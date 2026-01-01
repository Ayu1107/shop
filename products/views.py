from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from .models import Product, Category
from .forms import ProductForm, CategoryForm
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse
import csv
import datetime
from django.urls import reverse
from django.http import JsonResponse
from .models import ExportJob
from .tasks import generate_export_csv
from shop.decorators import staff_required
# Create your views here.

@staff_required
def product_list(request):
    """商品列表页"""
    products = Product.objects.filter(is_deleted=False).order_by('-created_at')

    # 可选的搜索和分类筛选（通过 GET）
    q = request.GET.get('q', '').strip()
    if q:
        products = products.filter(
            Q(name__icontains=q) | Q(sku__icontains=q)
        )

    category_id = request.GET.get('category', '').strip()
    if category_id:
        products = products.filter(category_id=category_id)

    status = request.GET.get('status', '').strip()
    if status:
        products = products.filter(status=status)

    # 用于筛选下拉列表的分类数据
    categories = Category.objects.filter(is_active=True, is_deleted=False).order_by('name')

    # 分页
    from django.core.paginator import Paginator
    paginator = Paginator(products, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'products': page_obj.object_list,
        'categories': categories,
        'search_query': q,
        'selected_category': category_id,
        'selected_status': status,
        'paginator': paginator,
        'page_obj': page_obj,
        'is_paginated': page_obj.has_other_pages(),
        'total_count': paginator.count,
    }
    return render(request, 'products/product_list.html', context)

@staff_required
def product_export_csv(request):
    """导出产品列表为 CSV，支持 q/category/status 筛选"""
    qs = Product.objects.filter(is_deleted=False)

    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(sku__icontains=q))

    category_id = request.GET.get('category', '').strip()
    if category_id:
        qs = qs.filter(category_id=category_id)

    status = request.GET.get('status', '').strip()
    if status:
        qs = qs.filter(status=status)

    qs = qs.order_by('-created_at')

    # 构建响应
    today = datetime.date.today().isoformat()
    filename = f'products_export_{today}.csv'
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    # 写入 BOM 以便 Excel 正确识别 UTF-8
    response.write('\ufeff')
    writer = csv.writer(response)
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

    return response

@staff_required
def product_export_async(request):
    """触发异步导出，创建 ExportJob 并调用 Celery 任务"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': '仅支持 POST'}, status=405)

    filters = {
        'q': request.POST.get('q', '').strip(),
        'category': request.POST.get('category', '').strip(),
        'status': request.POST.get('status', '').strip(),
    }

    job = ExportJob.objects.create(job_type='products', filters=filters, created_by=request.user)
    # enqueue task
    generate_export_csv.delay(job.id)

    return JsonResponse({'success': True, 'message': '导出任务已创建', 'job_id': job.id})

@staff_required
def export_job_status(request, pk):
    job = get_object_or_404(ExportJob, pk=pk)
    data = {
        'id': job.id,
        'status': job.status,
        'file_url': job.file.url if job.file else None,
        'message': job.message,
    }
    return JsonResponse({'success': True, 'job': data})

@staff_required
def export_job_download(request, pk):
    job = get_object_or_404(ExportJob, pk=pk)
    if not job.file:
        return HttpResponse('File not ready', status=404)
    # redirect to file URL (served by MEDIA)
    return redirect(job.file.url)

@staff_required
def product_detail(request, pk):
    """
    商品详情页面
    """
    product = get_object_or_404(
        Product.objects.select_related('category')
                       .prefetch_related('images'),
        pk=pk
    )
    
    # 获取主图优先级：ProductImage.is_primary -> Product.main_image -> 第一张 ProductImage
    main_image_obj = product.images.filter(is_primary=True).first()
    if main_image_obj:
        main_image_url = main_image_obj.image.url
    elif product.main_image:
        main_image_url = product.main_image.url
    else:
        first_img = product.images.first()
        main_image_url = first_img.image.url if first_img else None
    
    # 获取相关商品（同分类下的其他商品）
    related_products = Product.objects.filter(
        category=product.category,
        is_active=True
    ).exclude(pk=product.pk)[:4]
    
    # 增加浏览量
    product.view_count += 1
    product.save(update_fields=['view_count'])
    
    context = {
        'product': product,
        'main_image_url': main_image_url,
        'related_products': related_products,
    }
    return render(request, 'products/product_detail.html', context)

@staff_required
def product_create(request):
    """创建商品"""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            print("表单有效，准备保存学生信息")
            form.save()
            return redirect('products:product_list')
    else:
        form = ProductForm()
    return render(request, 'products_form.html', {
        'form': form,
        'title': '创建商品'
    })

@staff_required
def product_update(request, pk):
    """更新商品"""
    product = None
    if pk:
        product = get_object_or_404(
            Product.objects.select_related('category')
                           .prefetch_related('images'),
            pk=pk
        )
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            print("表单有效，准备保存学生信息")
            form.save()
            return redirect('products:product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'products_form.html', {
        'form': form,
        'title': '更新商品'
    })

@staff_required
def product_delete(request, pk):
    """删除商品（软删除）"""
    product = get_object_or_404(Product, pk=pk, is_deleted=False)
    product.delete()  # 使用模型中定义的软删除方法
    return redirect('products:product_list')

@staff_required
def category_list(request):
    """
    分类列表页面
    """
    # 搜索功能
    search_query = request.GET.get('search', '')
    if search_query:
        categories = Category.objects.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query),
            is_deleted=0  # 只显示未删除的
        ).select_related('parent')
    else:
        categories = Category.objects.filter(is_deleted=0).select_related('parent')
    
    # 状态筛选
    status_filter = request.GET.get('status', '')
    if status_filter == 'active':
        categories = categories.filter(is_active=True)
    elif status_filter == 'inactive':
        categories = categories.filter(is_active=False)
    
    # 排序
    sort_by = request.GET.get('sort', 'name')
    if sort_by in ['name', 'created_at', 'product_count']:
        categories = categories.order_by(sort_by)
    
    context = {
        'categories': categories,
        'search_query': search_query,
        'status_filter': status_filter,
        'sort_by': sort_by,
    }
    return render(request, 'category_list.html', context)

@staff_required
def category_create(request):
    """
    创建分类
    """
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            category = form.save(commit=False)
            category.created_by = request.user
            category.save()
            
            messages.success(request, f'分类 "{category.name}" 创建成功！')
            
            if 'save_and_add' in request.POST:
                return redirect('products:category_create')
            elif 'save_and_continue' in request.POST:
                return redirect('products:category_update', pk=category.pk)
            else:
                return redirect('products:category_list')
    else:
        form = CategoryForm()
    
    context = {
        'form': form,
        'title': '创建分类',
    }
    return render(request, 'form.html', context)

@staff_required
def category_update(request, pk):
    """
    编辑分类
    """
    category = get_object_or_404(Category, pk=pk)
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            category = form.save()
            messages.success(request, f'分类 "{category.name}" 更新成功！')
            
            if 'save_and_add' in request.POST:
                return redirect('products:category_create')
            elif 'save_and_continue' in request.POST:
                return redirect('products:category_update', pk=category.pk)
            else:
                return redirect('products:category_list')
    else:
        form = CategoryForm(instance=category)
    
    context = {
        'form': form,
        'category': category,
        'title': '编辑分类',
    }
    return render(request, 'form.html', context)

@staff_required
def category_delete(request, pk):
    """
    删除分类
    """
    category = get_object_or_404(Category, pk=pk)
    
    # GET: 显示删除确认页面；POST: 执行删除
    if request.method == 'POST':
        category_name = category.name
        # 检查是否有商品关联到此分类
        product_count = category.products.count()

        # 使用事务确保一致性：对关联商品和子分类执行软删除，然后删除当前分类
        with transaction.atomic():
            if product_count > 0:
                # 软删除当前分类下的商品
                category.products.update(is_deleted=True)

                # 软删除当前分类的所有子分类及其商品（直接一层）
                subcategories = Category.objects.filter(parent=category)
                for subcategory in subcategories:
                    subcategory.products.update(is_deleted=True)
                    subcategory.delete()

            # 软删除当前分类本身
            category.delete()

        messages.success(request, f'分类 "{category_name}" 删除成功！')

        # 对 AJAX 请求返回 JSON，前端负责刷新或跳转
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': f'分类 "{category_name}" 删除成功！',
            })

        return redirect('products:category_list')

    context = {
        'category': category,
    }
    return render(request, 'category_confirm_delete.html', context)

@staff_required
def category_toggle(request, pk):
    """
    切换分类状态（启用/禁用）
    """
    category = get_object_or_404(Category, pk=pk)
    
    if request.method == 'POST':
        category.is_active = not category.is_active
        category.save()
        
        action = "启用" if category.is_active else "禁用"
        messages.success(request, f'分类 "{category.name}" 已{action}')
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'is_active': category.is_active,
                'message': f'分类状态已更新'
            })
    
    return redirect('products:category_list')

@staff_required
def inventory(request):
    """库存管理页"""
    return HttpResponse("库存管理页")