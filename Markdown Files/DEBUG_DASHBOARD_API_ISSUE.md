# Debug Dashboard API Issue

## Current Problem

The Dashboard is showing "Failed to Load job" errors with 404 responses to `/api/jobs/` instead of the correct reorganized API endpoints like `/api/crawlmaster/jobs`.

## Debugging Steps

### 1. Clear All Caches (CRITICAL FIRST STEP)

**Option A: Browser Dev Tools**
1. Open Chrome/Firefox Dev Tools (F12)
2. Go to Application tab
3. Click "Clear Storage" 
4. Check all boxes and click "Clear site data"
5. Hard refresh (Ctrl+Shift+R or Cmd+Shift+R)

**Option B: Run Cache Clear Script**
1. Open browser console (F12 → Console)
2. Copy and paste the contents of `clear_cache_script.js`
3. Press Enter to run the script
4. Wait for automatic page reload

### 2. Test Direct API Calls

**Option A: Use Test HTML File**
1. Open `test_direct_api_call.html` in browser
2. Click "Test API Call" button
3. Check results to see which endpoints work

**Option B: Browser Console Test**
```javascript
// Test the correct endpoint
fetch('http://localhost:8000/api/crawlmaster/jobs')
  .then(r => r.json())
  .then(console.log)
  .catch(console.error);

// Test if old endpoint exists (should fail)
fetch('http://localhost:8000/api/jobs')
  .then(r => r.json())
  .then(console.log)
  .catch(console.error);
```

### 3. Check Network Tab

1. Open Dev Tools → Network tab
2. Clear network log
3. Refresh Dashboard page
4. Look for requests to:
   - ✅ `/api/crawlmaster/jobs` (should be 200)
   - ❌ `/api/jobs/` (should NOT appear, would be 404)

### 4. Check Console Logs

With the enhanced debugging, you should see logs like:
```
🔍 useJobs: Fetching jobs with filters: {...}
🚀 API Request: GET http://localhost:8000/api/crawlmaster/jobs
🔍 JOBS REQUEST DETECTED: {...}
🔍 API Service: Trying endpoint: /api/crawlmaster/jobs
✅ API Service: Success with /api/crawlmaster/jobs: {...}
```

### 5. Use Debug Features in Dashboard

1. If jobs fail to load, click "Test Direct API" button (dev mode only)
2. Click "Clear Cache & Retry" button
3. Check console for detailed debug information

## Expected vs Actual Behavior

### Expected (After Fix)
- Network tab shows: `GET /api/crawlmaster/jobs` → 200 OK
- Console shows: "API Service: Success with /api/crawlmaster/jobs"
- Dashboard displays job data

### Actual (Current Issue)
- Network tab shows: `GET /api/jobs/` → 404 Not Found
- Console shows: API errors
- Dashboard shows "Failed to load jobs"

## Possible Root Causes

### 1. Browser Caching (Most Likely)
- Old API requests cached in browser
- Service worker caching old endpoints
- React Query cache with stale data

### 2. Wrong Service Import
- Different API service being used
- Old import statements
- Cached module imports

### 3. Proxy/Redirect Issues
- Development server proxy configuration
- Backend redirects
- Network middleware

### 4. Environment Configuration
- Wrong API_BASE_URL
- Missing environment variables
- Development vs production config

## Troubleshooting Commands

### Check Environment Variables
```bash
# In frontend directory
echo $VITE_API_BASE_URL
# Should be empty (uses default) or http://localhost:8000
```

### Check Backend API
```bash
# Test backend directly
curl http://localhost:8000/api/crawlmaster/jobs
# Should return job data

curl http://localhost:8000/api/jobs
# Should return 404
```

### Check Frontend Build
```bash
# In frontend directory
npm run build
npm run preview
# Test if issue persists in production build
```

## Files Modified for Debugging

1. **`frontend/src/services/api.ts`**
   - Added fallback endpoints
   - Enhanced error logging
   - Cache-busting parameters

2. **`frontend/src/hooks/useJobs.ts`**
   - Disabled caching for debugging
   - Added comprehensive logging
   - Added cache clearing utility

3. **`frontend/src/lib/axios.ts`**
   - Enhanced request logging
   - Special logging for jobs endpoints
   - Full URL logging

4. **`frontend/src/pages/Dashboard/Dashboard.tsx`**
   - Added "Test Direct API" button
   - Enhanced error display
   - Direct API call testing

## Next Steps

1. **Clear all caches** (most important)
2. **Check network tab** for actual requests being made
3. **Review console logs** for detailed debugging info
4. **Test direct API calls** to verify backend is working
5. **Use debug buttons** in Dashboard for real-time testing

## If Issue Persists

If the issue continues after clearing caches:

1. **Check for service workers**: Look in Dev Tools → Application → Service Workers
2. **Disable browser extensions**: Some extensions can interfere with requests
3. **Try incognito mode**: Rules out browser-specific caching
4. **Check proxy settings**: Verify no proxy is redirecting requests
5. **Restart development server**: Both frontend and backend

## Success Indicators

The issue is resolved when you see:
- ✅ Network tab shows `GET /api/crawlmaster/jobs` → 200 OK
- ✅ Console shows successful API logs
- ✅ Dashboard displays job data
- ✅ No requests to `/api/jobs/` in network tab

The enhanced debugging and fallback mechanisms should help identify exactly where the issue is occurring.