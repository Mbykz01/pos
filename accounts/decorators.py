"""
Back-office access check.

Both Staff and the Admin are real, authenticated Django users now — so
@login_required alone is NOT enough to keep Staff out of the back office.
Every back-office view must use @admin_required instead.
"""
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def admin_required(view_func):
    """Allow only the Admin (superuser). Staff get bounced back to the till."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        messages.error(request, "That page is only available to the Admin.")
        return redirect('sales:till')
    return wrapper
