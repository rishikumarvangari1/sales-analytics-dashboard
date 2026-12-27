
from django.conf import settings
from django.db import models
from django.db.models import Q


class Dataset(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='datasets'
    )

    file_name = models.CharField(max_length=255)

    uploaded_at = models.DateTimeField(auto_now_add=True)

    total_rows = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    removed_rows = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    quality_report = models.JSONField(
        default=dict,
        blank=True
    )

    def __str__(self):
        return self.file_name

    class Meta:
        ordering = ['-uploaded_at']


class Sale(models.Model):
    dataset = models.ForeignKey(
        Dataset,
        on_delete=models.CASCADE,
        related_name='sales'
    )

    order_id = models.CharField(max_length=50)

    order_date = models.DateField()

    product = models.CharField(max_length=100)

    category = models.CharField(max_length=100)

    region = models.CharField(max_length=100)

    quantity = models.PositiveIntegerField()

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    cost = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return self.order_id

    class Meta:
        ordering = ['-order_date']

        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gt=0),
                name='sale_quantity_greater_than_zero'
            ),
            models.CheckConstraint(
                condition=Q(unit_price__gte=0),
                name='sale_unit_price_nonnegative'
            ),
            models.CheckConstraint(
                condition=Q(cost__gte=0),
                name='sale_cost_nonnegative'
            ),
        ]
