import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { useAuth } from '../contexts/AuthContext';
import { authAPI, cfVerificationAPI } from '../api/client';

export const Register: React.FC = () => {
  const { register, handleSubmit, formState: { errors }, watch } = useForm();
  const { login } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState('');
  const [step, setStep] = useState(1); // 1: registration, 2: CF verification
  const [registrationData, setRegistrationData] = useState<any>(null);
  const [verificationToken, setVerificationToken] = useState('');
  const [cfHandle, setCfHandle] = useState('');

  const password = watch('password');

  const onRegisterSubmit = async (data: any) => {
    try {
      setError('');
      setRegistrationData(data);
      setCfHandle(data.codeforces_handle);
      
      // First, register the user to get tokens
      const registerResponse = await authAPI.register(data);
      
      // Store tokens from registration
      localStorage.setItem('access_token', registerResponse.data.access_token);
      localStorage.setItem('refresh_token', registerResponse.data.refresh_token);
      
      // Now start CF verification with the new tokens (API will use them automatically)
      const verifyResponse = await cfVerificationAPI.startVerification(data.codeforces_handle);
      setVerificationToken(verifyResponse.data.verification_token);
      setStep(2);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to start verification');
    }
  };

  const onVerificationComplete = async () => {
    try {
      setError('');
      // Check verification
      const response = await cfVerificationAPI.checkVerification(verificationToken);
      
      if (response.data.is_verified) {
        // Update auth context with login
        await login(registrationData.username, registrationData.password);
        navigate('/leaderboard');
      } else {
        setError('Verification failed. Please submit the required problem.');
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Verification check failed');
    }
  };

  if (step === 2) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-primary to-secondary flex items-center justify-center p-4">
        <div className="bg-white rounded-lg shadow-xl p-8 w-full max-w-md">
          <h2 className="text-2xl font-bold mb-4 text-gray-800">Verify Codeforces Handle</h2>
          
          <div className="bg-blue-50 border-l-4 border-blue-500 p-4 mb-6 text-sm">
            <p className="font-semibold text-blue-900 mb-2">Instructions:</p>
            <ol className="list-decimal list-inside text-blue-800 space-y-1">
              <li>Go to: <a href="https://codeforces.com/problemset/problem/4/A" target="_blank" rel="noopener noreferrer" className="underline font-semibold">Problem 4A (Watermelon)</a></li>
              <li>Submit any code with a <strong>COMPILATION_ERROR</strong></li>
              <li>Click verify below</li>
            </ol>
          </div>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded mb-4">
              {error}
            </div>
          )}

          <p className="text-sm text-gray-600 mb-4">Handle: <span className="font-semibold">{cfHandle}</span></p>

          <button
            onClick={onVerificationComplete}
            className="w-full bg-gradient-to-r from-primary to-secondary text-white font-bold py-2 rounded-lg hover:opacity-90 transition mb-2"
          >
            Verify & Complete Registration
          </button>

          <button
            onClick={() => setStep(1)}
            className="w-full bg-gray-200 text-gray-800 font-bold py-2 rounded-lg hover:bg-gray-300 transition"
          >
            Back
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary to-secondary flex items-center justify-center p-4">
      <div className="bg-white rounded-lg shadow-xl p-8 w-full max-w-md">
        <h1 className="text-3xl font-bold mb-2 text-center text-gray-800">SCPC</h1>
        <p className="text-center text-gray-600 mb-8">Join the Community</p>

        <form onSubmit={handleSubmit(onRegisterSubmit)} className="space-y-4">
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded">
              {error}
            </div>
          )}

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Username</label>
            <input
              type="text"
              {...register('username', { required: 'Username is required', minLength: { value: 3, message: 'Min 3 chars' } })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
            />
            {errors.username && <p className="text-red-500 text-sm mt-1">{errors.username.message as string}</p>}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
            <input
              type="email"
              {...register('email', { required: 'Email is required', pattern: { value: /^[^\s@]+@[^\s@]+\.[^\s@]+$/, message: 'Invalid email' } })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
            />
            {errors.email && <p className="text-red-500 text-sm mt-1">{errors.email.message as string}</p>}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Codeforces Handle</label>
            <input
              type="text"
              {...register('codeforces_handle', { required: 'Codeforces handle is required' })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
            />
            {errors.codeforces_handle && <p className="text-red-500 text-sm mt-1">{errors.codeforces_handle.message as string}</p>}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
            <input
              type="password"
              {...register('password', { required: 'Password is required', minLength: { value: 8, message: 'Min 8 chars' } })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
            />
            {errors.password && <p className="text-red-500 text-sm mt-1">{errors.password.message as string}</p>}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Confirm Password</label>
            <input
              type="password"
              {...register('password_confirm', {
                required: 'Please confirm password',
                validate: (value) => value === password || 'Passwords do not match',
              })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
            />
            {errors.password_confirm && <p className="text-red-500 text-sm mt-1">{errors.password_confirm.message as string}</p>}
          </div>

          <button
            type="submit"
            className="w-full bg-gradient-to-r from-primary to-secondary text-white font-bold py-2 rounded-lg hover:opacity-90 transition"
          >
            Next: Verify Codeforces
          </button>
        </form>

        <p className="text-center text-gray-600 mt-6">
          Already have an account?{' '}
          <a href="/login" className="text-primary font-semibold hover:underline">
            Login
          </a>
        </p>
      </div>
    </div>
  );
};
