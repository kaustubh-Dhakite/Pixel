/**
 * PixelShop - AI Chatbot Widget
 * Floating chatbot with product-aware responses
 */

document.addEventListener('DOMContentLoaded', function() {
 const toggle = document.getElementById('chatbot-toggle');
 const panel = document.getElementById('chatbot-panel');
 const closeBtn = document.getElementById('close-chat');
 const input = document.getElementById('chat-input');
 const sendBtn = document.getElementById('chat-send');
 const messages = document.getElementById('chat-messages');

 if (!toggle || !panel) return;

 // Toggle chatbot panel
 toggle.addEventListener('click', function() {
 panel.classList.toggle('active');
 if (panel.classList.contains('active')) {
 toggle.textContent = '';
 input.focus();
 } else {
 toggle.textContent = '';
 }
 });

 closeBtn.addEventListener('click', function() {
 panel.classList.remove('active');
 toggle.textContent = '';
 });

 // Send message
 function sendMessage() {
 const text = input.value.trim();
 if (!text) return;

 // Add user message
 addMessage(text, 'user');
 input.value = '';

 // Show typing indicator
 const typing = showTyping();

 // Call chatbot API
 fetch('/api/chatbot', {
 method: 'POST',
 headers: { 'Content-Type': 'application/json' },
 body: JSON.stringify({ message: text })
 })
 .then(function(res) { return res.json(); })
 .then(function(data) {
 removeTyping(typing);
 addBotMessage(data);
 })
 .catch(function(err) {
 removeTyping(typing);
 addMessage('Sorry, I encountered an error. Please try again.', 'bot');
 });
 }

 sendBtn.addEventListener('click', sendMessage);
 input.addEventListener('keypress', function(e) {
 if (e.key === 'Enter') sendMessage();
 });

 // Quick action buttons
 document.addEventListener('click', function(e) {
 if (e.target.classList.contains('chat-action-btn')) {
 const msg = e.target.getAttribute('data-msg');
 if (msg) {
 if (msg.startsWith('/')) {
 window.location.href = msg;
 } else {
 input.value = msg;
 sendMessage();
 }
 }
 }
 });

 function addMessage(text, type) {
 const div = document.createElement('div');
 div.className = 'chat-msg ' + type;
 div.textContent = text;
 messages.appendChild(div);
 messages.scrollTop = messages.scrollHeight;
 }

 function addBotMessage(data) {
 const div = document.createElement('div');
 div.className = 'chat-msg bot';

 // Parse text with basic formatting
 let html = data.text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
 html = html.replace(/\n/g, '<br>');
 html = html.replace(/ /g, '&bull; ');
 div.innerHTML = html;

 // Add action buttons
 if (data.actions && data.actions.length > 0) {
 const actionsDiv = document.createElement('div');
 actionsDiv.className = 'chat-actions';
 data.actions.forEach(function(action) {
 const btn = document.createElement('button');
 btn.className = 'chat-action-btn';
 btn.textContent = action.label;
 btn.setAttribute('data-msg', action.url.startsWith('/') ? action.url : action.label);
 if (action.url.startsWith('/')) {
 btn.onclick = function() { window.location.href = action.url; };
 }
 actionsDiv.appendChild(btn);
 });
 div.appendChild(actionsDiv);
 }

 // Add product cards if available
 if (data.products && data.products.length > 0) {
 const productsDiv = document.createElement('div');
 productsDiv.style.cssText = 'display:flex;flex-wrap:wrap;gap:6px;margin-top:10px;';
 data.products.slice(0, 3).forEach(function(p) {
 const card = document.createElement('a');
 card.href = '/product/' + p.id;
 card.style.cssText = 'display:flex;align-items:center;gap:6px;padding:6px 10px;background:#f5f5f5;border-radius:8px;font-size:0.78rem;color:#1a1a2e;text-decoration:none;';
 card.innerHTML = '<strong>' + p.name.substring(0, 20) + '</strong><span style="color:#6F4A8E;font-weight:700;">' + p.price.toFixed(2) + '</span>';
 productsDiv.appendChild(card);
 });
 div.appendChild(productsDiv);
 }

 messages.appendChild(div);
 messages.scrollTop = messages.scrollHeight;
 }

 function showTyping() {
 const div = document.createElement('div');
 div.className = 'chat-typing';
 div.innerHTML = '<span></span><span></span><span></span>';
 messages.appendChild(div);
 messages.scrollTop = messages.scrollHeight;
 return div;
 }

 function removeTyping(el) {
 if (el && el.parentNode) el.parentNode.removeChild(el);
 }
});
