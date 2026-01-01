"""
商品管理模块 - 数据模型
包含：商品分类、商品、商品图片、商品规格等模型
"""
import os
import uuid
from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.text import slugify
from django.urls import reverse
from django.conf import settings

# ==================== 基础抽象模型 ====================

class TimeStampedModel(models.Model):
    """
    时间戳抽象模型
    所有模型都继承此类，自动记录创建和更新时间
    """
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        abstract = True  # 抽象模型，不会创建数据表


class SoftDeleteModel(models.Model):
    """
    软删除抽象模型
    支持逻辑删除，数据不会真正从数据库中删除
    """
    is_deleted = models.BooleanField('是否删除', default=False, db_index=True)
    deleted_at = models.DateTimeField('删除时间', null=True, blank=True)
    
    class Meta:
        abstract = True
    
    def delete(self, using=None, keep_parents=False):
        """重写删除方法，实现软删除"""
        from django.utils import timezone
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()
    
    def hard_delete(self):
        """真正删除数据"""
        super().delete()


class AuditModel(models.Model):
    """
    审计抽象模型
    记录创建者和更新者
    """
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL,
        null=True, 
        blank=True,
        related_name='%(class)s_created',
        verbose_name='创建者'
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='%(class)s_updated',
        verbose_name='更新者'
    )
    
    class Meta:
        abstract = True


# ==================== 商品分类模型 ====================

class Category(TimeStampedModel, SoftDeleteModel):
    """
    商品分类模型
    支持无限级分类（树形结构）
    
    示例：
        电子产品
        ├── 手机
        │   ├── 苹果
        │   └── 华为
        └── 电脑
    """
    name = models.CharField('分类名称', max_length=100)
    slug = models.SlugField('URL别名', max_length=100, unique=True, blank=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name='父级分类'
    )
    description = models.TextField('分类描述', blank=True)
    icon = models.CharField('图标类型', max_length=50, blank=True, help_text='Font Awesome图标类名，如: fa-mobile')
    image = models.ImageField('分类图片', upload_to='categories/', blank=True, null=True)
    sort_order = models.IntegerField('排序', default=0, help_text='数字越小越靠前')
    is_active = models.BooleanField('是否启用', default=True, db_index=True)
    
    class Meta:
        db_table = 'product_category'
        verbose_name = '商品分类'
        verbose_name_plural = verbose_name
        ordering = ['sort_order', 'name']
        indexes = [
            models.Index(fields=['parent', 'is_active']),
        ]
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        """保存时自动生成slug"""
        if not self.slug:
            base_slug = slugify(self.name) or f'category-{uuid.uuid4().hex[:8]}'
            self.slug = base_slug
            
            # 确保slug唯一
            counter = 1
            while Category.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f'{base_slug}-{counter}'
                counter += 1
        
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        """获取分类详情页URL"""
        return reverse('products:category_detail', kwargs={'slug': self.slug})
    
    def get_full_path(self):
        """
        获取完整路径
        例如: 电子产品 > 手机 > 苹果
        """
        path = [self.name]
        parent = self.parent
        while parent:
            path.insert(0, parent.name)
            parent = parent.parent
        return ' > '.join(path)
    
    def get_all_children(self):
        """获取所有子分类（递归）"""
        children = list(self.children.filter(is_active=True, is_deleted=False))
        for child in list(children):
            children.extend(child.get_all_children())
        return children
    
    def get_products_count(self):
        """获取该分类下的商品数量"""
        return self.products.filter(is_active=True, is_deleted=False).count()


# ==================== 商品模型 ====================

def product_image_upload_path(instance, filename):
    """商品图片上传路径"""
    ext = os.path.splitext(filename)[1]
    new_filename = f'{uuid.uuid4().hex}{ext}'
    return os.path.join('products', instance.sku or 'default', new_filename)


class Product(TimeStampedModel, SoftDeleteModel, AuditModel):
    """
    商品模型
    存储商品的核心信息
    """
    # 基本信息
    name = models.CharField('商品名称', max_length=200, db_index=True)
    sku = models.CharField('商品编号', max_length=50, unique=True, help_text='Stock Keeping Unit')
    slug = models.SlugField('URL别名', max_length=200, unique=True, blank=True)
    category = models.ForeignKey(
        'Category',
        on_delete=models.PROTECT,
        related_name='products',
        verbose_name='商品分类'
    )
    
    # 详细信息
    description = models.TextField('商品描述', blank=True)
    short_description = models.CharField('简短描述', max_length=500, blank=True)
    
    # 价格信息
    price = models.DecimalField(
        '销售价格',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    cost_price = models.DecimalField(
        '成本价格',
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    compare_price = models.DecimalField(
        '划线价格',
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='用于显示折扣对比'
    )
    
    # 库存信息
    stock = models.IntegerField(
        '库存数量',
        default=0,
        validators=[MinValueValidator(0)]
    )
    stock_warning = models.IntegerField(
        '库存预警值',
        default=10,
        help_text='库存低于此值时发出预警'
    )
    
    # 图片
    main_image = models.ImageField(
        '主图',
        upload_to=product_image_upload_path,
        blank=True,
        null=True
    )
    
    # 商品属性
    weight = models.DecimalField(
        '重量(kg)',
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True
    )
    unit = models.CharField('单位', max_length=20, default='件')
    
    # SEO信息
    meta_title = models.CharField('SEO标题', max_length=200, blank=True)
    meta_description = models.CharField('SEO描述', max_length=500, blank=True)
    meta_keywords = models.CharField('SEO关键词', max_length=200, blank=True)
    
    # 状态
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('active', '上架'),
        ('inactive', '下架'),
        ('out_of_stock', '缺货'),
    ]
    status = models.CharField(
        '商品状态',
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        db_index=True
    )
    is_active = models.BooleanField('是否启用', default=True, db_index=True)
    is_featured = models.BooleanField('是否精选', default=False, db_index=True)
    is_new = models.BooleanField('是否新品', default=False)
    is_hot = models.BooleanField('是否热卖', default=False)
    
    # 统计数据
    view_count = models.IntegerField('浏览次数', default=0)
    sale_count = models.IntegerField('销售数量', default=0)
    
    # 排序
    sort_order = models.IntegerField('排序', default=0)
    
    class Meta:
        db_table = 'product'
        verbose_name = '商品'
        verbose_name_plural = verbose_name
        ordering = ['-sort_order', '-created_at']
        indexes = [
            models.Index(fields=['sku']),
            models.Index(fields=['category', 'is_active']),
            models.Index(fields=['status', 'is_active']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f'{self.name} ({self.sku})'
    
    def save(self, *args, **kwargs):
        """保存时自动生成SKU和slug"""
        # 自动生成SKU
        if not self.sku:
            self.sku = self.generate_sku()
        
        # 自动生成slug
        if not self.slug:
            base_slug = slugify(self.name) or f'product-{uuid.uuid4().hex[:8]}'
            self.slug = base_slug
            
            counter = 1
            while Product.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f'{base_slug}-{counter}'
                counter += 1
        
        # 库存为0时自动设为缺货
        if self.stock == 0 and self.status == 'active':
            self.status = 'out_of_stock'
        
        super().save(*args, **kwargs)
    
    def generate_sku(self):
        """生成商品SKU编号"""
        from datetime import datetime
        prefix = 'PRD'
        timestamp = datetime.now().strftime('%Y%m%d')
        random_str = uuid.uuid4().hex[:6].upper()
        sku = f'{prefix}{timestamp}{random_str}'
        
        # 确保SKU唯一
        while Product.objects.filter(sku=sku).exists():
            random_str = uuid.uuid4().hex[:6].upper()
            sku = f'{prefix}{timestamp}{random_str}'
        
        return sku
    
    def get_absolute_url(self):
        """获取商品详情页URL"""
        return reverse('products:detail', kwargs={'slug': self.slug})
    
    def get_discount_percentage(self):
        """计算折扣百分比"""
        if self.compare_price and self.compare_price > self.price:
            discount = ((self.compare_price - self.price) / self.compare_price) * 100
            return round(discount)
        return 0
    
    def get_profit_margin(self):
        """计算利润率"""
        if self.cost_price and self.cost_price > 0:
            margin = ((self.price - self.cost_price) / self.cost_price) * 100
            return round(margin, 2)
        return 0
    
    def is_low_stock(self):
        """判断是否库存预警"""
        return self.stock <= self.stock_warning
    
    def increment_view_count(self):
        """增加浏览次数"""
        self.view_count += 1
        self.save(update_fields=['view_count'])
    
    def can_purchase(self, quantity=1):
        """判断是否可以购买"""
        return (
            self.is_active and 
            not self.is_deleted and 
            self.status == 'active' and 
            self.stock >= quantity
        )


# ==================== 商品图片模型 ====================

class ProductImage(TimeStampedModel):
    """
    商品图片模型
    一个商品可以有多张图片
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='所属商品'
    )
    image = models.ImageField('图片', upload_to=product_image_upload_path)
    alt_text = models.CharField('图片描述', max_length=200, blank=True)
    sort_order = models.IntegerField('排序', default=0)
    is_primary = models.BooleanField('是否主图', default=False)
    
    class Meta:
        db_table = 'product_image'
        verbose_name = '商品图片'
        verbose_name_plural = verbose_name
        ordering = ['sort_order', 'created_at']
    
    def __str__(self):
        return f'{self.product.name} - 图片{self.id}'
    
    def save(self, *args, **kwargs):
        """保存时处理主图逻辑"""
        super().save(*args, **kwargs)
        
        # 如果设置为主图，更新商品的主图字段
        if self.is_primary:
            # 取消其他图片的主图状态
            ProductImage.objects.filter(
                product=self.product
            ).exclude(pk=self.pk).update(is_primary=False)


# ==================== 导出任务模型 ====================
class ExportJob(TimeStampedModel):
    """记录异步导出任务的状态与结果"""
    JOB_TYPE_CHOICES = [
        ('products', 'Products'),
        ('orders', 'Orders'),
        ('categories', 'Categories'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    job_type = models.CharField('任务类型', max_length=32, choices=JOB_TYPE_CHOICES)
    filters = models.JSONField('筛选条件', null=True, blank=True)
    status = models.CharField('状态', max_length=16, choices=STATUS_CHOICES, default='pending', db_index=True)
    file = models.FileField('导出文件', upload_to='exports/', null=True, blank=True)
    message = models.TextField('消息', blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='export_jobs')
    started_at = models.DateTimeField('开始时间', null=True, blank=True)
    finished_at = models.DateTimeField('完成时间', null=True, blank=True)

    class Meta:
        db_table = 'export_job'
        verbose_name = '导出任务'
        verbose_name_plural = '导出任务'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_job_type_display()} - {self.id} - {self.status}'

    def mark_processing(self):
        self.status = 'processing'
        from django.utils import timezone
        self.started_at = timezone.now()
        self.save(update_fields=['status', 'started_at'])

    def mark_completed(self, file_path=None):
        self.status = 'completed'
        from django.utils import timezone
        self.finished_at = timezone.now()
        if file_path:
            self.file.name = file_path
        self.save(update_fields=['status', 'file', 'finished_at'])

    def mark_failed(self, message=''):
        self.status = 'failed'
        self.message = message
        from django.utils import timezone
        self.finished_at = timezone.now()
        self.save(update_fields=['status', 'message', 'finished_at'])
            
            # 更新商品主图
        self.product.main_image = self.image
        self.product.save(update_fields=['main_image'])


# ==================== 商品规格/SKU模型 ====================

class ProductVariant(TimeStampedModel, SoftDeleteModel):
    """
    商品规格/SKU模型
    用于管理商品的不同规格（如颜色、尺码等）
    
    示例：
        T恤 - 红色 - L码
        T恤 - 蓝色 - M码
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='variants',
        verbose_name='所属商品'
    )
    sku = models.CharField('规格编号', max_length=50, unique=True)
    name = models.CharField('规格名称', max_length=200, help_text='如: 红色-L码')
    
    # 规格属性（JSON格式存储）
    # 例如: {"颜色": "红色", "尺码": "L"}
    attributes = models.JSONField('规格属性', default=dict, blank=True)
    
    # 价格和库存
    price = models.DecimalField(
        '销售价格',
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='留空则使用商品价格'
    )
    stock = models.IntegerField('库存数量', default=0)
    
    # 图片
    image = models.ImageField('规格图片', upload_to=product_image_upload_path, blank=True, null=True)
    
    # 状态
    is_active = models.BooleanField('是否启用', default=True)
    
    class Meta:
        db_table = 'product_variant'
        verbose_name = '商品规格'
        verbose_name_plural = verbose_name
        ordering = ['product', 'name']
    
    def __str__(self):
        return f'{self.product.name} - {self.name}'
    
    def save(self, *args, **kwargs):
        """保存时自动生成SKU"""
        if not self.sku:
            base_sku = self.product.sku
            counter = 1
            self.sku = f'{base_sku}-V{counter:03d}'
            
            while ProductVariant.objects.filter(sku=self.sku).exclude(pk=self.pk).exists():
                counter += 1
                self.sku = f'{base_sku}-V{counter:03d}'
        
        super().save(*args, **kwargs)
    
    def get_price(self):
        """获取价格（如果规格没有设置价格，则使用商品价格）"""
        return self.price if self.price else self.product.price


# ==================== 商品标签模型 ====================

class ProductTag(TimeStampedModel):
    """
    商品标签模型
    用于商品分组和搜索优化
    """
    name = models.CharField('标签名称', max_length=50, unique=True)
    slug = models.SlugField('URL别名', max_length=50, unique=True, blank=True)
    color = models.CharField('标签颜色', max_length=7, default='#3b82f6', help_text='十六进制颜色值')
    
    class Meta:
        db_table = 'product_tag'
        verbose_name = '商品标签'
        verbose_name_plural = verbose_name
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name) or f'tag-{uuid.uuid4().hex[:8]}'
        super().save(*args, **kwargs)


class ProductTagRelation(models.Model):
    """商品-标签关联表"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='product_tags')
    tag = models.ForeignKey(ProductTag, on_delete=models.CASCADE, related_name='tagged_products')
    created_at = models.DateTimeField('添加时间', auto_now_add=True)
    
    class Meta:
        db_table = 'product_tag_relation'
        verbose_name = '商品标签关联'
        verbose_name_plural = verbose_name
        unique_together = [['product', 'tag']]
    
    def __str__(self):
        return f'{self.product.name} - {self.tag.name}'
