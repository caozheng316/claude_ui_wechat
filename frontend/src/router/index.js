import { createRouter, createWebHistory } from 'vue-router'
import ConfigWindow from '../ConfigWindow.vue'
import RenderWindow from '../RenderWindow.vue'

const routes = [
  {
    path: '/',
    name: 'Config',
    component: ConfigWindow,
    meta: { title: '设置窗口 - 微信聊天生成器' }
  },
  {
    path: '/render',
    name: 'Render',
    component: RenderWindow,
    meta: { title: '微信' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from) => {
  document.title = to.meta.title || '微信聊天生成器'
})

export default router
