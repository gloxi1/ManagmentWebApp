from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User, Group
from django.views.decorators.http import require_POST
from django.db.models import Count, Q
from datetime import date
from django.http import JsonResponse
from demoapp.models import Task
import json


def is_manager(user):
    return user.groups.filter(name='Managers').exists()


def is_worker(user):
    return user.groups.filter(name='Workers').exists()


def main(request):
    return render(request, 'main.html')


@user_passes_test(is_worker, login_url='/profile/')
def home(request):
    return redirect('demoapp:worker_home')


@user_passes_test(is_manager, login_url='/profile/')
def adm(request):
    return render(request, 'admin.html')


@user_passes_test(is_manager, login_url='/profile/')
def workers(request):
    # Берем всех пользователей
    all_users = User.objects.all().order_by('username')

    # Для каждого пользователя подтягиваем его задачи со статусом "В работе"
    for user in all_users:
        user.current_tasks = Task.objects.filter(
            assignee=user,
            status='in_progress'
        )

    context = {
        'workers': all_users
    }
    return render(request, 'workers.html', context)


# Новая вьюха для смены роли
@user_passes_test(is_manager, login_url='/profile/')
@require_POST
def change_role(request):
    try:
        data = json.loads(request.body)
        user_id = data.get('user_id')
        new_role = data.get('role')  # 'Managers' или 'Workers'

        user = User.objects.get(id=user_id)
        group = Group.objects.get(name=new_role)

        # Удаляем пользователя из всех групп
        user.groups.clear()
        # Добавляем в новую группу
        user.groups.add(group)

        return JsonResponse({'status': 'success'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@user_passes_test(is_manager, login_url='/profile/')
def tasks(request):
    return redirect('demoapp:task_list')


@user_passes_test(is_manager, login_url='/profile/')
def statistics(request):
    return render(request, 'statistics.html')


@login_required
def profile(request):
    context = {
        'username': request.user.username,
        'is_manager': is_manager(request.user),
        'is_worker': is_worker(request.user),
    }
    return render(request, 'profile.html', context)

# Статистика
@user_passes_test(is_manager, login_url='/profile/')
def statistics(request):
    # 1. Общее количество задач
    total_tasks = Task.objects.count()

    # 2. Статусы (для круговой диаграммы)
    status_counts = Task.objects.values('status').annotate(count=Count('id'))
    # Превращаем в словарь для удобства
    status_dict = {item['status']: item['count'] for item in status_counts}

    pending_count = status_dict.get('pending', 0)
    in_progress_count = status_dict.get('in_progress', 0)
    done_count = status_dict.get('done', 0)

    # Считаем проценты для CSS круговой диаграммы
    if total_tasks > 0:
        percent_done = (done_count / total_tasks) * 100
        percent_in_progress = (in_progress_count / total_tasks) * 100
        percent_pending = (pending_count / total_tasks) * 100
    else:
        percent_done = percent_in_progress = percent_pending = 0

    # 3. Приоритеты
    priority_counts = Task.objects.values('priority').annotate(count=Count('id'))
    priority_dict = {item['priority']: item['count'] for item in priority_counts}

    # 4. Топ исполнителей
    top_workers = User.objects.annotate(
        done_tasks=Count('assigned_tasks', filter=Q(assigned_tasks__status='done'))
    ).filter(done_tasks__gt=0).order_by('-done_tasks')[:5]

    # 5. Просроченные задачи
    overdue_tasks = Task.objects.filter(
        deadline__lt=date.today()
    ).exclude(status='done').count()

    context = {
        'total_tasks': total_tasks,
        'pending_count': pending_count,
        'in_progress_count': in_progress_count,
        'done_count': done_count,
        'percent_done': percent_done,
        'percent_in_progress': percent_in_progress,
        'percent_pending': percent_pending,
        'priority_high': priority_dict.get('high', 0),
        'priority_medium': priority_dict.get('medium', 0),
        'priority_low': priority_dict.get('low', 0),
        'top_workers': top_workers,
        'overdue_tasks': overdue_tasks,
    }
    return render(request, 'statistics.html', context)