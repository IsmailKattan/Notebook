# Chatbot Setup Guide - RAG with OpenSearch

This guide explains how to set up and use the RAG (Retrieval Augmented Generation) chatbot feature in your notebook application.

## 🎯 Recommended Free Models

Based on the OpenSearch documentation and your requirements, here are the best **free** options:

### 1. **Ollama (Recommended - Best for Local/Free)**
- ✅ **Completely free** - runs locally on your machine
- ✅ **No API keys required**
- ✅ **Privacy-friendly** - all data stays local
- ✅ **Easy setup** - single command installation
- ✅ **Works with curl/Postman** - HTTP API

**Recommended Models:**
- `llama3.1:8b` - Best balance of quality and speed (default)
- `mistral:7b` - Fast and efficient
- `llama3.2:3b` - Lightweight option for lower-end machines

### 2. **Hugging Face Inference API (Free Tier)**
- ✅ Free tier available (limited requests)
- ✅ No local installation needed
- ⚠️ Requires API key
- ⚠️ Rate limits on free tier

### 3. **DeepSeek API (Free Tier)**
- ✅ Free tier available
- ✅ High quality responses
- ⚠️ Requires API key
- ⚠️ Rate limits on free tier

---

## 📦 Installation & Setup

### Option 1: Ollama (Recommended)

#### Step 1: Install Ollama
**Windows:**
```powershell
# Download from https://ollama.com/download
# Or use winget:
winget install Ollama.Ollama
```

**Mac:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

#### Step 2: Pull a Model
```bash
# Pull the recommended model (this downloads ~4.7GB)
ollama pull llama3.1:8b

# Or try a lighter model:
ollama pull llama3.2:3b
```

#### Step 3: Start Ollama Server
Ollama runs automatically after installation. Verify it's running:
```bash
curl http://localhost:11434/api/tags
```

#### Step 4: Configure Environment Variables
Add to your `.env` file:
```env
# Ollama Configuration (Default - no changes needed if using defaults)
OLLAMA_BASE_URL=http://localhost:11434
CHATBOT_MODEL=llama3.1:8b

# RAG Configuration
MAX_CONTEXT_NOTES=5
MAX_CONTEXT_LENGTH=2000
```

### Option 2: Hugging Face

#### Step 1: Get API Key
1. Sign up at https://huggingface.co
2. Go to Settings → Access Tokens
3. Create a new token

#### Step 2: Configure Environment Variables
Add to your `.env` file:
```env
USE_HUGGINGFACE=true
HUGGINGFACE_API_KEY=your_api_key_here
HF_MODEL=mistralai/Mistral-7B-Instruct-v0.2
```

### Option 3: DeepSeek

#### Step 1: Get API Key
1. Sign up at https://platform.deepseek.com
2. Get your API key from the dashboard

#### Step 2: Configure Environment Variables
Add to your `.env` file:
```env
USE_DEEPSEEK=true
DEEPSEEK_API_KEY=your_api_key_here
```

---

## 🚀 Usage with cURL (Postman)

### 1. Health Check
Verify the chatbot service is running:

```bash
curl -X GET http://localhost:5000/api/chatbot/health
```

**Response:**
```json
{
  "status": "ok",
  "model": "llama3.1:8b",
  "provider": "ollama"
}
```

### 2. Chat with the Bot

**Basic Request:**
```bash
curl -X POST http://localhost:5000/api/chatbot/chat \
  -H "Content-Type: application/json" \
  -H "Cookie: session=your_session_cookie" \
  -d '{
    "message": "What notes do I have about Python programming?"
  }'
```

**With Conversation History:**
```bash
curl -X POST http://localhost:5000/api/chatbot/chat \
  -H "Content-Type: application/json" \
  -H "Cookie: session=your_session_cookie" \
  -d '{
    "message": "Tell me more about that",
    "history": [
      {"role": "user", "content": "What notes do I have about Python?"},
      {"role": "assistant", "content": "You have 3 notes about Python..."}
    ]
  }'
```

**Response:**
```json
{
  "response": "Based on your notes, you have several notes about Python programming covering topics like...",
  "sources": [
    {
      "title": "Python Basics",
      "note_id": 123,
      "score": 0.95
    },
    {
      "title": "Advanced Python",
      "note_id": 124,
      "score": 0.87
    }
  ],
  "error": null
}
```

### 3. Postman Collection Setup

1. **Create a new request:**
   - Method: `POST`
   - URL: `http://localhost:5000/api/chatbot/chat`
   - Headers:
     - `Content-Type: application/json`
     - `Cookie: session=your_session_cookie` (get this from browser after login)

2. **Body (raw JSON):**
   ```json
   {
     "message": "What are my notes about machine learning?"
   }
   ```

3. **Pre-request Script (to get session cookie):**
   ```javascript
   // First login to get session cookie
   pm.sendRequest({
       url: 'http://localhost:5000/login',
       method: 'POST',
       header: {'Content-Type': 'application/x-www-form-urlencoded'},
       body: {
           mode: 'urlencoded',
           urlencoded: [
               {key: 'username', value: 'ismail'},
               {key: 'password', value: 'ismail'}
           ]
       }
   }, function (err, res) {
       if (res.cookies.get('session')) {
           pm.environment.set('session_cookie', res.cookies.get('session').value);
       }
   });
   ```

---

## 🔧 Configuration Options

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `CHATBOT_MODEL` | `llama3.1:8b` | Model name for Ollama |
| `USE_HUGGINGFACE` | `false` | Enable Hugging Face API |
| `HUGGINGFACE_API_KEY` | - | Hugging Face API key |
| `HF_MODEL` | `mistralai/Mistral-7B-Instruct-v0.2` | Hugging Face model |
| `USE_DEEPSEEK` | `false` | Enable DeepSeek API |
| `DEEPSEEK_API_KEY` | - | DeepSeek API key |
| `MAX_CONTEXT_NOTES` | `5` | Max notes to include in context |
| `MAX_CONTEXT_LENGTH` | `2000` | Max characters in context |

---

## 🧪 Testing

### Test Ollama Directly
```bash
curl http://localhost:11434/api/generate -d '{
  "model": "llama3.1:8b",
  "prompt": "Hello, how are you?",
  "stream": false
}'
```

### Test Your Chatbot API
```bash
# Health check
curl http://localhost:5000/api/chatbot/health

# Chat (replace SESSION_COOKIE with actual cookie)
curl -X POST http://localhost:5000/api/chatbot/chat \
  -H "Content-Type: application/json" \
  -H "Cookie: session=SESSION_COOKIE" \
  -d '{"message": "What notes do I have?"}'
```

---

## 📝 How RAG Works

1. **User asks a question** → "What notes do I have about Python?"
2. **OpenSearch retrieves relevant notes** → Uses hybrid search (semantic + lexical)
3. **Context is built** → Top 5 most relevant notes are combined
4. **LLM generates response** → Model uses context + question to answer
5. **Response includes sources** → User can see which notes were used

---

## 🐛 Troubleshooting

### Ollama not responding
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama service
# Windows: Restart from Services or Task Manager
# Mac/Linux: 
sudo systemctl restart ollama
```

### Model not found
```bash
# List available models
ollama list

# Pull the model if missing
ollama pull llama3.1:8b
```

### API returns error
- Check Flask logs for detailed error messages
- Verify OpenSearch is running and accessible
- Ensure user is logged in (session cookie valid)
- Check environment variables are set correctly

### Slow responses
- Use a smaller model: `llama3.2:3b` instead of `llama3.1:8b`
- Reduce `MAX_CONTEXT_NOTES` in `.env`
- Reduce `MAX_CONTEXT_LENGTH` in `.env`

---

## 💡 Best Practices

1. **Start with Ollama** - It's the easiest and most reliable free option
2. **Use appropriate model size** - Larger models = better quality but slower
3. **Monitor context length** - Too much context can confuse the model
4. **Test with simple queries first** - Build up to complex questions
5. **Review sources** - Always check which notes the bot used

---

## 📚 Additional Resources

- [Ollama Documentation](https://ollama.com/docs)
- [OpenSearch RAG Tutorial](https://docs.opensearch.org/latest/tutorials/gen-ai/rag/index/)
- [Hugging Face Models](https://huggingface.co/models)
- [DeepSeek API Docs](https://platform.deepseek.com/api-docs/)

---

## 🎉 You're Ready!

Your chatbot is now set up and ready to use. Start with Ollama for the best free experience, and use the curl examples above to test it in Postman!

