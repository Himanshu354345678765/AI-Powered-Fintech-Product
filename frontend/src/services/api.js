import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default api

export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
}

export const transactionAPI = {
  list: () => api.get('/transactions/'),
  create: (data) => api.post('/transactions/', data),
  update: (id, data) => api.put(`/transactions/${id}`, data),
  delete: (id) => api.delete(`/transactions/${id}`),
}

export const dashboardAPI = {
  get: () => api.get('/dashboard/'),
}

export const insightsAPI = {
  analyzeExpenses: (data) => api.post('/insights/analyze-expenses', data),
  budgetPlanner: (data) => api.post('/insights/budget-planner', data),
  advisor: (data) => api.post('/insights/advisor', data),
}

export const fraudAPI = {
  check: (data) => api.post('/fraud/check', data),
}

export const creditAPI = {
  predict: (data) => api.post('/credit/predict', data),
}

export const reportAPI = {
  monthly: (data) => api.post('/reports/monthly', data),
  exportPDF: (data) =>
    api.post('/reports/export-pdf', data, { responseType: 'blob' }),
}

export const evaluationAPI = {
  rate: (data) => api.post('/evaluation/rate', data),
  stats: () => api.get('/evaluation/stats'),
  logs: () => api.get('/evaluation/logs'),
}

export const adminAPI = {
  stats: () => api.get('/admin/stats'),
  insightLogs: () => api.get('/admin/insight-logs'),
}
