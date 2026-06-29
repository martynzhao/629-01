import axios from 'axios'
import { ElMessage } from 'element-plus'

const http = axios.create({
  baseURL: '/api',
  timeout: 15000,
  headers: {
    'X-User-Role': localStorage.getItem('erpRole') || 'admin'
  }
})

http.interceptors.response.use(
  response => response.data,
  error => {
    ElMessage.error(error.response?.data?.message || '请求失败，请检查后端服务')
    return Promise.reject(error)
  }
)

export default http
