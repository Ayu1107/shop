from django.shortcuts import render
from .models import Product
from django.http import HttpResponse
# Create your views here.

def product_list(request):
    return render(request, 'product_list.html')

def product_detail(request):
    products = Product.objects.all()
    return render(request, 'product_detail.html',{
                 'products': products
             })

def product_create(request):
    return HttpResponse("创建商品")

def product_update(request):
    return HttpResponse("更新商品")

def product_delete(request):
    return HttpResponse("删除商品")