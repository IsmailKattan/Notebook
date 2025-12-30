# Ollama Setup and Testing Guide

## ✅ Ollama is Working!

Your Ollama installation is working correctly. Here's how to verify and use it:

## Quick Tests

### 1. Test Ollama from Python (No Flask needed)
```bash
python test_ollama.py
```

### 2. Test from Flask (Requires Flask running)
```bash
# Start Flask first
flask run
# or
python app.py

# Then in another terminal:
python test_flask_ollama.py
```

### 3. Test from Browser (After logging in)
1. Start Flask app
2. Login to your application
3. Visit: `http://localhost:5000/api/chatbot/health`
4. You should see JSON response with Ollama status

### 4. Test Chatbot UI
1. Start Flask app
2. Login
3. Click the chatbot button (bottom right)
4. Ask a question!

## Fixing PATH Issue in PowerShell

The issue you're seeing is that Ollama isn't in PATH in your current PowerShell session. Here are solutions:

### Option 1: Refresh PATH in Current Session (Temporary)
```powershell
$env:Path += ";$env:LOCALAPPDATA\Programs\Ollama"
ollama list
```

### Option 2: Restart PowerShell (Permanent)
1. Close your current PowerShell window
2. Open a new PowerShell window
3. Ollama should now work: `ollama list`

### Option 3: Add to PATH Permanently (If needed)
```powershell
# Add to user PATH permanently
[Environment]::SetEnvironmentVariable(
    "Path",
    [Environment]::GetEnvironmentVariable("Path", "User") + ";$env:LOCALAPPDATA\Programs\Ollama",
    "User"
)
# Then restart PowerShell
```

## Important Notes

1. **Ollama works from Python/Flask** - The PATH issue only affects the `ollama` command in PowerShell. Your Flask app connects to Ollama via HTTP (port 11434), which works fine!

2. **No PATH needed for Flask** - Flask doesn't need `ollama` command in PATH. It uses HTTP requests to `http://localhost:11434`, which works regardless of PATH.

3. **Test the chatbot** - The best way to verify everything works is to:
   - Start Flask: `flask run`
   - Login to your app
   - Click the chatbot button
   - Ask a question!

## Troubleshooting

### If Ollama connection fails in Flask:
1. Check if Ollama is running: `Test-NetConnection -ComputerName localhost -Port 11434`
2. Check Ollama URL in `.env`: Should be `OLLAMA_BASE_URL=http://localhost:11434`
3. Check model name in `.env`: Should be `CHATBOT_MODEL=gemma2:9b`

### If model not found:
```bash
# Pull the model again
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" pull gemma2:9b
```

## Summary

✅ **Ollama is working correctly!**
- Python can connect: `python test_ollama.py` ✅
- Model is installed: `gemma2:9b` ✅
- Flask can use it: Via HTTP API ✅

The PATH issue is just for the `ollama` command in PowerShell. It doesn't affect Flask functionality!

