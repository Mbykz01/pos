from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.db.models import Count, F, Sum
from django.shortcuts import redirect, render

from .decorators import admin_required
from .forms import StyledUserCreationForm


def admin_login(request):
    """The one sign-in screen, used by Staff and the Admin alike. Where you
    land afterwards depends on which kind of account it is."""
    if not User.objects.exists():
        return redirect('accounts:setup')

    if request.user.is_authenticated:
        return redirect('dashboard:home' if request.user.is_superuser else 'sales:till')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('dashboard:home' if form.get_user().is_superuser else 'sales:till')
        messages.error(request, "That name and password don't match our records. Try again.")
    else:
        form = AuthenticationForm(request)

    return render(request, 'accounts/login.html', {'form': form})


def first_run_setup(request):
    """
    Shown automatically on a brand-new install (no accounts yet) so the shop
    owner can create their own Admin login without touching a terminal.
    """
    if User.objects.exists():
        return redirect('accounts:login')

    if request.method == 'POST':
        form = StyledUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.is_staff = True
            user.is_superuser = True
            user.save(update_fields=['is_staff', 'is_superuser'])
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your till is ready — start by adding your first product.")
            return redirect('dashboard:home')
    else:
        form = StyledUserCreationForm()

    return render(request, 'accounts/first_run_setup.html', {'form': form})


def admin_logout(request):
    logout(request)
    messages.success(request, "Signed out.")
    return redirect('accounts:login')


@admin_required
def staff_list(request):
    """
    Sales totals for everyone who can ring up a sale — Staff *and* the
    Admin's own till activity. Previously this excluded the Admin entirely,
    which hid your own sales from your own totals page.
    """
    people = (
        User.objects
        .annotate(
            sale_count=Count('saletransaction', distinct=True),
            items_sold=Sum('saletransaction__items__quantity'),
            total_sales=Sum(F('saletransaction__items__quantity') * F('saletransaction__items__unit_price')),
            total_profit=Sum(F('saletransaction__items__quantity') * (
                F('saletransaction__items__unit_price') - F('saletransaction__items__unit_cost_price')
            )),
        )
        .order_by('-is_superuser', 'username')
    )
    return render(request, 'accounts/staff_list.html', {'staff': people})


@admin_required
def staff_add(request):
    if request.method == 'POST':
        form = StyledUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Staff login created for {user.username}.")
            return redirect('accounts:staff_list')
    else:
        form = StyledUserCreationForm()
    return render(request, 'accounts/staff_form.html', {'form': form})
