# Authentication Flow Test Checklist

## Test Environment
- Frontend: http://localhost:5174/
- Backend: http://localhost:8000/
- API Docs: http://localhost:8000/docs

## ✅ Test Cases to Verify

### 1. Login Flow
- [ ] Visit http://localhost:5174/ - should redirect to /chat
- [ ] If not authenticated, should redirect to /login
- [ ] Login page displays correctly with email/password form
- [ ] "Continue as Guest" button visible
- [ ] "Demo Login" button visible
- [ ] Link to register page works
- [ ] Invalid credentials show error toast
- [ ] Valid login redirects to /chat
- [ ] User session persisted in localStorage

### 2. Profile Menu
- [ ] ProfileMenu visible in sidebar footer (bottom left)
- [ ] Shows user avatar with initials
- [ ] Shows user full name
- [ ] Shows user email
- [ ] Clicking opens dropdown menu
- [ ] Dropdown shows: Profile, Settings, Help, Log out
- [ ] Clicking outside closes dropdown
- [ ] Guest mode shows "Guest User" and "Exit Guest Mode"

### 3. Profile Page
- [ ] Navigate to /profile via ProfileMenu
- [ ] Displays user full name and email
- [ ] "Edit Profile" button works
- [ ] Can update full name
- [ ] Email field is disabled (cannot change)
- [ ] "Change Password" section visible
- [ ] Password validation works (min 4 chars)
- [ ] New password and confirm must match
- [ ] "Delete Account" in danger zone
- [ ] Confirmation dialog before deletion

### 4. Settings Page
- [ ] Navigate to /settings via ProfileMenu
- [ ] Theme selection visible (Light/Dark/System)
- [ ] Theme selection works and persists
- [ ] "Enable Intelligent Model Selection" checkbox visible
- [ ] Checkbox toggles useDualModels state
- [ ] Default model dropdown visible
- [ ] Default model dropdown disabled when intelligent selection enabled
- [ ] "Save Changes" button works
- [ ] Success toast on save
- [ ] Settings persist to backend
- [ ] Settings reload correctly on page refresh

### 5. Help Page
- [ ] Navigate to /help via ProfileMenu
- [ ] Can access /help even without login (public page)
- [ ] Quick action cards visible
- [ ] Key features section visible
- [ ] FAQ section visible with 6 questions
- [ ] Contact support section visible
- [ ] "Back to Chat" link works

### 6. Guest Mode
- [ ] Click "Continue as Guest" on login page
- [ ] Sidebar shows "Guest Mode" banner
- [ ] ProfileMenu shows "Guest User"
- [ ] Guest mode flag in authStore is true
- [ ] Profile and Settings hidden for guests
- [ ] Help page accessible for guests
- [ ] "Exit Guest Mode" logs out and redirects to login

### 7. Model Selection Banner (Persistent)
- [ ] Send a message in chat
- [ ] Model selection banner appears
- [ ] Banner shows selected model name
- [ ] Banner shows reasoning (why this model)
- [ ] Banner does NOT fade after 5 seconds
- [ ] Banner stays visible until next message sent
- [ ] Banner clears when new message is sent

### 8. Routing
- [ ] / redirects to /chat
- [ ] /chat requires authentication
- [ ] /chat/:conversationId requires authentication
- [ ] /profile requires authentication
- [ ] /settings requires authentication
- [ ] /help is public (no auth required)
- [ ] /login is public
- [ ] /register is public
- [ ] Invalid routes show 404 NotFound page
- [ ] Browser back/forward buttons work correctly
- [ ] Direct URL navigation works

### 9. Logout Flow
- [ ] Click "Log out" in ProfileMenu
- [ ] User logged out from authStore
- [ ] localStorage cleared
- [ ] Redirected to /login
- [ ] Cannot access protected routes after logout
- [ ] Login again works correctly

### 10. Integration Tests
- [ ] Register new user
- [ ] Login with new user
- [ ] Update profile
- [ ] Change settings
- [ ] Create conversation
- [ ] Send messages with intelligent model selection
- [ ] View model selection banner
- [ ] Navigate between pages
- [ ] Logout
- [ ] Login as guest
- [ ] Send messages as guest
- [ ] Exit guest mode

## Manual Testing Instructions

### Quick Test Flow:
1. Open http://localhost:5174/ in browser
2. Click "Demo Login" to login quickly
3. Verify ProfileMenu in sidebar footer (bottom left)
4. Click ProfileMenu and verify dropdown opens
5. Navigate to Settings, verify theme selection
6. Toggle "Enable Intelligent Model Selection"
7. Save settings and verify success toast
8. Navigate to Profile, verify user info displayed
9. Navigate to Help, verify FAQ content
10. Return to Chat, send a message
11. Verify model selection banner appears and stays visible
12. Click "Log out" and verify redirect to login
13. Click "Continue as Guest"
14. Verify guest banner in sidebar
15. Send message as guest
16. Click "Exit Guest Mode"

## Automated Test Commands

```bash
# Run frontend tests
cd /Users/prashanth/Desktop/ChatEngine/frontend
npm run test

# Check TypeScript compilation
npm run build

# Run backend tests
cd /Users/prashanth/Desktop/ChatEngine/backend
pytest tests/ -v
```

## Known Issues to Watch For
- Port 5173 might be in use (using 5174 instead) ✅ Already handled
- WebSocket connection delays on first message
- Theme not applying immediately after change (may need page refresh)
- Settings page default model dropdown needs backend preference loading

## Success Criteria
✅ All protected routes require authentication
✅ ProfileMenu displays correctly with user info
✅ Settings page saves preferences to backend
✅ Profile page allows name editing
✅ Help page accessible to all users
✅ Model selection banner persists (doesn't fade)
✅ Guest mode works without authentication
✅ Logout clears session and redirects
✅ Navigation between all pages works smoothly
✅ UI matches Claude/ChatGPT style (profile menu in sidebar footer)
