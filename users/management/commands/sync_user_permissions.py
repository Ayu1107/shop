from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = '根据 user_type 同步用户的 is_staff / is_superuser 权限标志'

    def handle(self, *args, **options):
        User = get_user_model()
        users = User.objects.all()
        updated = 0
        for u in users:
            orig_staff = u.is_staff
            orig_super = u.is_superuser

            if u.user_type == 'admin':
                u.is_staff = True
                u.is_superuser = True
            elif u.user_type == 'staff':
                u.is_staff = True
            else:
                u.is_staff = False

            if u.is_staff != orig_staff or u.is_superuser != orig_super:
                u.save()
                updated += 1

        self.stdout.write(self.style.SUCCESS(f'Synced permissions for {updated} users.'))
