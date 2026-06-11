#!/usr/bin/env python
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatview.settings')
sys.path.append('.')
django.setup()

from chat.models import Chat, Message, FileAttachment
from django.contrib.auth.models import User

# Write output to file
with open('test_output.txt', 'w') as f:
    f.write("=== STARTING TEST ===\n")

    try:
        # Check database content
        f.write(f"Chats: {Chat.objects.count()}\n")
        f.write(f"Messages: {Message.objects.count()}\n")
        f.write(f"Attachments: {FileAttachment.objects.count()}\n")

        # List chats
        for chat in Chat.objects.all():
            f.write(f"Chat: {chat.id} - {chat.title} - User: {chat.user.username if chat.user else 'None'}\n")

        # List messages
        for msg in Message.objects.all():
            f.write(f"Message: {msg.id} - Chat: {msg.chat.title} - Role: {msg.role}\n")

        # List attachments
        for att in FileAttachment.objects.all():
            f.write(f"Attachment: {att.id} - File: {att.file_name} - Message: {att.message.id if att.message else 'None'}\n")

        f.write("=== TEST COMPLETED ===\n")

    except Exception as e:
        f.write(f"Error: {e}\n")
        import traceback
        f.write(f"Traceback: {traceback.format_exc()}\n")

print("Test completed. Check test_output.txt for results.")
