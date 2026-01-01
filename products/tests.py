from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import Category, Product


class CategoryDeleteTests(TestCase):
	def setUp(self):
		User = get_user_model()
		self.user = User.objects.create_user('staff', 'staff@example.com', 'pass')
		self.user.is_staff = True
		self.user.save()

		self.category = Category.objects.create(name='测试分类')
		# 创建三个商品
		self.products = [
			Product.objects.create(name=f'商品{i}', sku=f'SKU{i}', price='9.99', category=self.category)
			for i in range(3)
		]

	def test_delete_category_deletes_associated_products_ajax(self):
		self.client.force_login(self.user)
		url = reverse('products:category_delete', kwargs={'pk': self.category.pk})

		resp = self.client.post(url, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
		self.assertEqual(resp.status_code, 200)
		data = resp.json()
		self.assertTrue(data.get('success'))
		# 刷新并检查软删除标志
		self.category.refresh_from_db()
		self.assertTrue(self.category.is_deleted)

		for p in self.products:
			p.refresh_from_db()
			self.assertTrue(p.is_deleted)

