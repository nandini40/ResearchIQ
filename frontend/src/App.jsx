import { useState } from 'react';
import { clearAuth, getUser } from './store/auth';
import LoginPage from './pages/LoginPage';
import DashboardPage from './pages/DashboardPage';
import AdminPage from './pages/AdminPage';

export default function App() {
  const [user, setUser] = useState(getUser);

  function handleLogout() {
    clearAuth();
    setUser(null);
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <span className="topbar-title">ResearchIQ</span>
        {user && (
          <div className="topbar-actions">
            <span>{user.user_id}</span>
            <button type="button" className="secondary" onClick={handleLogout}>
              Sign out
            </button>
          </div>
        )}
      </header>

      {!user ? (
        <LoginPage onSuccess={setUser} />
      ) : user.is_admin ? (
        <AdminPage />
      ) : (
        <DashboardPage />
      )}
    </div>
  );
}
