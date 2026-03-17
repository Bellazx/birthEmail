import request from '../utils/request'

// 登录相关
export const login = (data) => request.post('/auth/login', data)
export const logout = () => request.post('/auth/logout')
export const checkLogin = () => request.get('/auth/check')

// 邮件配置
export const getEmailConfig = () => request.get('/config/email')
export const updateEmailConfig = (data) => request.post('/config/email', data)

// 图片配置
export const getImageConfig = () => request.get('/config/image')
export const updateImageConfig = (data) => request.post('/config/image', data)
export const uploadImage = (formData) => request.post('/config/image/upload', formData, {
  headers: {
    'Content-Type': 'multipart/form-data'
  }
})

// 预览
export const generatePreview = (data) => request.post('/preview', data)

// 日志
export const getLogs = (params) => request.get('/logs', { params })
export const getStatistics = (params) => request.get('/logs/statistics', { params })

// 员工管理
export const getStaffList = () => request.get('/staff')
export const getTodayBirthdayStaff = () => request.get('/staff/today-birthday')
export const sendEmailManually = (data) => request.post('/staff/send-email', data)

// 不合成名字配置
export const getNoSynthesizeNames = () => request.get('/config/no-synthesize-names')
export const updateNoSynthesizeNames = (data) => request.post('/config/no-synthesize-names', data)

// 藏头诗管理
export const getEmployeePoem = (params) => request.get('/staff/poem', { params })
export const setEmployeePoem = (data) => request.post('/staff/poem', data)
export const regenerateEmployeePoem = (data) => request.post('/staff/poem/regenerate', data, {
  timeout: 5000  // 启动任务只需要5秒超时（立即返回）
})
export const getRegenerateStatus = (params) => request.get('/staff/poem/regenerate-status', { params })
export const getAllPoems = () => request.get('/staff/poems')
export const batchGeneratePoems = (data) => request.post('/staff/poems/batch-generate', data)
export const getBatchGenerateStatus = () => request.get('/staff/poems/batch-status')

