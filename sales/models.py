import uuid
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone

from inventory.models import Product


def generate_receipt_no() -> str:
    """e.g. RC-20260621-4F2A — date-stamped so receipts sort and read naturally."""
    return f"RC-{timezone.now():%Y%m%d}-{uuid.uuid4().hex[:4].upper()}"


class SaleTransaction(models.Model):
    """One till transaction / one printed receipt. May contain several products."""

    receipt_no = models.CharField(max_length=32, unique=True, default=generate_receipt_no)
    cashier = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        help_text="Whoever was signed in at the till when this sale was made.",
    )
    customer_name = models.CharField(max_length=120, blank=True)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.receipt_no

    def get_absolute_url(self):
        return reverse("sales:receipt", args=[self.pk])

    @property
    def total_amount(self) -> Decimal:
        return sum((item.subtotal for item in self.items.all()), Decimal("0.00"))

    @property
    def total_profit(self) -> Decimal:
        return sum((item.profit_subtotal for item in self.items.all()), Decimal("0.00"))

    @property
    def total_items(self) -> int:
        return sum(item.quantity for item in self.items.all())

    @property
    def balance_due(self) -> Decimal:
        return self.total_amount - self.amount_paid

    @property
    def balance_owing(self) -> Decimal:
        """Positive amount the customer still owes, or 0 if fully paid/overpaid."""
        return max(self.balance_due, Decimal('0.00'))

    @property
    def change_due(self) -> Decimal:
        """Positive change to hand back to the customer, or 0 if nothing's owed."""
        return max(-self.balance_due, Decimal('0.00'))


class SaleItem(models.Model):
    """
    One product line on a receipt. Prices/profit are snapshotted at sale time
    so a later price change on the Product never rewrites sales history.
    """

    transaction = models.ForeignKey(SaleTransaction, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="sale_items")
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    unit_cost_price = models.DecimalField(max_digits=12, decimal_places=2)

    @property
    def subtotal(self) -> Decimal:
        return self.unit_price * self.quantity

    @property
    def profit_subtotal(self) -> Decimal:
        return (self.unit_price - self.unit_cost_price) * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"
