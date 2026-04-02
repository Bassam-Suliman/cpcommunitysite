# ACPC Frontend

Modern React-based frontend for the Syrian Competitive Programming Community (ACPC) platform.

## Features

- **Leaderboard**: View real-time competitive programming rankings filtered by period (All-time, Monthly, Weekly)
- **User Comparison**: Compare two Codeforces users with detailed analytics and visualization graphs
- **Problem Suggester**: Get personalized problem recommendations based on your rating and interests
- **User Profile**: View your personal statistics and leaderboard ranking
- **Authentication**: Secure JWT-based authentication with Codeforces handle verification

## Tech Stack

- **Framework**: React 18.2.0 with TypeScript 5.3.3
- **Build Tool**: Vite 5.0.8
- **Styling**: Tailwind CSS 3.4.1
- **Routing**: React Router 6.20
- **Form Management**: React Hook Form 7.48
- **HTTP Client**: Axios 1.6.2
- **Charts**: Chart.js 4.4.1 with react-chartjs-2 5.2
- **UI Components**: Custom Tailwind-based components

## Project Structure

```
frontend/
├── src/
│   ├── api/
│   │   └── client.ts           # Axios API client with interceptors
│   ├── components/
│   │   ├── AppShell.tsx        # Main layout wrapper
│   │   ├── Navbar.tsx          # Navigation bar
│   │   └── index.ts            # Component exports
│   ├── contexts/
│   │   └── AuthContext.tsx     # Global auth state management
│   ├── pages/
│   │   ├── Login.tsx           # Login page
│   │   ├── Register.tsx        # Registration with 2-step CF verification
│   │   ├── Leaderboard.tsx     # Leaderboard rankings
│   │   ├── Compare.tsx         # User comparison tool
│   │   ├── Problems.tsx        # Problem suggester
│   │   ├── Profile.tsx         # User profile page
│   │   └── index.ts            # Page exports
│   ├── App.tsx                 # Main app with routing
│   ├── main.tsx                # React entry point
│   └── styles.css              # Tailwind & custom styles
├── vite.config.ts              # Vite configuration
├── tsconfig.json               # TypeScript configuration
├── tailwind.config.js          # Tailwind configuration
├── postcss.config.js           # PostCSS configuration
├── package.json                # Dependencies
└── index.html                  # HTML entry point
```

## Installation

1. **Install Dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Configure Backend URL** (if needed)
   Edit `src/api/client.ts` and update `API_BASE_URL` if backend is on different host/port

3. **Start Development Server**
   ```bash
   npm run dev
   ```
   Frontend will be available at `http://localhost:3000`

4. **Build for Production**
   ```bash
   npm run build
   ```
   Output will be in `dist/` directory

## Pages Overview

### Login (`/login`)
- Email and password-based authentication
- Secure JWT token storage
- Auto-redirects to leaderboard on success

### Register (`/register`)
- Two-step registration process:
  1. Create account with Codeforces handle
  2. Verify handle by submitting compilation error on Codeforces problem 4A
- Form validation and error handling

### Leaderboard (`/leaderboard`)
- View rankings by period:
  - All Time: Total leaderboard score
  - This Month: Current month score
  - This Week: Current week score
- Search/filter by username
- Highlight current user's row
- Dynamic rank calculation

### Compare (`/compare`)
- Enter two Codeforces handles
- View side-by-side comparison:
  - Current and max ratings
  - Rank comparisons
  - Common contests data
  - Head-to-head win counts
- Visual graphs:
  - Problem distribution by rating bracket
  - Rating progression over time

### Problems (`/problems`)
- Personalized problem suggestions based on:
  - Target rating (auto-calculated from your max rating + 200)
  - Filter by tags (multiple selection)
  - Number of problems to suggest (1-10)
- Problems sorted by newest first
- Direct links to Codeforces problem pages
- Difficulty level color-coding

### Profile (`/profile`)
- Personal statistics:
  - Current and best rating
  - Problems solved count
  - Leaderboard rank
- Account information display
- Score breakdown (All-time, Monthly, Weekly)

## API Integration

The frontend communicates with the backend via REST API:

### Authentication Endpoints
- `POST /auth/register` - Create new account
- `POST /auth/login` - User login
- `POST /auth/refresh` - Refresh access token
- `GET /auth/me` - Get current user info

### Codeforces Verification
- `POST /codeforces/verify/start` - Start verification process
- `POST /codeforces/verify/check` - Check verification status
- `GET /codeforces/verify/status/{user_id}` - Get verification status

### Leaderboard
- `GET /leaderboard?period=all|month|week&limit=50` - Get leaderboard

### User Comparison
- `POST /compare` - Compare two users
- `GET /compare/{handle1}/{handle2}` - Alternative GET endpoint

### Problem Suggester
- `POST /problems/suggest` - Get problem suggestions
- `GET /problems/tags` - Get available tags

## State Management

### AuthContext
Global authentication state management with:
- User information storage
- Login/Register functions
- Token management (localStorage)
- Auto-refresh on app load
- Logout with cleanup

## Styling

- **Color Scheme**:
  - Primary: `#3B82F6` (Blue)
  - Secondary: `#8B5CF6` (Purple)
  - Gray Scale: Standard Tailwind grays

- **Responsive Design**: Mobile-first approach using Tailwind breakpoints
- **Animations**: Smooth transitions and loading states
- **Dark Mode**: Optional (can be added via Tailwind config)

## Error Handling

- API errors displayed in user-friendly messages
- Loading states with spinners
- Form validation with inline error messages
- Protected routes redirect unauthenticated users to login
- Network error recovery suggestions

## Performance

- Lazy loading of routes with React Router
- Component code splitting via Vite
- API request debouncing
- Efficient state management to prevent unnecessary re-renders
- Optimized bundle size (~83KB gzipped)

## Development

### Run Development Server
```bash
npm run dev
```

### Build for Production
```bash
npm run build
```

### Preview Production Build
```bash
npm run preview
```

### Lint Code
```bash
npm run lint
```

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers

## Backend Integration

Ensure the backend is running on `http://localhost:8000`. The frontend proxies API calls via:

```
/api/* → http://localhost:8000/*
```

Configure in `vite.config.ts` if backend URL changes.

## Deployment

### Frontend Hosting Options
1. **Vercel** - Optimized for Vite projects
2. **Netlify** - Simple deployment with build commands
3. **GitHub Pages** - Free static hosting
4. **Docker** - Custom containerized deployment
5. **AWS S3 + CloudFront** - CDN distribution

### Build Before Deployment
```bash
npm run build
```

Deploy the contents of the `dist/` folder.

## Contributing

When adding new features:
1. Create feature branch
2. Follow existing component patterns
3. Update this README with new endpoints/features
4. Test all API integrations
5. Ensure responsive design

## License

Part of ACPC platform. See root project LICENSE.
