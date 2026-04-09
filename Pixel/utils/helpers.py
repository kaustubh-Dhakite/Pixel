"""Utility helper functions."""
from datetime import datetime


def format_currency(amount):
    """Format a number as Indian Rupee currency."""
    if amount is None:
        return '₹0.00'
    return f'₹{amount:,.2f}'


def time_ago(dt):
    """Return a human-readable time difference."""
    if not dt:
        return 'Unknown'
    now = datetime.utcnow()
    diff = now - dt
    seconds = diff.total_seconds()

    if seconds < 60:
        return 'Just now'
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f'{minutes} min{"s" if minutes > 1 else ""} ago'
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f'{hours} hour{"s" if hours > 1 else ""} ago'
    elif seconds < 604800:
        days = int(seconds / 86400)
        return f'{days} day{"s" if days > 1 else ""} ago'
    else:
        return dt.strftime('%b %d, %Y')


def truncate_text(text, length=100):
    """Truncate text to specified length."""
    if not text:
        return ''
    if len(text) <= length:
        return text
    return text[:length].rsplit(' ', 1)[0] + '...'


def get_status_badge_class(status):
    """Return CSS class for order status badge."""
    status_classes = {
        'pending': 'badge-warning',
        'processing': 'badge-info',
        'shipped': 'badge-primary',
        'delivered': 'badge-success',
        'cancelled': 'badge-danger'
    }
    return status_classes.get(status, 'badge-secondary')
