from dashboard import executive_pdf_views
from dashboard import profit_what_if_views
from dashboard import abc_analysis_views
from dashboard import anomaly_views
from dashboard import basket_analysis_views
from dashboard import automated_report_views
from dashboard import restore_views
from dashboard import column_mapping_views
from dashboard import forecast_views
from dashboard import customer_analytics_views
from dashboard import date_range_views
from dashboard import saved_filter_views
from dashboard import audit_views
from dashboard import password_views
from dashboard import profile_views
from dashboard import regional_comparison_views
from dashboard import yearly_trend_views
"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from dashboard import notification_views

from dashboard import views, profitability_views, order_analytics_views, rename_views, statistics_views, search_views, missing_data_views, high_value_views, duplicate_views, alert_views, category_views, growth_views, target_views
from dashboard import feature_views

urlpatterns = [
    path('executive-pdf-report/', executive_pdf_views.executive_pdf_report, name='executive_pdf_report'),
    path('profit-what-if/', profit_what_if_views.profit_what_if, name='profit_what_if'),
    path('abc-product-analysis/', abc_analysis_views.abc_product_analysis, name='abc_product_analysis'),
    path('sales-anomalies/', anomaly_views.sales_anomaly_detection, name='sales_anomaly_detection'),
    path('product-basket-analysis/', basket_analysis_views.product_basket_analysis, name='product_basket_analysis'),
    path('automated-report/', automated_report_views.automated_report, name='automated_report'),
    path('deleted-datasets/', restore_views.deleted_datasets, name='deleted_datasets'),
    path('datasets/<int:dataset_id>/restore/', restore_views.restore_dataset, name='restore_dataset'),
    path('datasets/<int:dataset_id>/soft-delete/', restore_views.soft_delete_dataset, name='soft_delete_dataset'),
    path('csv-column-mapping/', column_mapping_views.csv_column_mapping, name='csv_column_mapping'),
    path('sales-forecast/', forecast_views.sales_forecast, name='sales_forecast'),
    path('customer-analytics/', customer_analytics_views.customer_analytics, name='customer_analytics'),
    path('date-range-report/', date_range_views.date_range_report, name='date_range_report'),
    path('saved-filters/', saved_filter_views.saved_filters, name='saved_filters'),
    path('saved-filters/<int:filter_id>/delete/', saved_filter_views.delete_saved_filter, name='delete_saved_filter'),
    path('admin/', admin.site.urls),

    # Dashboard
    path('', views.home, name='home'),

    # CSV Upload
    path('upload/', views.upload_file, name='upload'),

    # User Authentication
    path('register/', views.register, name='register'),
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='dashboard/login.html'
        ),
        name='login'
    ),
    path(
        'logout/',
        auth_views.LogoutView.as_view(next_page='login'),
        name='logout'
    ),

    # Excel Export
    path('export/', views.export_excel, name='export'),

    # Data Import History
    path('history/', views.history, name='history'),
    path(
        'history/delete/<int:dataset_id>/',
        views.delete_dataset,
        name='delete_dataset'
    ),

    # Advanced Reports
    path('reports/', views.advanced_reports, name='reports'),

    # Additional analytics and report exports
    path('export/csv/', feature_views.download_csv_report, name='export_csv'),
    path('export/pdf/', feature_views.download_pdf_report, name='export_pdf'),
    path('api/analytics/products/', feature_views.product_analytics_api, name='product_analytics_api'),
    path('api/analytics/regions/', feature_views.regional_analytics_api, name='regional_analytics_api'),
    path('targets/', target_views.sales_targets, name='sales_targets'),
    path('sales-growth/', growth_views.sales_growth, name='sales_growth'),
    path('category-performance/', category_views.category_performance, name='category_performance'),
    path('product-alerts/', alert_views.low_performing_products, name='product_alerts'),
    path('duplicate-transactions/', duplicate_views.duplicate_transactions, name='duplicate_transactions'),
    path('high-value-transactions/', high_value_views.high_value_transactions, name='high_value_transactions'),
    path('missing-data/', missing_data_views.missing_data_analysis, name='missing_data_analysis'),
    path('search-datasets/', search_views.search_datasets, name='search_datasets'),
    path('dataset-statistics/', statistics_views.dataset_statistics, name='dataset_statistics'),
    path('datasets/<int:dataset_id>/rename/', rename_views.rename_dataset, name='rename_dataset'),
    path('order-analytics/', order_analytics_views.order_analytics, name='order_analytics'),
    path('profitability/', profitability_views.profitability_analysis, name='profitability_analysis'),
    path('yearly-sales-trends/', yearly_trend_views.yearly_sales_trends, name='yearly_sales_trends'),
    path('regional-comparison/', regional_comparison_views.regional_sales_comparison, name='regional_sales_comparison'),
    path('profile/', profile_views.user_profile, name='user_profile'),
    path('change-password/', password_views.change_password, name='change_password'),
    path('audit-logs/', audit_views.audit_log_view, name='audit_logs'),
    path('notifications/', notification_views.notification_center, name='notification_center'),
    path('notifications/<int:notification_id>/read/', notification_views.mark_notification_read, name='mark_notification_read'),
]
