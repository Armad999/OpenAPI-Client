import copy
import os
from typing import List, Dict, Optional
from django.conf import settings
from openai import OpenAI

from modules.models import FileAsset

client = OpenAI(api_key=settings.OPENAI_API_KEY or os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = (
    "You are a very useful assistant. Cite your sources when searching web or using files."
)


def upload_file_to_openai(local_path: str) -> str:
    file = client.files.create(
        file=open(local_path, "rb"),
        purpose="user_data",
    )
    return file.id

def build_user_content(prompt: str, openai_file_ids: Optional[List[str]] = None) -> List[Dict]:
    content: List[Dict] = []
    if openai_file_ids:
        for fid in openai_file_ids:
            content.append({"type": "input_file", "file_id": fid})
    content.append({"type": "input_text", "text": prompt})
    return content

def collect_project_openai_files(project_id: Optional[int]) -> List[str]:
    if not project_id:
        return []
    qs = (
        FileAsset.objects
        .filter(project_id=project_id)
        .exclude(openai_file_id__isnull=True)
        .exclude(openai_file_id__exact="")
        .order_by("-created_at")
        .values_list("openai_file_id", flat=True)
    )
    return list(qs)

def create_conversation(items: List[Dict]) -> str:
    conversation= client.conversations.create(items= items)
    return conversation.id

def respond(
    prompt: str,
    web_search: bool = False,
    conversation_id: Optional[str] = None,
    project_id: Optional[int] = None,
    file_ids: Optional[List[str]] = None,
    max_output_tokens: Optional[int] = None,
):
    model = settings.OPENAI_MODEL
    tools = [{"type": "web_search"}] if web_search else None
    max_out = max_output_tokens or getattr(settings, "MAX_OUTPUT_TOKENS", 800)

    openai_file_ids: List[str] = []
    if file_ids:
        openai_file_ids = file_ids
    else:
        openai_file_ids = collect_project_openai_files(project_id)

    user_block = {
        "role": "user",
        "content": build_user_content(prompt, openai_file_ids=openai_file_ids),
    }

    kwargs: Dict = dict(
        model=model,
        input=[user_block],
        instructions=SYSTEM_PROMPT,
        max_output_tokens=max_out,
    )
    if tools:
        kwargs["tools"] = tools
    if not conversation_id:
        user_block_copy= copy.deepcopy(user_block)
        user_block_copy["type"]= "message"
        items= [user_block_copy,]
        conversation_id= create_conversation(items= items)

    kwargs["conversation"] = conversation_id

    response = client.responses.create(**kwargs)
    return response

def delete_conversation(conversation_id: str):
    delete = client.conversations.delete(conversation_id= conversation_id)
