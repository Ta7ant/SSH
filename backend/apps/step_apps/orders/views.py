from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Task
from .forms import TaskForm
from django.db.models import Q
from django.utils.translation import gettext_lazy as _


@login_required
def task_list(request):
    status = request.GET.get('status', None)
    order = request.GET.get('order', '-created_at')

    tasks = Task.objects.filter(status='new').order_by(order)

    if status:
        tasks = tasks.filter(status=status)

    return render(request, 'orders/task_list.html', {
        'tasks': tasks,
        'current_status': status,
        'current_order': order
    })


# @login_required
# def my_tasks(request):
#     status = request.GET.get('status', None)
#     order = request.GET.get('order', '-created_at')
#
#     tasks = Task.objects.filter(
#         Q(customer=request.user) |
#         Q(executor=request.user)
#     ).order_by(order)
#
#     if status:
#         tasks = tasks.filter(status=status)
#
#     return render(request, 'orders/my_tasks.html', {
#         'tasks': tasks,
#         'current_status': status,
#         'current_order': order
#     })

@login_required
def create_task(request):
    if request.method == 'POST':
        form = TaskForm(request.POST, request.FILES)
        if form.is_valid():
            task = form.save(commit=False)
            task.customer = request.user
            task.save()
            messages.success(request, _('Задание успешно создано!'))
            return redirect('orders:task_list')
    else:
        form = TaskForm()

    return render(request, 'orders/create_task.html', {'form': form})

@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)
    return render(request, 'orders/task_detail.html', {'task': task})


@login_required
def take_task(request, pk):
    task = get_object_or_404(Task, pk=pk)

    if task.executor is None and task.status == 'new':
        task.executor = request.user
        task.status = 'in_progress'
        task.save()
        messages.success(request, _('Вы взяли задание на выполнение!'))
    else:
        messages.error(request, _('Это задание уже взято другим исполнителем'))

    return redirect('orders:task_detail', pk=pk)


def complete_task(request, pk):
    task = get_object_or_404(Task, pk=pk)

    if request.user == task.executor and task.status == 'in_progress':
        task.executor_completed = True
        task.status = 'waiting_customer_review'
        task.save()
        messages.success(request, _('Вы подтвердили выполнение задания. Ожидайте подтверждения от заказчика.'))
    elif request.user == task.customer and task.status == 'waiting_customer_review':
        task.customer_completed = True
        task.status = 'completed'
        task.save()
        messages.success(request, _('Вы подтвердили выполнение задания. Задание завершено!'))
    else:
        messages.error(request, _('Вы не можете завершить это задание'))

    return redirect('orders:task_detail', pk=pk)


@login_required
def cancel_task(request, pk):
    task = get_object_or_404(Task, pk=pk)

    if request.user == task.customer and task.status in ['new', 'in_progress']:
        task.status = 'canceled'
        task.save()
        messages.success(request, _('Задание отменено!'))
    else:
        messages.error(request, _('Вы не можете отменить это задание'))

    return redirect('orders:task_detail', pk=pk)


@login_required
def delete_task(request, pk):
    task = get_object_or_404(Task, pk=pk)

    if request.user == task.customer:
        task.delete()
        messages.success(request, _('Задание удалено!'))
        return redirect('orders:my_tasks')
    else:
        messages.error(request, _('Вы не можете удалить это задание'))
        return redirect('orders:task_detail', pk=pk)


@login_required
def edit_task(request, pk):
    task = get_object_or_404(Task, pk=pk)

    if request.user != task.customer:
        messages.error(request, _('Вы не можете редактировать это задание'))
        return redirect('orders:task_detail', pk=pk)

    if request.method == 'POST':
        form = TaskForm(request.POST, request.FILES, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, _('Задание успешно обновлено!'))
            return redirect('orders:task_detail', pk=pk)
    else:
        form = TaskForm(instance=task)

    return render(request, 'orders/edit_task.html', {
        'form': form,
        'task': task
    })

# @login_required
# def my_executor_tasks(request):
#     status = request.GET.get('status', None)
#     order = request.GET.get('order', '-created_at')
#
#     tasks = Task.objects.filter(
#         executor=request.user
#     ).order_by(order)
#
#     if status:
#         tasks = tasks.filter(status=status)
#
#     return render(request, 'orders/my_executor_tasks.html', {
#         'tasks': tasks,
#         'current_status': status,
#         'current_order': order
#     })