from django.urls import path
from . import views

app_name = 'demoapp'

urlpatterns = [
    path('tasks/', views.task_list, name='task_list'),
    path('tasks/<int:task_id>/take/', views.task_take, name='task_take'),
    path('task/<int:task_id>/reject/', views.task_reject, name='task_reject'),
    path('tasks/<int:task_id>/done/', views.task_done, name='task_done'),
    path('tasks/<int:task_id>/delete/', views.task_delete, name='task_delete'),
    path('home/', views.worker_home, name='worker_home'),
]