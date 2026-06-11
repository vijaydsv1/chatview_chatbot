from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import SupportTicket, Chat, Message, FileAttachment

class SupportTicketTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.staff_user = User.objects.create_user(username='staffuser', password='testpassword', is_staff=True)
        self.client.login(username='testuser', password='testpassword')

    def test_ticket_creation(self):
        response = self.client.post(reverse('chat:ticket_create'), {
            'title': 'Test Ticket',
            'description': 'This is a test ticket.'
        })
        self.assertEqual(response.status_code, 302) 
        self.assertTrue(SupportTicket.objects.filter(title='Test Ticket').exists())

    def test_ticket_creation_empty_fields(self):
        response = self.client.post(reverse('chat:ticket_create'), {
            'title': '',
            'description': ''
        })
        self.assertEqual(response.status_code, 200)  
        self.assertFalse(SupportTicket.objects.filter(user=self.user).exists())

    def test_ticket_list(self):
        SupportTicket.objects.create(user=self.user, title='Test Ticket', description='This is a test ticket.')
        response = self.client.get(reverse('chat:ticket_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Ticket')

    def test_ticket_detail(self):
        ticket = SupportTicket.objects.create(user=self.user, title='Test Ticket', description='This is a test ticket.')
        response = self.client.get(reverse('chat:ticket_detail', args=[ticket.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Ticket')

    def test_ticket_detail_nonexistent(self):
        response = self.client.get(reverse('chat:ticket_detail', args=[999]))
        self.assertEqual(response.status_code, 404)

    def test_staff_ticket_list(self):
       
        ticket1 = SupportTicket.objects.create(user=self.user, title='User Ticket', description='User ticket description.')
        ticket2 = SupportTicket.objects.create(user=self.staff_user, title='Staff Ticket', description='Staff ticket description.')

      
        self.client.logout()
        self.client.login(username='staffuser', password='testpassword')

        response = self.client.get(reverse('chat:staff_ticket_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'User Ticket')
        self.assertContains(response, 'Staff Ticket')

    def test_staff_ticket_list_non_staff(self):
       
        response = self.client.get(reverse('chat:staff_ticket_list'))
        self.assertEqual(response.status_code, 403)  

class ChatDeletionTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.login(username='testuser', password='testpassword')

    def test_chat_deletion_with_messages_and_attachments(self):
        
        chat = Chat.objects.create(user=self.user, title="Test Chat for Deletion")

       
        message1 = Message.objects.create(chat=chat, role='user', content='Hello')
        message2 = Message.objects.create(chat=chat, role='assistant', content='Hi there!')

     
        attachment = FileAttachment.objects.create(
            message=message1,
            file_type='txt',
            file_name='test.txt',
            file_size=100
        )

    
        self.assertEqual(Message.objects.filter(chat=chat).count(), 2)
        self.assertEqual(FileAttachment.objects.filter(message__chat=chat).count(), 1)

       
        response = self.client.post(reverse('chat:delete', kwargs={'chat_id': chat.id}))
        self.assertEqual(response.status_code, 302)  # Redirect after deletion

    
        self.assertFalse(Chat.objects.filter(id=chat.id).exists())
        self.assertEqual(Message.objects.filter(chat_id=chat.id).count(), 0)
        self.assertEqual(FileAttachment.objects.filter(message__chat_id=chat.id).count(), 0)

    def test_chat_deletion_nonexistent_chat(self):
        response = self.client.post(reverse('chat:delete', kwargs={'chat_id': 999}))
        self.assertEqual(response.status_code, 404)

    def test_chat_deletion_wrong_user(self):
       
        other_user = User.objects.create_user(username='otheruser', password='otherpass')
        chat = Chat.objects.create(user=other_user, title="Other User's Chat")


        response = self.client.post(reverse('chat:delete', kwargs={'chat_id': chat.id}))
        self.assertEqual(response.status_code, 403)  # Forbidden

        self.assertTrue(Chat.objects.filter(id=chat.id).exists())

class FileAttachmentTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.login(username='testuser', password='testpassword')

    def test_file_attachment_creation(self):
      
        chat = Chat.objects.create(user=self.user, title="Test Chat")
        message = Message.objects.create(chat=chat, role='user', content='Test message')

        attachment = FileAttachment.objects.create(
            message=message,
            file_type='pdf',
            file_name='test.pdf',
            file_size=1024
        )

        self.assertEqual(attachment.file_type, 'pdf')
        self.assertEqual(attachment.file_name, 'test.pdf')
        self.assertEqual(attachment.file_size, 1024)
        self.assertIsNotNone(attachment.uploaded_at)

    def test_file_attachment_with_ticket(self):
    
        ticket = SupportTicket.objects.create(
            user=self.user,
            title='Test Ticket',
            description='Test description'
        )

      
        attachment = FileAttachment.objects.create(
            ticket=ticket,
            file_type='image',
            file_name='test.jpg',
            file_size=2048
        )

        self.assertEqual(attachment.ticket, ticket)
        self.assertEqual(attachment.file_type, 'image')
        self.assertEqual(attachment.file_name, 'test.jpg')

class ChatDetailTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.login(username='testuser', password='testpassword')

    def test_chat_detail_loads_messages(self):
       
        chat = Chat.objects.create(user=self.user, title="Test Chat")

        
        user_message = Message.objects.create(chat=chat, role='user', content='Hello, how are you?')
        assistant_message = Message.objects.create(chat=chat, role='assistant', content='I am doing well, thank you!')

        
        response = self.client.get(reverse('chat:detail', args=[chat.id]))
        self.assertEqual(response.status_code, 200)

        
        self.assertContains(response, 'Hello, how are you?')
        self.assertContains(response, 'I am doing well, thank you!')

       
        self.assertContains(response, 'Test Chat')

    def test_chat_detail_empty_chat(self):
       
        chat = Chat.objects.create(user=self.user, title="Empty Chat")

        response = self.client.get(reverse('chat:detail', args=[chat.id]))
        self.assertEqual(response.status_code, 200)

        
        self.assertContains(response, 'Welcome to ChatView')

    def test_chat_detail_wrong_user(self):
        
        other_user = User.objects.create_user(username='otheruser', password='otherpass')
        chat = Chat.objects.create(user=other_user, title="Other User's Chat")

      
        response = self.client.get(reverse('chat:detail', args=[chat.id]))
        self.assertEqual(response.status_code, 404)  

    def test_save_response_endpoint(self):
       
        chat = Chat.objects.create(user=self.user, title="Test Chat")

        
        response = self.client.post(
            reverse('chat:save_response', args=[chat.id]),
            {'content': 'This is a test response', 'role': 'assistant'},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)

        
        messages = Message.objects.filter(chat=chat, role='assistant')
        self.assertEqual(messages.count(), 1)
        self.assertEqual(messages.first().content, 'This is a test response')



