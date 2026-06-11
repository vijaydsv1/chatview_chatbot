from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.http import JsonResponse, StreamingHttpResponse, HttpResponseForbidden
import os
import json
from .models import SupportTicket, Chat, Message, FileAttachment
from .forms import SupportTicketForm, ChatForm, MessageForm
import time
from llm.openrouter import OpenRouterClient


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
def stream_chat_response(request, chat_id):
    if request.method != 'GET':
        return HttpResponseForbidden("Only GET allowed")

    chat = get_object_or_404(Chat, id=chat_id, user=request.user)

    # Get conversation history including the latest user message
    previous_messages = Message.objects.filter(chat=chat).order_by('created_at')
    conversation_history = []
    for msg in previous_messages:
        conversation_history.append({
            "role": msg.role,
            "content": msg.content
        })

    # If there's no conversation history, return empty response
    if not conversation_history:
        def empty_stream():
            yield "data: [DONE]\n\n"
        return StreamingHttpResponse(empty_stream(), content_type='text/event-stream')

    client = OpenRouterClient()

    def event_stream():
        messages = conversation_history

        try:
            # Call OpenRouter with streaming enabled using the actual conversation history
            response_lines = client.call_openrouter(messages, stream=True)
            for line in response_lines:
                if line:
                    decoded_line = line.decode('utf-8').strip()
                    if decoded_line.startswith('data: '):
                        data = decoded_line[6:]
                        if data == '[DONE]':
                            break
                        yield f"data: {data}\n\n"
                    else:
                        yield f"data: {decoded_line}\n\n"
                time.sleep(0.01)  # slight delay to avoid flooding
        except Exception as e:
            yield f"data: [ERROR] {str(e)}\n\n"

    return StreamingHttpResponse(event_stream(), content_type='text/event-stream')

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
            # Use streaming for AI response
            response_lines = client.call_openrouter(conversation_history + [{"role": "user", "content": message_content or ""}], stream=True)
            
            full_response = ""
            for line in response_lines:
                if line:
                    decoded_line = line.decode('utf-8').strip()
                    if decoded_line.startswith('data: '):
                        data = decoded_line[6:]
                        if data == '[DONE]':
                            break
                        # Parse JSON data
                        try:
                            json_data = json.loads(data)
                            if 'choices' in json_data and len(json_data['choices']) > 0:
                                delta = json_data['choices'][0].get('delta', {})
                                content = delta.get('content', '')
                                full_response += content
                        except Exception as e:
                            print(f"Error parsing streaming data: {e}")
            
            # Save AI response
            assistant_message = Message.objects.create(chat=chat, content=full_response, role='assistant')
            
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
    chat = get_object_or_404(Chat, id=chat_id, user=request.user)  # Get the chat for the user
    messages = Message.objects.filter(chat=chat)  # Get messages associated with the chat
    chats = Chat.objects.filter(user=request.user)  # Get all chats for the sidebar
    return render(request, 'chat/chat_detail.html', {'chat': chat, 'messages': messages, 'chats': chats})  # Render chat details

from django.http import Http404

@login_required
def chat_delete(request, chat_id):
    print(f"Chat delete request received for chat_id: {chat_id}")
    print(f"Request method: {request.method}")
    print(f"User: {request.user}")

    if request.method == 'POST':
        try:
            # Get the chat object
            chat = Chat.objects.get(id=chat_id, user=request.user)
            print(f"Found chat: {chat.title} (ID: {chat.id})")

            # Count messages and attachments before deletion
            message_count = chat.messages.count()
            print(f"Chat has {message_count} messages")

            total_attachments = 0
            for message in chat.messages.all():
                attachment_count = message.attachments.count()
                total_attachments += attachment_count
                print(f"Message {message.id} has {attachment_count} attachments")

            print(f"Total attachments to delete: {total_attachments}")

            # Delete file attachments first to avoid file system issues
            deleted_attachments = 0
            for message in chat.messages.all():
                print(f"Processing message {message.id}")
                for attachment in message.attachments.all():
                    try:
                        print(f"Deleting attachment {attachment.id}: {attachment.file_name}")
                        # Delete the actual file from storage if it exists and is not None
                        if attachment.file and attachment.file.name:
                            print(f"Attachment has file field: {attachment.file.name}")
                            if hasattr(attachment.file, 'storage'):
                                try:
                                    if attachment.file.storage.exists(attachment.file.name):
                                        print(f"Deleting file from storage: {attachment.file.name}")
                                        attachment.file.delete(save=False)
                                    else:
                                        print(f"File does not exist in storage: {attachment.file.name}")
                                except Exception as storage_error:
                                    print(f"Storage error for file {attachment.file.name}: {storage_error}")
                            else:
                                print(f"File field exists but no storage attribute: {attachment.file}")
                        else:
                            print(f"Attachment {attachment.id} has no file or file.name is empty")

                        # Delete the attachment record
                        attachment.delete()
                        deleted_attachments += 1
                        print(f"Successfully deleted attachment {attachment.id}")
                    except Exception as file_error:
                        print(f"Error deleting file attachment {attachment.id}: {file_error}")
                        import traceback
                        print(f"Attachment deletion traceback: {traceback.format_exc()}")
                        # Continue with other attachments even if one fails

            print(f"Successfully deleted {deleted_attachments} attachments")

            # Delete all messages (this will cascade to any remaining attachments)
            print("Deleting all messages...")
            deleted_messages = chat.messages.all().delete()
            print(f"Deleted messages result: {deleted_messages}")

      
            print("Deleting chat...")
            chat.delete()
            print(f"Successfully deleted chat {chat_id}")

            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True})
            else:
                return redirect('chat:home')

        except Chat.DoesNotExist:
            print(f"Chat with id {chat_id} does not exist or does not belong to user {request.user}")
          
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'Chat not found or you do not have permission to delete it.'
                }, status=404)
            else:
                from django.http import HttpResponseNotFound
                return HttpResponseNotFound('Chat not found or you do not have permission to delete it.')

    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': False, 'error': 'Invalid request method'})
    else:
        return redirect('chat:home')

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
def save_response(request, chat_id):
    if request.method == 'POST':
        chat = get_object_or_404(Chat, id=chat_id, user=request.user)

        
        if request.content_type == 'application/json':
            data = json.loads(request.body)
            content = data.get('content')
            role = data.get('role', 'assistant')

            if not content:
                return JsonResponse({'success': False, 'error': 'Content is required'})

            
            Message.objects.create(chat=chat, content=content, role=role)

            return JsonResponse({'success': True})
        else:
            return JsonResponse({'success': False, 'error': 'Invalid content type'})

    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
def staff_ticket_list(request):
    if not request.user.is_staff:
        from django.http import HttpResponseForbidden
        return HttpResponseForbidden("You do not have permission to access this page.")

    tickets = SupportTicket.objects.all()
    return render(request, 'chat/staff_ticket_list.html', {'tickets': tickets})
