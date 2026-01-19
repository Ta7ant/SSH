from django.db.models.signals import post_save
from django.dispatch import receiver
from backend.apps.step_apps.orders.models import Task
from .models import Chat

@receiver(post_save, sender=Task)
def handle_task_changes(sender, instance, **kwargs):
    # Создаем чат при назначении исполнителя
    if instance.executor and not hasattr(instance, 'chat'):
        Chat.objects.create(task=instance)

    # Обновляем статус чата при изменении задания
    if hasattr(instance, 'chat'):
        if instance.status == 'completed':
            instance.chat.delete()
        else:
            instance.chat.update_status()