from django import forms

from .models import Category, Product, StockLog


class _StyledFormMixin:
    """Apply the shared field-input class to every widget except checkboxes."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({'class': 'h-4 w-4 rounded border-ink/20 text-ledger'})
            else:
                field.widget.attrs.update({'class': 'field-input'})


class ProductForm(_StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name', 'category', 'image', 'sku',
            'cost_price', 'selling_price',
            'quantity_added', 'low_stock_threshold',
        ]
        labels = {
            'quantity_added': 'Opening stock quantity',
        }
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Peak Milk 400g'}),
            'sku': forms.TextInput(attrs={'placeholder': 'Optional'}),
        }


class RestockForm(_StyledFormMixin, forms.ModelForm):
    class Meta:
        model = StockLog
        fields = ['quantity_added', 'note']
        labels = {'quantity_added': 'Quantity to add'}
        widgets = {
            'note': forms.TextInput(attrs={'placeholder': 'e.g. New delivery from supplier'}),
        }


class CategoryForm(_StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
