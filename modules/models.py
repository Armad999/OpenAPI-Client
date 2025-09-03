from __future__ import annotations
from django.db import models
from django.utils.text import slugify


class Project(models.Model):
    name= models.CharField(max_length= 200, unique= True)
    description= models.TextField(blank= True)
    created_at= models.DateTimeField(auto_now_add= True)

    def __str__(self):
        return self.name


class Thread(models.Model):
    project= models.ForeignKey(Project, on_delete= models.CASCADE, related_name= "threads", null= True, blank= True)
    title= models.CharField(max_length= 200)
    created_at= models.DateTimeField(auto_now_add= True)
    conversation_id= models.CharField(max_length= 100, blank= True, null= True)

    def __str__(self):
        return self.title



class Message(models.Model):
    ROLE_CHOICES= [('system', 'system'), ('user', 'user'), ('assistant', 'assistant')]
    thread= models.ForeignKey(Thread, on_delete= models.CASCADE, related_name= 'messages')
    role= models.CharField(max_length= 10, choices= ROLE_CHOICES)
    content= models.TextField()
    created_at= models.DateTimeField(auto_now_add= True)
    tokens_in= models.IntegerField(default= 0)
    tokens_out= models.IntegerField(default= 0)
    cost_usd= models.FloatField(default= 0.0)
    references= models.JSONField(default= list, blank= True)

    class Meta:
        ordering= ['created_at']

def project_upload_to(file: FileAsset, filename: str) -> str:
    instance= file.project
    folder= slugify(instance.name) if instance else "sin-proyecto"
    return f"{folder}/{filename}"

class FileAsset(models.Model):
    project= models.ForeignKey(Project, on_delete= models.CASCADE, related_name= 'files')
    file= models.FileField(upload_to= project_upload_to)
    name= models.CharField(max_length= 255)
    mime= models.CharField(max_length= 100, blank= True)
    text_excerpt= models.TextField(blank= True)
    openai_file_id= models.CharField(max_length= 128, blank= True, null= True)
    created_at= models.DateTimeField(auto_now_add= True)


    def __str__(self):
        return self.name
    