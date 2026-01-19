# rating/models.py
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from ..orders.models import Task

User = get_user_model()

class Review(models.Model):
    RATING_CHOICES = [
        (1, '1 - Ужасно'),
        (2, '2 - Плохо'),
        (3, '3 - Нормально'),
        (4, '4 - Хорошо'),
        (5, '5 - Отлично'),
    ]

    reviewer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews_given',
        verbose_name=_('Автор отзыва')
    )
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews_received',
        verbose_name=_('Получатель отзыва')
    )
    rating = models.PositiveSmallIntegerField(
        _('Оценка'),
        choices=RATING_CHOICES
    )
    comment = models.TextField(
        _('Комментарий'),
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(
        _('Дата создания'),
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        _('Дата обновления'),
        auto_now=True
    )
    task = models.ForeignKey(
        Task,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Связанное задание')
    )

    class Meta:
        verbose_name = _('Отзыв')
        verbose_name_plural = _('Отзывы')
        unique_together = ('reviewer', 'recipient', 'task')

    def __str__(self):
        return f'Отзыв для {self.recipient} от {self.reviewer} по заданию #{self.task.id if self.task else "?"}'