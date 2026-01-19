from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

User = get_user_model()

class Task(models.Model):

    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('in_progress', 'В работе'),
        ('waiting_customer_review', 'Ожидает подтверждения заказчика'),
        ('waiting_executor_review', 'Ожидает подтверждения исполнителя'),
        ('completed', 'Завершен'),
        ('canceled', 'Отменен'),
    ]


    title = models.CharField(
        _('заголовок'),
        max_length=200,
    )
    description = models.TextField(
        _('описание')
    )
    price = models.DecimalField(
        _('цена'),
        max_digits=10,
        decimal_places=2,
    )


    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='tasks_created',
        verbose_name=_('Заказчик')
    )
    customer_complated = models.BooleanField(
        default=False,
        verbose_name=_('Заказчик подтвердил завершение'),
    )
    executor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tasks_assigned',
        verbose_name=_('Исполнитель')
    )
    executor_complated = models.BooleanField(
        default=False,
        verbose_name=_('Исполнитель подтвердил завершение'),
    )
    status = models.CharField(
        _('статус'),
        max_length=25,
        choices=STATUS_CHOICES,
        default='new'
    )


    created_at = models.DateTimeField(_('дата создания'), default=timezone.now)
    updated_at = models.DateTimeField(_('дата обновления'), auto_now=True)
    deadline = models.DateTimeField(_('срок выполнения'), null=True, blank=True)


    attachment = models.FileField(
        _('вложение'),
        upload_to='tasks/attachments/',
        null=True,
        blank=True
    )

    class Meta:
        verbose_name = _('задание')
        verbose_name_plural = _('задания')
        ordering = ['-created_at']

    def __str__(self):
        return self.title


