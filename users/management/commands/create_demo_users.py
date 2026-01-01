# users/management/commands/create_demo_users.py
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = '创建演示用户'

    def handle(self, *args, **options):
        # 创建管理员用户
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'first_name': '系统',
                'last_name': '管理员',
                'user_type': 'admin',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(
                self.style.SUCCESS('成功创建管理员用户: admin / admin123')
            )

        # 创建员工用户
        staff_user, created = User.objects.get_or_create(
            username='staff',
            defaults={
                'email': 'staff@example.com',
                'first_name': '商城',
                'last_name': '员工',
                'user_type': 'staff',
                'is_staff': True
            }
        )
        if created:
            staff_user.set_password('staff123')
            staff_user.save()
            self.stdout.write(
                self.style.SUCCESS('成功创建员工用户: staff / staff123')
            )

        # 创建客户用户
        customer_user, created = User.objects.get_or_create(
            username='customer',
            defaults={
                'email': 'customer@example.com',
                'first_name': '普通',
                'last_name': '客户',
                'user_type': 'customer'
            }
        )
        if created:
            customer_user.set_password('customer123')
            customer_user.save()
            self.stdout.write(
                self.style.SUCCESS('成功创建客户用户: customer / customer123')
            )