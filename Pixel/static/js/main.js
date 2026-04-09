/**
 * PixelShop - Main JavaScript
 * Core UI interactions, mobile nav, flash messages, AJAX helpers
 */

document.addEventListener('DOMContentLoaded', function() {
 // Mobile Navigation Toggle
 const mobileToggle = document.getElementById('mobile-toggle');
 const navbarNav = document.getElementById('navbar-nav');
 if (mobileToggle && navbarNav) {
 mobileToggle.addEventListener('click', function() {
 navbarNav.classList.toggle('open');
 this.textContent = navbarNav.classList.contains('open') ? '' : '';
 });
 }

 // Auto-dismiss flash messages after 5 seconds
 const flashMessages = document.querySelectorAll('.flash-msg');
 flashMessages.forEach(function(msg) {
 setTimeout(function() {
 msg.style.animation = 'slideOut 0.4s ease forwards';
 setTimeout(function() { msg.remove(); }, 400);
 }, 5000);
 });

 // Add slide-out animation
 const style = document.createElement('style');
 style.textContent = `
 @keyframes slideOut {
 from { opacity: 1; transform: translateX(0); }
 to { opacity: 0; transform: translateX(100px); }
 }
 `;
 document.head.appendChild(style);

 // Smooth scroll for anchor links
 document.querySelectorAll('a[href^="#"]').forEach(function(anchor) {
 anchor.addEventListener('click', function(e) {
 const target = document.querySelector(this.getAttribute('href'));
 if (target) {
 e.preventDefault();
 target.scrollIntoView({ behavior: 'smooth', block: 'start' });
 }
 });
 });

 // Navbar scroll effect
 let lastScrollY = 0;
 window.addEventListener('scroll', function() {
 const navbar = document.getElementById('main-navbar');
 if (!navbar) return;
 if (window.scrollY > 50) {
 navbar.style.boxShadow = '0 4px 30px rgba(111, 74, 142, 0.2)';
 } else {
 navbar.style.boxShadow = '0 4px 20px rgba(111, 74, 142, 0.12)';
 }
 lastScrollY = window.scrollY;
 });

 // Product card hover animations
 document.querySelectorAll('.product-card').forEach(function(card) {
 card.addEventListener('mouseenter', function() {
 this.style.transform = 'translateY(-6px)';
 });
 card.addEventListener('mouseleave', function() {
 this.style.transform = 'translateY(0)';
 });
 });

 // AJAX Add to Cart (progressive enhancement)
 document.querySelectorAll('form[action*="cart/add"]').forEach(function(form) {
 form.addEventListener('submit', function(e) {
 const btn = form.querySelector('button[type="submit"]');
 if (btn) {
 const originalText = btn.innerHTML;
 btn.innerHTML = ' Added!';
 btn.style.background = '#28a745';
 btn.style.borderColor = '#28a745';
 setTimeout(function() {
 btn.innerHTML = originalText;
 btn.style.background = '';
 btn.style.borderColor = '';
 }, 1500);
 }
 });
 });

 // Quantity controls animation
 document.querySelectorAll('.qty-controls button').forEach(function(btn) {
 btn.addEventListener('click', function() {
 this.style.transform = 'scale(0.9)';
 setTimeout(() => { this.style.transform = 'scale(1)'; }, 150);
 });
 });

 // Animate stats on scroll
 const observerOptions = { threshold: 0.5 };
 const observer = new IntersectionObserver(function(entries) {
 entries.forEach(function(entry) {
 if (entry.isIntersecting) {
 entry.target.style.animation = 'fadeInUp 0.6s ease forwards';
 observer.unobserve(entry.target);
 }
 });
 }, observerOptions);

 document.querySelectorAll('.stat-card, .feature-card').forEach(function(el) {
 el.style.opacity = '0';
 el.style.transform = 'translateY(20px)';
 observer.observe(el);
 });

 const fadeStyle = document.createElement('style');
 fadeStyle.textContent = `
 @keyframes fadeInUp {
 from { opacity: 0; transform: translateY(20px); }
 to { opacity: 1; transform: translateY(0); }
 }
 `;
 document.head.appendChild(fadeStyle);
});

// Utility: Show toast notification
function showToast(message, type) {
 type = type || 'info';
 const container = document.getElementById('flash-messages') || createFlashContainer();
 const toast = document.createElement('div');
 toast.className = 'flash-msg ' + type;
 toast.innerHTML = '<span>' + message + '</span><button class="close-flash" onclick="this.parentElement.remove()"></button>';
 container.appendChild(toast);
 setTimeout(function() {
 toast.style.animation = 'slideOut 0.4s ease forwards';
 setTimeout(function() { toast.remove(); }, 400);
 }, 4000);
}

function createFlashContainer() {
 const container = document.createElement('div');
 container.id = 'flash-messages';
 container.className = 'flash-messages';
 document.body.appendChild(container);
 return container;
}
