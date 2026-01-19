from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from backend.apps.step_apps.orders.models import Task

User = get_user_model()

# Create your models here.

class Chat(models.Model):
    task = models.OneToOneField(
        Task,
        on_delete=models.CASCADE,
        related_name='chat',
        verbose_name=_('Задание'),
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Дата создания'))
    is_active = models.BooleanField(default=True, verbose_name=_('Активен'))

    class Meta:
        verbose_name = _('Чат')
        verbose_name_plural = _('Чаты')
        ordering = ['-created_at']

    def __str__(self):
        return f"Чат по заданию {self.task}"

    def update_status(self):
        if self.task.status == 'completed':
            self.is_active = False
        else:
            self.is_active = True
        self.save()


class Message(models.Model):
    chat = models.ForeignKey(
        Chat,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name=_('Чат'),
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name=_('Оптравитель'),
    )
    content = models.TextField(verbose_name=_('содержание'), blank=True)
    attachment = models.FileField(
        _('Вложение'),
        upload_to='messages/attachments',
        null=True,
        blank=True,
    )
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name=_('время отправки'))
    is_read = models.BooleanField(default=False, verbose_name=_('прочитано'))

    class Meta:
        verbose_name = _('сообщение')
        verbose_name_plural = _('сообщения')
        ordering = ['-timestamp']

    def __str__(self):
        return f'Сообщение от {self.sender.username} в {self.timestamp}'