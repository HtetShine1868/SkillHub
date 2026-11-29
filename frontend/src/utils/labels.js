export const LEVEL_NAMES = ['None', 'Beginner', 'Elementary', 'Intermediate', 'Advanced', 'Expert']

export const titleCase = (value) =>
  value ? value.charAt(0).toUpperCase() + value.slice(1).toLowerCase() : ''

export const errorMessage = (error, fallback) => {
  if (error?.response?.status === 401) return 'Your session ended. Sign in again to continue.'
  if (!error?.response) return 'Cannot reach the server. Check your connection and try again.'
  return error.response.data?.message || fallback
}
