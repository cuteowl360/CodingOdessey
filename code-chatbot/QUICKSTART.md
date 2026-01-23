# 🚀 Quick Start Guide - Groq AI Chatbot

## Get Running in 3 Minutes!

### 1️⃣ Get Free API Key (30 seconds)
1. Go to: https://console.groq.com
2. Sign up (no credit card!)
3. Click "API Keys" → "Create API Key"
4. Copy your key

### 2️⃣ Install & Configure (1 minute)
Open PowerShell and run:

```powershell
# Navigate to backend
cd c:\Users\yifan\Downloads\stem_star\code-chatbot\backend

# Install dependencies
pip install -r requirements.txt

# Set your API key (replace with your actual key!)
$env:GROQ_API_KEY = "gsk_YOUR_ACTUAL_KEY_HERE"

# Start server
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
✓ System prompt loaded successfully
```

### 3️⃣ Open Chat Interface (30 seconds)
In a new PowerShell window:

```powershell
cd c:\Users\yifan\Downloads\stem_star\code-chatbot\frontend
start index.html
```

### 4️⃣ Test It! (30 seconds)
In the chat window, type:
```
create a flappy bird game
```

Press Enter and watch the magic happen! ✨

---

## 🎯 Example Prompts to Try

- `create a snake game with score tracking`
- `make a calculator with a nice UI`
- `build a todo list app`
- `create a tic tac toe game`
- `make a simple drawing app`

---

## ⚠️ Common Issues

### "Backend not running" error
→ Make sure you ran `python app.py` and see the server running

### "Invalid API key" error  
→ Check your API key is correct and set in `$env:GROQ_API_KEY`

### Blank chat window
→ Check browser console (F12) for errors, make sure backend is on port 5000

---

## 💡 Pro Tips

- **Shift+Enter** = New line in message
- **Enter** = Send message
- **Click examples** = Auto-fill prompts
- Backend stays running - don't close that window!

---

## 🔄 Restart Instructions

If you close the backend, restart with:

```powershell
cd c:\Users\yifan\Downloads\stem_star\code-chatbot\backend
$env:GROQ_API_KEY = "your-key-here"
python app.py
```

Frontend just needs: `start index.html`

---

## 📖 Full Documentation

See `README.md` for complete setup, configuration, and troubleshooting!

Enjoy your lightning-fast AI code generator! ⚡🤖

