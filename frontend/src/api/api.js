/**
 * api.js — Centralized API client using native fetch.
 * All backend calls go through these helpers.
 *
 * Base URL: http://localhost:8000
 * Auth:     Bearer token read from localStorage key "rl_token"
 */

const BASE_URL = 'http://localhost:8000'

// ── Token helpers ─────────────────────────────────────────────────────────

export const getToken = () => localStorage.getItem('rl_token')
export const setToken = (token) => localStorage.setItem('rl_token', token)
export const removeToken = () => localStorage.removeItem('rl_token')

// ── Core request helper ───────────────────────────────────────────────────

async function request(path, { method = 'GET', body, auth = false } = {}) {
  const headers = { 'Content-Type': 'application/json' }

  if (auth) {
    const token = getToken()
    if (token) headers['Authorization'] = `Bearer ${token}`
  }

  const res = await fetch(`${BASE_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  })

  const data = await res.json().catch(() => ({}))

  if (!res.ok) {
    const msg = data?.detail || data?.message || `Error ${res.status}`
    if (path.includes('/api/risk/')) {
      throw new Error('We could not verify this request right now. Please try again.')
    }
    throw new Error(typeof msg === 'string' ? msg : JSON.stringify(msg))
  }

  return data
}

// ── Auth ──────────────────────────────────────────────────────────────────

export const apiRegister = (body) =>
  request('/api/auth/register', { method: 'POST', body })

export const apiLogin = (body) =>
  request('/api/auth/login', { method: 'POST', body })

export const apiMe = () =>
  request('/api/auth/me', { auth: true })

export const apiVerifyMpin = (body) =>
  request('/api/auth/verify-mpin', { method: 'POST', body, auth: true })

// ── Dashboard ─────────────────────────────────────────────────────────────

export const apiDashboard = () =>
  request('/api/dashboard/me', { auth: true })

// ── Recovery ─────────────────────────────────────────────────────────────

export const apiRecoveryStart = (body) =>
  request('/api/recovery/start', { method: 'POST', body })

export const apiRiskEvaluate = (body) =>
  request('/api/risk/prelogin-evaluate', { method: 'POST', body })

export const apiVerifyLayer1 = (body) =>
  request('/api/recovery/verify-layer-1', { method: 'POST', body })

export const apiBeginLayer2 = (body) =>
  request('/api/recovery/begin-layer-2', { method: 'POST', body })

export const apiVerifyLayer2 = (body) =>
  request('/api/recovery/verify-layer-2', { method: 'POST', body })

export const apiVerifyLayer3 = (body) =>
  request('/api/recovery/verify-layer-3', { method: 'POST', body })

export const apiSendOtp = (body) =>
  request('/api/recovery/send-otp', { method: 'POST', body })

export const apiVerifyOtp = (body) =>
  request('/api/recovery/verify-otp', { method: 'POST', body })

export const apiSetNewMpin = (body) =>
  request('/api/recovery/set-new-mpin', { method: 'POST', body })
