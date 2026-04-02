import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { cfVerificationAPI } from '../api/client';

export const ProfileVerify: React.FC = () => {
  const navigate = useNavigate();
  const [error, setError] = useState('');
  const [verificationToken, setVerificationToken] = useState('');
  const [loading, setLoading] = useState(false);
  const [isVerifying, setIsVerifying] = useState(false);

  // Initialize verification on mount
  useEffect(() => {
    initVerification();
  }, []);

  const initVerification = async () => {
    const params = new URLSearchParams(window.location.search);
    const token = params.get('token');
    
    if (token) {
      setVerificationToken(token);
      return;
    }
    
    const storedToken = sessionStorage.getItem('profile_verification_token');
    if (storedToken) {
      setVerificationToken(storedToken);
      return;
    }
    
    // Auto-start verification if coming from profile edit
    await startVerificationProcess();
  };

  const startVerificationProcess = async () => {
    try {
      setError('');
      setLoading(true);
      const response = await cfVerificationAPI.startVerification('dummy');
      const token = response.data.verification_token;
      setVerificationToken(token);
      sessionStorage.setItem('profile_verification_token', token);
    } catch (err: any) {
      console.error('Start verification error:', err);
      setError(err.response?.data?.detail || 'Failed to start verification');
    } finally {
      setLoading(false);
    }
  };

  const handleStartVerification = async () => {
    await startVerificationProcess();
  };

  const handleVerifySubmission = async () => {
    if (!verificationToken) {
      setError('No verification token found');
      return;
    }

    try {
      setError('');
      setIsVerifying(true);
      console.log('Checking verification with token:', verificationToken);
      
      // Wait a moment for Codeforces API to index the submission
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      // Check verification
      const response = await cfVerificationAPI.checkVerification(verificationToken);
      console.log('Verification response:', response.data);

      if (response.data.is_verified) {
        // Clear token from session
        sessionStorage.removeItem('profile_verification_token');
        // Go back to profile
        setTimeout(() => {
          window.location.href = '/profile';
        }, 1000);
      } else {
        setError('Verification failed. Please ensure you submitted a COMPILATION_ERROR to problem 4A.');
      }
    } catch (err: any) {
      console.error('Verification check error:', err);
      setError(err.response?.data?.detail || 'Verification check failed');
    } finally {
      setIsVerifying(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary to-secondary flex items-center justify-center p-4">
      <div className="bg-white rounded-lg shadow-xl p-8 w-full max-w-md">
        <h2 className="text-2xl font-bold mb-6 text-gray-800">Verify Codeforces Handle</h2>

        <div className="bg-blue-50 border-l-4 border-blue-500 p-4 mb-6 text-sm">
          <p className="font-semibold text-blue-900 mb-3">Instructions:</p>
          <ol className="list-decimal list-inside text-blue-800 space-y-2">
            <li>Go to: <a href="https://codeforces.com/problemset/problem/4/A" target="_blank" rel="noopener noreferrer" className="underline font-semibold hover:text-blue-600">Problem 4A</a></li>
            <li>Submit code with <strong>COMPILATION_ERROR</strong></li>
            <li>Wait for submission to register</li>
            <li>Click "Verify" below</li>
          </ol>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded mb-4">
            {error}
          </div>
        )}

        {loading && !verificationToken && (
          <div className="text-center py-4">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary mx-auto mb-2"></div>
            <p className="text-gray-600">Generating verification token...</p>
          </div>
        )}

        {!verificationToken && !loading ? (
          <button
            onClick={handleStartVerification}
            disabled={loading}
            className="w-full bg-gradient-to-r from-primary to-secondary text-white font-bold py-2 rounded-lg hover:opacity-90 transition disabled:opacity-50 mb-2"
          >
            Start Verification
          </button>
        ) : verificationToken ? (
          <>
            <div className="bg-gray-50 border border-gray-200 p-3 rounded mb-4">
              <p className="text-xs text-gray-500 mb-1">Token:</p>
              <p className="text-sm font-mono text-gray-700 truncate">{verificationToken.slice(0, 15)}...</p>
            </div>

            <button
              onClick={handleVerifySubmission}
              disabled={isVerifying}
              className="w-full bg-gradient-to-r from-green-500 to-green-600 text-white font-bold py-2 rounded-lg hover:opacity-90 transition disabled:opacity-50 mb-2"
            >
              {isVerifying ? 'Verifying...' : 'Verify Submission'}
            </button>

            <button
              onClick={() => {
                setVerificationToken('');
                sessionStorage.removeItem('profile_verification_token');
                setError('');
              }}
              className="w-full bg-gray-200 text-gray-800 font-bold py-2 rounded-lg hover:bg-gray-300 transition"
            >
              Reset
            </button>
          </>
        ) : null}

        <button
          onClick={() => navigate('/profile')}
          className="w-full bg-gray-100 text-gray-700 font-semibold py-2 rounded-lg hover:bg-gray-200 transition mt-3"
        >
          Back to Profile
        </button>
      </div>
    </div>
  );
};
