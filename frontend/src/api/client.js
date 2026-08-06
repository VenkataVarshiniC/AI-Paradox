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

// ── Analytics ────────────────────────────────────────────────────
export const analyticsApi = {
  overview:     ()      => client.get('/analytics/overview').then(r => r.data),
  scatter:      (xAxis) => client.get(`/analytics/scatter?x_axis=${xAxis}`).then(r => r.data),
  leaderboard:  ()      => client.get('/analytics/leaderboard').then(r => r.data),
  shapGlobal:   ()      => client.get('/analytics/shap/global').then(r => r.data),
  causalEffects:()      => client.get('/analytics/causal/effects').then(r => r.data),
  causalDag:    ()      => client.get('/analytics/causal/dag').then(r => r.data),
  yearlyTrends: ()      => client.get('/analytics/trends/yearly').then(r => r.data),
  roiDistribution:(bins)=> client.get(`/analytics/distribution/roi?bins=${bins||20}`).then(r => r.data),
}

// ── ML Lab ───────────────────────────────────────────────────────
export const mlApi = {
  leaderboard:      ()   => client.get('/ml/leaderboard').then(r => r.data),
  championMeta:     ()   => client.get('/ml/champion/meta').then(r => r.data),
  featureImportance:()   => client.get('/ml/champion/feature-importance').then(r => r.data),
  shapGlobal:       ()   => client.get('/ml/shap/global').then(r => r.data),
  causalEffects:    ()   => client.get('/ml/causal/effects').then(r => r.data),
  featuresDoc:      ()   => client.get('/ml/features/engineering').then(r => r.data),
  retrain:          ()   => client.post('/ml/retrain').then(r => r.data),
}

// ── Simulator ────────────────────────────────────────────────────
export const simulatorApi = {
  predict: (payload) => client.post('/simulator/predict', payload).then(r => r.data),
  history: (sessionId) =>
    client.get(`/simulator/history${sessionId ? `?session_id=${sessionId}` : ''}`).then(r => r.data),
}

// ── Companies ────────────────────────────────────────────────────
export const companiesApi = {
  list: (params = {}) => {
    const qs = new URLSearchParams(params).toString()
    return client.get(`/companies${qs ? `?${qs}` : ''}`).then(r => r.data)
  },
  get:        (id)       => client.get(`/companies/${id}`).then(r => r.data),
  trajectory: (cid)      => client.get(`/companies/trajectory/${cid}`).then(r => r.data),
  create:     (payload)  => client.post('/companies', payload).then(r => r.data),
  update:     (id, data) => client.patch(`/companies/${id}`, data).then(r => r.data),
  remove:     (id)       => client.delete(`/companies/${id}`),
}

// ── Auth ─────────────────────────────────────────────────────────
export const authApi = {
  signup: (p) => client.post('/auth/signup', p).then(r => r.data),
  login:  (p) => client.post('/auth/login',  p).then(r => r.data),
  me:     ()  => client.get('/auth/me').then(r => r.data),
}

export default client
