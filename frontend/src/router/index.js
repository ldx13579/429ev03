import { createRouter, createWebHistory } from 'vue-router'
import { authApi } from '../api'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/athlete',
    name: 'AthleteLayout',
    component: () => import('../layouts/AthleteLayout.vue'),
    meta: { requiresAuth: true, role: 'athlete' },
    children: [
      {
        path: '',
        name: 'AthleteDashboard',
        component: () => import('../views/athlete/Dashboard.vue')
      },
      {
        path: 'sports',
        name: 'AthleteSports',
        component: () => import('../views/athlete/Sports.vue')
      },
      {
        path: 'registrations',
        name: 'AthleteRegistrations',
        component: () => import('../views/athlete/Registrations.vue')
      }
    ]
  },
  {
    path: '/coach',
    name: 'CoachLayout',
    component: () => import('../layouts/CoachLayout.vue'),
    meta: { requiresAuth: true, role: 'coach' },
    children: [
      {
        path: '',
        name: 'CoachDashboard',
        component: () => import('../views/coach/Dashboard.vue')
      },
      {
        path: 'registrations',
        name: 'CoachRegistrations',
        component: () => import('../views/coach/Registrations.vue')
      },
      {
        path: 'sports',
        name: 'CoachSports',
        component: () => import('../views/coach/Sports.vue')
      }
    ]
  },
  {
    path: '/',
    redirect: '/login'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, from, next) => {
  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)
  const requiredRole = to.matched.find(record => record.meta.role)?.meta.role
  
  const storedUser = localStorage.getItem('user')
  
  if (requiresAuth) {
    if (!storedUser) {
      next('/login')
      return
    }
    
    try {
      const user = JSON.parse(storedUser)
      
      if (requiredRole && user.role !== requiredRole) {
        if (user.role === 'athlete') {
          next('/athlete')
        } else {
          next('/coach')
        }
        return
      }
      
      next()
    } catch (e) {
      localStorage.removeItem('user')
      next('/login')
    }
  } else {
    if (storedUser && (to.path === '/login' || to.path === '/register')) {
      try {
        const user = JSON.parse(storedUser)
        if (user.role === 'athlete') {
          next('/athlete')
        } else {
          next('/coach')
        }
        return
      } catch (e) {
        localStorage.removeItem('user')
      }
    }
    next()
  }
})

export default router
