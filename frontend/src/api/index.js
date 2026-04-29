import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  withCredentials: true
})

api.interceptors.response.use(
  response => response,
  error => {
    if (error.response) {
      if (error.response.status === 401) {
        localStorage.removeItem('user')
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export const authApi = {
  login: (data) => api.post('/auth/login', data),
  logout: () => api.post('/auth/logout'),
  register: (data) => api.post('/auth/register', data),
  getCurrentUser: () => api.get('/auth/current_user')
}

export const sportsApi = {
  getSports: (category) => api.get('/sports', { params: { category } }),
  getCategories: () => api.get('/sports/categories'),
  getSport: (id) => api.get(`/sports/${id}`),
  createSport: (data) => api.post('/sports', data)
}

export const registrationsApi = {
  getRegistrations: () => api.get('/registrations'),
  createRegistration: (sportId) => api.post('/registrations', { sport_id: sportId }),
  updateRegistration: (id, newSportId) => api.put(`/registrations/${id}`, { new_sport_id: newSportId }),
  cancelRegistration: (id) => api.post(`/registrations/${id}/cancel`)
}

export const coachApi = {
  getRegistrations: (status) => api.get('/coach/registrations', { params: { status } }),
  approveRegistration: (id) => api.post(`/coach/registrations/${id}/approve`),
  rejectRegistration: (id) => api.post(`/coach/registrations/${id}/reject`),
  changeSport: (id, newSportId) => api.post(`/coach/registrations/${id}/change_sport`, { new_sport_id: newSportId }),
  exportRegistrations: () => api.get('/coach/export', { responseType: 'blob' }),
  getAthletes: () => api.get('/coach/athletes')
}

export default api
