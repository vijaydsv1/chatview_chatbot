import markdown2
import bleach
import requests
from django.utils.safestring import mark_safe


ALLOWED_TAGS = [
    'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
    'p', 'br', 'hr',
    'strong', 'em', 'b', 'i', 'u',
    'ul', 'ol', 'li',
    'blockquote', 'code', 'pre',
    'a', 'img',
    'table', 'thead', 'tbody', 'tr', 'th', 'td',
    'div', 'span'
]

ALLOWED_ATTRIBUTES = {
    'a': ['href', 'title', 'target', 'rel'],
    'img': ['src', 'alt', 'title', 'width', 'height'],
    'code': ['class'],
    'pre': ['class'],
    'div': ['class'],
    'span': ['class']
}

def render_markdown(text):
    """Convert markdown text to sanitized HTML"""
    if not text:
        return ""
    
   
    html = markdown2.markdown(
        text,
        extras=[
            'fenced-code-blocks',
            'code-friendly',
            'tables',
            'strike',
            'task_list',
            'header-ids',
            'toc',
            'footnotes',
            'cuddled-lists'
        ]
    )
    
   
    clean_html = bleach.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        strip=True
    )
    
    return mark_safe(clean_html)

def fetch_url(url):
    """Fetch content from a given URL."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  
        return {
            'status': 'success',
            'data': response.text
        }
    except requests.exceptions.RequestException as e:
        return {
            'status': 'error',
            'message': str(e)
        }
