import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3000,
    host: '0.0.0.0',
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/avatars': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/emoticons': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/exports': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
