/**
 * PixelShop - Voice Search (Web Speech API)
 * Mic button for voice-controlled product search
 */

document.addEventListener('DOMContentLoaded', function() {
 const voiceBtn = document.getElementById('voice-search-btn');
 const searchInput = document.getElementById('search-input');
 const searchForm = document.getElementById('search-form');

 if (!voiceBtn) return;

 // Check for Web Speech API support
 const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

 if (!SpeechRecognition) {
 voiceBtn.title = 'Voice search not supported in this browser';
 voiceBtn.style.opacity = '0.5';
 voiceBtn.style.cursor = 'not-allowed';
 return;
 }

 const recognition = new SpeechRecognition();
 recognition.continuous = false;
 recognition.interimResults = true;
 recognition.lang = 'en-US';
 recognition.maxAlternatives = 1;

 let isListening = false;

 voiceBtn.addEventListener('click', function() {
 if (isListening) {
 recognition.stop();
 return;
 }
 try {
 recognition.start();
 } catch (e) {
 console.error('Speech recognition error:', e);
 }
 });

 recognition.addEventListener('start', function() {
 isListening = true;
 voiceBtn.classList.add('listening');
 voiceBtn.textContent = '';
 voiceBtn.title = 'Listening... Click to stop';
 if (searchInput) {
 searchInput.placeholder = ' Listening...';
 searchInput.style.borderColor = '#dc3545';
 }
 });

 recognition.addEventListener('result', function(event) {
 let transcript = '';
 let isFinal = false;

 for (let i = event.resultIndex; i < event.results.length; i++) {
 transcript += event.results[i][0].transcript;
 if (event.results[i].isFinal) {
 isFinal = true;
 }
 }

 if (searchInput) {
 searchInput.value = transcript;
 }

 if (isFinal) {
 processVoiceCommand(transcript.toLowerCase().trim());
 }
 });

 recognition.addEventListener('end', function() {
 isListening = false;
 voiceBtn.classList.remove('listening');
 voiceBtn.textContent = '';
 voiceBtn.title = 'Voice Search';
 if (searchInput) {
 searchInput.placeholder = 'Search products...';
 searchInput.style.borderColor = '';
 }
 });

 recognition.addEventListener('error', function(event) {
 console.error('Speech recognition error:', event.error);
 isListening = false;
 voiceBtn.classList.remove('listening');
 voiceBtn.textContent = '';
 if (searchInput) {
 searchInput.placeholder = 'Search products...';
 searchInput.style.borderColor = '';
 }

 if (event.error === 'not-allowed') {
 showToast('Microphone access denied. Please allow microphone access.', 'warning');
 } else if (event.error !== 'aborted') {
 showToast('Voice search error. Please try again.', 'warning');
 }
 });

 function processVoiceCommand(command) {
 // Navigation commands
 if (command.includes('open cart') || command.includes('show cart') || command.includes('my cart')) {
 window.location.href = '/cart';
 return;
 }
 if (command.includes('my orders') || command.includes('show orders')) {
 window.location.href = '/orders';
 return;
 }
 if (command.includes('go home') || command.includes('home page')) {
 window.location.href = '/';
 return;
 }

 // Search commands - extract search term
 let searchTerm = command;
 const prefixes = ['search for', 'search', 'find', 'show me', 'show', 'look for', 'buy', 'get', 'i want', 'i need'];
 for (const prefix of prefixes) {
 if (command.startsWith(prefix)) {
 searchTerm = command.slice(prefix.length).trim();
 break;
 }
 }

 // Navigate to search results
 if (searchTerm && searchInput) {
 searchInput.value = searchTerm;
 if (searchForm) {
 searchForm.submit();
 } else {
 window.location.href = '/products?q=' + encodeURIComponent(searchTerm);
 }
 }
 }
});
