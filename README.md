# ACPC - Syrian Competitive Programming Community

A comprehensive full-stack web application for connecting competitive programmers, tracking progress, and fostering community interaction. Built with modern technologies for scalability and user experience.

## 🎯 Project Overview

ACPC platform helps Syrian competitive programmers:
- **Track Progress**: Real-time rating tracking from Codeforces
- **Compare Skills**: Detailed user comparison with analytics and visualizations
- **Find Problems**: Personalized problem recommendations based on skill level
- **Compete**: Community leaderboards by time period
- **Connect**: Build a collaborative programming community

## 📁 Project Structure

```
ACPC Website/
├── backend/                    # FastAPI Python backend
│   ├── app/
│   │   ├── models/            # SQLAlchemy ORM models
│   │   │   ├── user.py        # User & UserStats models
│   │   │   ├── codeforces.py  # CodeForcesVerification model
│   │   │   ├── problems.py    # Problem model
│   │   │   └── blog.py        # Blog models (deferred)
│   │   ├── routers/           # API endpoint handlers
│   │   │   ├── auth.py        # Authentication endpoints
│   │   │   ├── codeforces.py  # CF verification endpoints
│   │   │   ├── leaderboard.py # Leaderboard endpoints
│   │   │   ├── comparison.py  # User comparison endpoints
│   │   │   └── problems.py    # Problem suggester endpoints
│   │   ├── schemas/           # Pydantic request/response models
│   │   ├── services/          # Business logic services
│   │   │   ├── leaderboard.py # Scoring algorithm & background worker
│   │   │   ├── comparison.py  # User comparison with graph generation
│   │   │   ├── problems.py    # Problem filtering & suggestions
│   │   │   └── user.py        # User business logic
│   │   ├── utils/             # Utility functions
│   │   │   ├── auth.py        # Password hashing & JWT tokens
│   │   │   └── codeforces.py  # Codeforces API client
│   │   ├── main.py            # FastAPI app entry point
│   │   ├── config.py          # Configuration settings
│   │   └── database.py        # SQLAlchemy database setup
│   ├── tests/                 # Test suite
│   ├── requirements.txt       # Python dependencies
│   └── BACKEND_README.md      # Backend documentation
│
├── frontend/                   # React + TypeScript + Vite frontend
│   ├── src/
│   │   ├── api/
│   │   │   └── client.ts      # Axios API client with interceptors
│   │   ├── components/
│   │   │   ├── Navbar.tsx     # Navigation component
│   │   │   ├── AppShell.tsx   # Main layout wrapper
│   │   │   └── index.ts       # Component exports
│   │   ├── contexts/
│   │   │   └── AuthContext.tsx # Global auth state management
│   │   ├── pages/
│   │   │   ├── Login.tsx      # Login page
│   │   │   ├── Register.tsx   # Registration with CF verification
│   │   │   ├── Leaderboard.tsx # Leaderboard rankings
│   │   │   ├── Compare.tsx    # User comparison tool
│   │   │   ├── Problems.tsx   # Problem suggester
│   │   │   ├── Profile.tsx    # User profile
│   │   │   └── index.ts       # Page exports
│   │   ├── App.tsx            # Main app with routing
│   │   ├── main.tsx           # React entry point
│   │   └── styles.css         # Tailwind & custom styles
│   ├── index.html             # HTML entry point
│   ├── vite.config.ts         # Vite configuration
│   ├── tsconfig.json          # TypeScript configuration
│   ├── tailwind.config.js     # Tailwind CSS config
│   ├── postcss.config.js      # PostCSS config
│   ├── package.json           # Node dependencies
│   └── FRONTEND_README.md     # Frontend documentation
│
└── README.md                  # This file
```

## 🚀 Tech Stack

### Backend
- **Framework**: FastAPI 0.104+ (Python 3.12)
- **Database**: SQLite3 with SQLAlchemy ORM
- **Authentication**: JWT (30min access, 7-day refresh tokens)
- **Password Hashing**: Argon2id via passlib
- **Async**: Async/await with httpx for API calls
- **Validation**: Pydantic v2
- **API Integration**: Codeforces API client with 3-retry logic

### Frontend
- **Framework**: React 18.2.0 with TypeScript 5.3.3
- **Build Tool**: Vite 5.0.8
- **Styling**: Tailwind CSS 3.4.1 with custom components
- **Routing**: React Router 6.20
- **State**: React Context API
- **Forms**: React Hook Form 7.48
- **HTTP**: Axios 1.6.2
- **Charts**: Chart.js 4.4.1 with react-chartjs-2

### DevOps
- **Backend Server**: Can be run with Uvicorn
- **Frontend Server**: Vite dev server with proxy to backend
- **Database**: SQLite3 (file-based, no external DB needed)

## 📋 Features

### ✅ Implemented

1. **Authentication System**
   - User registration with email
   - Secure login with JWT tokens
   - Token refresh mechanism
   - Password hashing with Argon2id
   - Session management

2. **Codeforces Integration**
   - Handle verification via COMPILATION_ERROR submission
   - Real-time user data fetching
   - Submission history tracking
   - Rating history retrieval
   - Problem information sync

3. **Leaderboard System**
   - Multi-period rankings (All-time, Monthly, Weekly)
   - Intelligent scoring algorithm:
     - `score += max((problem_rating//100) - (user_max_rating//100) + 1, 0.1)`
   - Background worker processes users every 10 seconds
   - Automatic rating sync from Codeforces
   - Rank calculation and caching

4. **User Comparison**
   - Rating and rank comparison
   - Common contest statistics
   - Head-to-head win counts
   - Problem distribution visualization
   - Rating progression graphs (with timestamps)

5. **Problem Suggester**
   - Personalized recommendations based on user rating
   - Tag-based filtering
   - Rating range filtering (±100 from target)
   - Sorted by newest problems
   - Configurable result count (1-10)

6. **Frontend UI**
   - Responsive design (mobile-first)
   - Authentication flow with protected routes
   - Period-based leaderboard filtering
   - Form validation and error handling
   - Loading states and spinners
   - Base64-embedded graph visualization

### 🔄 In Progress / Planned

- [ ] FAQ/Chatbot system (deferred)
- [ ] Blog area with posts, comments, likes (deferred)
- [ ] User statistics dashboard
- [ ] Search and filtering improvements
- [ ] Email notifications
- [ ] Dark mode theme

## 🔐 Authentication Flow

### Registration
1. User enters username, email, Codeforces handle, and password
2. System hashes password with Argon2id
3. User receives verification token
4. User submits COMPILATION_ERROR on problem 4A within 1 minute
5. System verifies submission
6. Account activated, user can login

### Login
1. User enters username and password
2. System verifies credentials
3. Generate JWT access token (30 min) and refresh token (7 days)
4. Tokens stored in localStorage
5. User redirected to dashboard

### Token Refresh
- Access token expires after 30 minutes
- API interceptor automatically uses refresh token
- New access token generated transparently
- User session continues uninterrupted

## 📊 Leaderboard Scoring Algorithm

```python
# For each user:
# 1. Fetch all accepted problems from Codeforces
# 2. Filter by submission date (month/week)
# 3. For each problem:
#    score += max((problem_rating // 100) - (user_max_rating // 100) + 1, 0.1)
# 4. Update user.score, user.month_score, user.week_score
# 5. Update user.current_rating and user.best_rating from API
```

**Scoring Logic**:
- Higher problem ratings = more points
- Problems below user's rating give base score (0.1)
- Background worker processes one user every 10 seconds
- Scores updated incrementally for performance

## 🔗 API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - User login
- `POST /auth/refresh` - Refresh access token
- `GET /auth/me` - Get current user

### Codeforces Verification
- `POST /codeforces/verify/start` - Initiate verification
- `POST /codeforces/verify/check` - Check verification status
- `GET /codeforces/verify/status/{user_id}` - Get verification status

### Leaderboard
- `GET /leaderboard?period=all|month|week&limit=50` - Get rankings

### User Comparison
- `POST /compare` - Compare two users (request body)
- `GET /compare/{handle1}/{handle2}` - Compare two users (URL params)

### Problem Suggester
- `POST /problems/suggest` - Get problem suggestions
- `GET /problems/tags` - Get available problem tags

## 🏃 Getting Started

### Prerequisites
- Python 3.12+
- Node.js 18+ and npm
- Git

### Backend Setup

1. **Install Python Dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Run Backend Server**
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload
   ```
   Backend runs on `http://localhost:8000`

3. **API Documentation**
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

### Frontend Setup

1. **Install Dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Start Development Server**
   ```bash
   npm run dev
   ```
   Frontend runs on `http://localhost:3000`

3. **Build for Production**
   ```bash
   npm run build
   ```
   Output in `frontend/dist/`

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/
```

### Frontend Build Check
```bash
cd frontend
npm run build
```

## 📝 API Request Examples

### Register User
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "codeforces_handle": "tourist",
    "password": "secure_password"
  }'
```

### Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "secure_password"
  }'
```

### Get Leaderboard
```bash
curl http://localhost:8000/leaderboard?period=all&limit=50 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Compare Users
```bash
curl -X POST http://localhost:8000/compare \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "handle1": "tourist",
    "handle2": "Um_nik"
  }'
```

## 🐛 Troubleshooting

### Backend Issues
- **ModuleNotFoundError**: Run `pip install -r requirements.txt`
- **Port 8000 already in use**: Change port in main.py or kill existing process
- **Database errors**: Delete `app.db` and restart (fresh tables created)

### Frontend Issues
- **npm modules not found**: Delete `node_modules` and run `npm install`
- **Vite not found**: Run `npm install` from frontend directory
- **API 404 errors**: Ensure backend is running on port 8000

### Codeforces Verification Issues
- **Verification timeout**: Check problem 4A URL hasn't changed
- **Handle not found**: Verify Codeforces handle exists and is public
- **Compilation error not detected**: Must submit within 1 minute, with exact verdict

## 📚 Documentation

- **Backend**: See [backend/BACKEND_README.md](backend/BACKEND_README.md)
- **Frontend**: See [frontend/FRONTEND_README.md](frontend/FRONTEND_README.md)
- **API Docs**: Visit `http://localhost:8000/docs` when backend running

## 👥 Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make changes following existing code patterns
3. Test your changes
4. Commit with clear messages
5. Push and create pull request

## 📄 License

[Your License Here]

## 🤝 Support

For issues, questions, or suggestions:
1. Check documentation in README files
2. Review backend/frontend BACKEND_README.md and FRONTEND_README.md
3. Check API endpoint documentation at `/docs`
4. Open an issue with detailed information

## 🎉 Acknowledgments

- Codeforces API for real-time competitive programming data
- FastAPI framework for backend
- React and Vite for frontend
- Tailwind CSS for styling

---

**Last Updated**: February 2025
**Status**: Beta - Core features implemented and tested

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create `.env` file from `.env.example`:
   ```bash
   cp .env.example .env
   ```

5. Run the server:
   ```bash
   python -m app.main
   ```

   The API will be available at `http://localhost:8000`
   - API Docs: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Open `index.html` in a web browser or use a local server:
   ```bash
   python -m http.server 8080
   ```

   The frontend will be available at `http://localhost:8080`

## Next Steps

Before implementing the database models and API endpoints, the architecture and design plan should be reviewed and discussed.

## Contributing

Please ensure code is modular, readable, and well-documented.
