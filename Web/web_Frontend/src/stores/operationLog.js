import { defineStore } from 'pinia'
import operationLogApi from '../api/operation_logs'
import { useAuthStore } from './auth'

export const useOperationLogStore = defineStore('operationLog', {
  state: () => ({
    logList: [],
    total: 0,
    loading: false
  }),

  actions: {
    // 记录操作日志
    async recordLog(action, deviceId = null, detail = null) {
      try {
        console.log('recordLog called with:', action, deviceId, detail)
        // 从authStore获取当前用户
        const authStore = useAuthStore()
        const operator = authStore.user?.username || 'unknown'
        console.log('Operator:', operator)
        
        const logData = {
          operator,
          action,
          device_id: deviceId,
          detail
        }
        console.log('Log data:', logData)
        
        // 异步调用API，不等待结果
        operationLogApi.createOperationLog(logData)
          .then(() => console.log('Operation log API call successful'))
          .catch((error) => console.error('Error recording operation log:', error))
      } catch (error) {
        console.error('Error recording operation log:', error)
      }
    },

    // 获取操作日志列表
    async getOperationLogList(params) {
      this.loading = true
      try {
        const response = await operationLogApi.getOperationLogList(params)
        this.logList = response.items || []
        this.total = response.total || 0
        return response
      } catch (error) {
        console.error('Error fetching operation logs:', error)
        return { items: [], total: 0 }
      } finally {
        this.loading = false
      }
    }
  }
})
