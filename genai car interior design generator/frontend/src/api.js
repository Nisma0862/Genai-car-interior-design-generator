
import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export async function generateDesign(payload) {
  const res = await axios.post(`${API_BASE}/generate`, payload)
  return res.data
}

export async function fetchGallery() {
  const res = await axios.get(`${API_BASE}/gallery`)
  return res.data
}

export async function health() {
  const res = await axios.get(`${API_BASE}/health`)
  return res.data
}
