from django import forms
from django.contrib.auth.models import User
from .models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'assignee', 'priority', 'deadline']
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Название задачи',
                'id': 'taskTitle',
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Описание',
                'rows': 4,
                'id': 'taskDesc',
            }),
            'assignee': forms.Select(attrs={'id': 'taskAssignee'}),
            'priority': forms.Select(attrs={'id': 'taskPriority'}),
            'deadline': forms.DateInput(attrs={
                'type': 'date',
                'id': 'taskDeadline',
            }),
        }
        labels = {
            'title': 'Название',
            'description': 'Описание',
            'assignee': 'Исполнитель',
            'priority': 'Приоритет',
            'deadline': 'Дедлайн',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['assignee'].queryset = User.objects.filter(
            groups__name='Workers'
        ).order_by('username')
        self.fields['deadline'].required = False