from django.views.generic import TemplateView
from django.shortcuts import render

def dashboard(request):
    return render(request, 'dashboard.html')

def components_demo(request):
    return render(request, 'components_demo.html')