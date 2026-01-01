from django.contrib import admin
from django.urls import path
from . import views

app_name = 'orders'  # 设置命名空间

urlpatterns = [
    path('', views.order_list, name='list'),
    path('pending/', views.pending_orders, name='pending'),
    path('action/<int:pk>/', views.order_action, name='action'),
    path('create/', views.order_create, name='create'),
    path('<int:pk>/', views.order_detail, name='detail'),
    path('<int:pk>/edit/', views.order_edit, name='edit'),
    path('<int:pk>/delete/', views.order_delete, name='delete'),
]