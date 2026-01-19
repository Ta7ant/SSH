import pytz
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import LoginForm, RegisterForm, ProfileEditForm
import os
from .models import User
from ..orders.models import Task


def register_view(request):
    if request.user.is_authenticated:
        return redirect('/')

    form = RegisterForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Регистрация прошла успешно!')
        return redirect('/')

    return render(request, 'accounts/register.html', {'form': form, 'register_mode': True})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('/')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Добро пожаловать, {username}!')
                return redirect('/')
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'Вы успешно вышли из системы.')
    return redirect('/')


@login_required
def profile_view(request, user_id=None):
    if user_id:
        user = get_object_or_404(User, id=user_id)
    else:
        user = request.user

    user_tasks = Task.objects.filter(
        Q(customer=user) | Q(executor=user)
    ).select_related('customer', 'executor').prefetch_related('task_tags__tag').order_by('-created_at')

    completed_tasks_count = Task.objects.filter(
        Q(customer=user) | Q(executor=user),
        status='completed'
    ).count()

    context = {
        'user': user,
        'user_tasks': user_tasks,
        'completed_tasks_count': completed_tasks_count,
    }

    return render(request, 'accounts/profile.html', context)

def get_timezones():
    return sorted(pytz.all_timezones)


@login_required
def edit_profile_view(request):
    if request.method == 'POST':
        form = ProfileEditForm(
            request.POST,
            request.FILES,
            instance=request.user
        )
        if form.is_valid():
            # Обновляем часовой пояс
            new_timezone = request.POST.get('timezone', 'Europe/Moscow')
            if new_timezone in pytz.all_timezones:
                request.user.timezone = new_timezone

            # Обработка удаления аватара
            if 'avatar-clear' in request.POST and request.POST['avatar-clear']:
                if request.user.avatar:
                    if os.path.isfile(request.user.avatar.path):
                        os.remove(request.user.avatar.path)
                    request.user.avatar = None

            # Обработка нового аватара
            if 'avatar' in request.FILES:
                old_avatar = request.user.avatar
                if old_avatar and old_avatar.name:
                    if os.path.isfile(old_avatar.path):
                        os.remove(old_avatar.path)

            # Сохраняем форму
            user = form.save(commit=False)
            user.timezone = new_timezone
            user.save()

            messages.success(request, 'Профиль успешно обновлен!')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')

            # Если есть ошибки, показываем форму редактирования снова
            return render(request, 'accounts/profile.html', {
                'form': form,
                'edit_mode': True,
                'timezones': get_timezones(),
                'user': request.user
            })
    else:
        form = ProfileEditForm(instance=request.user)

    return render(request, 'accounts/profile.html', {
        'form': form,
        'edit_mode': True,
        'timezones': get_timezones(),
        'user': request.user
    })