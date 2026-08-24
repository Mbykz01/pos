from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import admin_required

from .forms import CategoryForm, ProductForm, RestockForm
from .models import Category, Product


@admin_required
def product_list(request):
    products = Product.objects.select_related('category').all()

    query = request.GET.get('q', '').strip()
    if query:
        products = products.filter(Q(name__icontains=query) | Q(sku__icontains=query))

    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)

    low_stock_only = request.GET.get('low_stock') == '1'
    if low_stock_only:
        products = [p for p in products if p.is_low_stock]

    categories = Category.objects.all()
    return render(request, 'inventory/product_list.html', {
        'products': products,
        'categories': categories,
        'query': query,
        'selected_category': category_id,
        'low_stock_only': low_stock_only,
    })


@admin_required
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'inventory/product_detail.html', {'product': product})


@admin_required
def product_add(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"{product.name} added to inventory.")
            return redirect('inventory:product_list')
    else:
        form = ProductForm()
    return render(request, 'inventory/product_form.html', {
        'form': form, 'title': 'Add a product',
    })


@admin_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f"{product.name} updated.")
            return redirect('inventory:product_detail', pk=product.pk)
    else:
        form = ProductForm(instance=product)
    return render(request, 'inventory/product_form.html', {
        'form': form, 'title': f'Edit {product.name}', 'product': product,
    })


@admin_required
def product_restock(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = RestockForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.product = product
            log.created_by = request.user
            log.save()
            product.quantity_added += log.quantity_added
            product.save(update_fields=['quantity_added'])
            messages.success(request, f"Added {log.quantity_added} units to {product.name}.")
            return redirect('inventory:product_detail', pk=product.pk)
    else:
        form = RestockForm()
    return render(request, 'inventory/restock_form.html', {'form': form, 'product': product})


@admin_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        name = product.name
        product.is_active = False
        product.save(update_fields=['is_active'])
        messages.success(request, f"{name} removed from the active catalogue.")
        return redirect('inventory:product_list')
    return render(request, 'inventory/product_confirm_delete.html', {'product': product})


@admin_required
def category_add(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Category added.")
            return redirect('inventory:product_add')
    else:
        form = CategoryForm()
    return render(request, 'inventory/category_form.html', {'form': form})
