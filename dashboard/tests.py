from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Dataset, Sale


class DashboardTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ravi', password='test-pass-123')
        self.other = User.objects.create_user(username='sita', password='test-pass-123')
        self.add_sale(self.user, 'South', 90000)
        self.add_sale(self.other, 'North', 5000)

    def add_sale(self, user, region, price):
        dataset = Dataset.objects.create(user=user, file_name='test.csv')
        Sale.objects.create(
            dataset=dataset, order_id='T1', order_date='2026-12-01',
            product='Laptop', category='Electronics', region=region,
            quantity=1, unit_price=price, cost=1000,
        )

    def test_login_is_required(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 302)

    def test_user_sees_only_own_sales(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('home'))
        self.assertEqual(response.context['revenue'], 90000)

    def test_region_filter(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('home'), {'region': 'North'})
        self.assertEqual(response.context['revenue'], 0)

    def test_excel_export(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('export'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('sales_report.xlsx', response['Content-Disposition'])