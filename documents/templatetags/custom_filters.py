from django import template
import os

register = template.Library()

@register.filter(name='get_file_extension')
def get_file_extension(filename):
    """Get the file extension from a filename"""
    if not filename:
        return ''
    return os.path.splitext(filename)[1][1:]


@register.filter
def file_extension(filename):
    if not filename:
        return 'file'
    return filename.lower().split('.')[-1] if '.' in filename else 'file'