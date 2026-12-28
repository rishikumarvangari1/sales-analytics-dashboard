from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from config.urls import urlpatterns
from .models import Sale

FIELDS = ['order_id', 'order_date', 'product', 'category',
          'region', 'quantity', 'unit_price', 'cost']


class SmokeTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user('smoke', password='test-pass-123')
        self.client.force_login(user)

    def test_mapping_import_and_all_pages(self):
        data = ','.join(FIELDS) + '\nMAP001,2026-12-20,Mouse,Electronics,South,2,500,300\n'
        post = {field: field for field in FIELDS}
        post['mapping_only'] = '1'
        post['csv_file'] = SimpleUploadedFile('map.csv', data.encode(), 'text/csv')
        with self.subTest(page='mapping import'):
            response = self.client.post(reverse('csv_column_mapping'), post)
            self.assertEqual(response.status_code, 302)
            self.assertTrue(Sale.objects.filter(order_id='MAP001').exists())

        for pattern in urlpatterns:
            name = getattr(pattern, 'name', None)
            if name and '<' not in str(pattern.pattern):
                with self.subTest(page=name):
                    self.assertLess(self.client.get(reverse(name)).status_code, 500)
