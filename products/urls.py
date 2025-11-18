from django.contrib import admin
from django.urls import path
from . import views
app_name = 'products' # 设置命名空间

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('create/', views.product_create, name='product_create')
]