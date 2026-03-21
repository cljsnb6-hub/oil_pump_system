import request from '../utils/request'

// 获取用户参数
const getUserParams = (device_id) => {
  return request.get('/user-params', { params: { device_id } })
}

// 更新用户参数
const updateUserParams = (device_id, params) => {
  return request.put('/user-params', params, { params: { device_id } })
}

export default {
  getUserParams,
  updateUserParams
}