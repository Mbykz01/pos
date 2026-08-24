from django.db import models


class StoreProfile(models.Model):
    """
    Singleton-style settings for the business running this till.
    Whatever is saved here prints at the top of every receipt.
    """

    store_name = models.CharField(max_length=150, default="My Store")
    address = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    receipt_footer = models.CharField(
        max_length=200, blank=True, default="Thank you for your patronage!"
    )
    logo = models.ImageField(upload_to="store/", blank=True, null=True)

    class Meta:
        verbose_name = "Store profile"
        verbose_name_plural = "Store profile"

    def __str__(self):
        return self.store_name

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
