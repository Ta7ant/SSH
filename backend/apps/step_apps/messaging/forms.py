from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Message
import os

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['content', 'attachment']
        widgets = {
            'content': forms.Textarea(attrs={
                'placeholder': _('Введите ваше сообщение...'),
                'rows': 3,
            }),
            'attachment': forms.FileInput(),
        }

    def clean_attachment(self):
        attachment = self.cleaned_data.get('attachment')
        if attachment:
            if attachment.size > 10*1024*1024:
                raise forms.ValidationError(_('Максимальный размер файла - 10МБ'))
            ext = os.path.splitext(attachment.name)[1].lower()
            valid_extensions = ['.jpg', '.jpeg', '.png', '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.zip', '.rar']
            if ext not in valid_extensions:
                raise forms.ValidationError(_('Недопустимый формат файла'))
        return attachment