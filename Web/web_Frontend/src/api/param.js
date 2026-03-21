import request from '../utils/request'

// 获取用户参数
const getUserParams = (deviceId) => {
  return request.get('/user-params', { params: { device_id: deviceId } })
}

// 保存用户参数
const saveUserParams = (deviceId, params) => {
  return request.put('/user-params', params, {
    params: { device_id: deviceId }
  })
}

export default {
  getUserParams,
  saveUserParams
}
