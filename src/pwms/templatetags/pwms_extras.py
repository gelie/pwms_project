"""Small template helpers shared across the PWMS pages."""

from django import template

from pwms.utils.documents import document_name as _document_name
from pwms.utils.richtext import render_rich_text as _render_rich_text

register = template.Library()


@register.filter
def document_name(url):
    """The file name at the end of a document URL (``""`` when it has none).

    Templates pair it with their own fallback:

        {{ bill.bill_document_url|document_name|default:"Download" }}
    """
    return _document_name(url)


@register.filter
def rich_text(value):
    """Server-sanitised rich text, for seeding the editor's DOM."""
    return _render_rich_text(value)
