document.addEventListener('DOMContentLoaded', function () {
    const chatbotContainer = document.getElementById('chatbot-container');
    const chatbotToggleBtn = document.getElementById('chatbot-toggle');
    const chatbotToggleIcon = document.getElementById('chatbot-toggle-icon');
    const floatingBtn = document.getElementById('chatbot-floating-btn');
    const chatInput = document.getElementById('chat-input');
    const chatSendBtn = document.getElementById('chat-send');
    const chatMessages = document.getElementById('chat-messages');

    // Toggle Chatbot
    function toggleChat() {
        if (chatbotContainer.classList.contains('minimized')) {
            chatbotContainer.classList.remove('minimized');
            floatingBtn.classList.add('d-none');
            floatingBtn.classList.remove('d-flex');
        } else {
            chatbotContainer.classList.add('minimized');
            floatingBtn.classList.remove('d-none');
            floatingBtn.classList.add('d-flex');
        }
    }

    if (chatbotToggleBtn) chatbotToggleBtn.addEventListener('click', toggleChat);
    if (floatingBtn) floatingBtn.addEventListener('click', toggleChat);

    function appendMessage(sender, text) {
        if (!chatMessages) return;
        const msgDiv = document.createElement('div');
        msgDiv.className = sender === 'user' ? 'd-flex justify-content-end mb-3' : 'd-flex mb-3';

        const bubble = document.createElement('div');
        bubble.className = sender === 'user'
            ? 'user-bubble p-3 shadow-sm'
            : 'bot-bubble p-3 shadow-sm';

        bubble.textContent = text;
        msgDiv.appendChild(bubble);
        chatMessages.appendChild(msgDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function appendTypingIndicator() {
        if (!chatMessages) return;
        const msgDiv = document.createElement('div');
        msgDiv.className = 'd-flex mb-3 typing-indicator-container';
        msgDiv.id = 'typing-indicator-container';

        const bubble = document.createElement('div');
        bubble.className = 'bot-bubble p-2 d-flex align-items-center justify-content-center shadow-sm typing-indicator';
        bubble.style.height = '36px';
        bubble.style.width = '48px';
        bubble.innerHTML = '<span></span><span></span><span></span>';

        msgDiv.appendChild(bubble);
        chatMessages.appendChild(msgDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function removeTypingIndicator() {
        const indicator = document.getElementById('typing-indicator-container');
        if (indicator) {
            indicator.remove();
        }
    }

    async function sendMessage() {
        const message = chatInput.value.trim();
        if (!message) return;

        // Add user message to UI
        appendMessage('user', message);
        chatInput.value = '';

        // Add typing indicator
        appendTypingIndicator();

        try {
            const response = await fetch('/api/chat/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': typeof csrfToken !== 'undefined' ? csrfToken : '',
                },
                body: JSON.stringify({ message: message })
            });

            const data = await response.json();
            removeTypingIndicator();

            if (response.ok) {
                appendMessage('bot', data.response);
            } else {
                appendMessage('bot', data.error || 'Sorry, I encountered an error.');
            }
        } catch (error) {
            removeTypingIndicator();
            appendMessage('bot', 'Network error. Please try again.');
            console.error('Chat error:', error);
        }
    }

    if (chatSendBtn) chatSendBtn.addEventListener('click', sendMessage);

    if (chatInput) {
        chatInput.addEventListener('keypress', function (e) {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
    }

    // Quick Replies Logic
    const quickReplies = document.querySelectorAll('.quick-reply-btn');
    quickReplies.forEach(btn => {
        btn.addEventListener('click', function () {
            if (chatInput) {
                chatInput.value = this.textContent;
                sendMessage();
            }
        });
    });
});
