import { useState } from 'react';
import { api } from '../api/client';
import { setAuth } from '../store/auth';

export default function LoginPage({ onSuccess }) {
  const [mode, setMode] = useState('user');
  const [userId, setUserId] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const data =
        mode === 'admin'
          ? await api.adminLogin(password)
          : await api.login(userId.trim(), password);
      setAuth(data);
      onSuccess({ user_id: data.user_id, is_admin: Boolean(data.is_admin) });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <div className="tabs">
        <button
          type="button"
          className={`tab ${mode === 'user' ? 'active' : ''}`}
          onClick={() => { setMode('user'); setPassword(''); setError(''); }}
        >
          User
        </button>
        <button
          type="button"
          className={`tab ${mode === 'admin' ? 'active' : ''}`}
          onClick={() => { setMode('admin'); setPassword(''); setError(''); }}
        >
          Admin
        </button>
      </div>

      {error && <div className="error-box">{error}</div>}

      <form onSubmit={handleSubmit}>
        {mode === 'user' && (
          <div className="form-group">
            <label htmlFor="userId">User ID</label>
            <input
              id="userId"
              type="text"
              value={userId}
              onChange={(e) => setUserId(e.target.value)}
              required
              autoComplete="username"
            />
          </div>
        )}

        <div className="form-group">
          <label htmlFor="password">
            {mode === 'admin' ? 'Time Code (HHMM)' : 'Password'}
          </label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            maxLength={mode === 'admin' ? 4 : 128}
            required
            autoComplete={mode === 'admin' ? 'off' : 'current-password'}
          />
        </div>

        <button type="submit" disabled={loading}>
          {loading ? 'Signing in...' : 'Sign in'}
        </button>
      </form>
    </div>
  );
}
