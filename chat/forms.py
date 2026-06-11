from django import forms
from .models import SupportTicket, Chat, Message

class MultipleFileInput(forms.FileInput):
    def __init__(self, attrs=None):
       
        super().__init__(attrs)
    
    def render(self, name, value, attrs=None, renderer=None):
    
        if attrs is None:
            attrs = {}
        attrs['multiple'] = 'multiple'
        return super().render(name, value, attrs, renderer)

class SupportTicketForm(forms.ModelForm):
    attachments = forms.FileField(
        required=False,
        widget=MultipleFileInput(),
        help_text="Upload PDF, TXT, or image files (max 10MB each)"
    )
    
    class Meta:
        model = SupportTicket
        fields = ['title', 'description', 'attachments']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }
    
    def clean_attachments(self):
        attachments = self.files.getlist('attachments')
        for attachment in attachments:
            if attachment.size > 10 * 1024 * 1024:  # 10MB limit
                raise forms.ValidationError(f"File {attachment.name} exceeds 10MB size limit")
            
            # Check file extensions
            allowed_extensions = ['.pdf', '.txt', '.jpg', '.jpeg', '.png', '.gif']
            file_extension = attachment.name.lower().split('.')[-1]
            if f'.{file_extension}' not in allowed_extensions:
                raise forms.ValidationError(f"File {attachment.name} has unsupported format. Allowed: PDF, TXT, JPG, PNG, GIF")
        
        return attachments

class ChatForm(forms.ModelForm):
    class Meta:
        model = Chat
        fields = ['title']

class MessageForm(forms.ModelForm):
    attachments = forms.FileField(
        required=False,
        widget=MultipleFileInput(),
        help_text="Upload PDF, TXT, or image files to include in your message"
    )
    
    class Meta:
        model = Message
        fields = ['content', 'attachments']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Type your message...'}),
        }
    
    def clean_attachments(self):
        attachments = self.files.getlist('attachments')
        for attachment in attachments:
            if attachment.size > 10 * 1024 * 1024:  # 10MB limit
                raise forms.ValidationError(f"File {attachment.name} exceeds 10MB size limit")
            
            # Check file extensions
            allowed_extensions = ['.pdf', '.txt', '.jpg', '.jpeg', '.png', '.gif']
            file_extension = attachment.name.lower().split('.')[-1]
            if f'.{file_extension}' not in allowed_extensions:
                raise forms.ValidationError(f"File {attachment.name} has unsupported format. Allowed: PDF, TXT, JPG, PNG, GIF")
        
        return attachments
