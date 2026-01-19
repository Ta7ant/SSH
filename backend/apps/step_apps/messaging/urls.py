from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    path('task/<int:task_id>/', views.chat_view, name='chat'),
    path('task/<int:task_id>/close/', views.close_chat, name='close_chat'),
]