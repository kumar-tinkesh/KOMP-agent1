import axios from 'axios';

// Base API configuration: use proxy '/api' if in dev mode, or fallback to window origin / localhost:8000
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor to attach Bearer token if present in localStorage
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Interceptor to handle 401 Unauthorized cleanly
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.dispatchEvent(new Event('auth-unauthorized'));
    }
    return Promise.reject(error);
  }
);

export const api = {
  // 1. Root / System Health
  async getHealth() {
    const res = await apiClient.get('/');
    return res.data;
  },

  // 2. Authentication
  async login(username, password) {
    const res = await apiClient.post('/auth/login', { username, password });
    return res.data;
  },

  // 3. Admin Operations
  async createClient(clientData) {
    const res = await apiClient.post('/admin/clients', clientData);
    return res.data;
  },

  async getClients() {
    const res = await apiClient.get('/admin/clients');
    return res.data;
  },

  async getClient(id) {
    const res = await apiClient.get(`/admin/clients/${id}`);
    return res.data;
  },

  async updateClient(id, clientData) {
    const res = await apiClient.put(`/admin/clients/${id}`, clientData);
    return res.data;
  },

  async deleteClient(id) {
    const res = await apiClient.delete(`/admin/clients/${id}`);
    return res.data;
  },

  // 4. Client Operations - Emails
  async fetchEmails({ limit = 5, status_filter = 'ALL' }) {
    const res = await apiClient.post('/client/emails', { limit, status_filter });
    return res.data;
  },

  // 5. Client Operations - View Attachment Text (In-Memory)
  async viewAttachments(msgId) {
    const res = await apiClient.get(`/client/emails/${msgId}/attachments/view`);
    return res.data;
  },

  // 6. Client Operations - Download Attachment (Binary Stream)
  async downloadAttachment(msgId, filename) {
    const res = await apiClient.get(
      `/client/emails/${msgId}/attachments/download`,
      {
        params: { filename },
        responseType: 'blob',
      }
    );
    return res.data;
  },

  // 7. Client Operations - Analyze Attachments via Gemini LLM
  async analyzeAttachments(msgId) {
    const res = await apiClient.get(`/client/emails/${msgId}/attachments/analyze`);
    return res.data;
  },
};

export default api;
