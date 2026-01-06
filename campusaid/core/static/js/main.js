/**
 * CampusAid - Main JavaScript File
 * Version: 1.0.0
 * Date: January 2026
 * Purpose: Handle all dynamic interactions and client-side logic
 */

// ============================================================
// UTILITY FUNCTIONS
// ============================================================

/**
 * Show a toast notification
 * @param {string} message - Message to display
 * @param {string} type - Type: 'success', 'error', 'warning', 'info'
 * @param {number} duration - Duration in milliseconds (default: 3000)
 */
function showToast(message, type = 'info', duration = 3000) {
  const toastHTML = `
    <div class="toast align-items-center text-white bg-${type === 'error' ? 'danger' : type} border-0" 
         role="alert" aria-live="assertive" aria-atomic="true">
      <div class="d-flex">
        <div class="toast-body">
          ${message}
        </div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
      </div>
    </div>
  `;

  const toastContainer = document.getElementById('toastContainer') || createToastContainer();
  const toastEl = document.createElement('div');
  toastEl.innerHTML = toastHTML;
  toastContainer.appendChild(toastEl.firstElementChild);

  const toast = new bootstrap.Toast(toastEl.firstElementChild);
  toast.show();

  setTimeout(() => {
    toastEl.firstElementChild.remove();
  }, duration);
}

/**
 * Create toast container if it doesn't exist
 */
function createToastContainer() {
  const container = document.createElement('div');
  container.id = 'toastContainer';
  container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
  document.body.appendChild(container);
  return container;
}

/**
 * Format currency
 * @param {number} amount - Amount to format
 * @returns {string} Formatted currency string
 */
function formatCurrency(amount) {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    minimumFractionDigits: 0,
    maximumFractionDigits: 2
  }).format(amount);
}

/**
 * Format date to readable format
 * @param {Date|string} date - Date to format
 * @returns {string} Formatted date string
 */
function formatDate(date) {
  if (typeof date === 'string') {
    date = new Date(date);
  }
  return date.toLocaleDateString('en-IN', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  });
}

/**
 * Format time to readable format
 * @param {Date|string} date - Date to format time from
 * @returns {string} Formatted time string
 */
function formatTime(date) {
  if (typeof date === 'string') {
    date = new Date(date);
  }
  return date.toLocaleTimeString('en-IN', {
    hour: '2-digit',
    minute: '2-digit'
  });
}

/**
 * Debounce function for search/input events
 * @param {Function} func - Function to debounce
 * @param {number} wait - Wait time in milliseconds
 */
function debounce(func, wait) {
  let timeout;
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
}

/**
 * Throttle function for scroll/resize events
 * @param {Function} func - Function to throttle
 * @param {number} limit - Limit time in milliseconds
 */
function throttle(func, limit) {
  let inThrottle;
  return function(...args) {
    if (!inThrottle) {
      func.apply(this, args);
      inThrottle = true;
      setTimeout(() => inThrottle = false, limit);
    }
  };
}

// ============================================================
// FORM HANDLING
// ============================================================

/**
 * Validate email format
 * @param {string} email - Email to validate
 * @returns {boolean} True if valid
 */
function isValidEmail(email) {
  const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return regex.test(email);
}

/**
 * Validate phone number (Indian format)
 * @param {string} phone - Phone to validate
 * @returns {boolean} True if valid
 */
function isValidPhone(phone) {
  const regex = /^[6-9]\d{9}$/;
  return regex.test(phone.replace(/\s+/g, ''));
}

/**
 * Show form validation errors
 * @param {HTMLFormElement} form - Form element
 * @param {Object} errors - Object with field: [errors] mapping
 */
function showFormErrors(form, errors) {
  // Clear previous errors
  form.querySelectorAll('.invalid-feedback').forEach(el => {
    el.style.display = 'none';
  });
  form.querySelectorAll('.is-invalid').forEach(el => {
    el.classList.remove('is-invalid');
  });

  // Show new errors
  Object.keys(errors).forEach(fieldName => {
    const field = form.querySelector(`[name="${fieldName}"]`);
    if (field) {
      field.classList.add('is-invalid');
      const errorEl = field.parentElement.querySelector('.invalid-feedback');
      if (errorEl) {
        errorEl.textContent = errors[fieldName][0];
        errorEl.style.display = 'block';
      }
    }
  });
}

/**
 * Clear form validation errors
 * @param {HTMLFormElement} form - Form element
 */
function clearFormErrors(form) {
  form.querySelectorAll('.is-invalid').forEach(el => {
    el.classList.remove('is-invalid');
  });
  form.querySelectorAll('.invalid-feedback').forEach(el => {
    el.style.display = 'none';
  });
}

/**
 * Reset form to initial state
 * @param {HTMLFormElement} form - Form element
 */
function resetForm(form) {
  form.reset();
  clearFormErrors(form);
}

// ============================================================
// SKILL MANAGEMENT
// ============================================================

/**
 * Delete skill with confirmation
 * @param {number} skillId - Skill ID to delete
 */
function deleteSkill(skillId) {
  if (confirm('Are you sure you want to delete this skill? This action cannot be undone.')) {
    // Create form and submit
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = `/skills/delete/${skillId}/`;
    
    const csrfInput = document.createElement('input');
    csrfInput.type = 'hidden';
    csrfInput.name = 'csrfmiddlewaretoken';
    csrfInput.value = getCSRFToken();
    form.appendChild(csrfInput);
    
    document.body.appendChild(form);
    form.submit();
  }
}

/**
 * Edit skill (open edit form)
 * @param {number} skillId - Skill ID to edit
 */
function editSkill(skillId) {
  const modal = new bootstrap.Modal(document.getElementById(`editSkillModal${skillId}`));
  modal.show();
}

/**
 * Search/filter skills
 * @param {string} query - Search query
 */
const searchSkills = debounce(function(query) {
  const skillCards = document.querySelectorAll('[data-skill-card]');
  
  skillCards.forEach(card => {
    const title = card.querySelector('.card-title')?.textContent.toLowerCase() || '';
    const description = card.querySelector('.card-text')?.textContent.toLowerCase() || '';
    
    const matches = title.includes(query.toLowerCase()) || 
                   description.includes(query.toLowerCase());
    
    card.parentElement.style.display = matches ? '' : 'none';
  });
}, 300);

// ============================================================
// HELP REQUEST MANAGEMENT
// ============================================================

/**
 * Accept a help request
 * @param {number} requestId - Request ID to accept
 */
function acceptHelpRequest(requestId) {
  if (confirm('Do you accept this help request? You will be responsible for providing the help.')) {
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = `/help/accept/${requestId}/`;
    
    const csrfInput = document.createElement('input');
    csrfInput.type = 'hidden';
    csrfInput.name = 'csrfmiddlewaretoken';
    csrfInput.value = getCSRFToken();
    form.appendChild(csrfInput);
    
    document.body.appendChild(form);
    form.submit();
  }
}

/**
 * Cancel a help request
 * @param {number} requestId - Request ID to cancel
 */
function cancelHelpRequest(requestId) {
  if (confirm('Cancel this help request? This will notify any helpers.')) {
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = `/help/cancel/${requestId}/`;
    
    const csrfInput = document.createElement('input');
    csrfInput.type = 'hidden';
    csrfInput.name = 'csrfmiddlewaretoken';
    csrfInput.value = getCSRFToken();
    form.appendChild(csrfInput);
    
    document.body.appendChild(form);
    form.submit();
  }
}

/**
 * Filter help requests by status
 * @param {string} status - Status to filter by
 */
function filterHelpRequests(status) {
  const requests = document.querySelectorAll('[data-request-card]');
  
  requests.forEach(card => {
    if (status === 'all') {
      card.parentElement.style.display = '';
    } else {
      const requestStatus = card.getAttribute('data-status');
      card.parentElement.style.display = requestStatus === status ? '' : 'none';
    }
  });
}

// ============================================================
// SESSION MANAGEMENT
// ============================================================

/**
 * Mark session as complete
 * @param {number} sessionId - Session ID
 */
function completeSession(sessionId) {
  if (confirm('Mark this session as complete?')) {
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = `/help/complete/${sessionId}/`;
    
    const csrfInput = document.createElement('input');
    csrfInput.type = 'hidden';
    csrfInput.name = 'csrfmiddlewaretoken';
    csrfInput.value = getCSRFToken();
    form.appendChild(csrfInput);
    
    document.body.appendChild(form);
    form.submit();
  }
}

/**
 * Leave review for a session
 * @param {number} sessionId - Session ID
 */
function leaveReview(sessionId) {
  const modal = new bootstrap.Modal(document.getElementById(`reviewModal${sessionId}`));
  modal.show();
}

/**
 * Submit review
 * @param {number} sessionId - Session ID
 * @param {number} rating - Rating (1-5)
 * @param {string} comment - Review comment
 */
function submitReview(sessionId, rating, comment) {
  if (rating < 1 || rating > 5) {
    showToast('Please select a rating between 1 and 5', 'error');
    return;
  }

  if (comment.trim().length < 10) {
    showToast('Review must be at least 10 characters long', 'error');
    return;
  }

  const form = document.createElement('form');
  form.method = 'POST';
  form.action = `/help/review/${sessionId}/`;

  const csrfInput = document.createElement('input');
  csrfInput.type = 'hidden';
  csrfInput.name = 'csrfmiddlewaretoken';
  csrfInput.value = getCSRFToken();
  form.appendChild(csrfInput);

  const ratingInput = document.createElement('input');
  ratingInput.type = 'hidden';
  ratingInput.name = 'rating';
  ratingInput.value = rating;
  form.appendChild(ratingInput);

  const commentInput = document.createElement('input');
  commentInput.type = 'hidden';
  commentInput.name = 'comment';
  commentInput.value = comment;
  form.appendChild(commentInput);

  document.body.appendChild(form);
  form.submit();
}

// ============================================================
// STAR RATING COMPONENT
// ============================================================

/**
 * Initialize star rating on review form
 * @param {string} containerId - Container element ID
 */
function initStarRating(containerId) {
  const container = document.getElementById(containerId);
  if (!container) return;

  const stars = container.querySelectorAll('[data-star]');
  const ratingInput = container.querySelector('input[name="rating"]');

  stars.forEach(star => {
    star.addEventListener('click', function() {
      const rating = this.getAttribute('data-star');
      ratingInput.value = rating;

      stars.forEach((s, index) => {
        if (index < rating) {
          s.classList.add('text-warning');
          s.classList.remove('text-secondary');
        } else {
          s.classList.remove('text-warning');
          s.classList.add('text-secondary');
        }
      });
    });

    star.addEventListener('mouseover', function() {
      const rating = this.getAttribute('data-star');
      stars.forEach((s, index) => {
        if (index < rating) {
          s.classList.add('opacity-75');
        } else {
          s.classList.remove('opacity-75');
        }
      });
    });
  });

  container.addEventListener('mouseout', function() {
    stars.forEach(s => s.classList.remove('opacity-75'));
  });
}

// ============================================================
// WALLET & TRANSACTIONS
// ============================================================

/**
 * Filter transactions by type
 * @param {string} type - Transaction type (earned, spent, all)
 */
function filterTransactions(type) {
  const transactions = document.querySelectorAll('[data-transaction]');

  transactions.forEach(tx => {
    if (type === 'all') {
      tx.style.display = '';
    } else {
      const txType = tx.getAttribute('data-transaction');
      tx.style.display = txType === type ? '' : 'none';
    }
  });
}

/**
 * Export transactions to CSV
 */
function exportTransactions() {
  const table = document.querySelector('[data-transactions-table]');
  if (!table) return;

  let csv = 'Date,Type,Amount,Description\n';
  
  const rows = table.querySelectorAll('tbody tr');
  rows.forEach(row => {
    const cells = row.querySelectorAll('td');
    const date = cells[0]?.textContent || '';
    const type = cells[1]?.textContent || '';
    const amount = cells[2]?.textContent || '';
    const description = cells[3]?.textContent || '';
    
    csv += `"${date}","${type}","${amount}","${description}"\n`;
  });

  downloadCSV(csv, 'transactions.csv');
}

/**
 * Download CSV file
 * @param {string} csv - CSV content
 * @param {string} filename - Filename
 */
function downloadCSV(csv, filename) {
  const link = document.createElement('a');
  link.href = 'data:text/csv;charset=utf-8,' + encodeURIComponent(csv);
  link.download = filename;
  link.click();
}

// ============================================================
// PROFILE & REVIEWS
// ============================================================

/**
 * Load more reviews (pagination)
 * @param {number} page - Page number
 */
function loadMoreReviews(page) {
  const reviewsContainer = document.getElementById('reviewsContainer');
  if (!reviewsContainer) return;

  // Show loading indicator
  const loader = document.createElement('div');
  loader.className = 'text-center py-3';
  loader.innerHTML = '<div class="spinner-border spinner-border-sm" role="status"><span class="visually-hidden">Loading...</span></div>';
  reviewsContainer.appendChild(loader);

  // Fetch more reviews (adjust URL as needed)
  fetch(`/profile/reviews/?page=${page}`)
    .then(response => response.json())
    .then(data => {
      loader.remove();
      if (data.reviews) {
        data.reviews.forEach(review => {
          const reviewEl = createReviewElement(review);
          reviewsContainer.appendChild(reviewEl);
        });
      }
    })
    .catch(error => {
      loader.remove();
      console.error('Error loading reviews:', error);
      showToast('Error loading reviews', 'error');
    });
}

/**
 * Create review element
 * @param {Object} review - Review data
 * @returns {HTMLElement} Review element
 */
function createReviewElement(review) {
  const div = document.createElement('div');
  div.className = 'border-bottom pb-3 mb-3';
  
  const stars = Array(review.rating).fill('★').join('');
  const emptyStars = Array(5 - review.rating).fill('☆').join('');
  
  div.innerHTML = `
    <div class="d-flex justify-content-between align-items-start mb-2">
      <div>
        <strong>${review.reviewer}</strong>
        <br>
        <small class="text-muted">${formatDate(review.date)}</small>
      </div>
      <div class="text-warning">${stars}${emptyStars}</div>
    </div>
    <p class="mb-0">${review.comment}</p>
  `;
  
  return div;
}

// ============================================================
// DASHBOARD
// ============================================================

/**
 * Initialize dashboard charts/statistics
 */
function initDashboard() {
  // Update stats if they exist
  updateDashboardStats();
  
  // Refresh recent sessions every 5 minutes
  setInterval(updateDashboardStats, 5 * 60 * 1000);
}

/**
 * Update dashboard statistics
 */
function updateDashboardStats() {
  const balanceEl = document.querySelector('[data-wallet-balance]');
  if (balanceEl) {
    // You can add real-time updates here via AJAX
    // fetch('/api/wallet/').then(r => r.json()).then(data => {...})
  }
}

// ============================================================
// SEARCH & FILTER
// ============================================================

/**
 * Initialize live search for help requests
 */
function initLiveSearch() {
  const searchInputs = document.querySelectorAll('[data-search]');
  
  searchInputs.forEach(input => {
    input.addEventListener('input', debounce(function(e) {
      const query = e.target.value;
      const dataType = this.getAttribute('data-search');
      
      if (dataType === 'skills') {
        searchSkills(query);
      } else if (dataType === 'requests') {
        searchRequests(query);
      }
    }, 300));
  });
}

/**
 * Search help requests
 * @param {string} query - Search query
 */
const searchRequests = debounce(function(query) {
  const requestCards = document.querySelectorAll('[data-request-card]');
  
  requestCards.forEach(card => {
    const title = card.querySelector('.card-title')?.textContent.toLowerCase() || '';
    const description = card.querySelector('.card-text')?.textContent.toLowerCase() || '';
    
    const matches = title.includes(query.toLowerCase()) || 
                   description.includes(query.toLowerCase());
    
    card.parentElement.style.display = matches ? '' : 'none';
  });
}, 300);

// ============================================================
// UTILITY: CSRF TOKEN
// ============================================================

/**
 * Get CSRF token from cookie
 * @returns {string} CSRF token
 */
function getCSRFToken() {
  const name = 'csrftoken';
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

// ============================================================
// INITIALIZATION ON PAGE LOAD
// ============================================================

document.addEventListener('DOMContentLoaded', function() {
  // Initialize Bootstrap tooltips and popovers
  const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
  tooltipTriggerList.map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl));

  const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
  popoverTriggerList.map(popoverTriggerEl => new bootstrap.Popover(popoverTriggerEl));

  // Initialize live search
  initLiveSearch();

  // Initialize dashboard if on dashboard page
  if (document.querySelector('[data-page="dashboard"]')) {
    initDashboard();
  }

  // Initialize star ratings if on review page
  document.querySelectorAll('[data-rating-container]').forEach(el => {
    initStarRating(el.id);
  });

  // Add enter key support for comment submission
  document.querySelectorAll('[data-review-comment]').forEach(el => {
    el.addEventListener('keydown', function(e) {
      if (e.key === 'Enter' && e.ctrlKey) {
        const submitBtn = this.closest('form')?.querySelector('[data-submit-review]');
        if (submitBtn) {
          submitBtn.click();
        }
      }
    });
  });

  // Add smooth scroll behavior
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
      e.preventDefault();
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        target.scrollIntoView({
          behavior: 'smooth',
          block: 'start'
        });
      }
    });
  });

  console.log('CampusAid JavaScript initialized successfully');
});

// ============================================================
// ERROR HANDLING
// ============================================================

/**
 * Global error handler
 */
window.addEventListener('error', function(event) {
  console.error('Global error:', event.error);
  // Optionally show user-friendly error message
  // showToast('An unexpected error occurred', 'error');
});

/**
 * Handle unhandled promise rejections
 */
window.addEventListener('unhandledrejection', function(event) {
  console.error('Unhandled promise rejection:', event.reason);
  // Optionally show user-friendly error message
  // showToast('An unexpected error occurred', 'error');
});

// ============================================================
// END OF FILE
// ============================================================