from django.shortcuts import render, get_object_or_404
from django.conf import settings
from .models import Project, Thread

def home(request):
    projects = Project.objects.order_by('-created_at')
    recent_threads = Thread.objects.select_related('project').order_by('-created_at')[:30]
    return render(request, 'home.html', {
        "projects": projects,
        "recent_threads": recent_threads,
        "openai_model": getattr(settings, "OPENAI_MODEL", "")
    })

def thread_detail(request, tid: int):
    thread = get_object_or_404(Thread.objects.select_related('project'), pk=tid)
    messages = thread.messages.all()
    files = thread.project.files.order_by('-created_at') if thread.project else []
    return render(request, 'thread_detail.html', {
        "thread": thread,
        "messages": messages,
        "files": files,
        "openai_model": getattr(settings, "OPENAI_MODEL", "")
    })

def project_detail(request, pk: int):
    project = get_object_or_404(Project, pk=pk)
    threads = project.threads.order_by('-created_at')
    current_thread = threads.first() if threads.exists() else None
    messages = current_thread.messages.all() if current_thread else []
    files = project.files.order_by('-created_at')
    return render(request, 'project_detail.html', {
        "project": project,
        "threads": threads,
        "current_thread": current_thread,
        "messages": messages,
        "files": files,
        "openai_model": getattr(settings, "OPENAI_MODEL", "")
    })
