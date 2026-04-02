import React, { useState, useEffect } from 'react';
import { useForm, Controller } from 'react-hook-form';
import { problemsAPI } from '../api/client';
import { useAuth } from '../contexts/AuthContext';

interface Problem {
  codeforces_id: string;
  title: string;
  difficulty?: number;
  tags: string[];
  rating?: number;
}

interface SuggestionResult {
  problems: Problem[];
  user_rating: number;
  suggested_rating: number;
}

export const Problems: React.FC = () => {
  const { user } = useAuth();
  const { register, handleSubmit, control, formState: { errors }, reset } = useForm({
    defaultValues: {
      rating: undefined,
      count: 5,
      tags: []
    }
  });
  
  const [result, setResult] = useState<SuggestionResult | null>(null);
  const [allTags, setAllTags] = useState<string[]>([]);
  const [selectedTags, setSelectedTags] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchTags();
  }, []);

  const fetchTags = async () => {
    try {
      const response = await problemsAPI.getTags();
      setAllTags(response.data.tags || []);
    } catch (err) {
      console.error('Failed to fetch tags:', err);
    }
  };

  const onSubmit = async (data: any) => {
    try {
      setError('');
      setLoading(true);
      const response = await problemsAPI.suggestProblems({
        rating: data.rating ? parseInt(data.rating) : undefined,
        tags: selectedTags.length > 0 ? selectedTags : undefined,
        count: parseInt(data.count)
      });
      setResult(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch suggestions.');
    } finally {
      setLoading(false);
    }
  };

  const toggleTag = (tag: string) => {
    setSelectedTags(prev =>
      prev.includes(tag) ? prev.filter(t => t !== tag) : [...prev, tag]
    );
  };

  const getDifficultyColor = (difficulty?: number): string => {
    if (!difficulty) return 'text-gray-500';
    if (difficulty < 1000) return 'text-green-600';
    if (difficulty < 1500) return 'text-blue-600';
    if (difficulty < 2000) return 'text-purple-600';
    if (difficulty < 2500) return 'text-red-600';
    return 'text-red-800';
  };

  const getDifficultyLabel = (difficulty?: number): string => {
    if (!difficulty) return 'N/A';
    if (difficulty < 1000) return 'Easy';
    if (difficulty < 1500) return 'Normal';
    if (difficulty < 2000) return 'Hard';
    if (difficulty < 2500) return 'Very Hard';
    return 'Extreme';
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-4xl font-bold text-gray-900">Problem Suggester</h1>
        <p className="text-gray-600 mt-2">Get personalized problem recommendations based on your rating</p>
      </div>

      {/* Input Form */}
      <div className="bg-white rounded-lg shadow p-6 space-y-6">
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          {/* Rating Input */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Target Rating (Optional)</label>
            <div className="flex gap-4">
              <input
                type="number"
                {...register('rating')}
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                placeholder="Default: Your max rating + 200"
                step="100"
                min="0"
              />
              <div className="text-sm text-gray-600 flex items-center">
                {user?.codeforces_handle && <p>Your handle: <span className="font-semibold">{user.codeforces_handle}</span></p>}
              </div>
            </div>
            {errors.rating && <p className="text-red-500 text-sm mt-1">{errors.rating.message as string}</p>}
          </div>

          {/* Problem Count */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Number of Problems</label>
            <select
              {...register('count')}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
            >
              {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(n => (
                <option key={n} value={n}>{n}</option>
              ))}
            </select>
          </div>

          {/* Tags */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-3">Filter by Tags (Optional)</label>
            <div className="flex flex-wrap gap-2">
              {allTags.slice(0, 15).map(tag => (
                <button
                  key={tag}
                  type="button"
                  onClick={() => toggleTag(tag)}
                  className={`px-4 py-2 rounded-full text-sm font-medium transition ${
                    selectedTags.includes(tag)
                      ? 'bg-gradient-to-r from-primary to-secondary text-white'
                      : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                  }`}
                >
                  {tag}
                </button>
              ))}
            </div>
            {selectedTags.length > 0 && (
              <p className="text-sm text-gray-600 mt-2">
                Selected: {selectedTags.join(', ')}
              </p>
            )}
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-gradient-to-r from-primary to-secondary text-white font-bold py-3 rounded-lg hover:opacity-90 transition disabled:opacity-50"
          >
            {loading ? 'Finding Problems...' : 'Get Suggestions'}
          </button>
        </form>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded">
            {error}
          </div>
        )}
      </div>

      {/* Results */}
      {result && (
        <div className="space-y-6">
          <div className="bg-gradient-to-r from-primary/10 to-secondary/10 rounded-lg p-6 border border-primary/20">
            <p className="text-gray-700">
              Suggested Rating Range: <span className="font-bold text-primary">{result.suggested_rating - 100} - {result.suggested_rating + 100}</span>
            </p>
          </div>

          {result.problems.length === 0 ? (
            <div className="bg-yellow-50 border border-yellow-200 text-yellow-800 px-4 py-3 rounded">
              No problems found with the selected criteria. Try adjusting your filters.
            </div>
          ) : (
            <div className="bg-white rounded-lg shadow overflow-hidden">
              <table className="w-full">
                <thead className="bg-gray-50 border-b border-gray-200">
                  <tr>
                    <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Problem</th>
                    <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Difficulty</th>
                    <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Tags</th>
                    <th className="px-6 py-3 text-center text-sm font-semibold text-gray-900">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {result.problems.map((problem, idx) => (
                    <tr key={idx} className="hover:bg-gray-50 transition">
                      <td className="px-6 py-4">
                        <div>
                          <p className="text-sm font-medium text-gray-900">{problem.title}</p>
                          <p className="text-xs text-gray-500">{problem.codeforces_id}</p>
                        </div>
                      </td>
                      <td className="px-6 py-4">
                        <div className="text-center">
                          {problem.rating && (
                            <>
                              <p className={`font-bold ${getDifficultyColor(problem.rating)}`}>
                                {problem.rating}
                              </p>
                              <p className="text-xs text-gray-600">
                                {getDifficultyLabel(problem.rating)}
                              </p>
                            </>
                          )}
                        </div>
                      </td>
                      <td className="px-6 py-4">
                        <div className="flex flex-wrap gap-1">
                          {problem.tags && problem.tags.slice(0, 3).map((tag, idx) => (
                            <span
                              key={idx}
                              className="inline-block bg-gray-200 text-gray-800 text-xs px-2 py-1 rounded"
                            >
                              {tag}
                            </span>
                          ))}
                          {problem.tags && problem.tags.length > 3 && (
                            <span className="text-xs text-gray-500">+{problem.tags.length - 3}</span>
                          )}
                        </div>
                      </td>
                      <td className="px-6 py-4 text-center">
                        <a
                          href={`https://codeforces.com/problemset/problem/${problem.codeforces_id}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-block bg-primary text-white px-4 py-2 rounded text-sm font-medium hover:opacity-90 transition"
                        >
                          View
                        </a>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
