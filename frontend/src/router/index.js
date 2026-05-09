import { createRouter, createWebHistory } from 'vue-router'
import { authState } from '../utils/auth'

const routes = [
    {
        path: '/login',
        component: () => import('../pages/LoginView.vue'),
        meta: { public: true }
    },
    {
        path: '/signup',
        component: () => import('../pages/SignupView.vue'),
        meta: { public: true }
    },
    {
        path: '/',
        component: () => import('../pages/HomeView.vue')
    },
    {
        path: '/:pathMatch(.*)*',
        redirect: '/'
    }
]

const router = createRouter({
    history: createWebHistory(),
    routes,
    scrollBehavior(to, from, savedPosition) {
        if (savedPosition) {
            return savedPosition
        }
        
        if (to.hash) {
            return {
                el: to.hash,
                behavior: 'smooth',
                top: 0
            }
        }
        
        return { top: 0 }
    }
})

router.beforeEach((to, from, next) => {
    if (to.meta.public) {
        if (authState.isAuthenticated && (to.path === '/login' || to.path === '/signup')) {
            return next('/')
        }
        return next()
    }
    if (!authState.isAuthenticated) {
        return next('/login')
    }
    next()
})

export default router
