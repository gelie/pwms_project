"""
Django management command to sync users from Oracle database (optimized for daily sync).

Membership and department resolution both use the curated group tree created by
``seed_structure``: :class:`pwms.membership.resolver.GroupResolver` maps Oracle's
``(CHILD_ORG_NAME, PARENT_ORG_NAME)`` pair onto it through
``pwms/membership/group_aliases.csv`` (built with ``audit_group_mapping``). The
Oracle-built group tree this command used to depend on is retired.

Key optimizations:
- Pre-loads all groups and roles into memory at start
- Batch processing with efficient queries
- Org groups/roles are looked up through the resolver; MP party + house-members
  groups (and the MP/Staff roles) are created on demand when missing
- Writes the ERP ``POSITIONDESC`` to ``User.positiondesc`` and links
  ``User.department`` to the resolved seeded group, so the profile reflects the
  same assignment that drives the memberships
- Optimized for speed (target: <2 minutes for 1600+ users)
- Users whose ``identity_source`` is not ``erp`` are managed in PWMS (Ministers
  appointed from outside the ERP, scraper placeholders, admin accounts): the
  sync never creates, updates or deactivates them, and it never ends their
  executive memberships
- Links each user to their manager from the Oracle ``EMPLOYEEID`` / ``SUPERVISORID``
  chain (``User.supervisor``) in a second pass, once every user exists; disable
  with ``--skip-supervisors``
- An Oracle organisation pair that does not resolve leaves the existing
  department and memberships untouched, and is listed at the end of the run

Usage:
    python manage.py sync_users_oracle
    python manage.py sync_users_oracle --dry-run
    python manage.py sync_users_oracle --verbose
    python manage.py sync_users_oracle --org-map path/to/aliases.csv
"""

from collections import Counter
from time import perf_counter

from django.core.management.base import CommandError
from django.utils import timezone

from pwms.management.commands.sync_base import OracleSyncBase
from pwms.membership.org_hierarchy import restore_acronym_case
from pwms.membership.resolver import GroupResolver, ResolverError
from pwms.membership.sync_service import MembershipSyncService
from pwms.models import Group, GroupMembership, Role, User
from pwms.models.groups import ParliamentTerm


class Command(OracleSyncBase):
    help = "Sync users from Oracle database (optimized for daily sync)"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.logger = self.setup_logging("oracle_user_sync")
        self.stats.update(
            {
                "oracle_users_fetched": 0,
                "local_users_found": 0,
                "new_users": 0,
                "updated_users": 0,
                "disabled_users": 0,
                "new_memberships": 0,
                "updated_memberships": 0,
                "deactivated_memberships": 0,
                "preserved_executive_memberships": 0,
                "skipped_local_users": 0,
                "fixed_passwords": 0,
                "supervisors_linked": 0,
                "supervisors_unresolved": 0,
                "departments_resolved": 0,
                "departments_unresolved": 0,
            }
        )
        self._role_cache = {}
        self._membership_sync: MembershipSyncService | None = None
        #: EMPLOYEEID -> User for every row handled this run; lets the supervisor
        #: pass resolve the chain even in a dry run, where nothing is written.
        self._employee_users: dict[str, User] = {}
        self._org_map: str | None = None
        self._term_number: int | None = None
        self._term: ParliamentTerm | None = None
        self._resolver: GroupResolver | None = None
        #: Oracle org pair -> unresolved department count, for the run report.
        self._unresolved_orgs: Counter[str] = Counter()

    def add_arguments(self, parser):
        self.add_common_arguments(parser)
        parser.add_argument(
            "--batch-size",
            type=int,
            default=100,
            help="Number of records to process in each batch (default: 100)",
        )
        parser.add_argument(
            "--force-update",
            action="store_true",
            help="Force update all users even if no changes detected",
        )
        parser.add_argument(
            "--skip-deactivation",
            action="store_true",
            help="Skip deactivation of users not found in Oracle",
        )
        parser.add_argument(
            "--skip-supervisors",
            action="store_true",
            help=(
                "Do not link users to their manager from the Oracle "
                "EMPLOYEEID / SUPERVISORID chain"
            ),
        )
        parser.add_argument(
            "--org-map",
            type=str,
            default=None,
            help=(
                "Alias CSV mapping Oracle org names to seeded paths "
                "(default: pwms/membership/group_aliases.csv)."
            ),
        )
        parser.add_argument(
            "--term",
            type=int,
            default=None,
            help=(
                "ParliamentTerm.number used to scope Houses (default: the term "
                "in force today)."
            ),
        )

    def handle(self, *args, **options):
        """Main command handler."""
        self.stats["start_time"] = perf_counter()
        self.validate_environment()

        if options["verbose"]:
            self.logger.setLevel(10)
            for handler in self.logger.handlers:
                handler.setLevel(10)

        dry_run = options["dry_run"]
        batch_size = options["batch_size"]
        force_update = options["force_update"]
        skip_deactivation = options["skip_deactivation"]
        skip_supervisors = options["skip_supervisors"]

        self._org_map = options["org_map"]
        self._term_number = options["term"]

        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    "🔍 DRY RUN MODE - No changes will be made to the database"
                )
            )
            self.logger.info("Starting Oracle user sync in DRY RUN mode")
        else:
            self.logger.info("Starting Oracle user sync")

        try:
            self.connect_to_oracle()
            self.sync_users(
                dry_run,
                batch_size,
                force_update,
                skip_deactivation,
                skip_supervisors,
            )

            if self.stats["errors"] == 0:
                self.stdout.write(
                    self.style.SUCCESS("✅ User sync completed successfully")
                )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f"⚠️  User sync completed with {self.stats['errors']} errors"
                    )
                )

        except CommandError:
            raise
        except Exception as e:
            self.logger.exception("User sync failed")
            self.stats["errors"] += 1
            raise CommandError(f"❌ User sync failed: {e!s}")

        finally:
            self.cleanup_connections()
            self.stats["end_time"] = perf_counter()
            self.print_summary()

    def sync_users(
        self,
        dry_run: bool,
        batch_size: int,
        force_update: bool,
        skip_deactivation: bool,
        skip_supervisors: bool,
    ):
        """Main sync logic with performance optimizations."""
        self.logger.info("🔄 Starting user synchronization...")

        oracle_users = self.fetch_oracle_users()
        self.stats["oracle_users_fetched"] = len(oracle_users)

        self.preload_groups_and_roles()

        existing_users = {
            user.idno_hmac: user
            for user in User.objects.filter(idno_hmac__isnull=False).exclude(
                idno_hmac=""
            )
        }
        existing_users_by_username = {u.username.lower(): u for u in User.objects.all()}

        # Count all existing users (by idno_hmac or username)
        total_existing = len(
            set(existing_users.values()) | set(existing_users_by_username.values())
        )
        self.stats["local_users_found"] = total_existing
        self.logger.info(
            f"📊 Found {total_existing} existing users in local database ({len(existing_users)} with idno_hmac, {len(existing_users_by_username)} total)"
        )

        oracle_user_items = list(oracle_users.items())
        total_batches = (len(oracle_user_items) + batch_size - 1) // batch_size

        self.logger.info(
            f"📦 Processing {len(oracle_user_items)} users in {total_batches} batches"
        )

        for batch_num in range(total_batches):
            start_idx = batch_num * batch_size
            end_idx = min(start_idx + batch_size, len(oracle_user_items))
            batch_users = oracle_user_items[start_idx:end_idx]

            self.logger.info(
                f"🔄 Processing batch {batch_num + 1}/{total_batches} ({len(batch_users)} users)"
            )

            self.process_user_batch(
                batch_users,
                existing_users,
                existing_users_by_username,
                force_update,
                dry_run,
            )

        if not skip_supervisors:
            self.assign_supervisors(oracle_users, dry_run)
        else:
            self.logger.info("⏭️  Skipping reporting-line assignment as requested")

        if not skip_deactivation:
            self.deactivate_missing_users(oracle_users, existing_users, dry_run)
        else:
            self.logger.info("⏭️  Skipping user deactivation as requested")

        self.logger.info("✅ User synchronization completed")

    def fetch_oracle_users(self) -> dict[str, tuple]:
        """Fetch users from Oracle database."""
        self.logger.info("📥 Fetching users from Oracle database...")

        query = """
            SELECT TITLE, LASTNAME, FIRSTNAME, MIDDLENAMES, EMAIL, IDNO, SEX,
                   POSITIONDESC, EMPLOYEETYPE, PARTYCODE, USERNAME, CHILD_ORG_NAME,
                   PARENT_ORG_NAME, EMPLOYEEID, SUPERVISORID
            FROM APPS.XXPER_PEOPLE_INTERFACE
            WHERE CURRENT_EMPLOYEE_FLAG = 'Y'
            AND ASSIGNMENT_STATUS = 'Active Assignment'
            AND EMAIL IS NOT NULL
            AND IDNO IS NOT NULL
            ORDER BY LASTNAME, FIRSTNAME
        """

        try:
            self.oracle_cursor.execute(query)
            rows = self.oracle_cursor.fetchall()

            oracle_users = {}
            duplicate_ids = []

            for row in rows:
                idno = row[5]
                if idno in oracle_users:
                    duplicate_ids.append(idno)
                    self.logger.warning(f"⚠️  Duplicate IDNO found: {idno}")
                    self.stats["warnings"] += 1
                else:
                    oracle_users[idno] = row

            if duplicate_ids:
                self.logger.warning(
                    f"⚠️  Found {len(duplicate_ids)} duplicate ID numbers"
                )

            self.logger.info(f"✅ Fetched {len(oracle_users)} users from Oracle")
            return oracle_users

        except Exception as e:
            self.logger.error(f"Failed to fetch users from Oracle: {e!s}")
            raise

    def preload_groups_and_roles(self):
        """Load the seeded group tree and roles into memory.

        The tree is indexed once through :class:`GroupResolver`, and the
        membership service receives the same resolver, so the department link
        and the memberships cannot disagree.
        """
        self.logger.info("📚 Pre-loading groups and roles into memory...")

        resolver = self._load_groups()

        for role in Role.objects.all():
            self._role_cache[role.name] = role

        self.logger.info(
            f"✅ Loaded {resolver.indexed_group_count} groups and "
            f"{len(self._role_cache)} roles"
        )

        self._membership_sync = MembershipSyncService(
            role_cache=self._role_cache,
            strip_group_code_prefix=self.strip_group_code_prefix,
            normalize_role_name=self.normalize_role_name,
            resolver=resolver,
        )

    def _load_groups(self) -> GroupResolver:
        """Index ``seed_structure``'s tree and validate the nodes this run needs."""
        self._term = self._resolve_term()
        try:
            self._resolver = GroupResolver.from_database(
                normalize=self._normalize_org_name,
                alias_file=self._org_map,
                term=self._term,
            )
        except ResolverError as exc:
            raise CommandError(str(exc)) from exc

        if self._resolver.alias_conflicts:
            self.logger.info(
                "Ignored ambiguous aliases: %s",
                ", ".join(self._resolver.alias_conflicts),
            )

        self.logger.info(
            "Resolving departments and staff memberships against the seeded group tree."
        )

        missing = []
        admin_root = self._resolver.admin_root
        secretary = (
            admin_root is not None
            and admin_root.children.filter(name="Secretary to Parliament").exists()
        )
        if not secretary:
            missing.append("Secretary to Parliament")
        if self._resolver.resolve_house("NA") is None:
            missing.append("National Assembly")
        if self._resolver.resolve_house("NCOP") is None:
            missing.append("National Council of Provinces")
        if missing:
            raise CommandError(
                "The seeded tree is incomplete: missing "
                + ", ".join(missing)
                + ". Run 'python manage.py seed_structure' first."
            )

        return self._resolver

    def _resolve_term(self) -> ParliamentTerm | None:
        if self._term_number is None:
            return GroupResolver.active_term()
        try:
            return ParliamentTerm.objects.get(number=self._term_number)
        except ParliamentTerm.DoesNotExist as exc:
            raise CommandError(
                f"ParliamentTerm number={self._term_number} does not exist."
            ) from exc

    def _normalize_org_name(self, raw: str) -> str:
        """Canonical PWMS spelling for a raw Oracle unit / cost-centre name."""
        return restore_acronym_case(self.strip_group_code_prefix(raw or ""))

    def _resolve_department_group(
        self, child_org_name: str | None, parent_org_name: str | None
    ) -> Group | None:
        """Resolve the user's home department from the Oracle org pair.

        Oracle's ``CHILD_ORG_NAME`` is the most specific unit (the section or
        cost centre); ``PARENT_ORG_NAME`` is its parent division.

        With the resolver the pair goes through the seeded tree: an alias hit
        first, then deterministic name matches. An unresolved pair returns
        ``None`` so the existing department is left alone, and is counted for
        the end-of-run report.
        """
        resolver = self._resolver
        if resolver is None:  # pragma: no cover - preload_groups_and_roles sets it
            return None

        no_child = not (child_org_name or "").strip()
        no_parent = not (parent_org_name or "").strip()
        if no_child and no_parent:
            # Oracle carries no organisation for this person; nothing to
            # resolve and nothing to report.
            return None

        resolution = resolver.resolve_org(child_org_name, parent_org_name)
        if resolution.resolved:
            self.stats["departments_resolved"] += 1
            return resolution.group

        self.stats["departments_unresolved"] += 1
        pair = f"{(child_org_name or '').strip()} / {(parent_org_name or '').strip()}"
        self._unresolved_orgs[pair] += 1
        return None

    def process_user_batch(
        self,
        batch_users: list,
        existing_users: dict,
        existing_users_by_username: dict,
        force_update: bool,
        dry_run: bool = False,
    ):
        """Process a batch of users with enhanced error handling."""
        batch_user_ids = []
        for idno, oracle_user in batch_users:
            id_hmac = User._compute_idno_hmac(idno or "")
            username = oracle_user[10]

            user = None
            if id_hmac and id_hmac in existing_users:
                user = existing_users[id_hmac]
            elif username and username.lower() in existing_users_by_username:
                user = existing_users_by_username[username.lower()]

            if user:
                batch_user_ids.append(user.id)

        existing_memberships = {}
        if batch_user_ids:
            memberships = GroupMembership.objects.filter(
                user_id__in=batch_user_ids
            ).select_related("group")

            for membership in memberships:
                key = (membership.user_id, membership.group_id)
                existing_memberships[key] = membership

        for idno, oracle_user in batch_users:
            try:
                self.process_single_user(
                    idno,
                    oracle_user,
                    existing_users,
                    existing_users_by_username,
                    existing_memberships,
                    force_update,
                    dry_run,
                )
            except Exception:
                username = oracle_user[10] if len(oracle_user) > 10 else "unknown"
                self.logger.exception(f"Error processing user {username}")
                self.stats["errors"] += 1

    def process_single_user(
        self,
        idno: str,
        oracle_user: tuple,
        existing_users: dict,
        existing_users_by_username: dict,
        existing_memberships: dict,
        force_update: bool,
        dry_run: bool = False,
    ):
        """Process a single user from Oracle data."""
        # Pad so a row from the test double (or an older query) that stops at
        # PARENT_ORG_NAME still unpacks; EMPLOYEEID / SUPERVISORID trail it.
        values = list(oracle_user or [])
        values += [""] * max(0, 15 - len(values))
        (
            _title,
            _lastname,
            _firstname,
            _middlenames,
            email,
            idno,
            sex,
            positiondesc,
            employeetype,
            _partycode,  # party is owned by the membership sync now
            username,
            child_org_name,
            parent_org_name,
            employee_id,
            _supervisor_id,
        ) = values[:15]
        # Strip to match _row_value() (which trims the supervisor chain), so a
        # VARCHAR the ERP pads with spaces still compares equal.
        employee_id = (employee_id or "").strip() or None
        positiondesc = (positiondesc or "").strip()

        name_data = self.normalize_name_fields(oracle_user)
        is_mp = employeetype == "Member"
        employee_type = "member" if is_mp else "staff"

        user = None
        id_hmac = User._compute_idno_hmac(idno or "")
        if id_hmac and id_hmac in existing_users:
            user = existing_users[id_hmac]
        elif username and username.lower() in existing_users_by_username:
            user = existing_users_by_username[username.lower()]

        if user is not None and user.identity_source != "erp":
            # The identity is owned by PWMS (e.g. a Minister appointed from
            # outside the ERP), so an Oracle row must not overwrite it - not
            # even the fields this sync otherwise treats as authoritative.
            self.stats["skipped_local_users"] += 1
            self.logger.warning(
                f"⏭️  Skipping locally managed user {user.username!r} "
                f"(identity_source={user.identity_source!r}); Oracle row for "
                f"{username!r} would overwrite it. Set identity_source='erp' "
                f"to hand this identity to the ERP sync."
            )
            return

        department = self._resolve_department_group(child_org_name, parent_org_name)

        if user:
            changes = []
            if user.username.lower() != username.lower():
                changes.append(f"username: {user.username} -> {username}")
            if user.email != email:
                changes.append(f"email: {user.email} -> {email}")
            if user.first_name != name_data["first_name"]:
                changes.append(
                    f"first_name: {user.first_name} -> {name_data['first_name']}"
                )
            if user.employee_type != employee_type:
                changes.append(
                    f"employee_type: {user.employee_type} -> {employee_type}"
                )
            if user.is_mp != is_mp:
                changes.append(f"is_mp: {user.is_mp} -> {is_mp}")
            if user.employee_id != employee_id:
                changes.append(f"employee_id: {user.employee_id} -> {employee_id}")
            if user.positiondesc != positiondesc:
                changes.append(
                    f"positiondesc: {user.positiondesc!r} -> {positiondesc!r}"
                )
            if department is not None and user.department_id != department.pk:
                previous = user.department.name if user.department_id else "—"
                changes.append(f"department: {previous} -> {department.name}")

            if changes or force_update:
                if not dry_run:
                    user.username = username.lower()
                    user.email = email
                    user.first_name = name_data["first_name"]
                    user.middle_name = name_data["middle_name"]
                    user.last_name = name_data["last_name"]
                    user.title = name_data["title"]
                    user.employee_type = employee_type
                    user.gender = sex.lower() if sex else ""
                    user.is_mp = is_mp
                    user.is_active = True
                    user.set_idno(idno or "")
                    user.employee_id = employee_id
                    user.positiondesc = positiondesc
                    if department is not None:
                        user.department = department
                    user.save()

                    if self.fix_bad_password_hash(user):
                        self.stats["fixed_passwords"] += 1

                self.stats["updated_users"] += 1
                if changes:
                    # Log only the record identifier and the number of changed
                    # fields: the field values include names and position titles.
                    self.logger.info(
                        "🔄 %sUpdated user id=%s (%d fields changed)",
                        "[DRY RUN] " if dry_run else "",
                        user.pk,
                        len(changes),
                    )
            else:
                if not dry_run and self.fix_bad_password_hash(user):
                    self.stats["fixed_passwords"] += 1

            self.handle_group_memberships(
                user, oracle_user, existing_memberships, dry_run
            )

        else:
            if not dry_run:
                user = User.objects.create(
                    username=username.lower(),
                    email=email,
                    first_name=name_data["first_name"],
                    middle_name=name_data["middle_name"],
                    last_name=name_data["last_name"],
                    title=name_data["title"],
                    employee_type=employee_type,
                    gender=sex.lower() if sex else "",
                    is_mp=is_mp,
                    is_active=True,
                    employee_id=employee_id,
                    positiondesc=positiondesc,
                    department=department,
                )
                user.set_idno(idno or "")
                user.save(update_fields=["idno_encrypted", "idno_hmac"])
                self.set_default_password(user)

                if id_hmac:
                    existing_users[id_hmac] = user
            else:
                user = User(
                    username=username.lower(),
                    email=email,
                    first_name=name_data["first_name"],
                    middle_name=name_data["middle_name"],
                    last_name=name_data["last_name"],
                    title=name_data["title"],
                    employee_type=employee_type,
                    gender=sex.lower() if sex else "",
                    is_mp=is_mp,
                    is_active=True,
                    employee_id=employee_id,
                    positiondesc=positiondesc,
                    department=department,
                )
                user.id = -1

            self.stats["new_users"] += 1
            self.logger.info(
                f"✨ {'[DRY RUN] ' if dry_run else ''}Created new user: {username} ({name_data['first_name']} {name_data['last_name']})"
            )

            self.handle_group_memberships(
                user, oracle_user, existing_memberships, dry_run
            )

        if employee_id:
            # Remember EMPLOYEEID -> User for this run so the supervisor pass can
            # resolve the chain even in a dry run (where the column is not
            # written) and without depending on processing order.
            self._employee_users[employee_id] = user

    def handle_group_memberships(
        self,
        user: User,
        oracle_user: tuple,
        existing_memberships: dict,
        dry_run: bool = False,
    ):
        """Handle group membership assignments via MembershipSyncService."""
        result = self._membership_sync.sync_user_membership(
            user=user,
            oracle_row=oracle_user,
            existing_memberships=existing_memberships,
            dry_run=dry_run,
        )

        self.stats["new_memberships"] += result.get("created", 0)
        self.stats["updated_memberships"] += result.get("updated", 0)
        # Party changes end the previous party membership rather than replacing it.
        self.stats["deactivated_memberships"] += result.get("ended", 0)
        # Skipped means a group/role could not be resolved for this user.
        self.stats["warnings"] += result.get("skipped", 0)

    def deactivate_missing_users(
        self,
        oracle_users: dict[str, tuple],
        existing_users: dict[str, User],
        dry_run: bool,
    ):
        """Deactivate local users that are no longer present in Oracle.

        Only ``identity_source == "erp"`` users are eligible: rows owned by
        PWMS (Ministers appointed from outside the ERP, scraper placeholders,
        admin accounts) are left active even when Oracle does not know them.
        Memberships in executive groups are never ended here either, so losing
        an ERP payroll record cannot silently end a political appointment.
        """
        oracle_hmacs = set(
            filter(
                None,
                [User._compute_idno_hmac(idno) for idno in oracle_users],
            )
        )
        local_hmacs = set(existing_users.keys())
        missing_hmacs = sorted(local_hmacs - oracle_hmacs)

        if not missing_hmacs:
            self.logger.info(
                "✅ No users to deactivate (all existing users are present in Oracle)"
            )
            return

        self.logger.info(
            f"🔄 Deactivating {len(missing_hmacs)} users not found in Oracle..."
        )
        today = timezone.now().date()

        for id_hmac in missing_hmacs:
            user = existing_users.get(id_hmac)
            if not user or not user.is_active:
                continue

            if user.identity_source != "erp":
                self.logger.debug(
                    f"Skipping locally managed user "
                    f"(identity_source={user.identity_source!r}): {user.username}"
                )
                continue

            active_qs = GroupMembership.objects.filter(user=user, is_active=True)
            # Political office and the committee's administering role outlive a
            # lost employment record: end only the memberships the ERP vouches
            # for, and preserve the protected ones.
            deactivatable_qs = active_qs.exclude(
                group__group_type__in=Group.EXECUTIVE_GROUP_TYPES
            ).exclude(role__name=Group.COMMITTEE_SECRETARY_ROLE)
            active_count = deactivatable_qs.count()
            preserved_count = active_qs.count() - active_count

            if preserved_count:
                self.stats["preserved_executive_memberships"] += preserved_count
                self.stats["warnings"] += 1
                self.logger.warning(
                    f"⚠️  {user.username} is missing from Oracle but still holds "
                    f"{preserved_count} protected membership(s); preserving them. "
                    f"Set identity_source='local' to keep this office holder's "
                    f"account active."
                )

            if not dry_run:
                try:
                    user.is_active = False
                    user.save(update_fields=["is_active"])

                    if active_count:
                        # Save row by row rather than a bulk ``update`` so the
                        # membership audit trail records each ended appointment
                        # (a queryset update bypasses the model signals).
                        for membership in deactivatable_qs:
                            membership.is_active = False
                            membership.end_date = today
                            membership.save(
                                update_fields=["is_active", "end_date", "updated_at"]
                            )
                except Exception:
                    self.logger.exception(f"Error deactivating user {user.username}")
                    self.stats["errors"] += 1
                    continue

            self.stats["disabled_users"] += 1
            self.stats["deactivated_memberships"] += active_count
            self.logger.info(
                f"{'[DRY RUN] ' if dry_run else ''}Deactivated user: {user.username}; "
                f"memberships deactivated: {active_count}; "
                f"executive memberships preserved: {preserved_count}"
            )

    #: Positions of EMPLOYEEID / SUPERVISORID in a fetcher row (appended last).
    EMPLOYEE_ID_INDEX = 13
    SUPERVISOR_ID_INDEX = 14

    @staticmethod
    def _row_value(row, index: int) -> str:
        """A row cell as a trimmed string, tolerating a short or NULL row."""
        if not row or index >= len(row):
            return ""
        value = row[index]
        if value is None:
            return ""
        return value.strip() if isinstance(value, str) else str(value)

    def assign_supervisors(self, oracle_users: dict[str, tuple], dry_run: bool = False):
        """Link each user to their manager from the Oracle SUPERVISORID chain.

        ``SUPERVISORID`` is the manager's ``EMPLOYEEID``, and both travel on the
        same rows, so the link is resolved *after* every user has been upserted -
        a report is routinely processed before the manager it points at exists.
        Matching goes through :attr:`User.employee_id`, so a manager who has since
        left the payroll (and is therefore absent from this feed) is still linked.

        A report whose manager is missing from the feed, or whose ``EMPLOYEEID``
        is not stored, is left **untouched** rather than cleared, so a resolved
        line is never silently dropped.
        """
        supervisor_of: dict[str, str] = {}
        for row in oracle_users.values():
            employee_id = self._row_value(row, self.EMPLOYEE_ID_INDEX)
            supervisor_id = self._row_value(row, self.SUPERVISOR_ID_INDEX)
            if employee_id and supervisor_id and employee_id != supervisor_id:
                supervisor_of[employee_id] = supervisor_id

        if not supervisor_of:
            self.logger.info("ℹ️  No supervisor links present in the Oracle feed")
            return

        wanted = set(supervisor_of) | set(supervisor_of.values())
        # This run's users first - that is what makes a dry run able to preview
        # the links, since nothing has been written to ``employee_id`` yet. Then
        # the database, for a manager absent from the feed but synced before.
        by_employee = dict(self._employee_users)
        missing = wanted - set(by_employee)
        if missing:
            for user in User.objects.filter(employee_id__in=missing):
                by_employee[user.employee_id] = user

        stored_ids = User.objects.exclude(employee_id__isnull=True).count()
        self.logger.info(
            f"🔗 Supervisor pass: {len(supervisor_of)} link(s) in the feed; "
            f"{len(self._employee_users)} employee id(s) recorded this run, "
            f"{stored_ids} store an employee_id in the database"
        )

        matched = changed = unresolved = 0
        updates = []
        for employee_id, supervisor_id in supervisor_of.items():
            report = by_employee.get(employee_id)
            manager = by_employee.get(supervisor_id)
            if report is None or manager is None or report is manager:
                unresolved += 1
                continue
            matched += 1
            if report.supervisor_id != manager.pk:
                changed += 1
                if not dry_run:
                    report.supervisor = manager
                    updates.append(report)

        if updates:
            User.objects.bulk_update(updates, ["supervisor"])

        self.stats["supervisors_linked"] += changed
        self.stats["supervisors_unresolved"] += unresolved
        self.logger.info(
            f"{'[DRY RUN] ' if dry_run else ''}Reporting line: {matched} resolved "
            f"({changed} updated), {unresolved} unresolved"
        )

    def normalize_name_fields(self, user_data: tuple) -> dict[str, str]:
        """Normalize and clean name fields from Oracle data."""
        title, lastname, firstname, middlenames = user_data[0:4]

        first_name = firstname.strip() if firstname else ""
        middle_name = middlenames.strip() if middlenames else ""
        last_name = lastname.strip() if lastname else ""

        if not first_name and middle_name:
            first_name = middle_name
            middle_name = ""
        elif not first_name:
            first_name = "UNKNOWN"
            self.stats["warnings"] += 1

        names = f"{first_name} {middle_name}".strip()
        initials = "".join([name[0].upper() for name in names.split() if name])

        return {
            "title": title.title().strip(".") if title else "",
            "first_name": first_name,
            "middle_name": middle_name,
            "last_name": last_name,
            "initials": initials,
        }

    def set_default_password(self, user) -> None:
        """Set default password for new users."""
        user.set_password("defaultpassword")
        user.save()

    def has_bad_password_hash(self, user) -> bool:
        """Check if user has an MD5-style password hash instead of proper Django hash."""
        if not user.password:
            return False
        return not user.password.startswith(("pbkdf2_sha256$", "argon2$", "bcrypt$"))

    def fix_bad_password_hash(self, user) -> bool:
        """Fix users with bad password hashes by setting default password."""
        if self.has_bad_password_hash(user):
            self.logger.debug(f"🔧 Fixing bad password hash for user: {user.username}")
            user.set_password("defaultpassword")
            user.save()
            return True
        return False

    def print_summary(self):
        """Print summary of user sync operation."""
        duration = self.stats["end_time"] - self.stats["start_time"]

        self.stdout.write("\n" + "=" * 80)
        self.stdout.write(self.style.SUCCESS("👥 ORACLE USER SYNC COMPLETED"))
        self.stdout.write("=" * 80)

        self.stdout.write(f"⏱️  Duration: {duration:.2f} seconds")
        if self.stats["oracle_users_fetched"] > 0:
            rate = self.stats["oracle_users_fetched"] / duration
            self.stdout.write(f"📈 Processing rate: {rate:.1f} users/second")

        self.stdout.write("\n📊 USER STATISTICS:")
        self.stdout.write(
            f"   Oracle users fetched: {self.stats['oracle_users_fetched']}"
        )
        self.stdout.write(f"   Local users found: {self.stats['local_users_found']}")
        self.stdout.write(f"   New users created: {self.stats['new_users']}")
        self.stdout.write(f"   Users updated: {self.stats['updated_users']}")
        self.stdout.write(f"   Users deactivated: {self.stats['disabled_users']}")
        self.stdout.write(
            f"   Skipped (locally managed): {self.stats['skipped_local_users']}"
        )

        self.stdout.write("\n👥 MEMBERSHIP STATISTICS:")
        self.stdout.write(f"   New memberships: {self.stats['new_memberships']}")
        self.stdout.write(
            f"   Updated memberships: {self.stats['updated_memberships']}"
        )
        self.stdout.write(
            f"   Deactivated memberships: {self.stats['deactivated_memberships']}"
        )
        self.stdout.write(
            "   Preserved executive memberships: "
            f"{self.stats['preserved_executive_memberships']}"
        )

        term_label = (
            f"{self._term.number} ({self._term.name})"
            if self._term is not None
            else "none"
        )
        self.stdout.write("\n🌱 SEEDED GROUP TREE:")
        self.stdout.write(f"   Term: {term_label}")
        self.stdout.write(
            "   Departments resolved / unresolved: "
            f"{self.stats['departments_resolved']} / "
            f"{self.stats['departments_unresolved']}"
        )
        for pair, count in self._unresolved_orgs.most_common(10):
            self.stdout.write(f"     {count:>4}  {pair or '—'}")

        self.stdout.write("\n🪜 REPORTING LINE:")
        self.stdout.write(
            f"   Supervisors linked / updated: {self.stats['supervisors_linked']}"
        )
        self.stdout.write(
            "   Unresolved (report or manager not matched): "
            f"{self.stats['supervisors_unresolved']}"
        )

        self.stdout.write("\n🔐 PASSWORD FIXES:")
        self.stdout.write(f"   Fixed password hashes: {self.stats['fixed_passwords']}")

        if self.stats["errors"] > 0:
            self.stdout.write(
                "\n" + self.style.ERROR(f"❌ ERRORS: {self.stats['errors']}")
            )
            self.stdout.write("   Check the log file for detailed error information.")

        if self.stats["warnings"] > 0:
            self.stdout.write(
                "\n" + self.style.WARNING(f"⚠️  WARNINGS: {self.stats['warnings']}")
            )

        if self.stats["errors"] == 0 and self.stats["warnings"] == 0:
            self.stdout.write(
                "\n" + self.style.SUCCESS("✅ No errors or warnings encountered")
            )

        self.stdout.write("\n📁 Log file: logs/oracle_user_sync.log")
        self.stdout.write("=" * 80)
