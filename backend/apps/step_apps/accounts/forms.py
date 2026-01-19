from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
import re, os
from PIL import Image

User = get_user_model()


class DynamicAuthWidgetFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if hasattr(self, 'fields'):
            for field_name, field in self.fields.items():
                field.widget.attrs.update({
                    'class': 'auth-widget-input',
                    'autocomplete': 'off',
                })


class LoginForm(DynamicAuthWidgetFormMixin, AuthenticationForm):
    username = forms.CharField(
        label='Логин/Email/Телефон',
        widget=forms.TextInput(attrs={
            'placeholder': _('логин, email или номер телефона'),
            'autofocus': True,
        })
    )

    password = forms.CharField(
        label='Пароль',
        strip=True,
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Введите пароль'),
        })
    )

    error_messages = {
        'invalid_login': _('Неверные учетные данные'),
        'inactive': _('Аккаунт деактивирован'),
    }


class RegisterForm(DynamicAuthWidgetFormMixin, UserCreationForm):
    password1 = forms.CharField(
        label=_('Пароль'),
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Минимум 8 символов'),
        }),
        help_text=_('Пароль должен содержать минимум 8 символов, включая буквы и цифры.'),
    )

    password2 = forms.CharField(
        label=_('Подтверждение пароля'),
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Повторите пароль'),
        })
    )

    error_messages = {'password_mismatch': 'Пароли не совпадают. Пожалуйста, введите одинаковые пароли.', }

    class Meta:
        model = User
        fields = ('username', 'phone', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': _('От 3 до 15 символов (a-z, 0-9, _)')}),
            'phone': forms.TextInput(attrs={'placeholder': _('+79991234567')}),
        }


    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not username:
            raise forms.ValidationError(_('Это поле обязательно.'))
        if len(username) < 3 or len(username) > 15:
            raise forms.ValidationError(_('Имя пользователя должно быть от 3 до 15 символов.'))
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(_('Этот логин уже занят.'))
        return username

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not phone:
            raise forms.ValidationError(_('Это поле обязательно.'))
        if len(phone) < 3 or len(phone) > 15:
            raise forms.ValidationError(_('Телефон должен быть от 9 до 15 символов.'))
        if User.objects.filter(phone=phone).exists():
            raise forms.ValidationError(_('Этот номер телефона уже используется'))
        return phone

    def clean_password1(self):
        password1 = self.cleaned_data.get('password1')
        if not re.search(r'[A-Za-z]', password1) or not re.search(r'[0-9]', password1):
            raise forms.ValidationError(
                _("Пароль должен содержать как буквы, так и цифры."),
                code='password_no_letters_or_digits',
            )
        if len(password1) < 8:
            raise forms.ValidationError(_('Пароль должен содержать минимум 8 символов.'))
        return password1

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError(
                self.error_messages['password_mismatch'],
                code='password_mismatch',
            )
        return password2

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'email' in self.fields:
            del self.fields['email']




class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'avatar']
        widgets = {
            'email': forms.EmailInput(attrs={
                'placeholder': 'your@email.com',
                'class': 'form-control'
            }),
            'first_name': forms.TextInput(attrs={
                'placeholder': 'Имя',
                'class': 'form-control'
            }),
            'last_name': forms.TextInput(attrs={
                'placeholder': 'Фамилия',
                'class': 'form-control'
            }),
            'avatar': forms.FileInput(attrs={
                'accept': 'image/jpeg, image/png'
            }),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(_('Этот email уже используется другим пользователем.'))
        return email

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['avatar'].widget.attrs.update({
            'accept': 'image/jpeg, image/png'
        })

    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')

        if avatar: # Проверка размера
            if avatar.size > 2 * 1024 * 1024:
                raise forms.ValidationError("Максимальный размер файла - 2MB")
            ext = os.path.splitext(avatar.name)[1].lower() # Проверка расширения
            if ext not in ['.jpg', '.jpeg', '.png']:
                raise forms.ValidationError("Допустимые форматы: JPG, JPEG, PNG")
            try: # Проверка, что это изображение
                img = Image.open(avatar)
                img.verify()
                avatar.seek(0)
            except Exception as e:
                raise forms.ValidationError("Невозможно прочитать изображение")
        return avatar