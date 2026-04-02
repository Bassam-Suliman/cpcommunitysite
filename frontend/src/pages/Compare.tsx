import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { comparisonAPI } from '../api/client';

interface ComparisonResult {
  user1: {
    handle: string;
    current_rating: number;
    max_rating: number;
    rank: string;
    max_rank: string;
  };
  user2: {
    handle: string;
    current_rating: number;
    max_rating: number;
    rank: string;
    max_rank: string;
  };
  contest_comparison: {
    common_contests: number;
    user1_wins: number;
    user2_wins: number;
  };
  rating_distribution_graph: string;
  rating_progression_graph: string;
}

export const Compare: React.FC = () => {
  const { register, handleSubmit, formState: { errors } } = useForm();
  const [result, setResult] = useState<ComparisonResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const onSubmit = async (data: any) => {
    try {
      setError('');
      setLoading(true);
      const response = await comparisonAPI.compareUsers(data.handle1, data.handle2);
      setResult(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Comparison failed. Check the handles.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-4xl font-bold text-gray-900">Compare Users</h1>
        <p className="text-gray-600 mt-2">Compare ratings, contests, and problem-solving progress</p>
      </div>

      {/* Input Form */}
      <div className="bg-white rounded-lg shadow p-6">
        <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">First Handle</label>
            <input
              type="text"
              {...register('handle1', { required: 'Handle is required' })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              placeholder="e.g., tourist"
            />
            {errors.handle1 && <p className="text-red-500 text-sm mt-1">{errors.handle1.message as string}</p>}
          </div>

          <div className="flex items-end">
            <div className="text-center text-gray-500 font-bold">VS</div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Second Handle</label>
            <input
              type="text"
              {...register('handle2', { required: 'Handle is required' })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              placeholder="e.g., Um_nik"
            />
            {errors.handle2 && <p className="text-red-500 text-sm mt-1">{errors.handle2.message as string}</p>}
          </div>

          <button
            type="submit"
            disabled={loading}
            className="md:col-span-3 bg-gradient-to-r from-primary to-secondary text-white font-bold py-2 rounded-lg hover:opacity-90 transition disabled:opacity-50"
          >
            {loading ? 'Comparing...' : 'Compare'}
          </button>
        </form>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded mt-4">
            {error}
          </div>
        )}
      </div>

      {/* Results */}
      {result && (
        <div className="space-y-6">
          {/* Ratings Comparison */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-xl font-bold text-gray-900 mb-4">{result.user1.handle}</h3>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-gray-600">Current Rating:</span>
                  <span className="font-semibold text-primary">{result.user1.current_rating}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Max Rating:</span>
                  <span className="font-semibold text-primary">{result.user1.max_rating}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Current Rank:</span>
                  <span className="font-semibold">{result.user1.rank}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Max Rank:</span>
                  <span className="font-semibold">{result.user1.max_rank}</span>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-xl font-bold text-gray-900 mb-4">{result.user2.handle}</h3>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-gray-600">Current Rating:</span>
                  <span className="font-semibold text-primary">{result.user2.current_rating}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Max Rating:</span>
                  <span className="font-semibold text-primary">{result.user2.max_rating}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Current Rank:</span>
                  <span className="font-semibold">{result.user2.rank}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Max Rank:</span>
                  <span className="font-semibold">{result.user2.max_rank}</span>
                </div>
              </div>
            </div>
          </div>

          {/* Contest Comparison */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-xl font-bold text-gray-900 mb-4">Contest Comparison</h3>
            <div className="grid grid-cols-3 gap-4">
              <div className="text-center">
                <div className="text-3xl font-bold text-primary">{result.contest_comparison.common_contests}</div>
                <p className="text-gray-600 text-sm mt-1">Common Contests</p>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-green-600">{result.contest_comparison.user1_wins}</div>
                <p className="text-gray-600 text-sm mt-1">{result.user1.handle} Wins</p>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-blue-600">{result.contest_comparison.user2_wins}</div>
                <p className="text-gray-600 text-sm mt-1">{result.user2.handle} Wins</p>
              </div>
            </div>
          </div>

          {/* Graphs */}
          {result.rating_distribution_graph && (
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-xl font-bold text-gray-900 mb-4">Problem Distribution by Rating</h3>
              <img src={result.rating_distribution_graph} alt="Rating Distribution" className="w-full" />
            </div>
          )}

          {result.rating_progression_graph && (
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-xl font-bold text-gray-900 mb-4">Rating Progression</h3>
              <img src={result.rating_progression_graph} alt="Rating Progression" className="w-full" />
            </div>
          )}
        </div>
      )}
    </div>
  );
};
