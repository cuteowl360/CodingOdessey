# 🚀 Groq AI Code Chatbot

A **lightning-fast** AI code generator powered by **Groq's Llama 3.1 70B Versatile** model. Get complete, working code for games, websites, and apps in seconds!

## ✨ Features

- ⚡ **Ultra-Fast Responses**: Powered by Groq's LPU inference (500+ tokens/sec)
- 🤖 **Llama 3.1 70B**: Meta's powerful open-source language model
- 💬 **Chat Interface**: Beautiful message bubbles with smooth animations
- 🎮 **Game Knowledge**: Knows how to build Flappy Bird, Snake, 2048, and more
- 🌐 **Website Templates**: Can generate complete web applications
- 💰 **Free Tier Available**: No credit card required to get started
- 🛡️ **Smart Error Handling**: Network errors, API failures, rate limits
- 📱 **Responsive Design**: Works perfectly on mobile and desktop

## Project Structure

```
code-chatbot/
├── backend/
│   ├── app.py                    # Flask server with OpenAI integration
│   ├── requirements.txt          # Python dependencies
│   └── prompts/
│       └── system_prompt.txt     # AI system prompt
└── frontend/
    ├── index.html                # Main UI
    ├── script.js                 # API integration
    └── styles.css                # Styling
```

## Setup Instructions

### Step 1: Get Your Free Groq API Key

1. Go to **[console.groq.com](https://console.groq.com)**
2. Sign up for a free account (no credit card required!)
3. Navigate to **API Keys** section
4. Create a new API key and **copy it**

### Step 2: Backend Setup

1. Navigate to backend directory:
```bash
cd code-chatbot/backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Set your Groq API key:

**Windows (PowerShell):**
```powershell
$env:GROQ_API_KEY = "your-groq-api-key-here"
```

**Windows (Command Prompt):**
```cmd
set GROQ_API_KEY=your-groq-api-key-here
```

**Linux/Mac:**
```bash
export GROQ_API_KEY="your-groq-api-key-here"
```

**Or create a `.env` file:**
```
GROQ_API_KEY=your-groq-api-key-here
```

4. Start the Flask server:
```bash
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
✓ System prompt loaded successfully
```

### Step 3: Frontend Setup

Simply open `frontend/index.html` in your browser:

```bash
# Windows
start frontend/index.html

# Mac
open frontend/index.html

# Linux
xdg-open frontend/index.html
```

Or just **double-click `index.html`** in the `frontend/` folder!

## Usage

1. **Start the backend server** (see Backend Setup above)
2. **Open the frontend** in your browser
3. **Type a request** like:
   - "create a flappy bird game"
   - "make a snake game"
   - "build a tic tac toe game"
   - "create a todo list app"
   - "make a TikTok homepage"
4. **Click "Generate Code"**
5. **Get complete, working code!**

## API Endpoints

### POST /generate
Generate code based on user message.

**Request:**
```json
{
  "message": "create a flappy bird game"
}
```

**Response:**
```json
{
  "success": true,
  "response": "<!DOCTYPE html>\n<html>...</html>"
}
```

### GET /health
Check backend status.

**Response:**
```json
{
  "status": "ok",
  "system_prompt_loaded": true
}
```

## System Prompt

The AI uses a special system prompt that:
- Interprets vague, short, or unclear requests
- Infers what the user wants to create
- Knows how common games and websites work
- Never asks for clarification
- Always outputs complete, runnable code
- Explains assumptions and how the code works

## 🚀 Groq vs OpenAI

| Feature | Groq | OpenAI |
|---------|------|--------|
| Speed | ⚡ **Ultra-fast** (500+ tokens/sec) | Slower |
| Cost | 💰 **Free tier available** | Requires payment |
| Model | Llama 3.1 70B Versatile | GPT-4 |
| Inference | LPU (Groq hardware) | GPU/TPU |

## 📋 Requirements

- **Python 3.8+**
- **Groq API Key** (free tier available at [console.groq.com](https://console.groq.com))
- **Modern Web Browser** (Chrome, Firefox, Edge, Safari)

## 📦 Dependencies

### Backend
- Flask 3.0.0
- flask-cors 4.0.0
- requests 2.31.0 (for Groq API calls)
- python-dotenv 1.0.0

### Frontend
- No external dependencies (vanilla JavaScript)

## ⚙️ Configuration

Edit `backend/app.py` to customize:

### Change Model
```python
'model': 'llama-3.1-70b-versatile',  # Fast and powerful
# Other options:
# 'llama-3.1-8b-instant'   - Faster, smaller model
# 'mixtral-8x7b-32768'     - Alternative model
```

### Adjust Response Length
```python
'max_tokens': 4096,  # Maximum response length
```

### Change Temperature
```python
'temperature': 0.7,  # 0.0 = focused, 1.0 = creative
```

### Change Port
```python
if __name__ == '__main__':
    app.run(debug=True, port=5000)  # Change port here
```

## 🐛 Troubleshooting

### "Backend not running" error in chat
✅ **Solution**: Make sure Flask server is started:
```bash
cd backend
python app.py
```

### "Invalid API key" error
✅ **Solution**: 
1. Verify your API key at [console.groq.com](https://console.groq.com)
2. Make sure you set the `GROQ_API_KEY` environment variable
3. Restart the backend after setting the variable

### "Rate limit exceeded" error
✅ **Solution**: 
- Groq free tier has limits
- Wait a moment and try again
- Upgrade your plan at [console.groq.com](https://console.groq.com)

### CORS errors in browser console
✅ **Solution**: 
- Make sure backend is running on `http://127.0.0.1:5000`
- Check that flask-cors is installed: `pip install flask-cors`

### Port 5000 already in use
✅ **Solution**: 
- Change port in `backend/app.py`: `app.run(debug=True, port=5001)`
- Update `API_URL` in `frontend/script.js` to match

## Future Enhancements

- [ ] Add chat history
- [ ] Save generated code to files
- [ ] Support for multiple AI models
- [ ] Code syntax highlighting
- [ ] Copy code to clipboard button
- [ ] Download generated code as .html
- [ ] User authentication
- [ ] Code templates library

## License

MIT License - feel free to use and modify!

## 🌟 Credits

- **Groq** - Lightning-fast LLM inference ([groq.com](https://groq.com))
- **Meta** - Llama 3.1 open-source model
- **Flask** - Python web framework

Created for STEM education - helping kids build anything they can imagine! 🚀

## 📚 Resources

- [Groq Documentation](https://console.groq.com/docs)
- [Groq API Playground](https://console.groq.com/playground)
- [Llama 3.1 Model Card](https://huggingface.co/meta-llama/Meta-Llama-3.1-70B)
- [Flask Documentation](https://flask.palletsprojects.com/)

