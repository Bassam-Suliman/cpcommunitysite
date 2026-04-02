import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { useAuth } from '../contexts/AuthContext';
import { leaderboardAPI, authAPI } from '../api/client';

interface UserStats {
  username: string;
  email: string;
  codeforces_handle: string;
  score: number;
  month_score: number;
  week_score: number;
  current_rating: number;
  best_rating: number;
  problems_solved: number;
}

export const Profile: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const { register, handleSubmit, formState: { errors }, watch, reset } = useForm();
  const [stats, setStats] = useState<UserStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [leaderboardRank, setLeaderboardRank] = useState<number | null>(null);
  const [isEditing, setIsEditing] = useState(false);
  const [editError, setEditError] = useState('');
  const [editSuccess, setEditSuccess] = useState('');
  const [deleteConfirm, setDeleteConfirm] = useState(false);
  const [needsVerification, setNeedsVerification] = useState(false);
  const { logout } = useAuth();

  useEffect(() => {
    fetchUserStats();
  }, [user]);

  const fetchUserStats = async () => {
    if (!user?.codeforces_handle) {
      setLoading(false);
      return;
    }

    try {
      // Fetch leaderboard to find user rank
      const response = await leaderboardAPI.getLeaderboard('all', 500);
      const userRank = response.data.findIndex((u: any) => u.username === user.username) + 1;
      setLeaderboardRank(userRank || null);

      // Use user data from auth context
      setStats({
        username: user.username || '',
        email: user.email || '',
        codeforces_handle: user.codeforces_handle || '',
        score: user.score || 0,
        month_score: user.month_score || 0,
        week_score: user.week_score || 0,
        current_rating: user.user_stats?.current_rating || 0,
        best_rating: user.user_stats?.best_rating || 0,
        problems_solved: user.user_stats?.total_problems_solved || 0,
      });
    } catch (err) {
      console.error('Failed to fetch user stats:', err);
    } finally {
      setLoading(false);
    }
  };

  const onEditSubmit = async (data: any) => {
    try {
      setEditError('');
      setEditSuccess('');
      
      // current_password is always required
      if (!data.current_password) {
        setEditError('Current password is required');
        return;
      }
      
      const updateData: any = {
        current_password: data.current_password
      };
      
      // Track if handle changed
      const handleChanged = data.codeforces_handle && data.codeforces_handle !== user?.codeforces_handle;
      
      // Only include fields that were changed
      if (data.email && data.email !== user?.email) updateData.email = data.email;
      if (data.password) updateData.password = data.password;
      if (handleChanged) {
        updateData.codeforces_handle = data.codeforces_handle;
      }
      
      if (Object.keys(updateData).length === 1 && updateData.current_password) {
        setEditError('No changes to save');
        return;
      }
      
      await authAPI.updateProfile(updateData);
      
      // If handle changed, show verification prompt
      if (handleChanged) {
        setEditSuccess('Profile updated! Your new handle is pending verification.');
        setNeedsVerification(true);
        setIsEditing(false);
      } else {
        setEditSuccess('Profile updated successfully!');
        setTimeout(() => {
          window.location.reload();
        }, 1000);
      }
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || 'Failed to update profile';
      setEditError(errorMsg);
    }
  };

  const onDeleteProfile = async () => {
    try {
      await authAPI.deleteProfile();
      logout();
      navigate('/login');
    } catch (err: any) {
      alert('Failed to delete profile: ' + (err.response?.data?.detail || 'Unknown error'));
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded">
        Failed to load profile information.
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-4xl font-bold text-gray-900">My Profile</h1>
        <p className="text-gray-600 mt-2">View your statistics and progress</p>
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

        {/* Rating Information */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-4">Rating Summary</h3>
          <div className="space-y-3">
            <div className="flex justify-between items-center border-b pb-3">
              <span className="text-gray-600">Current Rating</span>
              <span className="text-2xl font-bold text-primary">{stats.current_rating}</span>
            </div>
            <div className="flex justify-between items-center border-b pb-3">
              <span className="text-gray-600">Best Rating</span>
              <span className="text-2xl font-bold text-green-600">{stats.best_rating}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Problems Solved</span>
              <span className="text-2xl font-bold text-blue-600">{stats.problems_solved}</span>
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
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <a
            href="/leaderboard"
            className="block p-4 border-2 border-primary text-primary rounded-lg hover:bg-primary hover:text-white transition font-semibold text-center"
          >
            View Leaderboard
          </a>
          <a
            href="/compare"
            className="block p-4 border-2 border-secondary text-secondary rounded-lg hover:bg-secondary hover:text-white transition font-semibold text-center"
          >
            Compare with Others
          </a>
          <button
            onClick={() => {
              setIsEditing(true);
              reset({
                current_password: '',
                email: user?.email || '',
                codeforces_handle: user?.codeforces_handle || '',
                password: '',
              });
            }}
            className="block p-4 border-2 border-blue-500 text-blue-500 rounded-lg hover:bg-blue-500 hover:text-white transition font-semibold"
          >
            Edit Profile
          </button>
          <button
            onClick={() => setDeleteConfirm(true)}
            className="block p-4 border-2 border-red-500 text-red-500 rounded-lg hover:bg-red-500 hover:text-white transition font-semibold"
          >
            Delete Account
          </button>
        </div>
      </div>

      {/* Edit Profile Modal */}
      {isEditing && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg shadow-xl p-8 w-full max-w-md">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Edit Profile</h2>

            {editError && (
              <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded mb-4">
                {editError}
              </div>
            )}

            {editSuccess && (
              <div className="bg-green-50 border border-green-200 text-green-800 px-4 py-3 rounded mb-4">
                {editSuccess}
              </div>
            )}

            <form onSubmit={handleSubmit(onEditSubmit)} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Current Password *</label>
                <input
                  type="password"
                  {...register('current_password', {
                    required: 'Current password is required'
                  })}
                  placeholder="Enter your current password"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                />
                {errors.current_password && (
                  <p className="text-red-500 text-sm mt-1">{errors.current_password.message as string}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                <input
                  type="email"
                  {...register('email')}
                  placeholder={user?.email}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">New Password</label>
                <input
                  type="password"
                  {...register('password')}
                  placeholder="Leave blank to keep current password"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                />
                {errors.password && (
                  <p className="text-red-500 text-sm mt-1">{errors.password.message as string}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Codeforces Handle</label>
                <input
                  type="text"
                  {...register('codeforces_handle')}
                  placeholder={user?.codeforces_handle}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                />
                {editSuccess && user?.codeforces_handle && (
                  <p className="text-blue-500 text-sm mt-1">Handle will need to be re-verified after change</p>
                )}
              </div>

              <div className="flex gap-3 pt-4">
                <button
                  type="submit"
                  className="flex-1 bg-gradient-to-r from-primary to-secondary text-white font-bold py-2 rounded-lg hover:opacity-90 transition"
                >
                  Save Changes
                </button>
                <button
                  type="button"
                  onClick={() => setIsEditing(false)}
                  className="flex-1 bg-gray-200 text-gray-800 font-bold py-2 rounded-lg hover:bg-gray-300 transition"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Handle Verification Modal */}
      {needsVerification && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg shadow-xl p-8 w-full max-w-md">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">Verify New Handle</h2>
            
            <div className="bg-amber-50 border border-amber-200 p-4 rounded-lg mb-4">
              <p className="text-gray-700 mb-3">
                Your Codeforces handle has been updated but needs verification before it becomes active.
              </p>
              <p className="text-sm text-gray-600 mb-4">
                Click the button below to verify your new handle.
              </p>
            </div>

            {editSuccess && (
              <div className="bg-green-50 border border-green-200 text-green-800 px-4 py-3 rounded mb-4">
                {editSuccess}
              </div>
            )}

            <div className="flex gap-3">
              <button
                onClick={() => {
                  navigate('/profile/verify');
                }}
                className="flex-1 bg-gradient-to-r from-primary to-secondary text-white font-bold py-2 rounded-lg hover:opacity-90 transition"
              >
                Verify Handle
              </button>
              <button
                onClick={() => setNeedsVerification(false)}
                className="flex-1 bg-gray-200 text-gray-800 font-bold py-2 rounded-lg hover:bg-gray-300 transition"
              >
                Later
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      {deleteConfirm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg shadow-xl p-8 w-full max-w-md">
            <h2 className="text-2xl font-bold text-red-600 mb-4">Delete Account</h2>
            <p className="text-gray-700 mb-6">
              Are you sure you want to delete your account? This action cannot be undone.
            </p>
            <div className="flex gap-3">
              <button
                onClick={onDeleteProfile}
                className="flex-1 bg-red-500 text-white font-bold py-2 rounded-lg hover:bg-red-600 transition"
              >
                Delete Account
              </button>
              <button
                onClick={() => setDeleteConfirm(false)}
                className="flex-1 bg-gray-200 text-gray-800 font-bold py-2 rounded-lg hover:bg-gray-300 transition"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
