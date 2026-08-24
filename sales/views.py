from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from inventory.models import Product

from .models import SaleItem, SaleTransaction

CART_SESSION_KEY = 'till_cart'


def _get_cart(request):
    return request.session.setdefault(CART_SESSION_KEY, {})


def _cart_lines(request):
    """Turn the {product_id: qty} session cart into rich rows for display."""
    cart = _get_cart(request)
    lines = []
    total = Decimal('0.00')
    for product_id, qty in cart.items():
        try:
            product = Product.objects.get(pk=product_id, is_active=True)
        except Product.DoesNotExist:
            continue
        subtotal = product.selling_price * qty
        total += subtotal
        lines.append({'product': product, 'quantity': qty, 'subtotal': subtotal})
    return lines, total


@login_required
def till(request):
    products = Product.objects.filter(is_active=True).select_related('category')

    query = request.GET.get('q', '').strip()
    if query:
        products = products.filter(name__icontains=query)

    cart = _get_cart(request)
    in_stock_products = []
    for p in products:
        if p.quantity_remaining > 0:
            p.cart_qty = cart.get(str(p.pk), 0)
            in_stock_products.append(p)

    lines, total = _cart_lines(request)

    return render(request, 'sales/till.html', {
        'products': in_stock_products,
        'lines': lines,
        'total': total,
        'query': query,
    })


@login_required
@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    cart = _get_cart(request)
    key = str(product_id)
    current_qty = cart.get(key, 0)

    if current_qty + 1 > product.quantity_remaining:
        messages.error(request, f"Only {product.quantity_remaining} units of {product.name} left in stock.")
    else:
        cart[key] = current_qty + 1
        request.session.modified = True

    return redirect('sales:till')


@login_required
@require_POST
def cart_remove(request, product_id):
    cart = _get_cart(request)
    key = str(product_id)
    if key in cart:
        cart[key] -= 1
        if cart[key] <= 0:
            del cart[key]
        request.session.modified = True
    return redirect('sales:till')


@login_required
@require_POST
def cart_clear(request):
    request.session[CART_SESSION_KEY] = {}
    return redirect('sales:till')


@login_required
def checkout(request):
    if request.method != 'POST':
        return redirect('sales:till')

    lines, total = _cart_lines(request)
    if not lines:
        messages.error(request, "The cart is empty — add at least one item before checking out.")
        return redirect('sales:till')

    customer_name = request.POST.get('customer_name', '').strip()
    amount_paid_raw = request.POST.get('amount_paid', '').strip()
    try:
        amount_paid = Decimal(amount_paid_raw) if amount_paid_raw else total
    except Exception:
        amount_paid = total
    if amount_paid < 0:
        amount_paid = total

    try:
        with transaction.atomic():
            # Re-check stock right before committing, in case two sales raced each other.
            for line in lines:
                product = Product.objects.select_for_update().get(pk=line['product'].pk)
                if line['quantity'] > product.quantity_remaining:
                    raise ValueError(f"Not enough stock left for {product.name}.")

            sale = SaleTransaction.objects.create(
                cashier=request.user,
                customer_name=customer_name,
                amount_paid=amount_paid,
            )
            for line in lines:
                product = line['product']
                SaleItem.objects.create(
                    transaction=sale,
                    product=product,
                    quantity=line['quantity'],
                    unit_price=product.selling_price,
                    unit_cost_price=product.cost_price,
                )
    except ValueError as exc:
        messages.error(request, str(exc))
        return redirect('sales:till')

    request.session[CART_SESSION_KEY] = {}
    messages.success(request, f"Sale completed — receipt {sale.receipt_no}.")
    return redirect('sales:receipt', pk=sale.pk)


@login_required
def receipt(request, pk):
    sale = get_object_or_404(SaleTransaction, pk=pk)
    return render(request, 'sales/receipt.html', {'sale': sale})


@login_required
def sale_history(request):
    sales = (
        SaleTransaction.objects.select_related('cashier')
        .prefetch_related('items__product')
        .all()
    )
    return render(request, 'sales/sale_history.html', {
        'sales': sales,
        # Profit is back-office information — Staff never see it, even here.
        'can_see_profit': request.user.is_superuser,
        # The Admin reaches this page from the back-office sidebar and should
        # stay inside that shell; Staff reach it from the till's "Receipts"
        # button and get the same full-screen shell the till itself uses.
        'base_template': 'base.html' if request.user.is_superuser else 'pos_base.html',
    })
