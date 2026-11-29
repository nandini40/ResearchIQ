import { getToken, clearAuth } from '../store/auth';

const API_BASE = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '');

async function request(path, options = {}) {
  const token = getToken();
  const isFormData = options.body instanceof FormData;
  const headers = {
    ...(!isFormData ? { 'Content-Type': 'application/json' } : {}),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (res.status === 401 && token) {
    clearAuth();
    window.location.reload();
  }

  let data = {};
  try {
    data = await res.json();
  } catch {
    data = {};
  }

  if (!res.ok) {
    throw new Error(data.error || `Request failed (${res.status})`);
  }
  return data;
}

export const api = {
  login: (user_id, password) =>
    request('/api/auth/login/', {
      method: 'POST',
      body: JSON.stringify({ user_id, password }),
    }),

  adminLogin: (password) =>
    request('/api/auth/admin-login/', {
      method: 'POST',
      body: JSON.stringify({ password }),
    }),

  getBalance: () => request('/api/balance/'),

  consumeToken: (amount = 1) =>
    request('/api/consume-token/', {
      method: 'POST',
      body: JSON.stringify({ amount }),
    }),

  listUsers: () => request('/api/auth/users/'),

  createUser: (user_id, password, initial_credits) =>
    request('/api/auth/users/', {
      method: 'POST',
      body: JSON.stringify({ user_id, password, initial_credits: Number(initial_credits) }),
    }),

  topUp: (user_id, amount) =>
    request('/api/topup/', {
      method: 'POST',
      body: JSON.stringify({ user_id, amount: Number(amount) }),
    }),

  listPapers: () => request('/api/papers/'),

  uploadPaper: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return request('/api/papers/upload/', {
      method: 'POST',
      body: formData,
    });
  },

  askPaper: (paper_id, question) =>
    request('/api/papers/ask/', {
      method: 'POST',
      body: JSON.stringify({ paper_id: Number(paper_id), question }),
    }),

  summarizePaper: (paper_id) =>
    request('/api/papers/summarize/', {
      method: 'POST',
      body: JSON.stringify({ paper_id: Number(paper_id) }),
    }),
};
