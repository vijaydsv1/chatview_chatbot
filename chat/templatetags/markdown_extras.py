from django import template
from chat.utils import render_markdown

register = template.Library()

@register.filter(name='markdown')
def markdown_filter(value):
    """Convert markdown text to HTML"""
    return render_markdown(value)
