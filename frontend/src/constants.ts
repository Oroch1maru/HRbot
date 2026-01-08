export const COLORS = {
  brand: '#E22E2F',
  background: '#F7F7F7',
  white: '#FFFFFF',
  text: {
    primary: '#1A1A1A',
    secondary: '#5F5F5F',
  },
  border: '#E0E0E0',
  input: '#F3F3F3',
} as const;

export const TIMING = {
  typingSpeed: 20,
  botDelay: 800,
  botDelayVariance: 800,
  uploadSimulation: 1500,
} as const;

export const API_ENDPOINTS = {
  auth: {
    login: '/auth/login',
    logout: '/auth/logout',
    callback: '/auth/callback',
  },
  session: {
    check: '/api/session/check',
    me: '/api/me',
  },
  query: '/query',
  admin: {
    stats: '/admin/stats',
    files: '/admin/files',
    upload: '/admin/upload',
  },
} as const;
