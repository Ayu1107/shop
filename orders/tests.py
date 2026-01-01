from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Order


class OrderViewsTest(TestCase):
	def setUp(self):
		User = get_user_model()
		self.staff = User.objects.create_user(username='staff', password='pass', is_staff=True)
		self.client = Client()
		self.client.login(username='staff', password='pass')

	def test_order_list_empty(self):
		resp = self.client.get(reverse('orders:list'))
		self.assertEqual(resp.status_code, 200)

	def test_order_detail(self):
		order = Order.objects.create()
		resp = self.client.get(reverse('orders:detail', args=[order.pk]))
		self.assertEqual(resp.status_code, 200)
