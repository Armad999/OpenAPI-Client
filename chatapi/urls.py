from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from modules import views, api

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('thread/<int:tid>/', views.thread_detail, name='thread_detail'),
    path('project/<int:pk>/', views.project_detail, name='project_detail'),
    path('api/project/create', api.create_project, name='create_project'),
    path('api/project/delete', api.delete_project, name='delete_project'),
    path('api/thread/create', api.create_thread, name='create_thread'),
    path('api/thread/delete', api.delete_thread, name='delete_thread'),
    path('api/message/send', api.send_message, name='send_message'),
    path('api/file/upload', api.upload_file, name='upload_file'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
