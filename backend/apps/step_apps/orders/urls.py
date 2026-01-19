from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('', views.task_list, name='task_list'),
    path('create/', views.create_task, name='create_task'),
    path('<int:pk>/', views.task_detail, name='task_detail'),
    path('<int:pk>/take/', views.take_task, name='take_task'),
    path('<int:pk>/complete/', views.complete_task, name='complete_task'),
    path('<int:pk>/cancel/', views.cancel_task, name='cancel_task'),
    path('<int:pk>/delete/', views.delete_task, name='delete_task'),
    path('<int:pk>/edit/', views.edit_task, name='edit_task'),
]