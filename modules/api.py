import json
from typing import List
from django.db import IntegrityError
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, HttpRequest
from django.shortcuts import get_object_or_404
from django.conf import settings

from .models import Project, Thread, Message, FileAsset
from .services.openai_client import upload_file_to_openai, respond, delete_conversation
from .services.file_utils import extract_text_excerpt


@csrf_exempt
@require_POST
def create_project(request: HttpRequest):
    try:
        data= json.loads(request.body)
        name= data.get('name', 'Proyecto')
        description= data.get('description', '')
        p= Project.objects.create(name= name, description= description)
        return JsonResponse({"ok": True, "project_id": p.id, "name": p.name})
    except IntegrityError:
        return JsonResponse({"ok": False, "error": "Ya existe un proyecto con ese nombre."}, status= 400)


@csrf_exempt
@require_POST
def create_thread(request: HttpRequest):
    data= json.loads(request.body or "{}")
    project_id= data.get("project_id")
    title= data.get("title", "Nuevo chat")
    project= None
    if project_id:
        project= get_object_or_404(Project, pk= project_id)
    t= Thread.objects.create(project= project, title= title)
    return JsonResponse({"ok": True, "thread_id": t.id, "project_id": project_id})


@csrf_exempt
@require_POST
def upload_file(request: HttpRequest):
    project_id= request.POST.get('project_id')
    project= get_object_or_404(Project, pk= project_id)
    f= request.FILES['file']

    asset= FileAsset.objects.create(
        project= project, file= f, name= f.name, mime= f.content_type or ''
    )

    from pathlib import Path as _P
    local_path= _P(asset.file.path)
    asset.text_excerpt= extract_text_excerpt(local_path)

    try:
        openai_file_id= upload_file_to_openai(str(local_path))
        asset.openai_file_id= openai_file_id
    except Exception:
        asset.openai_file_id= None

    asset.save()
    return JsonResponse({
        "ok": True,
        "file_id": asset.id,
        "name": asset.name,
        "openai_file_id": asset.openai_file_id
    })


@csrf_exempt
@require_POST
def send_message(request: HttpRequest):
    data= json.loads(request.body)
    thread_id= data['thread_id']
    user_text= data['text']
    use_web= bool(data.get('use_web'))
    include_file_ids: List[int]= data.get('file_ids', [])

    thread= get_object_or_404(Thread, pk= thread_id)

    explicit_openai_file_ids: List[str]= []
    if include_file_ids:
        for fid in include_file_ids:
            try:
                fa= FileAsset.objects.get(pk= fid, project= thread.project)
                if fa.openai_file_id:
                    explicit_openai_file_ids.append(fa.openai_file_id)
            except FileAsset.DoesNotExist:
                pass

    Message.objects.create(thread= thread, role= 'user', content= user_text)

    conversation_id= getattr(thread, "conversation_id", None)
    project_id= getattr(thread, "project_id", None)

    resp= respond(
        prompt= user_text,
        web_search= use_web,
        conversation_id= conversation_id,
        project_id= project_id,
        file_ids= explicit_openai_file_ids or None,
        max_output_tokens= settings.MAX_OUTPUT_TOKENS
    )

    if not conversation_id:
        thread.conversation_id= resp.conversation.id
        thread.save()

    full= resp.output_text

    Message.objects.create(thread= thread, role= 'assistant', content= full)

    return JsonResponse({"response": full})


@csrf_exempt
@require_POST
def delete_project(request: HttpRequest):
    data= json.loads(request.body or "{}")
    pid= data.get("project_id")
    project= get_object_or_404(Project, pk= pid)
    
    project.delete()
    return JsonResponse({"ok": True})


@csrf_exempt
@require_POST
def delete_thread(request: HttpRequest):
    data= json.loads(request.body or "{}")
    tid= data.get("thread_id")
    thread= get_object_or_404(Thread, pk= tid)

    conversation_id= getattr(thread, "conversation_id", None)
    project_id= getattr(thread, "project_id", None)
    if conversation_id:
        delete_conversation(conversation_id= conversation_id)

    thread.delete()
    return JsonResponse({"ok": True, "project_id": project_id})
