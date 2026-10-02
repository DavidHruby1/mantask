import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import KanbanView from '@/views/KanbanView.vue'

const routes = [
    {
        path: '/login',
        name: 'login',
        component: () => import('@/views/Login.vue'),
    },
    {
        path: '/bootstrap',
        name: 'bootstrap',
        component: () => import('@/views/Bootstrap.vue'),
    },
    {
        path: '/',
        name: 'app',
        component: () => import('@/views/Layout.vue'),
        redirect: { name: 'kanban' },
        children: [
            {
                path: 'kanban',
                name: 'kanban',
                component: KanbanView,
            },
        ],
    }
]

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes,
})

// Refreshes server-backed auth state before choosing the route.
// Each auth state has one valid entry route, which prevents redirect loops.
router.beforeEach(async (target) => {
    const auth = useAuthStore()
    await auth.loadStatus()

    if (auth.bootstrapped === null || auth.authenticated === null) {
        return false
    }

    if (auth.bootstrapped === false) {
        return target.name === 'bootstrap' ? true : { name: 'bootstrap' }
    }

    if (auth.authenticated === false) {
        return target.name === 'login' ? true : { name: 'login' }
    }

    if (target.name === 'login' || target.name === 'bootstrap') {
        return { name: 'app' }
    }
})

export default router
