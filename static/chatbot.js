/**
 * AI Helper Chatbot - Kid-Friendly Assistant
 * Cute, helpful, and accessible AI companion for STEM Star
 */

class STEMChatbot {
  constructor() {
    this.isOpen = false;
    this.isMinimized = false;
    this.conversationHistory = [];
    this.isDragging = false;
    this.dragOffset = { x: 0, y: 0 };
    
    this.init();
  }
  
  init() {
    this.createChatbotHTML();
    this.attachEventListeners();
    this.loadConversationHistory();
  }
  
  createChatbotHTML() {
    const chatbotHTML = `
      <div class="ai-chatbot-widget" id="aiChatbotWidget">
        <!-- Floating Bubble Button -->
        <div class="chatbot-bubble" id="chatbotBubble">
          <span class="chatbot-bubble-icon">🤖</span>
        </div>
        
        <!-- Chatbot Window -->
        <div class="chatbot-window hidden" id="chatbotWindow">
          <!-- Header -->
          <div class="chatbot-header" id="chatbotHeader">
            <div class="chatbot-header-left">
              <div class="chatbot-avatar">✨</div>
              <div class="chatbot-header-text">
                <h3>STEM Helper</h3>
                <p>Here to help you build!</p>
              </div>
            </div>
            <div class="chatbot-header-actions">
              <button class="chatbot-btn-header" id="chatbotMinimize" title="Minimize">
                <span>−</span>
              </button>
              <button class="chatbot-btn-header" id="chatbotClose" title="Close">
                <span>×</span>
              </button>
            </div>
          </div>
          
          <!-- Messages Area -->
          <div class="chatbot-messages" id="chatbotMessages">
            <!-- Welcome message -->
            <div class="chatbot-welcome">
              <div class="chatbot-welcome-icon">🌟</div>
              <h4>Hi there! I'm your STEM Helper!</h4>
              <p>I can help you with coding, robotics, science projects, and more!</p>
              
              <div class="chatbot-quick-actions">
                <button class="chatbot-quick-btn" onclick="stemChatbot.sendQuickQuestion('How do I start coding?')">
                  💻 How do I start coding?
                </button>
                <button class="chatbot-quick-btn" onclick="stemChatbot.sendQuickQuestion('Explain what a variable is')">
                  📦 Explain what a variable is
                </button>
                <button class="chatbot-quick-btn" onclick="stemChatbot.sendQuickQuestion('What Arduino project should I build?')">
                  🔧 What Arduino project should I build?
                </button>
                <button class="chatbot-quick-btn" onclick="stemChatbot.sendQuickQuestion('Fix my Python code error')">
                  🐛 Fix my Python code error
                </button>
              </div>
            </div>
          </div>
          
          <!-- Input Area -->
          <div class="chatbot-input-area">
            <div class="chatbot-input-container">
              <textarea 
                class="chatbot-input" 
                id="chatbotInput" 
                placeholder="Ask me anything about STEM! 🚀"
                rows="1"
              ></textarea>
              <button class="chatbot-btn-send" id="chatbotSend">
                <span>➤</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    `;
    
    document.body.insertAdjacentHTML('beforeend', chatbotHTML);
  }
  
  attachEventListeners() {
    const bubble = document.getElementById('chatbotBubble');
    const closeBtn = document.getElementById('chatbotClose');
    const minimizeBtn = document.getElementById('chatbotMinimize');
    const sendBtn = document.getElementById('chatbotSend');
    const input = document.getElementById('chatbotInput');
    const header = document.getElementById('chatbotHeader');
    
    bubble.addEventListener('click', () => this.toggleChatbot());
    closeBtn.addEventListener('click', () => this.closeChatbot());
    minimizeBtn.addEventListener('click', () => this.toggleMinimize());
    sendBtn.addEventListener('click', () => this.sendMessage());
    
    // Send on Enter (Shift+Enter for new line)
    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        this.sendMessage();
      }
    });
    
    // Auto-resize textarea
    input.addEventListener('input', () => {
      input.style.height = 'auto';
      input.style.height = Math.min(input.scrollHeight, 120) + 'px';
    });
    
    // Make window draggable
    header.addEventListener('mousedown', (e) => this.startDrag(e));
    document.addEventListener('mousemove', (e) => this.drag(e));
    document.addEventListener('mouseup', () => this.stopDrag());
  }
  
  toggleChatbot() {
    const window = document.getElementById('chatbotWindow');
    const bubble = document.getElementById('chatbotBubble');
    
    this.isOpen = !this.isOpen;
    
    if (this.isOpen) {
      window.classList.remove('hidden');
      bubble.classList.add('hidden');
      this.scrollToBottom();
      document.getElementById('chatbotInput').focus();
    } else {
      window.classList.add('hidden');
      bubble.classList.remove('hidden');
    }
  }
  
  closeChatbot() {
    const window = document.getElementById('chatbotWindow');
    const bubble = document.getElementById('chatbotBubble');
    
    this.isOpen = false;
    window.classList.add('hidden');
    bubble.classList.remove('hidden');
  }
  
  toggleMinimize() {
    const window = document.getElementById('chatbotWindow');
    this.isMinimized = !this.isMinimized;
    
    if (this.isMinimized) {
      window.classList.add('minimized');
    } else {
      window.classList.remove('minimized');
    }
  }
  
  async sendMessage() {
    const input = document.getElementById('chatbotInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Add user message to UI
    this.addMessage('user', message);
    input.value = '';
    input.style.height = 'auto';
    
    // 🔥 Get current code from editor if it exists
    let fullMessage = message;
    if (typeof editor !== 'undefined' && editor) {
      const code = editor.getValue();
      if (code.trim()) {
        // Detect code type
        let codeType = 'html';
        if (code.includes('import turtle') || code.includes('def ')) {
          codeType = 'python';
        } else if (code.includes('<canvas') || code.includes('<!DOCTYPE')) {
          codeType = 'html';
        }
        fullMessage += `\n\n📝 Here's my current code (modify this if needed):\n\`\`\`${codeType}\n${code}\`\`\``;
      }
    }
    
    // Show typing indicator
    this.showTypingIndicator();
    
    // Send to AI API
    try {
      const response = await fetch('/api/ai-helper/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: fullMessage,
          history: this.conversationHistory.slice(-10) // Last 10 messages for context
        })
      });
      
      const data = await response.json();
      
      this.hideTypingIndicator();
      
      if (data.success) {
        this.addMessage('assistant', data.response);
        
        // 🔥 NEW: If on code editor page and response contains code, auto-update editor
        if (typeof editor !== 'undefined' && editor) {
          const extractedCode = this.extractCodeFromResponse(data.response);
          if (extractedCode) {
            console.log('📝 Code detected! Updating editor from chatbot...');
            editor.setValue(extractedCode);
            this.showCodeUpdateNotification();
            
            // 🔥 AUTO-RUN: Automatically run the updated code
            if (typeof runCode !== 'undefined') {
              setTimeout(() => {
                console.log('🎮 Auto-running updated code from chatbot...');
                runCode();
              }, 500);
            }
          }
        }
        
        // Update conversation history
        this.conversationHistory.push(
          { role: 'user', content: message },
          { role: 'assistant', content: data.response }
        );
        this.saveConversationHistory();
      } else {
        this.addMessage('assistant', '😔 Oops! I had trouble understanding that. Can you try asking in a different way?');
      }
    } catch (error) {
      this.hideTypingIndicator();
      this.addMessage('assistant', '😔 Sorry, I\'m having connection issues. Please try again in a moment!');
      console.error('Chatbot error:', error);
    }
  }
  
  extractCodeFromResponse(response) {
    if (!response) return null;
    
    // Try to extract code blocks in order of priority
    const patterns = [
      /```html\s*\n([\s\S]*?)```/i,       // ```html\n...\n```
      /```python\s*\n([\s\S]*?)```/i,     // ```python\n...\n```
      /```javascript\s*\n([\s\S]*?)```/i, // ```javascript\n...\n```
      /```\s*\n([\s\S]*?)```/,             // ```\n...\n```
      /```([\s\S]*?)```/                   // ```...```
    ];
    
    for (const pattern of patterns) {
      const match = response.match(pattern);
      if (match && match[1]) {
        const code = match[1].trim();
        // Only extract if it's substantial code (more than 50 chars)
        if (code.length > 50) {
          console.log('✅ Extracted code with pattern:', pattern);
          return code;
        }
      }
    }
    
    // Check if the entire response looks like code
    if (response.includes('<!DOCTYPE html>') || response.includes('<html>')) {
      console.log('✅ Response appears to be HTML code');
      return response.trim();
    }
    
    return null;
  }
  
  showCodeUpdateNotification() {
    const notification = document.createElement('div');
    notification.style.cssText = `
      position: fixed;
      top: 80px;
      left: 50%;
      transform: translateX(-50%);
      background: linear-gradient(135deg, #10b981, #00d4ff);
      color: white;
      padding: 1rem 2rem;
      border-radius: 12px;
      font-weight: 600;
      font-size: 1rem;
      z-index: 10000;
      box-shadow: 0 8px 32px rgba(0, 212, 255, 0.4);
      animation: slideInDown 0.3s ease-out;
      text-align: center;
    `;
    notification.innerHTML = '✨ Code Editor Updated! ✨';
    document.body.appendChild(notification);
    
    setTimeout(() => {
      notification.style.animation = 'slideOutUp 0.3s ease-in';
      setTimeout(() => notification.remove(), 300);
    }, 3000);
  }
  
  sendQuickQuestion(question) {
    const input = document.getElementById('chatbotInput');
    input.value = question;
    this.sendMessage();
  }
  
  addMessage(role, content) {
    const messagesContainer = document.getElementById('chatbotMessages');
    
    const messageHTML = `
      <div class="chatbot-message ${role}">
        <div class="chatbot-message-avatar">
          ${role === 'assistant' ? '✨' : '👤'}
        </div>
        <div class="chatbot-message-content">
          ${this.formatMessage(content)}
        </div>
      </div>
    `;
    
    messagesContainer.insertAdjacentHTML('beforeend', messageHTML);
    this.scrollToBottom();
  }
  
  formatMessage(content) {
    // Format code blocks
    content = content.replace(/```(.*?)```/gs, '<pre><code>$1</code></pre>');
    
    // Format inline code
    content = content.replace(/`([^`]+)`/g, '<code>$1</code>');
    
    // Format line breaks
    content = content.replace(/\n/g, '<br>');
    
    return content;
  }
  
  showTypingIndicator() {
    const messagesContainer = document.getElementById('chatbotMessages');
    
    const typingHTML = `
      <div class="chatbot-typing" id="chatbotTyping">
        <div class="chatbot-typing-avatar">✨</div>
        <div class="chatbot-typing-dots">
          <div class="chatbot-typing-dot"></div>
          <div class="chatbot-typing-dot"></div>
          <div class="chatbot-typing-dot"></div>
        </div>
      </div>
    `;
    
    messagesContainer.insertAdjacentHTML('beforeend', typingHTML);
    this.scrollToBottom();
  }
  
  hideTypingIndicator() {
    const typing = document.getElementById('chatbotTyping');
    if (typing) typing.remove();
  }
  
  scrollToBottom() {
    const messagesContainer = document.getElementById('chatbotMessages');
    setTimeout(() => {
      messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }, 100);
  }
  
  startDrag(e) {
    const window = document.getElementById('chatbotWindow');
    this.isDragging = true;
    
    const rect = window.getBoundingClientRect();
    this.dragOffset = {
      x: e.clientX - rect.left,
      y: e.clientY - rect.top
    };
    
    window.style.transition = 'none';
  }
  
  drag(e) {
    if (!this.isDragging) return;
    
    const window = document.getElementById('chatbotWindow');
    
    let newX = e.clientX - this.dragOffset.x;
    let newY = e.clientY - this.dragOffset.y;
    
    // Keep within viewport bounds
    const maxX = document.documentElement.clientWidth - window.offsetWidth;
    const maxY = document.documentElement.clientHeight - window.offsetHeight;
    
    newX = Math.max(0, Math.min(newX, maxX));
    newY = Math.max(0, Math.min(newY, maxY));
    
    window.style.left = newX + 'px';
    window.style.bottom = 'auto';
    window.style.right = 'auto';
    window.style.top = newY + 'px';
  }
  
  stopDrag() {
    if (!this.isDragging) return;
    
    this.isDragging = false;
    const window = document.getElementById('chatbotWindow');
    window.style.transition = '';
  }
  
  loadConversationHistory() {
    const saved = localStorage.getItem('stemChatHistory');
    if (saved) {
      try {
        this.conversationHistory = JSON.parse(saved);
      } catch (e) {
        this.conversationHistory = [];
      }
    }
  }
  
  saveConversationHistory() {
    localStorage.setItem('stemChatHistory', JSON.stringify(this.conversationHistory.slice(-20)));
  }
}

// Initialize chatbot when page loads
let stemChatbot;
document.addEventListener('DOMContentLoaded', () => {
  stemChatbot = new STEMChatbot();
});
