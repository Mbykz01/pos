from .models import StoreProfile


def store_profile(request):
    """Makes {{ store_profile }} available in every template, everywhere —
    used by the POS front screen to show the real store name/logo."""
    return {'store_profile': StoreProfile.get_solo()}
