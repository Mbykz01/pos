from django import forms

from .models import StoreProfile


class StoreProfileForm(forms.ModelForm):
    class Meta:
        model = StoreProfile
        fields = ['store_name', 'address', 'phone', 'receipt_footer', 'logo']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name != 'logo':
                field.widget.attrs.update({'class': 'field-input'})
