# Chatbot cURL Examples for Postman

Quick reference for testing the chatbot API with cURL commands (Postman format).

## Prerequisites

1. Make sure you're logged in to get a session cookie
2. Replace `YOUR_SESSION_COOKIE` with your actual session cookie value
3. Replace `localhost:5000` with your actual server URL if different

## 1. Health Check

```bash
curl -X GET http://localhost:5000/api/chatbot/health
```

**Expected Response:**
```json
{
  "status": "ok",
  "model": "llama3.1:8b",
  "provider": "ollama"
}
```

---

## 2. Basic Chat Request

```bash
curl -X POST http://localhost:5000/api/chatbot/chat \
  -H "Content-Type: application/json" \
  -H "Cookie: session=YOUR_SESSION_COOKIE" \
  -d '{
    "message": "What notes do I have about Python?"
  }'
```

---

## 3. Chat with Specific Question

```bash
curl -X POST http://localhost:5000/api/chatbot/chat \
  -H "Content-Type: application/json" \
  -H "Cookie: session=YOUR_SESSION_COOKIE" \
  -d '{
    "message": "Summarize my notes about machine learning"
  }'
```

---

## 4. Chat with Conversation History

```bash
curl -X POST http://localhost:5000/api/chatbot/chat \
  -H "Content-Type: application/json" \
  -H "Cookie: session=YOUR_SESSION_COOKIE" \
  -d '{
    "message": "Tell me more about that",
    "history": [
      {
        "role": "user",
        "content": "What notes do I have about Python?"
      },
      {
        "role": "assistant",
        "content": "You have 3 notes about Python covering basics, advanced topics, and libraries."
      }
    ]
  }'
```

---

## 5. Search for Notes by Topic

```bash
curl -X POST http://localhost:5000/api/chatbot/chat \
  -H "Content-Type: application/json" \
  -H "Cookie: session=YOUR_SESSION_COOKIE" \
  -d '{
    "message": "What are my notes about Flask framework?"
  }'
```

---

## 6. Get Summary of All Notes

```bash
curl -X POST http://localhost:5000/api/chatbot/chat \
  -H "Content-Type: application/json" \
  -H "Cookie: session=YOUR_SESSION_COOKIE" \
  -d '{
    "message": "Give me a summary of all my notes"
  }'
```

---

## Response Format

All chat requests return:

```json
{
  "response": "The chatbot's answer based on your notes...",
  "sources": [
    {
      "title": "Note Title",
      "note_id": 123,
      "score": 0.95
    }
  ],
  "error": null
}
```

If there's an error:
```json
{
  "response": "Error message",
  "sources": [],
  "error": "Error description"
}
```

---

## Getting Your Session Cookie

### Method 1: Browser DevTools
1. Log in to your application in the browser
2. Open DevTools (F12)
3. Go to Application/Storage → Cookies
4. Copy the `session` cookie value

### Method 2: Login via cURL
```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -c cookies.txt \
  -d "username=ismail&password=ismail"

# Then use the cookie from cookies.txt
```

---

## Postman Setup

1. **Create Environment Variables:**
   - `base_url`: `http://localhost:5000`
   - `session_cookie`: Your session cookie value

2. **Create Request:**
   - Method: `POST`
   - URL: `{{base_url}}/api/chatbot/chat`
   - Headers:
     - `Content-Type: application/json`
     - `Cookie: session={{session_cookie}}`
   - Body (raw JSON):
     ```json
     {
       "message": "Your question here"
     }
     ```

3. **Pre-request Script (Auto-login):**
   ```javascript
   pm.sendRequest({
       url: pm.environment.get("base_url") + '/login',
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

## Testing Tips

1. **Start Simple:** Test with basic questions first
2. **Check Sources:** Always verify which notes were used
3. **Monitor Response Time:** First request may be slower (model loading)
4. **Test Edge Cases:** Try questions with no matching notes
5. **Verify Context:** Make sure your notes are indexed in OpenSearch

---

## Common Questions

**Q: How do I know if Ollama is running?**
```bash
curl http://localhost:11434/api/tags
```

**Q: What if I get "Model not found" error?**
```bash
ollama pull llama3.1:8b
```

**Q: How do I change the model?**
Update `.env` file:
```env
CHATBOT_MODEL=mistral:7b
```



