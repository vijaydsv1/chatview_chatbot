# OpenRouter Integration Setup

This guide explains how to set up and use the OpenRouter integration with tool calling capabilities.

## Prerequisites

1. OpenRouter API key from https://openrouter.ai/
2. Python 3.8+ with Django 5.2.5

## Setup Instructions

### 1. Configure API Key

Edit `chatview/chatview/local_settings.py` and add your OpenRouter API key:

```python
OPENROUTER_API_KEY = "your-openrouter-api-key"
```

Alternatively, you can set it as an environment variable:

```bash
export OPENROUTER_API_KEY="your-openrouter-api-key"
```

### 2. Test the Integration

Run the test script to verify everything works:

```bash
cd chatview
python test_openrouter.py
```

### 3. Start the Development Server

```bash
python manage.py runserver
```

## How It Works

### Tool Calling Flow

1. **User Message**: User sends a message to the chat
2. **Model Call**: OpenRouter is called with the message and tool schema
3. **Tool Detection**: If model suggests `fetch_url` tool, it's executed
4. **Tool Execution**: The URL is fetched and content returned
5. **Final Response**: Model receives tool results and generates final response

### Available Tools

- **fetch_url**: Fetches content from a given URL
  - Parameters: `url` (string, required)
  - Returns: Content of the webpage or error message

### Model Configuration

- **Model**: `mistralai/mistral-small-3.2-24b-instruct`
- **Base URL**: `https://openrouter.ai/api/v1`
- **Authentication**: Bearer token with OpenRouter API key

## Error Handling

- If OpenRouter fails, the system falls back to simple random responses
- All errors are logged to the console for debugging
- URL fetching has timeout and error handling

## Customization

### Adding New Tools

1. Add the tool function to `chat/utils.py`
2. Update the tools schema in `llm/openrouter.py`
3. Add tool execution logic in `execute_tool_call()` method

### Changing Models

Edit the `model` attribute in `OpenRouterClient` class:

```python
self.model = "your-preferred-model"
```

## Troubleshooting

### Common Issues

1. **API Key Not Set**: Make sure `OPENROUTER_API_KEY` is configured
2. **Network Issues**: Check internet connection and firewall settings
3. **Rate Limits**: OpenRouter may have rate limits on free tier

### Debug Mode

Enable debug output by adding print statements or using Django's logging:

```python
import logging
logger = logging.getLogger(__name__)
logger.debug("Debug message")
```

## Security Notes

- API keys should never be committed to version control
- URL fetching is limited to prevent abuse
- All user input is sanitized before processing
