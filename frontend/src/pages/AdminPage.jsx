import { useEffect, useState } from 'react';
import { api } from '../api/client';

export default function AdminPage() {
  const [users, setUsers] = useState([]);
  const [newUserId, setNewUserId] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [initialCredits, setInitialCredits] = useState(10);
  const [topUpUserId, setTopUpUserId] = useState('');
  const [topUpAmount, setTopUpAmount] = useState(10);
  const [error, setError] = useState('');
  const [status, setStatus] = useState('');

  async function fetchUsers() {
    try {
      const data = await api.listUsers();
      setUsers(data.users || []);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    fetchUsers();
  }, []);

  async function handleCreateUser(e) {
    e.preventDefault();
    setError('');
    setStatus('');
    try {
      const res = await api.createUser(newUserId.trim(), newPassword, initialCredits);
      setStatus(`Created ${res.user_id} (${res.balance} credits).`);
      setNewUserId('');
      setNewPassword('');
      setInitialCredits(10);
      fetchUsers();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleTopUp(e) {
    e.preventDefault();
    setError('');
    setStatus('');
    try {
      const res = await api.topUp(topUpUserId.trim(), topUpAmount);
      setStatus(`Updated ${res.user_id}: ${res.balance} credits.`);
      setTopUpUserId('');
      setTopUpAmount(10);
      fetchUsers();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <>
      {error && <div className="error-box">{error}</div>}
      {status && <div className="error-box">{status}</div>}

      <div className="card">
        <h2 className="card-title">Create User</h2>
        <form onSubmit={handleCreateUser}>
          <div className="form-group">
            <label htmlFor="newUserId">User ID</label>
            <input
              id="newUserId"
              type="text"
              value={newUserId}
              onChange={(e) => setNewUserId(e.target.value)}
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="newPassword">Password (min 8 chars)</label>
            <input
              id="newPassword"
              type="password"
              minLength={8}
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="initialCredits">Initial Credits</label>
            <input
              id="initialCredits"
              type="number"
              min="0"
              value={initialCredits}
              onChange={(e) => setInitialCredits(e.target.value)}
              required
            />
          </div>
          <button type="submit">Create</button>
        </form>
      </div>

      <div className="card">
        <h2 className="card-title">Top Up Credits</h2>
        <form onSubmit={handleTopUp} className="row">
          <div>
            <label htmlFor="topUpUserId">User ID</label>
            <input
              id="topUpUserId"
              type="text"
              value={topUpUserId}
              onChange={(e) => setTopUpUserId(e.target.value)}
              required
            />
          </div>
          <div>
            <label htmlFor="topUpAmount">Amount</label>
            <input
              id="topUpAmount"
              type="number"
              min="1"
              value={topUpAmount}
              onChange={(e) => setTopUpAmount(e.target.value)}
              required
            />
          </div>
          <button type="submit">Add</button>
        </form>
      </div>

      <div className="card">
        <h2 className="card-title">Users</h2>
        <table>
          <thead>
            <tr>
              <th>User ID</th>
              <th>Role</th>
              <th>Credits</th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.user_id}>
                <td>{u.user_id}</td>
                <td>{u.is_staff ? 'Admin' : 'User'}</td>
                <td>{u.balance}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
