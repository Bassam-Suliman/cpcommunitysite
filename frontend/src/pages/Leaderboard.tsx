import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { leaderboardAPI } from '../api/client';
import { useAuth } from '../contexts/AuthContext';

interface LeaderboardUser {
  id: number;
  username: string;
  codeforces_handle: string;
  rank?: number;
  score: number;
  month_score: number;
  week_score: number;
  user_stats?: {
    best_rating: number;
  };
}

export const Leaderboard: React.FC = () => {
  const [users, setUsers] = useState<LeaderboardUser[]>([]);
  const [loading, setLoading] = useState(true);
  const [period, setPeriod] = useState('all');
  const [sortBy, setSortBy] = useState('score');
  const { user: currentUser } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    const fetchLeaderboard = async () => {
      try {
        setLoading(true);
        const response = await leaderboardAPI.getLeaderboard(period, 100);
        let sortedUsers = response.data.map((u: any, idx: number) => ({
          ...u,
          rank: idx + 1,
        }));

        // Sort by selected column
        if (sortBy === 'rating') {
          sortedUsers.sort((a, b) => (b.user_stats?.best_rating || 0) - (a.user_stats?.best_rating || 0));
        } else if (sortBy === 'month_score') {
          sortedUsers.sort((a, b) => b.month_score - a.month_score);
        } else if (sortBy === 'week_score') {
          sortedUsers.sort((a, b) => b.week_score - a.week_score);
        } else {
          // Default: sort by all-time score
          sortedUsers.sort((a, b) => b.score - a.score);
        }

        // Recalculate ranks after sorting
        sortedUsers = sortedUsers.map((u, idx) => ({ ...u, rank: idx + 1 }));
        setUsers(sortedUsers);
      } catch (error) {
        console.error('Failed to fetch leaderboard', error);
      } finally {
        setLoading(false);
      }
    };

    fetchLeaderboard();
  }, [period, sortBy]);

  const getScoreByPeriod = (user: LeaderboardUser) => {
    if (period === 'week') return user.week_score;
    if (period === 'month') return user.month_score;
    return user.score;
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-4xl font-bold text-gray-900">Leaderboard</h1>
        <p className="text-gray-600 mt-2">Top competitive programmers in the community</p>
      </div>

      {/* Period Selector */}
      <div className="space-y-4">
        <div className="flex gap-3">
          {['all', 'month', 'week'].map((p) => (
            <button
              key={p}
              onClick={() => setPeriod(p)}
              className={`px-6 py-2 rounded-lg font-semibold transition ${
                period === p
                  ? 'bg-gradient-to-r from-primary to-secondary text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {p === 'all' ? 'All Time' : p === 'month' ? 'This Month' : 'This Week'}
            </button>
          ))}
        </div>

        {/* Sort Selector */}
        <div className="flex items-center gap-3">
          <label className="text-sm font-semibold text-gray-700">Sort by:</label>
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="px-4 py-2 border border-gray-300 rounded-lg bg-white text-gray-900 font-medium hover:border-gray-400 transition"
          >
            <option value="score">All-Time Score</option>
            <option value="month_score">Monthly Score</option>
            <option value="week_score">Weekly Score</option>
            <option value="rating">Max Rating (Codeforces)</option>
          </select>
        </div>
      </div>

      {/* Leaderboard Table */}
      {loading ? (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
        </div>
      ) : (
        <div className="bg-white rounded-lg shadow overflow-hidden">
          <table className="min-w-full">
            <thead className="bg-gradient-to-r from-primary to-secondary text-white">
              <tr>
                <th className="px-6 py-4 text-left font-semibold">Rank</th>
                <th className="px-6 py-4 text-left font-semibold">Username</th>
                <th className="px-6 py-4 text-left font-semibold">Codeforces Handle</th>
                <th className="px-6 py-4 text-right font-semibold">Max Rating</th>
                <th className="px-6 py-4 text-right font-semibold">Score</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {users.map((u) => (
                <tr
                  key={u.id}
                  className={`hover:bg-gray-50 transition ${
                    currentUser?.id === u.id ? 'bg-blue-50' : ''
                  }`}
                >
                  <td className="px-6 py-4">
                    <span className="inline-flex items-center justify-center h-8 w-8 rounded-full bg-gradient-to-r from-primary to-secondary text-white font-bold text-sm">
                      {u.rank}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <button
                      onClick={() => navigate(`/user/${u.username}`)}
                      className="font-semibold text-primary hover:underline cursor-pointer"
                    >
                      {u.username}
                    </button>
                  </td>
                  <td className="px-6 py-4 text-gray-700">{u.codeforces_handle}</td>
                  <td className="px-6 py-4 text-right">
                    <span className="font-bold text-lg text-purple-600">{u.user_stats?.best_rating || '-'}</span>
                  </td>
                  <td className="px-6 py-4 text-right">
                    <span className="font-bold text-lg text-primary">{getScoreByPeriod(u).toFixed(2)}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {users.length === 0 && (
            <div className="text-center py-12 text-gray-500">No users found</div>
          )}
        </div>
      )}
    </div>
  );
};
