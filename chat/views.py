from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.http import JsonResponse
import os
import json
from .models import SupportTicket, Chat, Message, FileAttachment
from .forms import SupportTicketForm, ChatForm, MessageForm

@login_required
def home(request):
    chats = Chat.objects.filter(user=request.user)
    return render(request, 'chat/home.html', {'chats': chats})

@login_required
def chat_create(request):
    if request.method == 'POST':
        chat = Chat.objects.create(user=request.user)
        return redirect('chat:home')

@login_required
def send_message(request, chat_id):
    if request.method == 'POST':
        chat = get_object_or_404(Chat, id=chat_id, user=request.user)
        
        # Handle both form data and JSON data
        if request.content_type == 'application/json':
            data = json.loads(request.body)
            message_content = data.get('message')
            file_attachments = data.get('attachments', [])
        else:
            message_content = request.POST.get('message')
            file_attachments = []
            
        if not message_content and not file_attachments:
            return JsonResponse({'success': False, 'error': 'Message content or file attachment is required'})
            
        # Save user message
        user_message = Message.objects.create(chat=chat, content=message_content or '', role='user')
        
        # Handle file attachments
        file_attachment_data = []
        for file_info in file_attachments:
            # In a real implementation, this would handle actual file uploads
            # For now, we'll simulate the file processing
            file_attachment = FileAttachment.objects.create(
                message=user_message,
                file_type=file_info.get('type', 'other'),
                file_name=file_info.get('name', 'unknown'),
                file_size=file_info.get('size', 0)
            )
            file_attachment_data.append({
                'file_path': file_attachment.file.path if file_attachment.file else '',
                'file_name': file_attachment.file_name,
                'file_type': file_attachment.file_type
            })
        
        # Generate AI response
        try:
            from llm.openrouter import OpenRouterClient
            client = OpenRouterClient()
            
            # Get conversation history
            previous_messages = Message.objects.filter(chat=chat).order_by('created_at')
            conversation_history = []
            
            for msg in previous_messages:
                conversation_history.append({
                    "role": msg.role,
                    "content": msg.content
                })
            
            # Generate AI response with file attachments
            ai_response = client.generate_response(
                message_content or '', 
                conversation_history,
                file_attachment_data
            )
            
            # Save AI response
            assistant_message = Message.objects.create(chat=chat, content=ai_response, role='assistant')
            
            return JsonResponse({
                'success': True, 
                'user_message': {'content': user_message.content}, 
                'assistant_message': {'content': assistant_message.content},
                'chat_title': chat.title
            })
            
        except Exception as e:
            # If AI fails, still return the user message
            print(f"AI response error: {e}")
            return JsonResponse({
                'success': True, 
                'user_message': {'content': user_message.content}, 
                'assistant_message': {'content': "I apologize, but I'm having trouble generating a response at the moment."},
                'chat_title': chat.title
            })

@login_required
def chat_detail(request, chat_id):
    chat = get_object_or_404(Chat, id=chat_id, user=request.user) 
    messages = Message.objects.filter(chat=chat)  
    chats = Chat.objects.filter(user=request.user) 
    return render(request, 'chat/chat_detail.html', {'chat': chat, 'messages': messages, 'chats': chats})  

@login_required
def chat_delete(request, chat_id):
    if request.method == 'POST':
        chat = get_object_or_404(Chat, id=chat_id, user=request.user)
        chat.delete()
        return JsonResponse({'success': True})
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
def ticket_create(request):
    if request.method == 'POST':
        form = SupportTicketForm(request.POST, request.FILES)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.user = request.user
            ticket.save()
            
           
            files = request.FILES.getlist('attachments')
            for file in files:
              
                file_extension = os.path.splitext(file.name)[1].lower()
                if file_extension in ['.pdf']:
                    file_type = 'pdf'
                elif file_extension in ['.txt']:
                    file_type = 'txt'
                elif file_extension in ['.jpg', '.jpeg', '.png', '.gif']:
                    file_type = 'image'
                else:
                    file_type = 'other'
                
                FileAttachment.objects.create(
                    ticket=ticket,
                    file=file,
                    file_type=file_type,
                    file_name=file.name,
                    file_size=file.size
                )
            
            return redirect('chat:ticket_list')
    else:
        form = SupportTicketForm()
    return render(request, 'chat/ticket_create.html', {'form': form})

@login_required
def ticket_list(request):
    tickets = SupportTicket.objects.filter(user=request.user)
    return render(request, 'chat/ticket_list.html', {'tickets': tickets})

@login_required
def ticket_detail(request, ticket_id):
    ticket = get_object_or_404(SupportTicket, id=ticket_id, user=request.user)
    return render(request, 'chat/ticket_detail.html', {'ticket': ticket})

@login_required
def staff_ticket_list(request):
    tickets = SupportTicket.objects.all()
    return render(request, 'chat/staff_ticket_list.html', {'tickets': tickets})
