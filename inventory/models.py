from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum
from django.urls import reverse


class Category(models.Model):
    """Optional grouping, e.g. 'Drinks', 'Provisions', 'Fuel', 'Cosmetics'."""

    name = models.CharField(max_length=80, unique=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    """
    One stock item sold in the shop.

    Stock logic (kept deliberately simple so the numbers always reconcile):
      quantity_added     -> total units ever brought into stock (set on create,
                             increased again any time the admin restocks)
      quantity_sold      -> derived: sum of every SaleItem ever sold for this product
      quantity_remaining -> derived: quantity_added - quantity_sold
    """

    name = models.CharField(max_length=150)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="products"
    )
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    sku = models.CharField("Code / Barcode", max_length=64, blank=True)

    cost_price = models.DecimalField(
        "Cost price (₦ per unit)", max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="What you pay to acquire one unit. Used to work out profit.",
    )
    selling_price = models.DecimalField(
        "Selling price (₦ per unit)", max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    quantity_added = models.PositiveIntegerField(
        "Quantity in stock (total ever added)", default=0
    )
    low_stock_threshold = models.PositiveIntegerField(
        default=5, help_text="Get a warning on the dashboard when remaining stock drops to this."
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("inventory:product_detail", args=[self.pk])

    # ---- derived figures, computed live so they can never drift out of sync ----

    @property
    def profit_per_unit(self) -> Decimal:
        return self.selling_price - self.cost_price

    @property
    def quantity_sold(self) -> int:
        total = self.sale_items.aggregate(total=Sum("quantity"))["total"]
        return total or 0

    @property
    def quantity_remaining(self) -> int:
        return self.quantity_added - self.quantity_sold

    @property
    def amount_sold(self) -> Decimal:
        """₦ value of everything sold so far, at selling price."""
        return self.selling_price * self.quantity_sold

    @property
    def amount_remaining(self) -> Decimal:
        """₦ value of stock still sitting on the shelf, at selling price."""
        return self.selling_price * self.quantity_remaining

    @property
    def total_profit(self) -> Decimal:
        return self.profit_per_unit * self.quantity_sold

    @property
    def is_low_stock(self) -> bool:
        return self.quantity_remaining <= self.low_stock_threshold

    @property
    def stock_value_at_cost(self) -> Decimal:
        """How much capital is tied up in the remaining shelf stock."""
        return self.cost_price * self.quantity_remaining


class StockLog(models.Model):
    """Audit trail every time stock is added/restocked, so history isn't lost."""

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="stock_logs")
    quantity_added = models.PositiveIntegerField()
    note = models.CharField(max_length=200, blank=True)
    created_by = models.ForeignKey(
        "auth.User", on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"+{self.quantity_added} {self.product.name} on {self.created_at:%Y-%m-%d}"
