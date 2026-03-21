import request from '../utils/request'

// 获取设备列表
const getDeviceList = (params) => {
  console.log('getDeviceList called with params:', params)
  return request.get('/devices', { params })
}

// 创建新设备
const createDevice = (deviceData) => {
  return request.post('/devices', deviceData)
}

// 更新设备信息
const updateDevice = (deviceId, deviceData) => {
  return request.put(`/devices/${deviceId}`, deviceData)
}

// 删除设备
const deleteDevice = (deviceId) => {
  return request.delete(`/devices/${deviceId}`)
}

export default {
  getDeviceList,
  createDevice,
  updateDevice,
  deleteDevice
}