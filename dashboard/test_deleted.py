from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Dataset, Sale


class DeletedDataTests(TestCase):
    def test_deleted_sales_are_not_counted(self):
        user = get_user_model().objects.create_user('gone', password='test-pass-123')
        dataset = Dataset.objects.create(user=user, file_name='a.csv', is_deleted=True)
        Sale.objects.create(dataset=dataset, order_id='D1', order_date='2026-12-01',
                            product='Laptop', category='Electronics', region='South',
                            quantity=1, unit_price=500, cost=100)
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse('home')).context['revenue'], 0)
