# users/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('customer', '客户'),
        ('staff', '员工'),
        ('admin', '管理员'),
    )
    
    email = models.EmailField(_('email address'), unique=True)
    phone = models.CharField(_('phone number'), max_length=15, blank=True)
    user_type = models.CharField(_('user type'), max_length=10, choices=USER_TYPE_CHOICES, default='customer')
    avatar = models.ImageField(_('avatar'), upload_to='avatars/', null=True, blank=True)
    date_of_birth = models.DateField(_('date of birth'), null=True, blank=True)
    address = models.TextField(_('address'), blank=True)
    city = models.CharField(_('city'), max_length=50, blank=True)
    country = models.CharField(_('country'), max_length=50, blank=True)
    postal_code = models.CharField(_('postal code'), max_length=10, blank=True)
    
    # 邮箱验证相关
    email_verified = models.BooleanField(_('email verified'), default=False)
    verification_token = models.CharField(max_length=100, blank=True)
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
        ordering = ['-date_joined']
    
    def __str__(self):
        return self.username
    
    @property
    def is_customer(self):
        return self.user_type == 'customer'
    
    @property
    def is_staff_member(self):
        return self.user_type in ['staff', 'admin']
    
    @property
    def is_admin(self):
        return self.user_type == 'admin'

    def save(self, *args, **kwargs):
        """
        在保存时同步 user_type 与 Django 的权限标志。
        - `admin` 类型自动设为 is_staff 和 is_superuser
        - `staff` 类型自动设为 is_staff
        - 其他类型则清除 is_staff（但不自动撤销 is_superuser，避免意外降级）
        """
        if self.user_type == 'admin':
            self.is_staff = True
            self.is_superuser = True
        elif self.user_type == 'staff':
            self.is_staff = True
        else:
            # 非管理员/员工的用户默认不应有后台登录权限
            self.is_staff = False

        super().save(*args, **kwargs)

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(_('bio'), blank=True)
    company = models.CharField(_('company'), max_length=100, blank=True)
    website = models.URLField(_('website'), blank=True)
    
    # 社交媒体
    facebook = models.URLField(blank=True)
    twitter = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    
    # 通知设置
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('user profile')
        verbose_name_plural = _('user profiles')
    
    def __str__(self):
        return f"{self.user.username}'s Profile"