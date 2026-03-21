import request from '../utils/request'

// 获取操作日志列表
const getOperationLogList = (params) => {
  return request.get('/operation-logs', { params })
}

// 创建操作日志
const createOperationLog = (logData) => {
  return request.post('/operation-logs', logData)
}

export default {
  getOperationLogList,
  createOperationLog
}