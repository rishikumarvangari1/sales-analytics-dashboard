
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .forms import UploadFileForm
from .models import Dataset, Sale


User = get_user_model()


class DashboardTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='ravi',
            password='test-pass-123'
        )

        self.other = User.objects.create_user(
            username='sita',
            password='test-pass-123'
        )

        self.add_sale(self.user, 'South', 90000)
        self.add_sale(self.other, 'North', 5000)

    def add_sale(self, user, region, price):
        dataset = Dataset.objects.create(
            user=user,
            file_name='test.csv'
        )

        Sale.objects.create(
            dataset=dataset,
            order_id='T1',
            order_date='2026-12-01',
            product='Laptop',
            category='Electronics',
            region=region,
            quantity=1,
            unit_price=price,
            cost=1000,
        )

    def test_login_is_required(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 302)

    def test_user_sees_only_own_sales(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['revenue'], 90000)

    def test_region_filter(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('home'),
            {'region': 'North'}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['revenue'], 0)

    def test_excel_export(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('export'))

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            'sales_report.xlsx',
            response['Content-Disposition']
        )

    def test_history_page(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('history'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'test.csv')

    def test_history_shows_only_own_datasets(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('history'))

        self.assertEqual(len(response.context['datasets']), 1)

    def test_delete_dataset(self):
        self.client.force_login(self.user)

        dataset = Dataset.objects.filter(
            user=self.user
        ).first()

        response = self.client.post(
            reverse('delete_dataset', args=[dataset.id])
        )

        self.assertEqual(response.status_code, 302)
        dataset.refresh_from_db()
        self.assertTrue(dataset.is_deleted)
        self.assertIsNotNone(dataset.deleted_at)

    def test_cannot_delete_another_users_dataset(self):
        self.client.force_login(self.user)

        dataset = Dataset.objects.filter(
            user=self.other
        ).first()

        response = self.client.post(
            reverse('delete_dataset', args=[dataset.id])
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            Dataset.objects.filter(id=dataset.id).exists()
        )

    def test_csv_upload_rejects_non_csv(self):
        uploaded_file = SimpleUploadedFile(
            'sales.pdf',
            b'test content',
            content_type='application/pdf'
        )

        form = UploadFileForm(files={'file': uploaded_file})

        self.assertFalse(form.is_valid())

    def test_csv_upload_rejects_empty_file(self):
        uploaded_file = SimpleUploadedFile(
            'empty.csv',
            b'',
            content_type='text/csv'
        )

        form = UploadFileForm(files={'file': uploaded_file})

        self.assertFalse(form.is_valid())

    def test_csv_upload_successfully_saves_records(self):
        self.client.force_login(self.user)

        csv_content = (
            'order_id,order_date,product,category,region,'
            'quantity,unit_price,cost\n'
            'A101,2026-12-01,Laptop,Electronics,South,2,50000,40000\n'
        )

        uploaded_file = SimpleUploadedFile(
            'sales.csv',
            csv_content.encode('utf-8'),
            content_type='text/csv'
        )

        response = self.client.post(
            reverse('upload'),
            {'file': uploaded_file}
        )

        self.assertEqual(response.status_code, 302)

        dataset = Dataset.objects.filter(
            user=self.user,
            file_name='sales.csv'
        ).first()

        self.assertIsNotNone(dataset)
        self.assertEqual(dataset.total_rows, 1)
        self.assertEqual(dataset.removed_rows, 0)
        self.assertEqual(dataset.quality_report['valid_rows'], 1)

        self.assertTrue(
            Sale.objects.filter(
                dataset=dataset,
                order_id='A101'
            ).exists()
        )

    def test_csv_upload_records_rejected_rows(self):
        self.client.force_login(self.user)

        csv_content = (
            'order_id,order_date,product,category,region,'
            'quantity,unit_price,cost\n'
            'A101,2026-12-01,Laptop,Electronics,South,2,50000,40000\n'
            'A102,invalid-date,Mouse,Accessories,North,1,500,200\n'
        )

        uploaded_file = SimpleUploadedFile(
            'quality_test.csv',
            csv_content.encode('utf-8'),
            content_type='text/csv'
        )

        response = self.client.post(
            reverse('upload'),
            {'file': uploaded_file}
        )

        self.assertEqual(response.status_code, 302)

        dataset = Dataset.objects.get(
            user=self.user,
            file_name='quality_test.csv'
        )

        self.assertEqual(dataset.total_rows, 2)
        self.assertEqual(dataset.removed_rows, 1)
        self.assertEqual(dataset.quality_report['valid_rows'], 1)
        self.assertEqual(dataset.quality_report['rejected_rows'], 1)

        self.assertIn(
            'Invalid order dates',
            dataset.quality_report['rejection_reasons']
        )

    def test_sale_rejects_zero_quantity(self):
        dataset = Dataset.objects.create(
            user=self.user,
            file_name='constraint_test.csv'
        )

        with self.assertRaises(Exception):
            Sale.objects.create(
                dataset=dataset,
                order_id='INVALID',
                order_date='2026-12-01',
                product='Laptop',
                category='Electronics',
                region='South',
                quantity=0,
                unit_price=1000,
                cost=500
            )
