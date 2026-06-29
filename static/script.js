// Auto-refresh dashboard every 10 seconds
if (window.location.pathname === '/dashboard') {
    setTimeout(() => location.reload(), 10000);
  }
  
  // Show login attempt count warning
  const errorMsg = document.querySelector('.error-msg');
  if (errorMsg) {
    setTimeout(() => {
      errorMsg.style.opacity = '0';
      errorMsg.style.transition = 'opacity 1s';
    }, 4000);
  }