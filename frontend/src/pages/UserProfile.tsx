import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { leaderboardAPI } from '../api/client';

interface UserStats {
  username: string;
  email: string;
  codeforces_handle: string;
  score: number;
  month_score: number;
  week_score: number;
}

export const UserProfile: React.FC = () => {
  const { username } = useParams<{ username: string }>();
  const navigate = useNavigate();
  const [stats, setStats] = useState<UserStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [leaderboardRank, setLeaderboardRank] = useState<number | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchUserStats();
  }, [username]);

  const fetchUserStats = async () => {
    if (!username) {
      setError('Username not provided');
      setLoading(false);
      return;
    }

    try {
      setError('');
      // Fetch leaderboard to find user and their rank
      const response = await leaderboardAPI.getLeaderboard('all', 500);
      const user = response.data.find((u: any) => u.username === username);

      if (!user) {
        setError('User not found');
        setLoading(false);
        return;
      }

      const userRank = response.data.findIndex((u: any) => u.username === username) + 1;
      setLeaderboardRank(userRank || null);

      setStats({
        username: user.username || '',
        email: user.email || '',
        codeforces_handle: user.codeforces_handle || '',
        score: user.score || 0,
        month_score: user.month_score || 0,
        week_score: user.week_score || 0,
      });
    } catch (err) {
      console.error('Failed to fetch user stats:', err);
      setError('Failed to load user profile');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="space-y-6">
        <button
          onClick={() => navigate('/leaderboard')}
          className="text-primary hover:underline font-semibold"
        >
          ← Back to Leaderboard
        </button>
        <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded">
          {error}
        </div>
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="space-y-6">
        <button
          onClick={() => navigate('/leaderboard')}
          className="text-primary hover:underline font-semibold"
        >
          ← Back to Leaderboard
        </button>
        <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded">
          Failed to load profile information.
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <button
        onClick={() => navigate('/leaderboard')}
        className="text-primary hover:underline font-semibold"
      >
        ← Back to Leaderboard
      </button>

      <div>
        <h1 className="text-4xl font-bold text-gray-900">{stats.username}'s Profile</h1>
        <p className="text-gray-600 mt-2">View detailed statistics and ranking</p>
      </div>

      {/* Header Card */}
      <div className="bg-gradient-to-r from-primary to-secondary rounded-lg shadow p-8 text-white">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-3xl font-bold">{stats.username}</h2>
            <p className="text-white/80 mt-1">Codeforces: {stats.codeforces_handle}</p>
          </div>
          {leaderboardRank && (
            <div className="text-right">
              <div className="text-5xl font-bold">#{leaderboardRank}</div>
              <p className="text-white/80">Leaderboard Rank</p>
            </div>
          )}
        </div>
      </div>

      {/* Contact Information */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-4">Account Information</h3>
          <div className="space-y-3">
            <div>
              <p className="text-gray-600 text-sm">Username</p>
              <p className="font-semibold text-gray-900">{stats.username}</p>
            </div>
            <div>
              <p className="text-gray-600 text-sm">Email</p>
              <p className="font-semibold text-gray-900">{stats.email}</p>
            </div>
            <div>
              <p className="text-gray-600 text-sm">Codeforces Handle</p>
              <a
                href={`https://codeforces.com/profile/${stats.codeforces_handle}`}
                target="_blank"
                rel="noopener noreferrer"
                className="font-semibold text-primary hover:underline"
              >
                {stats.codeforces_handle}
              </a>
            </div>
          </div>
        </div>
      </div>

      {/* Leaderboard Scores */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-4">All-Time Score</h3>
          <p className="text-4xl font-bold text-primary">{stats.score.toFixed(2)}</p>
          <p className="text-gray-600 text-sm mt-2">Total leaderboard points</p>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-4">Monthly Score</h3>
          <p className="text-4xl font-bold text-blue-600">{stats.month_score.toFixed(2)}</p>
          <p className="text-gray-600 text-sm mt-2">This month</p>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-4">Weekly Score</h3>
          <p className="text-4xl font-bold text-green-600">{stats.week_score.toFixed(2)}</p>
          <p className="text-gray-600 text-sm mt-2">This week</p>
        </div>
      </div>

      {/* Actions */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-bold text-gray-900 mb-4">Quick Actions</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <a
            href={`/compare?user=${stats.username}`}
            className="block p-4 border-2 border-secondary text-secondary rounded-lg hover:bg-secondary hover:text-white transition font-semibold text-center"
          >
            Compare with This User
          </a>
          <button
            onClick={() => navigate('/leaderboard')}
            className="block p-4 border-2 border-primary text-primary rounded-lg hover:bg-primary hover:text-white transition font-semibold"
          >
            View Leaderboard
          </button>
        </div>
      </div>
    </div>
  );
};
