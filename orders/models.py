import uuid
from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Order(models.Model):
	"""订单模型，记录用户下单信息和状态"""
	ORDER_STATUS = [
		('pending', '待处理'),
		('paid', '已付款'),
		('processing', '处理'),
		('shipped', '已发货'),
		('completed', '已完成'),
		('cancelled', '已取消'),
		('refunded', '已退款'),
	]

	PAYMENT_STATUS = [
		('pending', '未支付'),
		('paid', '已支付'),
		('failed', '支付失败'),
		('refunded', '已退款'),
	]

	order_number = models.CharField('订单号', max_length=64, unique=True, db_index=True)
	user = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name='orders'
	)
	status = models.CharField('订单状态', max_length=20, choices=ORDER_STATUS, default='pending', db_index=True)
	payment_status = models.CharField('支付状态', max_length=20, choices=PAYMENT_STATUS, default='pending', db_index=True)

	subtotal = models.DecimalField('商品小计', max_digits=10, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0.00'))])
	shipping_cost = models.DecimalField('运费', max_digits=10, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0.00'))])
	tax = models.DecimalField('税费', max_digits=10, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0.00'))])
	total = models.DecimalField('订单金额', max_digits=12, decimal_places=2, default=Decimal('0.00'))

	paid_at = models.DateTimeField('支付时间', null=True, blank=True)
	shipped_at = models.DateTimeField('发货时间', null=True, blank=True)
	cancelled_at = models.DateTimeField('取消时间', null=True, blank=True)

	created_at = models.DateTimeField('创建时间', auto_now_add=True)
	updated_at = models.DateTimeField('更新时间', auto_now=True)

	note = models.TextField('订单备注', blank=True)

	class Meta:
		db_table = 'shop_order'
		verbose_name = '订单'
		verbose_name_plural = '订单'
		ordering = ['-created_at']

	def __str__(self):
		return self.order_number

	def save(self, *args, **kwargs):
		# 自动生成 order_number
		if not self.order_number:
			self.order_number = self._generate_order_number()

		# 计算 total
		self.total = (self.subtotal or Decimal('0.00')) + (self.shipping_cost or Decimal('0.00')) + (self.tax or Decimal('0.00'))
		super().save(*args, **kwargs)

	def _generate_order_number(self):
		prefix = 'ORD'
		dt = timezone.now().strftime('%Y%m%d%H%M%S')
		uniq = uuid.uuid4().hex[:6].upper()
		return f'{prefix}{dt}{uniq}'


class OrderItem(models.Model):
	"""订单明细，记录每个商品在订单中的快照信息"""
	order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
	product = models.ForeignKey('products.Product', on_delete=models.SET_NULL, null=True, blank=True)
	product_name = models.CharField('商品名称', max_length=200)
	sku = models.CharField('商品SKU', max_length=50, blank=True)
	quantity = models.PositiveIntegerField('数量', default=1)
	unit_price = models.DecimalField('单价', max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))])
	line_total = models.DecimalField('小计', max_digits=12, decimal_places=2, default=Decimal('0.00'))

	class Meta:
		db_table = 'shop_order_item'
		verbose_name = '订单项'
		verbose_name_plural = '订单项'

	def __str__(self):
		return f'{self.product_name} x{self.quantity}'

	def save(self, *args, **kwargs):
		self.line_total = (self.unit_price or Decimal('0.00')) * (self.quantity or 0)
		super().save(*args, **kwargs)


def _update_order_totals(order):
	"""Helper: 重新计算订单的 subtotal 与 total"""
	items = order.items.all()
	subtotal = sum((item.line_total for item in items), Decimal('0.00'))
	order.subtotal = subtotal
	order.total = subtotal + (order.shipping_cost or Decimal('0.00')) + (order.tax or Decimal('0.00'))
	order.save()


from django.db.models.signals import post_save, post_delete


def _on_orderitem_saved(sender, instance, **kwargs):
	if instance.order_id:
		_update_order_totals(instance.order)


def _on_orderitem_deleted(sender, instance, **kwargs):
	if instance.order_id:
		try:
			_update_order_totals(instance.order)
		except Order.DoesNotExist:
			pass


post_save.connect(_on_orderitem_saved, sender=OrderItem)
post_delete.connect(_on_orderitem_deleted, sender=OrderItem)


class ShippingAddress(models.Model):
	"""订单的收货地址信息，绑定到订单或用户"""
	user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='shipping_addresses')
	order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='shipping_address', null=True, blank=True)

	full_name = models.CharField('收货人', max_length=100)
	phone = models.CharField('联系电话', max_length=30)
	address_line1 = models.CharField('地址行1', max_length=200)
	address_line2 = models.CharField('地址行2', max_length=200, blank=True)
	city = models.CharField('城市', max_length=100)
	state = models.CharField('省/州', max_length=100, blank=True)
	postal_code = models.CharField('邮编', max_length=20, blank=True)
	country = models.CharField('国家', max_length=100)

	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		db_table = 'shop_shipping_address'
		verbose_name = '收货地址'
		verbose_name_plural = '收货地址'

	def __str__(self):
		return f'{self.full_name} - {self.address_line1}, {self.city}'

