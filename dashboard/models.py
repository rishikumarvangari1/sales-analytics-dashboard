from django.conf import settings
from django.db import models

class Dataset(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    file_name = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file_name

class Sale(models.Model):
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE)
    order_id = models.CharField(max_length=50)
    order_date = models.DateField()
    product = models.CharField(max_length=100)
    category = models.CharField(max_length=100)
    region = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    cost = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.order_id