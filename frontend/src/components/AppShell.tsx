import React from 'react';
import { Navbar } from './Navbar';

interface AppShellProps {
  children: React.ReactNode;
}

export const AppShell: React.FC<AppShellProps> = ({ children }) => {
  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="container mx-auto px-4 py-8">
        {children}
      </main>
      <footer className="bg-gray-900 text-white py-12 mt-16">
        <div className="container mx-auto px-4">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
            <div>
              <h4 className="font-bold mb-4">ACPC</h4>
              <p className="text-gray-400 text-sm">
                Syrian Competitive Programming Community - Track, Compare, and Improve
              </p>
            </div>
            <div>
              <h4 className="font-bold mb-4">Features</h4>
              <ul className="space-y-2 text-sm text-gray-400">
                <li><a href="/leaderboard" className="hover:text-white transition">Leaderboard</a></li>
                <li><a href="/compare" className="hover:text-white transition">Compare Users</a></li>
                <li><a href="/problems" className="hover:text-white transition">Problem Suggester</a></li>
              </ul>
            </div>
            <div>
              <h4 className="font-bold mb-4">Resources</h4>
              <ul className="space-y-2 text-sm text-gray-400">
                <li><a href="https://codeforces.com" target="_blank" rel="noopener noreferrer" className="hover:text-white transition">Codeforces</a></li>
                <li><a href="https://codeforces.com/api/help" target="_blank" rel="noopener noreferrer" className="hover:text-white transition">API Docs</a></li>
              </ul>
            </div>
            <div>
              <h4 className="font-bold mb-4">Community</h4>
              <ul className="space-y-2 text-sm text-gray-400">
                <li><a href="#" className="hover:text-white transition">Discord</a></li>
                <li><a href="#" className="hover:text-white transition">Telegram</a></li>
              </ul>
            </div>
          </div>
          <div className="border-t border-gray-800 pt-8 text-center text-gray-400 text-sm">
            <p>&copy; 2025 ACPC - Syrian Competitive Programming Community. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  );
};
