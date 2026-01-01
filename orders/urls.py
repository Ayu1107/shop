from django.contrib import admin
from django.urls import path
from . import views

app_name = 'orders'  # 设置命名空间

urlpatterns = [
    path('', views.order_list, name='order_list'),
    path('pending/', views.pending_orders, name='order_pending'),
    path('action/<int:pk>/', views.order_action, name='order_action'),
    path('create/', views.order_create, name='order_create'),
    path('<int:pk>/', views.order_detail, name='order_detail'),
    path('<int:pk>/edit/', views.order_edit, name='order_edit'),
    path('<int:pk>/delete/', views.order_delete, name='order_delete'),
]