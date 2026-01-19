from django.db import models
from django.utils.translation import gettext_lazy as _
from backend.apps.step_apps.orders.models import Task
from django.utils.text import slugify

class Tag(models.Model):
    name = models.CharField(
        _('название'),
        max_length=50,
        unique=True
    )
    slug = models.SlugField(
        _('slug'),
        max_length=50,
        unique=True
    )
    created_at = models.DateTimeField(
        _('дата создания'),
        auto_now_add=True
    )

    class Meta:
        verbose_name = _('тег')
        verbose_name_plural = _('теги')
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

class TaskTag(models.Model):
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='task_tags',
        verbose_name=_('задание')
    )
    tag = models.ForeignKey(
        Tag,
        on_delete=models.CASCADE,
        related_name='tagged_tasks',
        verbose_name=_('тег')
    )
    created_at = models.DateTimeField(
        _('дата создания'),
        auto_now_add=True
    )

    class Meta:
        verbose_name = _('тег задания')
        verbose_name_plural = _('теги заданий')
        unique_together = ('task', 'tag')
        ordering = ['-created_at']