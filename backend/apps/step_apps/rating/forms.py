# rating/forms.py
from django import forms
from .models import Review
from django.utils.translation import gettext_lazy as _

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment', 'task']
        widgets = {
            'comment': forms.Textarea(attrs={
                'placeholder': _('Опишите ваше впечатление о сотрудничестве'),
                'rows': 4
            }),
            'task': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, task=None, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.task = task
        self.user = user

    def clean(self):
        cleaned_data = super().clean()
        if not self.instance.pk:
            if Review.objects.filter(reviewer=self.user, task=self.task).exists():
                raise forms.ValidationError('Вы уже оставляли отзыв по этому заданию')
        return cleaned_data