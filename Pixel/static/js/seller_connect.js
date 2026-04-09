/**
 * PixelShop - Seller Connect
 * Customer-to-seller inquiry system
 */

function openSellerConnect(sellerId, productId, storeName) {
 const modal = document.getElementById('seller-connect-modal');
 const storeLabel = document.getElementById('seller-connect-store');
 const sellerInput = document.getElementById('inquiry-seller-id');
 const productInput = document.getElementById('inquiry-product-id');
 const form = document.getElementById('seller-inquiry-form');
 const success = document.getElementById('inquiry-success');

 if (!modal) return;

 storeLabel.textContent = 'Contacting: ' + storeName;
 sellerInput.value = sellerId;
 productInput.value = productId;
 form.style.display = 'block';
 success.style.display = 'none';
 modal.classList.add('active');
}

function closeSellerConnect() {
 const modal = document.getElementById('seller-connect-modal');
 if (modal) modal.classList.remove('active');
}

document.addEventListener('DOMContentLoaded', function() {
 const form = document.getElementById('seller-inquiry-form');
 const modal = document.getElementById('seller-connect-modal');

 if (!form) return;

 form.addEventListener('submit', function(e) {
 e.preventDefault();

 const sellerId = document.getElementById('inquiry-seller-id').value;
 const productId = document.getElementById('inquiry-product-id').value;
 const subject = document.getElementById('inquiry-subject').value.trim();
 const message = document.getElementById('inquiry-message').value.trim();

 if (!message) {
 showToast('Please enter a message.', 'warning');
 return;
 }

 fetch('/api/inquiry', {
 method: 'POST',
 headers: { 'Content-Type': 'application/json' },
 body: JSON.stringify({
 seller_id: parseInt(sellerId),
 product_id: parseInt(productId),
 subject: subject,
 message: message
 })
 })
 .then(function(res) { return res.json(); })
 .then(function(data) {
 if (data.success) {
 form.style.display = 'none';
 document.getElementById('inquiry-success').style.display = 'block';
 showToast('Inquiry sent successfully!', 'success');
 setTimeout(function() { closeSellerConnect(); }, 2500);
 } else {
 showToast(data.error || 'Failed to send inquiry.', 'danger');
 }
 })
 .catch(function(err) {
 showToast('Error sending inquiry. Please try again.', 'danger');
 });
 });

 // Close modal on overlay click
 if (modal) {
 modal.addEventListener('click', function(e) {
 if (e.target === modal) closeSellerConnect();
 });
 }

 // Close modal on Escape key
 document.addEventListener('keydown', function(e) {
 if (e.key === 'Escape') closeSellerConnect();
 });
});
