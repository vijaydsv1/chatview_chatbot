import requests
import json
import base64
import mimetypes
from typing import List, Dict, Any, Optional
from django.conf import settings
from chat.utils import fetch_url

class OpenRouterClient:
    def __init__(self):
        self.base_url = "https://openrouter.ai/api/v1"
        self.default_model = "mistralai/mistral-small-3.2-24b-instruct"  
        self.multimodal_model = "openai/gpt-5-nano"  
        self.api_key = getattr(settings, 'OPENROUTER_API_KEY', None)
        
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY not configured in settings")
    
    def get_headers(self):
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8000",  
            "X-Title": "ChatView AI Assistant"  
        }
    
    def get_tools_schema(self):
        """Define the tools schema for function calling"""
        return [
            {
                "type": "function",
                "function": {
                    "name": "fetch_url",
                    "description": "Fetch content from a given URL to get information from web pages",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "description": "The URL to fetch content from"
                            }
                        },
                        "required": ["url"],
                        "additionalProperties": False
                    }
                }
            }
        ]
    
    def determine_model(self, messages: List[Dict[str, Any]]) -> str:
        """Determine which model to use based on message content"""
        for message in messages:
            if message.get('role') == 'user':
                content = message.get('content', [])
                if isinstance(content, list):
                    for item in content:
                        if item.get('type') == 'image':
                            return self.multimodal_model
        return self.default_model
    
    def encode_file_to_base64(self, file_path: str) -> str:
        """Encode a file to base64"""
        with open(file_path, 'rb') as file:
            return base64.b64encode(file.read()).decode('utf-8')
    
    def get_mime_type(self, filename: str) -> str:
        """Get MIME type from filename"""
        mime_type, _ = mimetypes.guess_type(filename)
        return mime_type or 'application/octet-stream'
    
    def prepare_message_content(self, text: str, file_attachments: List[Dict] = None) -> List[Dict]:
        """Prepare message content with text and optional file attachments"""
        content = [{"type": "text", "text": text}]
        
        if file_attachments:
            for attachment in file_attachments:
                if attachment['file_type'] == 'image':
                    
                    content.append({
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": self.get_mime_type(attachment['file_name']),
                            "data": self.encode_file_to_base64(attachment['file_path'])
                        }
                    })
                elif attachment['file_type'] in ['pdf', 'txt']:
                   
                    extracted_text = self.extract_text_from_file(attachment['file_path'])
                    content.append({
                        "type": "text",
                        "text": f"\n[Content from {attachment['file_name']}]:\n{extracted_text}"
                    })
        
        return content
    
    def extract_text_from_file(self, file_path: str) -> str:
        """Extract text from PDF and TXT files"""
        try:
            if file_path.lower().endswith('.pdf'):
                
                return "[PDF content extraction would be implemented here]"
            elif file_path.lower().endswith('.txt'):
                with open(file_path, 'r', encoding='utf-8') as file:
                    return file.read()
            else:
                return f"[Content from {file_path} - format not supported for text extraction]"
        except Exception as e:
            return f"[Error extracting text from file: {str(e)}]"
    
    def call_openrouter(self, messages: List[Dict[str, Any]], tools: Optional[List[Dict]] = None, stream: bool = False):
        """Make a call to OpenRouter API with support for multimodal content and streaming"""
        model = self.determine_model(messages)
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 1000,
            "stream": stream
        }
        
        if tools:
            payload["tools"] = tools
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.get_headers(),
                json=payload,
                timeout=30,  
                stream=stream
            )
            response.raise_for_status()
            if stream:
                return response.iter_lines()
            else:
                return response.json()
        except requests.exceptions.Timeout:
            print("OpenRouter API timeout - request took too long")
            raise Exception("OpenRouter API timeout - request took too long")
        except requests.exceptions.RequestException as e:
            print(f"OpenRouter API error: {str(e)}")
            raise Exception(f"OpenRouter API error: {str(e)}")
    
    def execute_tool_call(self, tool_call: Dict[str, Any]):
        """Execute a tool call and return the result"""
        function_name = tool_call['function']['name']
        arguments = json.loads(tool_call['function']['arguments'])
        
        if function_name == 'fetch_url':
            url = arguments.get('url')
            if not url:
                return {"error": "URL parameter is required"}
            
            result = fetch_url(url)
            return result
        else:
            return {"error": f"Unknown function: {function_name}"}
    
    def process_with_tool_calling(self, messages: List[Dict[str, Any]]):
        """Process a conversation with tool calling support"""
        tools = self.get_tools_schema()
        
       
        response = self.call_openrouter(messages, tools)
        
        
        if response.get('choices') and response['choices'][0].get('message', {}).get('tool_calls'):
            tool_calls = response['choices'][0]['message']['tool_calls']
            tool_results = []
            
            
            for tool_call in tool_calls:
                result = self.execute_tool_call(tool_call)
                tool_results.append({
                    "role": "tool",
                    "content": json.dumps(result),
                    "tool_call_id": tool_call['id']
                })
            
            
            new_messages = messages + [
                response['choices'][0]['message'],
                *tool_results
            ]
            
           
            final_response = self.call_openrouter(new_messages)
            return final_response
        
       
        return response
    
    def generate_response(self, user_message: str, conversation_history: List[Dict[str, Any]] = None, 
                         file_attachments: List[Dict] = None):
        """Generate a response using OpenRouter with support for file attachments"""
        messages = []
        
        
        if conversation_history:
            messages.extend(conversation_history)
        
      
        message_content = self.prepare_message_content(user_message, file_attachments)
        
        messages.append({
            "role": "user",
            "content": message_content
        })
        
        try:
       
            response = self.process_with_tool_calling(messages)
            
            if response.get('choices'):
                return response['choices'][0]['message']['content']
            else:
                print(f"OpenRouter response missing choices: {response}")
                return "I apologize, but I'm having trouble generating a response at the moment."
                
        except Exception as e:
            print(f"OpenRouter error in generate_response: {e}")
         
            return f"I understand you're asking about '{user_message[:50]}...'. Let me think about that."
        