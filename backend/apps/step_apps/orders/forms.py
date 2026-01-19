from django import forms
from .models import Task
from django.utils.translation import gettext_lazy as _
import os
from PIL import Image


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'price', 'deadline', 'attachment']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': _('Оглавление')}),
            'description': forms.Textarea(attrs={'placeholder': _('Подробное описание задания')}),
            'price': forms.NumberInput(attrs={'placeholder': _('Укажите бюджет')}),
            'deadline': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'attachment': forms.FileInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['attachment'].required = False

    def clean_attachment(self):
        attachment = self.cleaned_data.get('attachment')

        if attachment:
            if attachment.size > 5 * 1024 * 1024:
                raise forms.ValidationError(_("Максимальный размер файла - 5MB"))

            ext = os.path.splitext(attachment.name)[1].lower()
            valid_extensions = ['.jpg', '.jpeg', '.png', '.pdf', '.doc', '.docx']
            if ext not in valid_extensions:
                raise forms.ValidationError(_("Неподдерживаемый формат файла"))

            if ext in ['.jpg', '.jpeg', '.png']:
                try:
                    img = Image.open(attachment)
                    img.verify()
                    attachment.seek(0)
                except Exception:
                    raise forms.ValidationError(_("Невозможно прочитать изображение"))

        return attachment