import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', component: () => import('../views/Welcome.vue') },
  { path: '/login', component: () => import('../views/Login.vue') },
  { path: '/system', component: () => import('../views/System.vue') },
   // 👈 加了热力图路由
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router