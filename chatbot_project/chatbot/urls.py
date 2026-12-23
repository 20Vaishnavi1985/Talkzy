from django.urls import path
from .import views 
urlpatterns = [
    path('', views.Home, name='Home'),
    path('chat/', views.chat, name='chat_api'),
    path(
        'load-conversation/<int:conversation_id>/',
        views.load_conversation,
        name='load_conversation'
    ),
    path(
    'delete-conversation/<int:conversation_id>/',
    views.delete_conversation,
    name='delete_conversation'
    ),
]
