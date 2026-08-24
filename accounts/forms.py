from django.contrib.auth.forms import UserCreationForm


class StyledUserCreationForm(UserCreationForm):
    """Username + password. Used both for the one-time Admin setup and for
    creating Staff logins — the only difference is which flags get set
    afterwards in the view, not anything in this form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'field-input'})
