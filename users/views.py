# users/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils.translation import gettext_lazy as _
from .models import User, UserProfile
from .forms import (UserRegistrationForm, UserLoginForm, UserUpdateForm, 
                   UserProfileForm, PasswordChangeForm)
from django.db.models import Q

def staff_required(login_url=None):
    return user_passes_test(lambda u: u.is_staff_member, login_url=login_url)

def register(request):
    """
    用户注册视图
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # 创建用户资料
            UserProfile.objects.create(user=user)
            
            # 方法1: 使用 authenticate 然后 login（推荐）
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, _('注册成功！欢迎使用我们的系统。'))
            else:
                # 如果认证失败，只显示成功消息但不自动登录
                messages.success(request, _('注册成功！请登录以继续。'))
                return redirect('users:login')
            
            # 根据用户类型重定向
            if user.is_staff_member:
                return redirect('dashboard')
            else:
                return redirect('home')
        else:
            messages.error(request, _('请更正下面的错误。'))
    else:
        form = UserRegistrationForm()
    
    context = {
        'form': form,
        'title': _('用户注册')
    }
    return render(request, 'users/register.html', context)

def user_login(request):
    """
    用户登录视图
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserLoginForm(data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            remember_me = form.cleaned_data.get('remember_me', False)
            
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                
                # 记住我功能
                if not remember_me:
                    request.session.set_expiry(0)  # 浏览器关闭时过期
                
                messages.success(request, _('Login successful!'))
                
                # 检查next参数
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                
                # 根据用户类型重定向
                if user.is_staff_member:
                    return redirect('dashboard')
                else:
                    return redirect('home')
            else:
                messages.error(request, _('Invalid username or password.'))
        else:
            messages.error(request, _('Please correct the errors below.'))
    else:
        form = UserLoginForm()
    
    context = {
        'form': form,
        'title': _('User Login')
    }
    return render(request, 'users/login.html', context)

@login_required
def user_logout(request):
    """
    用户登出视图
    """
    logout(request)
    messages.success(request, _('You have been successfully logged out.'))
    return redirect('users:user_login')

@login_required
def profile(request):
    """
    用户资料页面
    """
    user = request.user
    profile, created = UserProfile.objects.get_or_create(user=user)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, request.FILES, instance=user)
        profile_form = UserProfileForm(request.POST, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, _('Profile updated successfully!'))
            return redirect('profile')
        else:
            messages.error(request, _('Please correct the errors below.'))
    else:
        user_form = UserUpdateForm(instance=user)
        profile_form = UserProfileForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'title': _('User Profile')
    }
    return render(request, 'users/profile.html', context)

@login_required
def change_password(request):
    """
    修改密码视图
    """
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # 保持用户登录状态
            messages.success(request, _('Password changed successfully!'))
            return redirect('profile')
        else:
            messages.error(request, _('Please correct the errors below.'))
    else:
        form = PasswordChangeForm(request.user)
    
    context = {
        'form': form,
        'title': _('Change Password')
    }
    return render(request, 'users/change_password.html', context)

@login_required
@staff_required
def user_list(request):
    """
    用户列表（仅员工和管理员可见）
    """
    users = User.objects.all().select_related('profile')
    
    # 搜索功能
    search_query = request.GET.get('search', '')
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    # 用户类型筛选
    user_type = request.GET.get('user_type', '')
    if user_type:
        users = users.filter(user_type=user_type)
    
    context = {
        'users': users,
        'search_query': search_query,
        'user_type': user_type,
        'title': _('User Management')
    }
    return render(request, 'users/user_list.html', context)

@login_required
@staff_required
def user_detail(request, pk):
    """
    用户详情（仅员工和管理员可见）
    """
    user = get_object_or_404(User, pk=pk)
    context = {
        'user_obj': user,  # 使用user_obj避免与request.user冲突
        'title': _('User Details')
    }
    return render(request, 'users/user_detail.html', context)