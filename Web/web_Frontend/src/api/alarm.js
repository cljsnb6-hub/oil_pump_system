import request from '../utils/request'

// 获取报警列表
const getAlarmList = (params) => {
  return request.get('/alarms', { params })
}

// 处理报警
const processAlarm = (alarmId, processData) => {
  return request.put(`/alarms/${alarmId}`, processData)
}

export default {
  getAlarmList,
  processAlarm
}
