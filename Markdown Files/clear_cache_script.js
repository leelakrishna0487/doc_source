// Script to clear all caches and force refresh
// Run this in the browser console to clear all caches

console.log('🔄 Starting cache clearing process...');

// Clear localStorage
console.log('🔄 Clearing localStorage...');
const localStorageKeys = Object.keys(localStorage);
localStorageKeys.forEach(key => {
  if (key.includes('job') || key.includes('api') || key.includes('query')) {
    console.log(`🔄 Removing localStorage key: ${key}`);
    localStorage.removeItem(key);
  }
});

// Clear sessionStorage
console.log('🔄 Clearing sessionStorage...');
const sessionStorageKeys = Object.keys(sessionStorage);
sessionStorageKeys.forEach(key => {
  if (key.includes('job') || key.includes('api') || key.includes('query')) {
    console.log(`🔄 Removing sessionStorage key: ${key}`);
    sessionStorage.removeItem(key);
  }
});

// Clear all caches
if ('caches' in window) {
  console.log('🔄 Clearing browser caches...');
  caches.keys().then(cacheNames => {
    console.log('🔍 Found caches:', cacheNames);
    return Promise.all(
      cacheNames.map(cacheName => {
        console.log(`🔄 Deleting cache: ${cacheName}`);
        return caches.delete(cacheName);
      })
    );
  }).then(() => {
    console.log('✅ All caches cleared');
  });
} else {
  console.log('ℹ️ Cache API not supported');
}

// Check for service workers
if ('serviceWorker' in navigator) {
  console.log('🔄 Checking service workers...');
  navigator.serviceWorker.getRegistrations().then(registrations => {
    console.log('🔍 Found service workers:', registrations.length);
    registrations.forEach((registration, index) => {
      console.log(`🔍 Service worker ${index + 1}:`, registration.scope);
      // Uncomment the next line to unregister service workers
      // registration.unregister();
    });
    
    if (registrations.length === 0) {
      console.log('✅ No service workers found');
    }
  });
} else {
  console.log('ℹ️ Service workers not supported');
}

// Clear React Query cache if available
if (window.queryClient) {
  console.log('🔄 Clearing React Query cache...');
  window.queryClient.clear();
  console.log('✅ React Query cache cleared');
} else {
  console.log('ℹ️ React Query client not found on window');
}

// Force reload after clearing
setTimeout(() => {
  console.log('🔄 Forcing page reload...');
  window.location.reload(true);
}, 1000);

console.log('✅ Cache clearing process completed');