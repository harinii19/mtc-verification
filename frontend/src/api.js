import axios from 'axios'

const API = axios.create({
  baseURL: import.meta.env.VITE_API_URL
})

// Automatically attach token to every request
API.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

console.log(import.meta.env.VITE_API_URL)

export default API