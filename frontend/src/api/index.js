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

export const resultsApi = {
  getSportRegistrations: (sportId) => api.get(`/results/sports/${sportId}/registrations`),
  enterResult: (data) => api.post('/results/enter', data),
  calculateRanks: (sportId) => api.post(`/results/sports/${sportId}/calculate-ranks`),
  confirmResult: (resultId) => api.post(`/results/confirm/${resultId}`),
  getSportResults: (sportId) => api.get(`/results/sports/${sportId}`),
  getMyResults: () => api.get('/results/my-results'),
  getResultDetail: (resultId) => api.get(`/results/${resultId}`)
}

export const standingsApi = {
  getTeamStandings: () => api.get('/standings/team'),
  getMedalCount: () => api.get('/standings/medal-count'),
  getAthletePoints: () => api.get('/standings/athlete-points'),
  getSportsSummary: () => api.get('/standings/sports-summary'),
  recalculate: () => api.post('/standings/recalculate')
}

export const announcementsApi = {
  getAnnouncements: () => api.get('/announcements'),
  getAnnouncement: (id) => api.get(`/announcements/${id}`),
  createAnnouncement: (data) => api.post('/announcements', data),
  updateAnnouncement: (id, data) => api.put(`/announcements/${id}`, data),
  deleteAnnouncement: (id) => api.delete(`/announcements/${id}`),
  getTypes: () => api.get('/announcements/types'),
  getAllAdmin: () => api.get('/announcements/admin')
}

export const messagesApi = {
  getMessages: (isRead) => api.get('/messages', { params: { is_read: isRead } }),
  getUnreadCount: () => api.get('/messages/unread-count'),
  getMessage: (id) => api.get(`/messages/${id}`),
  markAsRead: (id) => api.post(`/messages/mark-read/${id}`),
  markAllAsRead: () => api.post('/messages/mark-all-read'),
  deleteMessage: (id) => api.post(`/messages/delete/${id}`),
  sendMessage: (data) => api.post('/messages/send', data)
}

export const declarationsApi = {
  getMyDeclaration: () => api.get('/declarations/my'),
  signDeclaration: () => api.post('/declarations/sign'),
  getStatus: () => api.get('/declarations/status'),
  checkRequired: () => api.get('/declarations/check-required')
}

export const checkinApi = {
  getCheckinRegistrations: (sportId) => api.get(`/checkin/sports/${sportId}/registrations`),
  scanCheckin: (token) => api.post(`/checkin/scan/${token}`),
  manualCheckin: (registrationId) => api.post(`/checkin/manual/${registrationId}`),
  cancelCheckin: (registrationId) => api.post(`/checkin/cancel/${registrationId}`),
  getMyCheckinStatus: (sportId) => api.get(`/checkin/my-status/${sportId}`)
}

export const teamRegistrationsApi = {
  getRelaySports: () => api.get('/team-registrations/relay-sports'),
  getTeamRegistrations: (sportId, status) => api.get('/team-registrations', { params: { sport_id: sportId, status } }),
  createTeamRegistration: (data) => api.post('/team-registrations', data),
  getTeamRegistration: (id) => api.get(`/team-registrations/${id}`),
  approveTeamRegistration: (id) => api.post(`/team-registrations/${id}/approve`),
  rejectTeamRegistration: (id) => api.post(`/team-registrations/${id}/reject`),
  addAthlete: (id, athleteId) => api.post(`/team-registrations/${id}/add-athlete`, { athlete_id: athleteId }),
  removeAthlete: (teamId, regId) => api.post(`/team-registrations/${teamId}/remove-athlete/${regId}`)
}

export default api
