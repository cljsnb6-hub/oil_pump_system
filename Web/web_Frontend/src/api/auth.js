import request from '../utils/request'

// 登录
const login = (data) => {
  // 模拟登录，返回静态数据
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({
        code: 200,
        data: {
          token: 'mock-token-123456',
          user: {
            id: 1,
            username: data.username,
            role: data.username === 'admin' ? 'admin' : 'user'
          }
        }
      })
    }, 500)
  })
  // 真实接口
  // return request.post('/auth/login', data)
}

// 登出
const logout = () => {
  // 模拟登出
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({ code: 200 })
    }, 300)
  })
  // 真实接口
  // return request.post('/auth/logout')
}

export default {
  login,
  logout
}