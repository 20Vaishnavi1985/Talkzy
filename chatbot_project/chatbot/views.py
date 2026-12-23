from django.shortcuts import render
from django.http import JsonResponse
import json
from .chatbot_engine  import get_response
from .models import Conversation, Message
from django.shortcuts import get_object_or_404


def Home(request):
    return render(request,'chatbot/home.html')


def chat(request):
    if request.method == 'POST':

        data = json.loads(request.body)

        message = data.get('message')
        conversation_id = data.get('conversation_id')

        print("Message received:", message)

        # Generate Talkzy's response
        response = get_response(message)

        # Save conversation only for logged-in users
        if request.user.is_authenticated:

            if conversation_id:
                conversation = get_object_or_404(
                    Conversation,
                    id=conversation_id,
                    user=request.user
                )
            else:
                conversation = Conversation.objects.create(
                    user=request.user,
                    title=message[:200]
                )

            # Save user's message
            Message.objects.create(
                conversation=conversation,
                sender='user',
                content=message
            )

            # Save Talkzy's response
            Message.objects.create(
                conversation=conversation,
                sender='bot',
                content=response
            )

            conversation_id = conversation.id

        return JsonResponse({
            'response': response,
            'conversation_id': conversation_id
        })

    
    if request.user.is_authenticated:
        conversations = Conversation.objects.filter(
        user=request.user
        ).order_by('-created_at')
    else:
        conversations = []

    return render(request, 'chatbot/chat.html', {
    'conversations': conversations,
    'user_name': request.user.first_name if request.user.is_authenticated else None
     })
def load_conversation(request, conversation_id):

    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Login required'}, status=401)

    conversation = get_object_or_404(
        Conversation,
        id=conversation_id,
        user=request.user
    )

    messages = conversation.messages.all().order_by('created_at')

    message_list = []

    for msg in messages:
        message_list.append({
            'sender': msg.sender,
            'content': msg.content
        })

    return JsonResponse({
        'messages': message_list,
        'conversation_id': conversation.id
    })
def delete_conversation(request, conversation_id):

    if not request.user.is_authenticated:
        return JsonResponse(
            {'error': 'Login required'},
            status=401
        )

    if request.method != 'POST':
        return JsonResponse(
            {'error': 'Invalid request'},
            status=405
        )

    conversation = get_object_or_404(
        Conversation,
        id=conversation_id,
        user=request.user
    )

    conversation.delete()

    return JsonResponse({
        'success': True,
        'message': 'Conversation deleted successfully'
    })