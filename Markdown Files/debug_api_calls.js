// Simple script to test API calls and debug the issue
// Run this in the browser console to see what's happening

console.log('🔍 Starting API debugging...');

// Test the correct endpoint
fetch('http://localhost:8000/api/crawlmaster/jobs')
  .then(response => {
    console.log('✅ /api/crawlmaster/jobs response status:', response.status);
    return response.json();
  })
  .then(data => {
    console.log('✅ /api/crawlmaster/jobs response data:', data);
  })
  .catch(error => {
    console.error('❌ /api/crawlmaster/jobs error:', error);
  });

// Test the old endpoint to see if it exists
fetch('http://localhost:8000/api/jobs')
  .then(response => {
    console.log('⚠️ /api/jobs response status:', response.status);
    return response.json();
  })
  .then(data => {
    console.log('⚠️ /api/jobs response data:', data);
  })
  .catch(error => {
    console.error('❌ /api/jobs error (expected):', error);
  });

// Check if there are any service workers
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.getRegistrations().then(registrations => {
    console.log('🔍 Service workers found:', registrations.length);
    registrations.forEach(registration => {
      console.log('🔍 Service worker:', registration.scope);
    });
  });
} else {
  console.log('🔍 No service workers supported');
}

// Check localStorage for any cached data
console.log('🔍 LocalStorage keys:', Object.keys(localStorage));
Object.keys(localStorage).forEach(key => {
  if (key.includes('job') || key.includes('api')) {
    console.log(`🔍 LocalStorage ${key}:`, localStorage.getItem(key));
  }
});

// Check sessionStorage
console.log('🔍 SessionStorage keys:', Object.keys(sessionStorage));
Object.keys(sessionStorage).forEach(key => {
  if (key.includes('job') || key.includes('api')) {
    console.log(`🔍 SessionStorage ${key}:`, sessionStorage.getItem(key));
  }
});

console.log('🔍 API debugging complete. Check the logs above.');