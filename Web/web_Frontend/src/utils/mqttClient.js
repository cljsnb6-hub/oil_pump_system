import * as mqtt from 'mqtt'

class MqttClient {
  constructor() {
    this.client = null
    this.options = {
      clientId: 'oil-pump-web-' + Math.random().toString(16).substring(2, 8),
      clean: true,
      connectTimeout: 4000,
      reconnectPeriod: 1000,
      username: 'chen',
      password: 'cl20030724'
    }
  }

  // 连接MQTT broker
  connect() {
    if (this.client && this.client.connected) {
      return
    }

    this.client = mqtt.connect(import.meta.env.VITE_MQTT_WS_URL, this.options)

    this.client.on('connect', () => {
      console.log('MQTT connected')
    })

    this.client.on('error', (error) => {
      console.error('MQTT error:', error)
    })

    this.client.on('reconnect', () => {
      console.log('MQTT reconnecting...')
    })
  }

  // 订阅主题
  subscribe(topic, callback) {
    if (!this.client) {
      this.connect()
    }

    this.client.subscribe(topic, (error) => {
      if (error) {
        console.error('Subscribe error:', error)
        return
      }
    })

    this.client.on('message', (topic, payload) => {
      callback(topic, JSON.parse(payload.toString()))
    })
  }

  // 发布消息
  publish(topic, message) {
    if (!this.client) {
      this.connect()
    }

    this.client.publish(topic, JSON.stringify(message))
  }

  // 断开连接
  disconnect() {
    if (this.client) {
      this.client.end()
      this.client = null
    }
  }
}

// 导出单例
export default new MqttClient()