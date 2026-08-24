from django.contrib import admin

from .models import SaleItem, SaleTransaction


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0


@admin.register(SaleTransaction)
class SaleTransactionAdmin(admin.ModelAdmin):
    list_display = ['receipt_no', 'customer_name', 'cashier', 'created_at']
    inlines = [SaleItemInline]
