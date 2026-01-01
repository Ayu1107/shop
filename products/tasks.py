import csv
import tempfile
from django.core.files import File
from django.conf import settings
from .models import ExportJob, Product
try:
    from shop.celery import shared_task
except Exception:
    # Celery may not be installed in test or simple dev envs; provide a no-op decorator
    def shared_task(*args, **kwargs):
        def _decorator(f):
            return f
        return _decorator
from django.db.models import Q
from django.utils import timezone


@shared_task(bind=True)
def generate_export_csv(self, job_id):
    try:
        job = ExportJob.objects.get(pk=job_id)
    except ExportJob.DoesNotExist:
        return {'success': False, 'message': 'Job not found'}

    job.mark_processing()

    filters = job.filters or {}
    qs = Product.objects.filter(is_deleted=False)

    q = filters.get('q', '').strip()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(sku__icontains=q))

    category_id = filters.get('category')
    if category_id:
        qs = qs.filter(category_id=category_id)

    status = filters.get('status')
    if status:
        qs = qs.filter(status=status)

    qs = qs.order_by('-created_at')

    # write CSV to temp file
    try:
        with tempfile.NamedTemporaryFile(mode='w+', suffix='.csv', delete=False, encoding='utf-8', newline='') as tmp:
            # write BOM
            tmp.write('\ufeff')
            writer = csv.writer(tmp)
            writer.writerow(['ID', 'Name', 'SKU', 'Category', 'Price', 'Stock', 'Status', 'Is Active', 'Created At'])
            for p in qs:
                writer.writerow([
                    p.id,
                    p.name,
                    p.sku,
                    p.category.name if p.category else '',
                    str(p.price),
                    p.stock,
                    p.get_status_display(),
                    'Yes' if p.is_active else 'No',
                    p.created_at.strftime('%Y-%m-%d %H:%M') if p.created_at else '',
                ])
            tmp_path = tmp.name

        # save file to ExportJob.file
        with open(tmp_path, 'rb') as f:
            django_file = File(f)
            filename = f'exports/products_export_{timezone.now().strftime("%Y%m%d%H%M%S")}.csv'
            job.file.save(filename, django_file, save=False)
            job.mark_completed(file_path=job.file.name)

        return {'success': True, 'file': job.file.url}
    except Exception as e:
        job.mark_failed(message=str(e))
        return {'success': False, 'message': str(e)}
