from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from .models import Task
from .forms import TaskForm
from django.views.decorators.http import require_POST

def is_manager(user):
    return user.groups.filter(name='Managers').exists()


def is_worker(user):
    return user.groups.filter(name='Workers').exists()


@user_passes_test(is_manager, login_url='/profile/')
def task_list(request):
    """Список всех задач + форма создания. Только для менеджеров."""
    tasks = Task.objects.all().select_related('assignee', 'created_by')

    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.created_by = request.user
            task.status = 'pending'
            task.save()
            messages.success(request, f'Задача «{task.title}» создана')
            return redirect('demoapp:task_list')
    else:
        form = TaskForm()

    return render(request, 'tasks.html', {
        'tasks': tasks,
        'form': form,
    })

@user_passes_test(is_worker, login_url='/profile/')
def worker_home(request):
    """Страница воркера: его задачи."""
    my_tasks = Task.objects.filter(assignee=request.user).select_related('created_by')

    current_tasks = my_tasks.filter(status='in_progress')
    pending_tasks = my_tasks.filter(status='pending')
    done_tasks = my_tasks.filter(status='done')

    return render(request, 'home.html', {
        'current_tasks': current_tasks,
        'pending_tasks': pending_tasks,
        'done_tasks': done_tasks,
    })


@user_passes_test(is_worker, login_url='/profile/')
def task_take(request, task_id):
    """Воркер берёт задачу в работу."""
    task = get_object_or_404(Task, id=task_id, assignee=request.user)
    if task.status == 'pending':
        task.status = 'in_progress'
        task.save()
        messages.success(request, f'Задача «{task.title}» взята в работу')
    return redirect('demoapp:worker_home')


@user_passes_test(is_worker, login_url='/profile/')
def task_done(request, task_id):
    """Воркер завершает задачу."""
    task = get_object_or_404(Task, id=task_id, assignee=request.user)
    if task.status == 'in_progress':
        task.status = 'done'
        task.save()
        messages.success(request, f'Задача «{task.title}» выполнена')
    return redirect('demoapp:worker_home')


@user_passes_test(is_manager, login_url='/profile/')
def task_delete(request, task_id):
    """Менеджер удаляет задачу."""
    task = get_object_or_404(Task, id=task_id)
    task.delete()
    messages.success(request, 'Задача удалена')
    return redirect('demoapp:task_list')


@user_passes_test(is_worker, login_url='/profile/')
@require_POST
def task_reject(request, task_id):
    """Воркер отклоняет задачу, оставляя причину."""
    task = get_object_or_404(Task, id=task_id, assignee=request.user)

    if task.status == 'pending':
        reason = request.POST.get('reason', '').strip()
        if reason:
            task.is_rejected = True
            task.reject_reason = reason
            task.status = 'pending'  # Или можно сделать статус 'rejected', если хотите добавить его в STATUS_CHOICES
            task.save()
            messages.success(request, 'Задача отклонена.')
        else:
            messages.error(request, 'Вы должны указать причину отклонения!')

    return redirect('demoapp:worker_home')


from django.shortcuts import render

