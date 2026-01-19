# rating/urls.py
from django.urls import path
from . import views

app_name = 'rating'

urlpatterns = [
    path('task/<int:task_id>/review/', views.add_review, name='add_review'),
    path('review/<int:review_id>/delete/', views.delete_review, name='delete_review'),
]