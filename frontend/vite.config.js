import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  base: '/birth-email/',
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    port: 3000,
    proxy: {
      // 匹配 /birth-email/api 路径并重写为 /birth-email/api（保持前缀）
      '/birth-email/api': {
        target: 'http://localhost:5005',
        changeOrigin: true
      }
    }
  }
})

