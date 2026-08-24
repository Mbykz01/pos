from django.contrib import messages
from django.db.models import Count, F, Sum
from django.db.models.functions import TruncDate
from django.shortcuts import redirect, render
from django.utils import timezone

from accounts.decorators import admin_required
from inventory.models import Product
from sales.models import SaleItem, SaleTransaction

from .charts import build_pie_slices, build_weekly_trend
from .forms import StoreProfileForm
from .models import StoreProfile


def _day_bounds(day):
    """Timezone-aware start/end for a calendar day, since SQLite has no native date type."""
    start = timezone.make_aware(timezone.datetime.combine(day, timezone.datetime.min.time()))
    end = start + timezone.timedelta(days=1)
    return start, end


@admin_required
def home(request):
    today = timezone.localdate()
    start, end = _day_bounds(today)

    todays_items = SaleItem.objects.filter(transaction__created_at__gte=start, transaction__created_at__lt=end)
    today_totals = todays_items.aggregate(
        amount=Sum(F('unit_price') * F('quantity')),
        profit=Sum((F('unit_price') - F('unit_cost_price')) * F('quantity')),
        items_sold=Sum('quantity'),
    )

    # Today's sales broken down by who made them — this is the per-staff
    # visibility the back office is for.
    by_staff = (
        SaleTransaction.objects.filter(created_at__gte=start, created_at__lt=end)
        .values('cashier__username')
        .annotate(
            sale_count=Count('pk', distinct=True),
            items_sold=Sum('items__quantity'),
            amount=Sum(F('items__quantity') * F('items__unit_price')),
            profit=Sum(F('items__quantity') * (F('items__unit_price') - F('items__unit_cost_price'))),
        )
        .order_by('-amount')
    )

    products = Product.objects.filter(is_active=True)
    low_stock = [p for p in products if p.is_low_stock]
    out_of_stock = [p for p in low_stock if p.quantity_remaining <= 0]

    recent_sales = (
        SaleTransaction.objects.filter(created_at__gte=start, created_at__lt=end)
        .select_related('cashier')
        .order_by('-created_at')[:8]
    )

    # Last 7 days (including today), for the bar chart — always shows the
    # same number of days regardless of how recently the shop opened.
    daily_rows = []
    for i in range(6, -1, -1):
        day = today - timezone.timedelta(days=i)
        d_start, d_end = _day_bounds(day)
        amount = (
            SaleItem.objects.filter(transaction__created_at__gte=d_start, transaction__created_at__lt=d_end)
            .aggregate(amount=Sum(F('unit_price') * F('quantity')))['amount']
            or 0
        )
        daily_rows.append({'label': day.strftime('%a'), 'date': day, 'amount': amount})
    weekly_trend, weekly_max = build_weekly_trend(daily_rows)

    # Top products by all-time revenue, for the pie chart. Uses the actual
    # price each item sold at (SaleItem.unit_price), not today's price, so
    # this stays accurate even after a price change.
    TOP_N = 5
    product_revenue = list(
        Product.objects.annotate(revenue=Sum(F('sale_items__quantity') * F('sale_items__unit_price')))
        .filter(revenue__gt=0)
        .order_by('-revenue')
    )
    pie_items = [(p.name, float(p.revenue)) for p in product_revenue[:TOP_N]]
    rest = product_revenue[TOP_N:]
    if rest:
        pie_items.append(('Other', sum(float(p.revenue) for p in rest)))
    pie_slices, pie_total = build_pie_slices(pie_items)

    return render(request, 'dashboard/home.html', {
        'today': today,
        'today_amount': today_totals['amount'] or 0,
        'today_profit': today_totals['profit'] or 0,
        'today_items_sold': today_totals['items_sold'] or 0,
        'by_staff': by_staff,
        'product_count': products.count(),
        'low_stock': low_stock,
        'out_of_stock_count': len(out_of_stock),
        'recent_sales': recent_sales,
        'weekly_trend': weekly_trend,
        'weekly_max': weekly_max,
        'pie_slices': pie_slices,
        'pie_total': pie_total,
    })


@admin_required
def reports(request):
    """
    Daily profit history — grows by one row every day a sale is made,
    exactly the running, ever-increasing ledger requested. Back office only.
    """
    daily = (
        SaleItem.objects.annotate(day=TruncDate('transaction__created_at'))
        .values('day')
        .annotate(
            amount=Sum(F('unit_price') * F('quantity')),
            profit=Sum((F('unit_price') - F('unit_cost_price')) * F('quantity')),
            items_sold=Sum('quantity'),
        )
        .order_by('-day')
    )

    grand_total_profit = sum((row['profit'] or 0) for row in daily)
    grand_total_amount = sum((row['amount'] or 0) for row in daily)

    return render(request, 'dashboard/reports.html', {
        'daily': daily,
        'grand_total_profit': grand_total_profit,
        'grand_total_amount': grand_total_amount,
    })


@admin_required
def store_settings(request):
    profile = StoreProfile.get_solo()

    if request.method == 'POST':
        form = StoreProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Store details updated — they'll show on the next receipt.")
            return redirect('dashboard:store_settings')
    else:
        form = StoreProfileForm(instance=profile)

    return render(request, 'dashboard/store_settings.html', {'form': form, 'profile': profile})
