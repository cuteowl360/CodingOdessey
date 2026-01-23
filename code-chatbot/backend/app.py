from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend requests

# Load Groq API key from environment variable
GROQ_API_KEY = os.getenv('GROQ_API_KEY', 'your-groq-api-key-here')

# Load system prompt from file
def load_system_prompt():
    prompt_path = os.path.join(os.path.dirname(__file__), 'prompts', 'system_prompt.txt')
    with open(prompt_path, 'r', encoding='utf-8') as f:
        return f.read().strip()

SYSTEM_PROMPT = load_system_prompt()

@app.route('/generate', methods=['POST'])
def generate():
    """Generate code based on user message using Groq API"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400
        
        # Call Groq API
        headers = {
            'Authorization': f'Bearer {GROQ_API_KEY}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'model': 'llama-3.1-70b-versatile',
            'messages': [
                {'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': user_message}
            ],
            'temperature': 0.7,
            'max_tokens': 4096
        }
        
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 401:
            return jsonify({
                'success': False,
                'error': 'Invalid Groq API key. Please set GROQ_API_KEY environment variable.'
            }), 401
        
        if response.status_code == 429:
            return jsonify({
                'success': False,
                'error': 'Rate limit exceeded. Please try again later.'
            }), 429
        
        response.raise_for_status()
        
        # Extract the assistant's reply
        result = response.json()
        ai_reply = result['choices'][0]['message']['content']
        
        return jsonify({
            'success': True,
            'response': ai_reply
        })
        
    except requests.exceptions.Timeout:
        return jsonify({
            'success': False,
            'error': 'Request timed out. Please try again.'
        }), 504
    except requests.exceptions.RequestException as e:
        return jsonify({
            'success': False,
            'error': f'API Error: {str(e)}'
        }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error: {str(e)}'
        }), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'system_prompt_loaded': bool(SYSTEM_PROMPT)})

if __name__ == '__main__':
    print('🚀 Code Chatbot Backend Starting...')
    print(f'📝 System Prompt Loaded: {len(SYSTEM_PROMPT)} characters')
    print('💡 Set GROQ_API_KEY environment variable before running!')
    print('🌐 Server running on http://127.0.0.1:5000')
    app.run(debug=True, host='127.0.0.1', port=5000)

