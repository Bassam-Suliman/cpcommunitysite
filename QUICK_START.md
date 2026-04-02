# ACPC Quick Start Guide

Get the entire ACPC platform running locally in 5 minutes.

## ⚡ Quick Setup (5 minutes)

### Step 1: Start the Backend (Terminal 1)

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

✅ Backend running at `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Step 2: Start the Frontend (Terminal 2)

```bash
cd frontend
npm install
npm run dev
```

✅ Frontend running at `http://localhost:3000`

---

## 🎯 Testing the System

### 1. Create an Account

1. Open `http://localhost:3000`
2. Click "Get Started" or go to `/register`
3. Fill in registration form:
   - Username: `testuser`
   - Email: `test@example.com`
   - Codeforces Handle: `tourist` (any valid CF handle)
   - Password: `your_secure_password`
4. Click "Register"
5. Follow Codeforces verification instructions:
   - Go to Codeforces problem 4A
   - Submit any code with "COMPILATION_ERROR" verdict
   - Return and click "Check Verification"
6. You're now registered!

### 2. Login

1. Go to `/login`
2. Enter credentials:
   - Username: `testuser`
   - Password: `your_secure_password`
3. Click "Login"
4. You'll be redirected to leaderboard

### 3. Explore Features

#### **Leaderboard** (`/leaderboard`)
- View rankings by period
- Click "All Time", "This Month", "This Week"
- See your rank highlighted in blue

#### **Compare** (`/compare`)
- Enter two Codeforces handles
- View:
  - Rating comparison
  - Rank comparison
  - Contest statistics
  - Problem distribution graphs
  - Rating progression graphs

#### **Problems** (`/problems`)
- Get personalized problem recommendations
- Adjust target rating (optional)
- Filter by tags
- Select number of problems (1-10)
- Click problem link to solve on Codeforces

#### **Profile** (`/profile`)
- View your stats
- See leaderboard rank
- Check rating progression
- View score breakdown

---

## 📊 Database

SQLite database automatically created at `backend/app.db`

To reset database:
```bash
# Stop backend
cd backend
rm app.db
# Restart backend (tables will be recreated)
python -m uvicorn app.main:app --reload
```

---

## 🔐 Authentication Tokens

Tokens stored in browser localStorage:
- `access_token` - Valid for 30 minutes
- `refresh_token` - Valid for 7 days

Clear tokens (logout) by:
- Clicking logout in navbar
- Or manually: Open DevTools → Application → LocalStorage → Clear

---

## 📱 Responsive Design

The app works on all devices:
- **Desktop**: Full layout with sidebar
- **Tablet**: Adjusted spacing
- **Mobile**: Hamburger menu, stacked layout

Test mobile view: F12 (DevTools) → Toggle device toolbar

---

## 🐛 Troubleshooting

### Backend Issues

**"Port 8000 already in use"**
```bash
# Find and kill process on port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

**"Module not found" or import errors**
```bash
cd backend
pip install -r requirements.txt
```

**Database locked**
```bash
rm backend/app.db
# Restart backend
```

### Frontend Issues

**"npm: command not found"**
- Install Node.js from https://nodejs.org (LTS version)

**"Cannot find module"**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

**"localhost:3000 connection refused"**
- Make sure you ran `npm run dev` from frontend folder
- Check that no other app is using port 3000

**API calls returning 404**
- Ensure backend is running on port 8000
- Check vite.config.ts proxy settings

### Codeforces Verification Issues

**"Verification failed"**
1. Ensure you submitted to problem 4A on Codeforces
2. Code must have "COMPILATION_ERROR" verdict
3. Submission must be within 1 minute of starting verification
4. Codeforces handle must be public

**"User not found"**
- Double-check Codeforces handle spelling
- Ensure profile is public: codeforces.com/settings/social

---

## 📊 Sample Test Data

### Test Codeforces Handles (Public Profiles)
- `tourist` - One of the best competitive programmers
- `Um_nik` - Top rated competitive programmer
- `Errichto` - Famous competitive programmer & educator
- `jiangly` - Top competitive programmer
- `antontrygubO_o` - Codeforces administrator

### Test Locally
Create multiple accounts and compare them!

---

## 🚀 Production Deployment

### Backend Deployment
```bash
# Install dependencies
pip install -r requirements.txt

# Set environment
export ENVIRONMENT=production

# Run with gunicorn (production-grade server)
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Frontend Deployment
```bash
# Build for production
npm run build

# Deploy dist/ folder to:
# - Vercel (easiest for Vite)
# - Netlify
# - GitHub Pages
# - AWS S3 + CloudFront
# - Your own server
```

---

## 📚 API Examples

### Test with cURL

**Get Leaderboard**
```bash
curl http://localhost:8000/leaderboard?period=all&limit=10 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Compare Users**
```bash
curl -X POST http://localhost:8000/compare \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{"handle1": "tourist", "handle2": "Um_nik"}'
```

**Get Problem Suggestions**
```bash
curl -X POST http://localhost:8000/problems/suggest \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{"rating": 1600, "count": 5}'
```

---

## 🔗 Important URLs

When running locally:

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Swagger Docs | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| Home Page | http://localhost:3000 |
| Login | http://localhost:3000/login |
| Register | http://localhost:3000/register |
| Leaderboard | http://localhost:3000/leaderboard |
| Compare | http://localhost:3000/compare |
| Problems | http://localhost:3000/problems |
| Profile | http://localhost:3000/profile |

---

## 📝 Environment Files

### Backend `.env` (Optional)
```env
DATABASE_URL=sqlite:///./app.db
JWT_SECRET=your_secret_key_here_change_in_production
ENVIRONMENT=development
```

### Frontend Configuration
Edit `frontend/src/api/client.ts`:
```typescript
const API_BASE_URL = 'http://localhost:8000'; // Change for production
```

---

## 🎯 Common Workflows

### Workflow 1: Check Leaderboard Updates
1. Start backend (processes users every 10 seconds)
2. Multiple users will gradually appear
3. Scores update as new submissions are detected

### Workflow 2: Compare Two Users
1. Go to Compare page
2. Enter two real Codeforces handles
3. See detailed comparison with graphs

### Workflow 3: Get Problem Recommendations
1. Go to Problems page
2. Adjust rating if desired
3. Filter by tags
4. Get personalized suggestions

### Workflow 4: Track Your Progress
1. Go to Profile page
2. See your rating progression
3. Check leaderboard rank
4. View score breakdown

---

## 💡 Pro Tips

1. **Monitor Background Worker**: Leaderboard updates every 10 seconds, check backend console
2. **Use Browser DevTools**: F12 to monitor network requests and debug
3. **Check API Docs**: Visit http://localhost:8000/docs for interactive API testing
4. **Multiple Windows**: Open frontend in one window, keep DevTools open in another
5. **Clear Cache**: If issues, clear browser cache (Ctrl+Shift+Del)

---

## 📞 Getting Help

1. **Check Logs**: Both backend and frontend print errors to console
2. **API Documentation**: http://localhost:8000/docs (interactive)
3. **README Files**: 
   - `README.md` - Main project overview
   - `backend/BACKEND_README.md` - Backend details
   - `frontend/FRONTEND_README.md` - Frontend details
4. **Check Troubleshooting Section**: Above in this guide

---

## ✅ Verification Checklist

After setup, verify everything works:

- [ ] Backend running on port 8000
- [ ] Frontend running on port 3000
- [ ] Can access http://localhost:3000
- [ ] Can navigate to register page
- [ ] Can fill registration form
- [ ] Can start Codeforces verification
- [ ] Can submit problem on Codeforces
- [ ] Verification completes successfully
- [ ] Can login with created account
- [ ] Can see leaderboard
- [ ] Can compare two users
- [ ] Can get problem suggestions
- [ ] Can view profile
- [ ] Can logout

---

## 🎉 You're Ready!

Your ACPC platform is now fully functional!

**Next Steps**:
1. Explore all features
2. Customize styling (colors in tailwind.config.js)
3. Deploy to production
4. Invite other users

Happy coding! 🚀

---

**Last Updated**: February 2025
**Version**: 1.0.0
