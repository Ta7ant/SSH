from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages as django_messages
from django.utils.translation import gettext_lazy as _
from backend.apps.step_apps.orders.models import Task
from .models import Chat, Message
from .forms import MessageForm


@login_required
def chat_view(request, task_id):
    task = get_object_or_404(Task, pk=task_id)

    if request.user not in [task.customer, task.executor]:
        django_messages.error(request, _('У вас нет доступа к этому чату'))
        return redirect('orders:task_detail', pk=task_id)

    chat, created = Chat.objects.get_or_create(task=task)

    if request.method == 'POST':
        form = MessageForm(request.POST, request.FILES)
        if form.is_valid():
            if not chat.is_active:
                django_messages.error(request, _('Чат закрыт, нельзя отправлять сообщения'))
                return redirect('messaging:chat', task_id=task_id)

            message = form.save(commit=False)
            message.chat = chat
            message.sender = request.user
            message.save()
            return redirect('messaging:chat', task_id=task_id)
    else:
        form = MessageForm()

    Message.objects.filter(chat=chat).exclude(sender=request.user).update(is_read=True)

    chat_messages = chat.messages.all().order_by('timestamp')

    return render(request, 'messaging/chat.html', {
        'task': task,
        'chat': chat,
        'form': form,
        'chat_messages': chat_messages
    })


@login_required
def close_chat(request, task_id):
    task = get_object_or_404(Task, pk=task_id)

    if request.user == task.customer and task.status == 'waiting_customer_review':
        task.status = 'completed'
        task.save()

        django_messages.success(request, _('Вы подтвердили выполнение задания. Чат закрыт.'))
        return redirect('orders:task_detail', pk=task_id)

    django_messages.error(request, _('Вы не можете закрыть этот чат'))
    return redirect('messaging:chat', task_id=task_id)