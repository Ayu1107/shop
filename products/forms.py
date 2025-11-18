"""
商品管理模块 - 表单
包含：商品分类、商品、商品图片、商品规格等表单
"""
from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from decimal import Decimal
import os

from .models import Category, Product, ProductImage, ProductVariant, ProductTag


# ==================== 基础表单配置 ====================

class BaseModelForm(forms.ModelForm):
    """
    基础模型表单
    统一样式和配置
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 为所有字段添加 CSS 类
        for field_name, field in self.fields.items():
            # 获取现有的 class
            css_classes = field.widget.attrs.get('class', '')
            
            # 添加统一的表单控件类
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = f'{css_classes} form-check-input'.strip()
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = f'{css_classes} form-select'.strip()
            elif isinstance(field.widget, forms.Textarea):
                field.widget.attrs['class'] = f'{css_classes} form-textarea'.strip()
            elif isinstance(field.widget, forms.FileInput):
                field.widget.attrs['class'] = f'{css_classes} form-file-input'.strip()
            else:
                field.widget.attrs['class'] = f'{css_classes} form-input'.strip()
            
            # 必填字段添加星号标记
            if field.required:
                field.label = f'{field.label}'
                field.widget.attrs['required'] = 'required'


# ==================== 商品分类表单 ====================

class CategoryForm(BaseModelForm):
    """
    商品分类表单
    用于创建和编辑商品分类
    """
    class Meta:
        model = Category
        fields = [
            'name', 'parent', 'description', 'icon', 
            'image', 'sort_order', 'is_active'
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': '请输入分类名称',
                'maxlength': 100,
            }),
            'parent': forms.Select(attrs={
                'placeholder': '选择父级分类（可选）',
            }),
            'description': forms.Textarea(attrs={
                'placeholder': '请输入分类描述',
                'rows': 4,
            }),
            'icon': forms.TextInput(attrs={
                'placeholder': '例如：fa-mobile（Font Awesome 图标类名）',
            }),
            'image': forms.FileInput(attrs={
                'accept': 'image/*',
            }),
            'sort_order': forms.NumberInput(attrs={
                'placeholder': '数字越小越靠前',
                'min': 0,
            }),
        }
        help_texts = {
            'parent': '不选择则为顶级分类',
            'icon': '可在 fontawesome.com 查找图标类名',
            'sort_order': '用于控制分类显示顺序',
        }
    
    def clean(self):
        """表单整体验证"""
        cleaned_data = super().clean()
        parent = cleaned_data.get('parent')
        
        # 防止将分类设置为自己的父级
        if self.instance and parent and parent.id == self.instance.id:
            raise ValidationError('不能将分类设置为自己的父级分类')
        
        # 防止循环引用（如 A -> B -> A）
        if parent:
            current = parent
            while current.parent:
                if self.instance and current.parent.id == self.instance.id:
                    raise ValidationError('不能创建循环引用的分类结构')
                current = current.parent
        
        return cleaned_data
    
    def clean_name(self):
        """验证分类名称"""
        name = self.cleaned_data.get('name')
        
        # 检查同级分类中是否有重名
        parent = self.data.get('parent') or None
        existing = Category.objects.filter(
            name=name,
            parent=parent,
            is_deleted=False
        )
        
        if self.instance.pk:
            existing = existing.exclude(pk=self.instance.pk)
        
        if existing.exists():
            raise ValidationError('同级分类中已存在相同名称的分类')
        
        return name


# ==================== 商品表单 ====================

class ProductForm(BaseModelForm):
    """
    商品表单
    用于创建和编辑商品
    """
    # 自定义字段（不在模型中的字段）
    tags = forms.CharField(
        label='商品标签',
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': '输入标签，用逗号分隔，如：新品,热卖,推荐',
        }),
        help_text='多个标签用逗号分隔'
    )
    
    class Meta:
        model = Product
        fields = [
            'name', 'category', 'description', 'short_description',
            'price', 'cost_price', 'compare_price',
            'stock', 'stock_warning', 'main_image',
            'weight', 'unit', 'status', 'is_active',
            'is_featured', 'is_new', 'is_hot',
            'meta_title', 'meta_description', 'meta_keywords',
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': '请输入商品名称',
                'maxlength': 200,
            }),
            'category': forms.Select(attrs={
                'placeholder': '选择商品分类',
            }),
            'short_description': forms.TextInput(attrs={
                'placeholder': '简短描述，用于列表页展示',
                'maxlength': 500,
            }),
            'description': forms.Textarea(attrs={
                'placeholder': '详细描述商品信息、特点、参数等',
                'rows': 8,
            }),
            'price': forms.NumberInput(attrs={
                'placeholder': '销售价格',
                'step': '0.01',
                'min': '0.01',
            }),
            'cost_price': forms.NumberInput(attrs={
                'placeholder': '成本价格',
                'step': '0.01',
                'min': '0',
            }),
            'compare_price': forms.NumberInput(attrs={
                'placeholder': '划线价格（选填）',
                'step': '0.01',
                'min': '0',
            }),
            'stock': forms.NumberInput(attrs={
                'placeholder': '库存数量',
                'min': '0',
            }),
            'stock_warning': forms.NumberInput(attrs={
                'placeholder': '库存预警值',
                'min': '0',
                'value': '10',
            }),
            'weight': forms.NumberInput(attrs={
                'placeholder': '商品重量（kg）',
                'step': '0.01',
                'min': '0',
            }),
            'unit': forms.TextInput(attrs={
                'placeholder': '计量单位',
                'value': '件',
            }),
            'main_image': forms.FileInput(attrs={
                'accept': 'image/*',
            }),
            'status': forms.Select(),
            'meta_title': forms.TextInput(attrs={
                'placeholder': '页面标题（留空则使用商品名称）',
            }),
            'meta_description': forms.TextInput(attrs={
                'placeholder': '页面描述',
            }),
            'meta_keywords': forms.TextInput(attrs={
                'placeholder': '关键词，用逗号分隔',
            }),
        }
        labels = {
            'is_featured': '精选商品',
            'is_new': '新品',
            'is_hot': '热卖',
        }
        help_texts = {
            'compare_price': '用于显示折扣对比，必须大于销售价格',
            'stock_warning': '库存低于此值时会发出预警',
            'meta_title': 'SEO 优化，不超过 60 个字符',
            'meta_description': 'SEO 优化，不超过 160 个字符',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # 分类下拉框只显示启用的分类
        self.fields['category'].queryset = Category.objects.filter(
            is_active=True,
            is_deleted=False
        )
        
        # 如果是编辑模式，加载已有的标签
        if self.instance.pk:
            existing_tags = self.instance.product_tags.values_list('tag__name', flat=True)
            self.fields['tags'].initial = ','.join(existing_tags)
    
    def clean_price(self):
        """验证价格"""
        price = self.cleaned_data.get('price')
        if price and price <= 0:
            raise ValidationError('销售价格必须大于 0')
        return price
    
    def clean_cost_price(self):
        """验证成本价"""
        cost_price = self.cleaned_data.get('cost_price')
        if cost_price and cost_price < 0:
            raise ValidationError('成本价格不能为负数')
        return cost_price
    
    def clean(self):
        """表单整体验证"""
        cleaned_data = super().clean()
        price = cleaned_data.get('price')
        compare_price = cleaned_data.get('compare_price')
        cost_price = cleaned_data.get('cost_price')
        
        # 验证划线价格必须大于销售价格
        if compare_price and price and compare_price <= price:
            raise ValidationError({
                'compare_price': '划线价格必须大于销售价格才能显示折扣'
            })
        
        # 提醒成本价高于售价（允许但提示）
        if cost_price and price and cost_price > price:
            self.add_error('cost_price', '成本价高于销售价格，可能会亏损')
        
        return cleaned_data
    
    def clean_main_image(self):
        """验证图片"""
        image = self.cleaned_data.get('main_image')
        
        if image:
            # 检查文件大小（5MB）
            if image.size > 5 * 1024 * 1024:
                raise ValidationError('图片大小不能超过 5MB')
            
            # 检查文件扩展名
            ext = os.path.splitext(image.name)[1].lower()
            valid_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
            if ext not in valid_extensions:
                raise ValidationError(f'只支持以下格式的图片: {", ".join(valid_extensions)}')
        
        return image
    
    def save(self, commit=True):
        """保存表单"""
        instance = super().save(commit=False)
        
        # 自动填充 SEO 字段（如果为空）
        if not instance.meta_title:
            instance.meta_title = instance.name
        
        if not instance.meta_description and instance.short_description:
            instance.meta_description = instance.short_description
        
        if commit:
            instance.save()
            
            # 处理标签
            tags_input = self.cleaned_data.get('tags', '')
            if tags_input:
                # 删除旧标签关联
                instance.product_tags.all().delete()
                
                # 添加新标签
                tag_names = [t.strip() for t in tags_input.split(',') if t.strip()]
                for tag_name in tag_names:
                    tag, created = ProductTag.objects.get_or_create(name=tag_name)
                    instance.product_tags.create(tag=tag)
        
        return instance


# ==================== 商品快速编辑表单 ====================

class ProductQuickEditForm(forms.ModelForm):
    """
    商品快速编辑表单
    用于快速修改价格、库存等关键信息
    """
    class Meta:
        model = Product
        fields = ['price', 'stock', 'status', 'is_active']
        widgets = {
            'price': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01'}),
            'stock': forms.NumberInput(attrs={'min': '0'}),
        }


# ==================== 商品图片表单 ====================

class ProductImageForm(BaseModelForm):
    """
    商品图片表单
    用于上传商品图片
    """
    class Meta:
        model = ProductImage
        fields = ['image', 'alt_text', 'sort_order', 'is_primary']
        widgets = {
            'image': forms.FileInput(attrs={
                'accept': 'image/*',
            }),
            'alt_text': forms.TextInput(attrs={
                'placeholder': '图片描述（用于SEO和无障碍访问）',
            }),
            'sort_order': forms.NumberInput(attrs={
                'placeholder': '显示顺序',
                'value': '0',
                'min': '0',
            }),
        }
    
    def clean_image(self):
        """验证图片"""
        image = self.cleaned_data.get('image')
        
        if image:
            # 检查文件大小
            if image.size > 5 * 1024 * 1024:
                raise ValidationError('图片大小不能超过 5MB')
            
            # 检查文件类型
            ext = os.path.splitext(image.name)[1].lower()
            if ext not in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
                raise ValidationError('只支持 JPG、PNG、GIF、WebP 格式的图片')
        
        return image


# ==================== 商品规格表单 ====================

class ProductVariantForm(BaseModelForm):
    """
    商品规格表单
    用于添加商品的不同规格（如颜色、尺码）
    """
    class Meta:
        model = ProductVariant
        fields = ['name', 'price', 'stock', 'image', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': '例如：红色-L码',
            }),
            'price': forms.NumberInput(attrs={
                'placeholder': '留空则使用商品价格',
                'step': '0.01',
                'min': '0',
            }),
            'stock': forms.NumberInput(attrs={
                'placeholder': '库存数量',
                'min': '0',
            }),
            'image': forms.FileInput(attrs={
                'accept': 'image/*',
            }),
        }
        help_texts = {
            'price': '如果规格价格不同，可以单独设置',
        }


# ==================== 搜索筛选表单 ====================

class ProductSearchForm(forms.Form):
    """
    商品搜索表单
    用于商品列表页的搜索和筛选
    """
    q = forms.CharField(
        label='搜索关键词',
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': '输入商品名称、SKU 或描述...',
            'class': 'search-input',
        })
    )
    
    category = forms.ModelChoiceField(
        label='商品分类',
        queryset=Category.objects.filter(is_active=True, is_deleted=False),
        required=False,
        empty_label='所有分类',
        widget=forms.Select(attrs={
            'class': 'form-select',
        })
    )
    
    status = forms.ChoiceField(
        label='商品状态',
        choices=[('', '所有状态')] + Product.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select',
        })
    )
    
    is_active = forms.NullBooleanField(
        label='是否启用',
        required=False,
        widget=forms.Select(
            choices=[
                ('', '全部'),
                ('true', '已启用'),
                ('false', '已禁用'),
            ],
            attrs={'class': 'form-select'}
        )
    )
    
    price_min = forms.DecimalField(
        label='最低价格',
        required=False,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'placeholder': '最低价格',
            'step': '0.01',
            'min': '0',
        })
    )
    
    price_max = forms.DecimalField(
        label='最高价格',
        required=False,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'placeholder': '最高价格',
            'step': '0.01',
            'min': '0',
        })
    )
    
    stock_status = forms.ChoiceField(
        label='库存状态',
        choices=[
            ('', '全部'),
            ('in_stock', '有货'),
            ('low_stock', '库存预警'),
            ('out_of_stock', '缺货'),
        ],
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select',
        })
    )
    
    order_by = forms.ChoiceField(
        label='排序方式',
        choices=[
            ('-created_at', '最新添加'),
            ('created_at', '最早添加'),
            ('price', '价格从低到高'),
            ('-price', '价格从高到低'),
            ('name', '名称 A-Z'),
            ('-name', '名称 Z-A'),
            ('-sale_count', '销量最高'),
            ('-view_count', '浏览最多'),
        ],
        required=False,
        initial='-created_at',
        widget=forms.Select(attrs={
            'class': 'form-select',
        })
    )
    
    def clean(self):
        """验证价格范围"""
        cleaned_data = super().clean()
        price_min = cleaned_data.get('price_min')
        price_max = cleaned_data.get('price_max')
        
        if price_min and price_max and price_min > price_max:
            raise ValidationError('最低价格不能大于最高价格')
        
        return cleaned_data


# ==================== 批量操作表单 ====================

class ProductBulkActionForm(forms.Form):
    """
    商品批量操作表单
    """
    action = forms.ChoiceField(
        label='批量操作',
        choices=[
            ('', '选择操作...'),
            ('activate', '批量启用'),
            ('deactivate', '批量禁用'),
            ('delete', '批量删除'),
            ('update_category', '批量修改分类'),
            ('update_status', '批量修改状态'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-select',
        })
    )
    
    product_ids = forms.CharField(
        widget=forms.HiddenInput()
    )
    
    # 批量修改分类时使用
    new_category = forms.ModelChoiceField(
        label='新分类',
        queryset=Category.objects.filter(is_active=True, is_deleted=False),
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select',
        })
    )
    
    # 批量修改状态时使用
    new_status = forms.ChoiceField(
        label='新状态',
        choices=Product.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select',
        })
    )
    
    def clean_product_ids(self):
        """验证商品ID"""
        ids_str = self.cleaned_data.get('product_ids', '')
        if not ids_str:
            raise ValidationError('请选择要操作的商品')
        
        try:
            ids = [int(id.strip()) for id in ids_str.split(',') if id.strip()]
            if not ids:
                raise ValidationError('请选择要操作的商品')
            return ids
        except ValueError:
            raise ValidationError('商品ID格式错误')
    
    def clean(self):
        """验证操作参数"""
        cleaned_data = super().clean()
        action = cleaned_data.get('action')
        
        if action == 'update_category' and not cleaned_data.get('new_category'):
            raise ValidationError({'new_category': '请选择新的分类'})
        
        if action == 'update_status' and not cleaned_data.get('new_status'):
            raise ValidationError({'new_status': '请选择新的状态'})
        
        return cleaned_data


# ==================== 批量导入表单 ====================

class ProductImportForm(forms.Form):
    """
    商品批量导入表单
    支持从 Excel/CSV 文件导入商品
    """
    file = forms.FileField(
        label='导入文件',
        validators=[
            FileExtensionValidator(
                allowed_extensions=['xlsx', 'xls', 'csv'],
                message='只支持 Excel (.xlsx, .xls) 或 CSV 文件'
            )
        ],
        widget=forms.FileInput(attrs={
            'accept': '.xlsx,.xls,.csv',
            'class': 'form-file-input',
        }),
        help_text='支持 Excel (.xlsx, .xls) 或 CSV 格式'
    )
    
    update_existing = forms.BooleanField(
        label='更新已存在的商品',
        required=False,
        initial=False,
        help_text='如果商品SKU已存在，是否更新商品信息',
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
        })
    )
    
    def clean_file(self):
        """验证文件"""
        file = self.cleaned_data.get('file')
        
        if file:
            # 检查文件大小（10MB）
            if file.size > 10 * 1024 * 1024:
                raise ValidationError('文件大小不能超过 10MB')
        
        return file
