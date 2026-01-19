from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _
from django.utils import timezone


class User(AbstractUser):
    username_validator = RegexValidator(
        regex=r'^[a-zA-Z0-9_]{3,15}$',
        message=_('Имя пользователя должно содержать от 3 до 15 символов')
    )

    username = models.CharField(
        _('username'),
        max_length=15,
        unique=True,
        validators=[username_validator],
        help_text=_('От 3 до 15 символов. Только буквы, цифры и подчеркивания.')
    )

    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message=_("Формат: '+79991234567'")
    )
    phone = models.CharField(
        _('phone'),
        max_length=15,
        unique=True,
        validators=[phone_regex],
        help_text=_('Номер телефона в международном формате')
    )

    email = models.EmailField(
        _('email'),
        blank=True,
        null=True,
        unique=False,
        help_text=_('Электронная почта для уведомлений')
    )

    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        verbose_name=_('Аватар'),
        help_text=_('Загрузите изображение (JPG/PNG) до 2MB')
    )

    is_phone_verified = models.BooleanField(
        _('phone verified'),
        default=False,
        help_text=_('Отметка о верификации телефона')
    )

    last_activity = models.DateTimeField(
        _('last activity'),
        default=timezone.now,
        help_text=_('Последняя активность пользователя')
    )

    timezone = models.CharField(
        _('timezone'),
        max_length=50,
        default='Europe/Moscow',
        help_text=_('Часовой пояс пользователя')
    )

    rating = models.FloatField(
        _('Рейтинг'),
        null=True,
        blank=True,
        help_text=_('Средний рейтинг пользователя на основе отзывов')
    )

    REQUIRED_FIELDS = ['username']
    USERNAME_FIELD = 'phone'

    def __str__(self):
        return self.username

    class Meta:
        verbose_name = _('Пользователь')
        verbose_name_plural = _('Пользователи')
        indexes = [
            models.Index(fields=['phone']),
            models.Index(fields=['email']),
            models.Index(fields=['last_activity']),
        ]