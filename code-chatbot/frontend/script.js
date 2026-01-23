// ============================================
// GROQ BACKEND API CONFIGURATION
// ============================================
const API_URL = 'http://127.0.0.1:5000/generate';

// ============================================
// DOM ELEMENTS
// ============================================
const chatWindow = document.getElementById('chatWindow');
const userInput = document.getElementById('userInput');
const sendBtn = document.getElementById('sendBtn');
const btnText = document.getElementById('btnText');
const btnLoader = document.getElementById('btnLoader');

// ============================================
// SEND MESSAGE FUNCTION
// ============================================
async function sendMessage() {
    const message = userInput.value.trim();
    
    if (!message) {
        alert('Please enter a message!');
        return;
    }
    
    // Add user message to chat
    addMessage(message, 'user');
    
    // Clear input
    userInput.value = '';
    userInput.style.height = 'auto';
    
    // Disable send button
    setButtonLoading(true);
    
    try {
        // Call backend API (which calls Groq)
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message: message })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Add AI response to chat
            addMessage(data.response, 'ai');
        } else {
            // Show error message
            addMessage(`❌ Error: ${data.error}`, 'error');
        }
        
    } catch (error) {
        console.error('Connection Error:', error);
        
        // Show connection error
        addMessage(
            `❌ Connection Error: ${error.message}\n\n` +
            `Make sure the backend server is running!\n\n` +
            `To start:\n` +
            `1. cd code-chatbot/backend\n` +
            `2. pip install -r requirements.txt\n` +
            `3. Set GROQ_API_KEY environment variable\n` +
            `4. python app.py`,
            'error'
        );
    } finally {
        // Re-enable send button
        setButtonLoading(false);
    }
}

// ============================================
// ADD MESSAGE TO CHAT
// ============================================
function addMessage(text, type) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    
    const bubble = document.createElement('div');
    bubble.className = `${type}-bubble`;
    
    if (type === 'user') {
        bubble.innerHTML = `<strong>You:</strong> ${escapeHtml(text)}`;
    } else if (type === 'ai') {
        bubble.innerHTML = `<strong>🤖 AI:</strong> <pre>${escapeHtml(text)}</pre>`;
    } else if (type === 'error') {
        bubble.innerHTML = escapeHtml(text);
        bubble.style.whiteSpace = 'pre-wrap';
    }
    
    messageDiv.appendChild(bubble);
    chatWindow.appendChild(messageDiv);
    
    // Scroll to bottom with smooth animation
    setTimeout(() => {
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }, 10);
}

// ============================================
// ESCAPE HTML (PREVENT XSS)
// ============================================
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ============================================
// BUTTON LOADING STATE
// ============================================
function setButtonLoading(loading) {
    if (loading) {
        sendBtn.disabled = true;
        btnText.style.display = 'none';
        btnLoader.style.display = 'inline-block';
    } else {
        sendBtn.disabled = false;
        btnText.style.display = 'inline';
        btnLoader.style.display = 'none';
    }
}

// ============================================
// SET EXAMPLE TEXT
// ============================================
function setExample(text) {
    userInput.value = text;
    userInput.focus();
}

// ============================================
// EVENT LISTENERS
// ============================================

// Send button click
sendBtn.addEventListener('click', sendMessage);

// Enter key to send (Shift+Enter for new line)
userInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

// Auto-resize textarea
userInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 150) + 'px';
});

// ============================================
// INITIAL SETUP
// ============================================
console.log('🚀 Groq AI Chat loaded!');
console.log('🔗 Backend API:', API_URL);
