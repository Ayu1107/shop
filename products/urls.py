from django.contrib import admin
from django.urls import path
from . import views

app_name = 'products'  # 设置命名空间

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('create/', views.product_create, name='product_create'),
    path('<int:pk>/', views.product_detail, name='product_detail'),
    path('<int:pk>/edit/', views.product_update, name='product_update'),
    path('<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/create/', views.category_create, name='category_create'),
    path('categories/<int:pk>/edit/', views.category_update, name='category_update'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),
    path('categories/<int:pk>/toggle/', views.category_toggle, name='category_toggle'),
    path('export/csv/', views.product_export_csv, name='product_export_csv'),
    path('export/async/', views.product_export_async, name='product_export_async'),
    path('export/jobs/<int:pk>/status/', views.export_job_status, name='export_job_status'),
    path('export/jobs/<int:pk>/download/', views.export_job_download, name='export_job_download'),
    path('inventory/', views.inventory, name='inventory'),  # 管理后台路径
]