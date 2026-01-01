from decimal import Decimal
from django import forms
from django.forms import inlineformset_factory

from .models import Order, OrderItem, ShippingAddress


class OrderForm(forms.ModelForm):
    """用于后台编辑订单的表单（或管理员接口）"""

    class Meta:
        model = Order
        fields = [
            'user', 'status', 'payment_status',
            'shipping_cost', 'tax', 'note'
        ]
        widgets = {
            'note': forms.Textarea(attrs={'rows': 3}),
        }

    def clean(self):
        cleaned = super().clean()
        shipping = cleaned.get('shipping_cost') or Decimal('0.00')
        tax = cleaned.get('tax') or Decimal('0.00')
        if shipping < 0:
            self.add_error('shipping_cost', '运费不能为负数')
        if tax < 0:
            self.add_error('tax', '税费不能为负数')
        return cleaned

    def save(self, commit=True):
        instance = super().save(commit=False)
        # 模型的 save 会在保存时自动计算 total
        if commit:
            instance.save()
        return instance


class OrderItemForm(forms.ModelForm):
    """订单项的表单（用于行表单集）"""

    class Meta:
        model = OrderItem
        fields = ['product', 'product_name', 'sku', 'quantity', 'unit_price']

    def clean_quantity(self):
        q = self.cleaned_data.get('quantity')
        if q is None or q <= 0:
            raise forms.ValidationError('数量必须为正整数')
        return q

    def clean_unit_price(self):
        p = self.cleaned_data.get('unit_price')
        if p is None or p < Decimal('0.00'):
            raise forms.ValidationError('单价不能为负')
        return p


OrderItemFormSet = inlineformset_factory(
    Order,
    OrderItem,
    form=OrderItemForm,
    extra=1,
    can_delete=True,
)


class ShippingAddressForm(forms.ModelForm):
    """收货地址表单，可用于结账页或订单详情页的编辑"""

    class Meta:
        model = ShippingAddress
        fields = [
            'full_name', 'phone', 'address_line1', 'address_line2',
            'city', 'state', 'postal_code', 'country'
        ]

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not phone:
            raise forms.ValidationError('请填写联系电话')
        return phone


class CheckoutForm(forms.Form):
    """简易的结账表单：用于前端结账流程（若使用 API，请改用序列化器）"""

    full_name = forms.CharField(max_length=100)
    phone = forms.CharField(max_length=30)
    address_line1 = forms.CharField(max_length=200)
    address_line2 = forms.CharField(max_length=200, required=False)
    city = forms.CharField(max_length=100)
    state = forms.CharField(max_length=100, required=False)
    postal_code = forms.CharField(max_length=20, required=False)
    country = forms.CharField(max_length=100)

    use_existing_address = forms.BooleanField(required=False, initial=False)
    existing_address_id = forms.IntegerField(required=False)

    payment_method = forms.ChoiceField(choices=[('online', '在线支付'), ('cod', '货到付款')], initial='online')

    note = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}), required=False)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('use_existing_address') and not cleaned.get('existing_address_id'):
            raise forms.ValidationError('选择使用已有地址时请提供地址 ID')
        return cleaned
