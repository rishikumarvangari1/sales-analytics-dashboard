from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Q


class Dataset(models.Model):
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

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


class SalesTarget(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sales_targets"
    )

    year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(2000), MaxValueValidator(2100)]
    )

    month = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)]
    )

    target_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-year", "-month"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "year", "month"],
                name="unique_user_monthly_sales_target"
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.month}/{self.year}"


class Notification(models.Model):
    CATEGORY_CHOICES = [
        ("info", "Information"),
        ("success", "Success"),
        ("warning", "Warning"),
        ("danger", "Important"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications"
    )
    title = models.CharField(max_length=150)
    message = models.TextField()
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="info"
    )
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class SavedDashboardFilter(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="saved_dashboard_filters"
    )
    name = models.CharField(max_length=100)
    filters = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "name"],
                name="unique_saved_filter_name_per_user"
            )
        ]

    def __str__(self):
        return self.name
