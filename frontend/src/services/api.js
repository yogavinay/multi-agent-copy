import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const getRuns = async (limit = 100) => {
  const response = await api.get('/api/runs', { params: { limit } })
  return response.data
}

export const getRun = async (runId) => {
  const response = await api.get(`/api/runs/${runId}`)
  return response.data
}

export const getRunLogs = async (runId) => {
  const response = await api.get(`/api/runs/${runId}/logs`)
  return response.data
}

export const getRunFixes = async (runId) => {
  const response = await api.get(`/api/runs/${runId}/fixes`)
  return response.data
}

export const getStats = async () => {
  const response = await api.get('/api/stats')
  return response.data
}

export default api

