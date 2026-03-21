import { defineStore } from 'pinia'
import api from '../api'
import mqttClient from '../utils/mqttClient'
import { ElMessage } from 'element-plus'

// 设备状态管理
export const useDeviceStore = defineStore('device', {
  state: () => ({
    deviceList: [],
    currentDeviceId: null,
    currentDeviceDetail: null,
    realtimeData: {
      stroke: 0,
      strokeCount: 0,
      speed: 0,
      upSpeed: 0,
      downSpeed: 0,
      mode: '',
      strokeMidpoint: 0,
      workingCondition: '',
      rodPosition: 0,
      maxLoad: 0,
      current: 0,
      voltage: 0
    },
    chartData: {
      speed: [],
      current: []
    },
    isLoading: false
  }),

  getters: {
    currentDevice: (state) => {
      return state.deviceList.find(device => device.device_id === state.currentDeviceId)
    }
  },

  actions: {
    // 获取设备列表
    async getDeviceList() {
      console.log('getDeviceList called')
      this.isLoading = true
      try {
        console.log('Calling api.device.getDeviceList()')
        const response = await api.device.getDeviceList()
        console.log('Response:', response)
        this.deviceList = response
        // 默认为第一个设备
        if (response.length > 0 && !this.currentDeviceId) {
          this.currentDeviceId = response[0].device_id
        }
      } catch (error) {
        console.error('Get device list error:', error)
        console.error('Error details:', error.message, error.response)
        ElMessage.error('获取设备列表失败')
      } finally {
        this.isLoading = false
      }
    },

    // 创建设备
    async createDevice(deviceData) {
      try {
        const response = await api.device.createDevice(deviceData)
        this.deviceList.push(response)
        ElMessage.success('设备创建成功')
        return true
      } catch (error) {
        console.error('Create device error:', error)
        ElMessage.error('设备创建失败')
        return false
      }
    },

    // 更新设备
    async updateDevice(deviceId, deviceData) {
      try {
        const response = await api.device.updateDevice(deviceId, deviceData)
        const index = this.deviceList.findIndex(item => item.device_id === deviceId)
        if (index !== -1) {
          this.deviceList[index] = response
        }
        ElMessage.success('设备更新成功')
        return true
      } catch (error) {
        console.error('Update device error:', error)
        ElMessage.error('设备更新失败')
        return false
      }
    },

    // 删除设备
    async deleteDevice(deviceId) {
      try {
        await api.device.deleteDevice(deviceId)
        const index = this.deviceList.findIndex(item => item.device_id === deviceId)
        if (index !== -1) {
          this.deviceList.splice(index, 1)
        }
        ElMessage.success('设备删除成功')
        return true
      } catch (error) {
        console.error('Delete device error:', error)
        ElMessage.error('设备删除失败')
        return false
      }
    },

    // 切换设备
    switchDevice(deviceId) {
      this.currentDeviceId = deviceId
      // 订阅新设备的MQTT主题
      this.subscribeToMqtt(deviceId)
    },

    // 设置当前设备
    async setCurrentDevice(deviceId) {
      this.currentDeviceId = deviceId
      // 尝试获取设备详情
      try {
        const response = await api.device.getDeviceList({ device_id: deviceId })
        if (response && response.length > 0) {
          this.currentDeviceDetail = response[0]
        }
      } catch (error) {
        console.error('Get device detail error:', error)
      }
      // 订阅新设备的MQTT主题
      this.subscribeToMqtt(deviceId)
    },

    // 更新当前设备详情
    updateCurrentDeviceDetail(updatedDevice) {
      if (!updatedDevice) return
      
      // 更新 currentDeviceDetail
      this.currentDeviceDetail = updatedDevice
      
      // 更新 deviceList 中的对应设备
      const index = this.deviceList.findIndex(d => d.device_id === updatedDevice.device_id)
      if (index !== -1) {
        this.deviceList[index] = updatedDevice
      }
      
      console.log('Device detail updated:', updatedDevice)
    },

    // 验证当前设备是否存在
    async validateCurrentDevice() {
      if (!this.currentDeviceId) {
        return { valid: false, reason: 'no_device' }
      }
      
      // 检查设备是否在设备列表中
      const deviceExists = this.deviceList.some(d => d.device_id === this.currentDeviceId)
      if (!deviceExists) {
        console.warn(`监控的设备 ${this.currentDeviceId} 不存在，已自动切换`)
        // 触发设备切换逻辑
        this.checkAndUpdateCurrentDevice([this.currentDeviceId])
        return { valid: false, reason: 'device_not_found' }
      }
      
      return { valid: true }
    },

    // 订阅MQTT主题
    subscribeToMqtt(deviceId) {
      mqttClient.subscribe(`pump/${deviceId}/sensor`, (topic, message) => {
        this.realtimeData = message
        // 更新图表数据
        this.updateChartData(message)
      })
    },

    // 更新图表数据
    updateChartData(data) {
      // 限制数据点数量
      const maxPoints = 50
      
      // 更新速度数据
      this.chartData.speed.push({
        time: new Date().toLocaleTimeString(),
        value: data.speed
      })
      if (this.chartData.speed.length > maxPoints) {
        this.chartData.speed.shift()
      }

      // 更新电流数据
      this.chartData.current.push({
        time: new Date().toLocaleTimeString(),
        value: data.current
      })
      if (this.chartData.current.length > maxPoints) {
        this.chartData.current.shift()
      }
    },

    // 保存设备参数
    async saveDeviceParams(params) {
      try {
        // 更新用户参数
        await api.user_params.updateUserParams(this.currentDeviceId, params)
        
        // 更新实时数据
        this.realtimeData.strokeCount = params.strokeCount
        this.realtimeData.stroke = params.stroke
        this.realtimeData.strokeMidpoint = params.strokeMidpoint
        this.realtimeData.mode = params.mode
        this.realtimeData.workingCondition = params.workingCondition
        
        // 记录操作日志
        const user = JSON.parse(localStorage.getItem('user')) || { username: 'unknown' }
        await api.operation_logs.createOperationLog({
          device_id: this.currentDeviceId,
          operator: user.username,
          action: '修改参数',
          detail: `修改了设备 ${this.currentDeviceDetail?.device_name || this.currentDeviceId} 的运行参数`
        })
        
        return true
      } catch (error) {
        console.error('Save device params error:', error)
        return false
      }
    },

    // 检查并更新当前设备
    checkAndUpdateCurrentDevice(deletedDeviceIds) {
      // 确保deletedDeviceIds是数组
      const idsToCheck = Array.isArray(deletedDeviceIds) ? deletedDeviceIds : [deletedDeviceIds]
      
      // 检查设备列表是否已加载
      if (!this.deviceList || this.deviceList.length === 0) {
        console.warn('设备列表为空，无法切换设备')
        this.currentDeviceId = null
        this.currentDeviceDetail = null
        return {
          switched: true,
          newDeviceId: null,
          reason: 'no_devices_available'
        }
      }
      
      // 检查当前设备是否被删除
      if (idsToCheck.includes(this.currentDeviceId)) {
        let newDeviceId = null
        let switchReason = ''
        
        // 查找第一个运行中的设备
        const runningDevice = this.deviceList.find(device => device.status === 'running')
        if (runningDevice) {
          newDeviceId = runningDevice.device_id
          switchReason = '切换到运行中的设备'
        } 
        // 如果没有运行中的设备，使用第一个设备
        else if (this.deviceList.length > 0) {
          newDeviceId = this.deviceList[0].device_id
          switchReason = '切换到第一个可用设备'
        }
        
        // 更新当前设备ID
        this.currentDeviceId = newDeviceId
        
        // 如果有新设备，获取其详情并订阅MQTT
        if (newDeviceId) {
          this.setCurrentDevice(newDeviceId)
          console.log(switchReason + `: ${newDeviceId}`)
        } else {
          // 如果没有设备，清空当前设备详情
          this.currentDeviceDetail = null
          console.warn('所有设备已被删除')
        }
        
        return {
          switched: true,
          newDeviceId,
          reason: switchReason
        }
      }
      
      return {
        switched: false
      }
    }
  }
})