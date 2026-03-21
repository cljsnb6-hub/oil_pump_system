                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            <template>
  <div class="dashboard">
    <div class="dashboard-header">
      <h2>监控界面</h2>
      <div class="header-info">
        <el-select v-model="deviceStore.currentDeviceId" @change="handleDeviceChange" placeholder="选择抽油机" style="width: 180px;">
          <el-option
            v-for="device in deviceStore.deviceList"
            :key="device.device_id"
            :label="device.device_name"
            :value="device.device_id"
          />
        </el-select>
        <div class="current-device" v-if="deviceStore.currentDeviceDetail">
          当前监控: <span class="device-name">{{ deviceStore.currentDeviceDetail.device_name }}</span>
          <el-button 
            type="danger" 
            size="small" 
            @click="goToAlarm" 
            v-if="currentDeviceStatus === 'fault'"
            style="margin-left: 10px"
          >
            查看故障
          </el-button>
        </div>
      </div>
    </div>
    
    <!-- 无设备提示 -->
    <div v-if="!deviceStore.currentDeviceId" class="no-device-prompt">
      <div class="prompt-text">当前无设备，请在设备管理页面添加设备</div>
    </div>
    
    <!-- 数据面板和模型 -->
    <div v-else class="dashboard-content">
      <!-- 运行参数 -->
      <el-card class="control-panel">
        <template #header>
          <div class="card-header">
            <span>运行参数</span>
          </div>
        </template>
        <div class="parameters-grid full-height">
          <div class="parameter-item">
            <span class="parameter-label">冲次：</span>
            <div class="parameter-value">{{ deviceStore.realtimeData.strokeCount }} 次/分钟</div>
          </div>
          <div class="parameter-item">
            <span class="parameter-label">上行目标速度：</span>
            <div class="parameter-value">{{ deviceStore.realtimeData.upSpeed }} RPM</div>
          </div>
          <div class="parameter-item">
            <span class="parameter-label">冲程：</span>
            <div class="parameter-value">{{ deviceStore.realtimeData.stroke }} 米</div>
          </div>
          <div class="parameter-item">
            <span class="parameter-label">下行目标速度：</span>
            <div class="parameter-value">{{ deviceStore.realtimeData.downSpeed }} RPM</div>
          </div>
          <div class="parameter-item">
            <span class="parameter-label">运行模式：</span>
            <div class="parameter-value">{{ deviceStore.realtimeData.mode === 'auto' ? '自动' : '手动' }}</div>
          </div>
          <div class="parameter-item">
            <span class="parameter-label">实时位置：</span>
            <div class="parameter-value">{{ deviceStore.realtimeData.rodPosition.toFixed(2) }} m</div>
          </div>
        </div>
      </el-card>
      
      <!-- 中间抽油机模型 -->
      <div class="pump-model-area">
        <el-card class="pump-card">
          <template #header>
            <div class="card-header">
              <span>抽油机模型</span>
            </div>
          </template>
          <div class="pump-model-container">
            <PumpModel 
              :position="rodPositionPercent" 
              :max-stroke="deviceStore.realtimeData.stroke || 4.0" 
              :status="currentDeviceStatus"
              @start="handleStart"
              @stop="handleStop"
            />
          </div>
        </el-card>
      </div>
      
      <!-- 状态监测 -->
      <el-card class="status-panel">
        <template #header>
          <div class="card-header">
            <span>状态监测</span>
          </div>
        </template>
        <div class="parameters-grid">
          <div class="parameter-item">
            <span class="parameter-label">最大载荷比：</span>
            <div class="parameter-value">{{ deviceStore.realtimeData.maxLoad }} %</div>
          </div>
          <div class="parameter-item">
            <span class="parameter-label">输出电流：</span>
            <div class="parameter-value">{{ deviceStore.realtimeData.current }} A</div>
          </div>
          <div class="parameter-item">
            <span class="parameter-label">母线电压：</span>
            <div class="parameter-value">{{ deviceStore.realtimeData.voltage }} V</div>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useDeviceStore } from '../stores/device'
import { useOperationLogStore } from '../stores/operationLog'
import PumpModel from '../components/PumpModel.vue'

const deviceStore = useDeviceStore()
const operationLogStore = useOperationLogStore()
const router = useRouter()

// 计算抽头位置百分比（不保留小数）
const rodPositionPercent = computed(() => {
  if (!deviceStore.realtimeData.rodPosition || !deviceStore.realtimeData.stroke) return 0
  return Math.round((deviceStore.realtimeData.rodPosition / deviceStore.realtimeData.stroke) * 100)
})

// 计算当前设备状态
const currentDeviceStatus = computed(() => {
  const currentDevice = deviceStore.deviceList.find(device => device.device_id === deviceStore.currentDeviceId)
  return currentDevice?.status || 'running'
})

// 处理启动操作
const handleStart = () => {
  console.log('启动抽油机')
  // 这里可以添加启动抽油机的API调用
  // 模拟启动成功
  const currentDevice = deviceStore.deviceList.find(device => device.device_id === deviceStore.currentDeviceId)
  if (currentDevice) {
    currentDevice.status = 'running'
  }
}

// 处理停止操作
const handleStop = () => {
  console.log('停止抽油机')
  // 这里可以添加停止抽油机的API调用
  // 模拟停止成功
  const currentDevice = deviceStore.deviceList.find(device => device.device_id === deviceStore.currentDeviceId)
  if (currentDevice) {
    currentDevice.status = 'stopped'
  }
}

// 处理设备选择变化
const handleDeviceChange = async (deviceId) => {
  await deviceStore.setCurrentDevice(deviceId)
}

// 跳转到报警页面
const goToAlarm = () => {
  router.push({
    path: '/dashboard/alarm',
    query: { device_id: deviceStore.currentDeviceId }
  })
}

// 跳转到设备管理页面
const goToDeviceManage = () => {
  router.push('/dashboard/device')
}

// 初始化
onMounted(async () => {
  // 获取设备列表
  await deviceStore.getDeviceList()
  
  // 从localStorage中获取device_id参数
  const storedDeviceId = localStorage.getItem('currentDeviceId')
  
  // 优先使用URL参数中的device_id，然后使用store中的currentDeviceId，最后使用第一个设备
  if (storedDeviceId) {
    await deviceStore.setCurrentDevice(storedDeviceId)
  } else if (deviceStore.currentDeviceId) {
    await deviceStore.setCurrentDevice(deviceStore.currentDeviceId)
  } else if (deviceStore.deviceList.length > 0) {
    await deviceStore.setCurrentDevice(deviceStore.deviceList[0].device_id)
  }
  
  // 验证当前设备是否存在，如果不存在则自动切换
  const validationResult = await deviceStore.validateCurrentDevice()
  if (!validationResult.valid && validationResult.reason === 'device_not_found') {
    ElMessage.warning('监控的设备不存在，已自动切换到其他设备')
  }
  
  // 模拟抽头位置更新，增加移动速度和范围
  let direction = 1 // 1表示上行，0表示下行
  setInterval(() => {
    // 只有在运行状态才更新位置
    if (deviceStore.currentDeviceId && currentDeviceStatus.value === 'running') {
      const currentPosition = deviceStore.realtimeData.rodPosition || 0
      // 增加冲程范围，使抽头移动距离更长
      const stroke = 6.0 // 增加到6米
      deviceStore.realtimeData.stroke = stroke // 更新stroke值
      
      // 模拟上行和下行速度
      if (direction) {
        deviceStore.realtimeData.upSpeed = 0.3
        deviceStore.realtimeData.downSpeed = 0
        let newPosition = currentPosition + 0.4
        if (newPosition > stroke) {
          newPosition = stroke
          direction = 0
        }
        deviceStore.realtimeData.rodPosition = newPosition
      } else {
        deviceStore.realtimeData.upSpeed = 0
        deviceStore.realtimeData.downSpeed = 0.4
        let newPosition = currentPosition - 0.4
        if (newPosition < 0) {
          newPosition = 0
          direction = 1
        }
        deviceStore.realtimeData.rodPosition = newPosition
      }
    }
  }, 400)
})
</script>

<style scoped>
.dashboard {
  height: 100%;
}

.no-device-prompt {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
  background-color: #fafafa;
  border-radius: 8px;
  margin: 20px;
}

.prompt-text {
  font-size: 16px;
  color: #909399;
  text-align: center;
  line-height: 1.5;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.dashboard-header h2 {
  font-size: 20px;
  margin: 0;
  color: #303133;
  white-space: nowrap;
}

.header-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.current-device {
  font-size: 16px;
  color: #303133;
}

.device-name {
  font-weight: bold;
  color: #409eff;
}

.dashboard-content {
  display: flex;
  justify-content: center;
  align-items: flex-start;
  gap: 20px;
  min-height: calc(100% - 60px);
  padding: 0 20px;
}

.control-panel {
  flex: 1.2;
  min-width: 400px;
  max-width: 500px;
  display: flex;
  flex-direction: column;
}

.status-panel {
  flex: 1;
  min-width: 300px;
  max-width: 400px;
  display: flex;
  flex-direction: column;
}

.pump-model-area {
  flex: 1.2;
  min-width: 400px;
  max-width: 500px;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  overflow: visible;
}

.pump-card {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  height: auto;
  min-height: 500px;
  overflow: visible;
  padding: 20px;
  box-sizing: border-box;
}

.parameters-grid {
  display: flex;
  flex-direction: column;
  gap: 25px;
  margin-top: 20px;
  margin-bottom: 20px;
}

.parameters-grid.full-height {
  height: auto;
  min-height: 300px;
  gap: 25px;
}

.parameter-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding-left: 20px;
  padding-right: 10px;
}

.parameter-label {
  font-size: 18px;
  font-weight: bold;
  color: #409eff;
}

.parameter-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.pump-model-container {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  min-height: 400px;
  transform: scale(1);
  transform-origin: center top;
  margin: 10px auto 20px;
  overflow: visible;
}

.card-header {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  font-size: 20px;
  font-weight: 600;
}

/* 响应式调整 */
@media (max-width: 1200px) {
  .dashboard-content {
    flex-direction: column;
    align-items: center;
  }
  
  .control-panel,
  .status-panel,
  .pump-model-area {
    width: 100%;
    max-width: 600px;
  }
  
  .pump-model-area {
    min-height: 400px;
  }
}

@media (max-width: 768px) {
  .parameters-grid {
    grid-template-columns: 1fr;
  }
  
  .dashboard-content {
    padding: 0 10px;
  }
}
</style>