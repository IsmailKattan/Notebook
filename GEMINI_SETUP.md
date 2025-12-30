# Gemini API Setup Guide

This guide explains how to set up the Gemini API for the chatbot feature.

## Prerequisites

1. A Google Cloud account
2. Access to Google AI Studio or Google Cloud Console
3. A Gemini API key

## Getting Your Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey) or [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new API key for Gemini
3. Copy the API key (it will look like: `AIza...`)

## Environment Variables

Create a `.env` file in the root directory of the project with the following variables:

```env
# Gemini API Configuration
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-pro
```

### Available Models

- `gemini-pro` - Standard model (default)
- `gemini-pro-vision` - For vision tasks
- `gemini-1.5-pro` - Latest model (if available)

## Installation

1. Install the required Python package:
```bash
pip install google-generativeai
```

Or install all requirements:
```bash
pip install -r requirements.txt
```

## Features

The chatbot integration provides:

- **Hybrid Search**: Uses OpenSearch hybrid search to find relevant notes
- **Chat History**: Maintains conversation history per user session
- **Source References**: Shows which notes were used to answer questions
- **Session Management**: Automatically manages chat sessions

## API Endpoints

- `POST /api/chatbot/chat` - Send a message and get a response
- `GET /api/chatbot/history?session_id=<id>` - Get chat history
- `GET /api/chatbot/sessions` - Get all user sessions
- `GET /api/chatbot/sources?note_ids=<ids>` - View source notes

## Usage

1. Make sure your `.env` file has the `GEMINI_API_KEY` set
2. Start the Flask application
3. Open the chatbot from the main interface
4. Ask questions about your notes

## Troubleshooting

### "GEMINI_API_KEY not found" Error

- Ensure your `.env` file exists in the project root
- Verify the variable name is exactly `GEMINI_API_KEY`
- Restart the Flask application after adding the key

### API Rate Limits

- Free tier has rate limits
- Consider implementing rate limiting for production use
- Monitor usage in Google Cloud Console

### Model Not Found

- Verify the model name in `GEMINI_MODEL` is correct
- Check available models in [Google AI Studio](https://makersuite.google.com/)

## Security Notes

- Never commit your `.env` file to version control
- Add `.env` to `.gitignore`
- Use environment variables in production instead of `.env` files
- Rotate API keys regularly

