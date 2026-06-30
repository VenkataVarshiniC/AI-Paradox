import axios from 'axios'

const client = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
})

client.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export const analyticsApi = {
  overview: () => client.get('/analytics/overview').then((r) => r.data),
  scatter: (xAxis) => client.get(`/analytics/scatter?x_axis=${xAxis}`).then((r) => r.data),
}

export const companiesApi = {
  list: (params = {}) => {
    const qs = new URLSearchParams(params).toString()
    return client.get(`/companies${qs ? `?${qs}` : ''}`).then((r) => r.data)
  },
  get: (id) => client.get(`/companies/${id}`).then((r) => r.data),
  create: (payload) => client.post('/companies', payload).then((r) => r.data),
  update: (id, payload) => client.patch(`/companies/${id}`, payload).then((r) => r.data),
  remove: (id) => client.delete(`/companies/${id}`),
}

export const simulatorApi = {
  predict: (payload) => client.post('/simulator/predict', payload).then((r) => r.data),
  history: (sessionId) =>
    client.get(`/simulator/history${sessionId ? `?session_id=${sessionId}` : ''}`).then((r) => r.data),
}

export const authApi = {
  signup: (payload) => client.post('/auth/signup', payload).then((r) => r.data),
  login: (payload) => client.post('/auth/login', payload).then((r) => r.data),
  me: () => client.get('/auth/me').then((r) => r.data),
}

export default client
