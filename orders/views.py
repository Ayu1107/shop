from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from shop.decorators import staff_required, admin_required
from .models import Order, OrderItem, ShippingAddress
from .forms import OrderForm, OrderItemFormSet
from django.http import JsonResponse
from django.utils import timezone

@staff_required
def order_list(request):
    """订单列表，支持搜索和状态筛选，带分页"""
    qs = Order.objects.select_related('user').order_by('-created_at')

    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(
            Q(order_number__icontains=q) |
            Q(user__username__icontains=q) |
            Q(items__product_name__icontains=q)
        ).distinct()

    status = request.GET.get('status', '').strip()
    if status:
        qs = qs.filter(status=status)

    paginator = Paginator(qs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # 将结果包装为模板期望的简单对象（提供 customer/total_price/created 字段）
    from types import SimpleNamespace
    orders_for_template = []
    for order in page_obj.object_list:
        customer = order.user.get_full_name() if order.user and hasattr(order.user, 'get_full_name') else (order.user.email if order.user else '匿名')
        orders_for_template.append(SimpleNamespace(
            id=order.id,
            customer=customer,
            total_price=order.total,
            status=order.status,
            created=order.created_at,
            get_status_display=order.get_status_display,
            original=order,
        ))

    context = {
        'orders': orders_for_template,
        'order_status_choices': Order.ORDER_STATUS,
        'paginator': paginator,
        'page_obj': page_obj,
        'is_paginated': page_obj.has_other_pages(),
    }
    return render(request, 'orders/order_list.html', context)


@staff_required
def order_detail(request, pk):
    """订单详情，支持修改订单状态、标记发货/取消等操作"""
    order = get_object_or_404(Order.objects.prefetch_related('items', 'shipping_address'), pk=pk)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'change_status':
            new_status = request.POST.get('status')
            if new_status and new_status in dict(Order.ORDER_STATUS):
                order.status = new_status
                order.save()
                messages.success(request, '订单状态已更新')
            else:
                messages.error(request, '无效的状态')
            return redirect('orders:detail', pk=pk)

        if action == 'cancel':
            order.status = 'cancelled'
            order.cancelled_at = order.cancelled_at or None
            order.save()
            messages.success(request, '订单已取消')
            return redirect('orders:detail', pk=pk)

    context = {
        'order': order,
    }
    return render(request, 'orders/order_detail.html', context)


@staff_required
def order_create(request):
    """简单创建订单（用于后台快速录单），创建后跳转到编辑页面以添加明细"""
    if request.method == 'POST':
        form = OrderForm(request.POST, request.FILES)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user  # 记录创建者
            order.save()
            messages.success(request, '订单已创建，请添加订单明细')
            
            if 'save_and_add' in request.POST:
                return redirect('orders:order_create')
            elif 'save_and_continue' in request.POST:
                return redirect('orders:order_edit', pk=order.pk)
            else:
                # 默认跳转到编辑页面
                return redirect('orders:list')    
            
    else:
            form = OrderForm()  # 如果表单无效，重新渲染空表单
        # 仅创建空订单，管理员可在编辑页添加明细
    context = {
        'form': form,
        'title': '新建订单',
    }

    return render(request, 'form.html', context)


@staff_required
def order_edit(request, pk):
    """编辑订单（修改收货信息、添加/删除明细在更复杂的实现中处理）"""
    order = get_object_or_404(Order, pk=pk)

    if request.method == 'POST':
        # 允许编辑部分字段：shipping info 和 note
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        address_line1 = request.POST.get('address_line1')
        city = request.POST.get('city')
        country = request.POST.get('country')

        addr, created = ShippingAddress.objects.get_or_create(order=order)
        addr.full_name = full_name or addr.full_name
        addr.phone = phone or addr.phone
        addr.address_line1 = address_line1 or addr.address_line1
        addr.city = city or addr.city
        addr.country = country or addr.country
        addr.save()

        messages.success(request, '订单信息已保存')
        return redirect('orders:detail', pk=order.pk)

    context = {
        'order': order,
        'title': '编辑订单',
    }
    return render(request, 'form.html', context)


@staff_required
def order_delete(request, pk):
    """删除订单（仅允许 POST）"""
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        order.delete()
        messages.success(request, '订单已删除')
        return redirect('orders:list')

    return render(request, 'orders/order_confirm_delete.html', {'order': order})


@staff_required
def pending_orders(request):
    """专门显示待处理订单，便于快速操作"""
    qs = Order.objects.filter(status='pending').select_related('user').order_by('-created_at')

    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(
            Q(order_number__icontains=q) |
            Q(user__username__icontains=q) |
            Q(items__product_name__icontains=q)
        ).distinct()

    paginator = Paginator(qs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    from types import SimpleNamespace
    orders_for_template = []
    for order in page_obj.object_list:
        customer = order.user.get_full_name() if order.user and hasattr(order.user, 'get_full_name') else (order.user.email if order.user else '匿名')
        orders_for_template.append(SimpleNamespace(
            id=order.id,
            customer=customer,
            total_price=order.total,
            status=order.status,
            created=order.created_at,
            get_status_display=order.get_status_display,
            original=order,
        ))

    context = {
        'orders': orders_for_template,
        'paginator': paginator,
        'page_obj': page_obj,
        'is_paginated': page_obj.has_other_pages(),
    }
    return render(request, 'orders/pending_list.html', context)


@staff_required
def order_action(request, pk):
    """对单个订单执行快速操作（仅接受 POST）。支持 AJAX 返回 JSON"""
    order = get_object_or_404(Order, pk=pk)

    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': '仅支持 POST 请求'}, status=405)

    action = request.POST.get('action')
    now = timezone.now()

    if action == 'mark_paid':
        order.payment_status = 'paid'
        order.paid_at = order.paid_at or now
        order.status = 'paid'
        order.save()
        return JsonResponse({'success': True, 'message': '订单已标记为已付款', 'status': order.status})

    if action == 'process':
        order.status = 'processing'
        order.save()
        return JsonResponse({'success': True, 'message': '订单已进入处理流程', 'status': order.status})

    if action == 'ship':
        order.status = 'shipped'
        order.shipped_at = order.shipped_at or now
        order.save()
        return JsonResponse({'success': True, 'message': '订单已标记为已发货', 'status': order.status})

    if action == 'cancel':
        order.status = 'cancelled'
        order.cancelled_at = order.cancelled_at or now
        order.save()
        return JsonResponse({'success': True, 'message': '订单已取消', 'status': order.status})

    if action == 'complete':
        order.status = 'completed'
        order.save()
        return JsonResponse({'success': True, 'message': '订单已完成', 'status': order.status})

    return JsonResponse({'success': False, 'message': '未知的操作'}, status=400)
