<template>
  <div class="pump-model-container">
    <div class="pump-model">
      <div class="derrick"></div>
      <div 
        class="horsehead" 
        :style="{ transform: `translateY(${rodPosition}%)` }"
        :class="status"
      ></div>
      <div class="base"></div>
    </div>
    <div class="status-indicator">
      <span class="status-dot" :class="status"></span>
      {{ statusText }}
    </div>
    <div class="control-buttons">
      <el-button 
        type="primary" 
        @click="handleStartStop" 
        :loading="isLoading"
      >
        {{ status === 'running' ? '停止' : '启动' }}
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  // 当前抽油杆位置（百分比 0-100，0为顶部，100为底部）
  position: {
    type: Number,
    default: 0
  },
  // 最大冲程（米），用于计算显示
  maxStroke: {
    type: Number,
    default: 4.0
  },
  // 当前状态：running（运行）/stopped（停止）/fault（故障）
  status: {
    type: String,
    default: 'running',
    validator: (value) => ['running', 'stopped', 'fault'].includes(value)
  }
})

const emit = defineEmits(['start', 'stop'])

const isLoading = ref(false)

// 计算抽头位置（确保在井架的红色区域内活动）
const rodPosition = computed(() => {
  // 计算实际移动距离，确保抽头在井架的可见范围内活动
  const position = Math.max(0, Math.min(100, props.position))
  // 调整移动范围，让抽头在井架的有效区域内活动
  // 假设红色区域是井架的80%高度，从顶部10%到底部10%
  const minPosition = 10 // 顶部边界
  const maxPosition = 90 // 底部边界
  const range = maxPosition - minPosition
  return minPosition + (position / 100) * range
})



// 计算状态文本
const statusText = computed(() => {
  switch (props.status) {
    case 'running': return '运行中'
    case 'stopped': return '已停止'
    case 'fault': return '故障'
    default: return '未知'
  }
})

// 处理启停操作
const handleStartStop = async () => {
  isLoading.value = true
  try {
    if (props.status === 'running') {
      emit('stop')
    } else if (props.status === 'stopped') {
      emit('start')
    }
  } catch (error) {
    console.error('Control error:', error)
  } finally {
    isLoading.value = false
  }
}
</script>

<style scoped>
.pump-model-container {
  width: 100%;
  min-height: 350px;
  height: auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  gap: 15px;
  overflow: visible;
  box-sizing: border-box;
}

.pump-model {
  position: relative;
  width: 100px;
  height: 250px;
  margin-bottom: 10px;
}

.derrick {
  position: absolute;
  top: 0;
  left: 35px;
  width: 30px;
  height: 230px;
  background-color: #d9d9d9;
  border-radius: 4px 4px 0 0;
  box-shadow: inset 0 0 10px rgba(0, 0, 0, 0.1);
}

.horsehead {
  position: absolute;
  top: 10px;
  left: 30px;
  width: 40px;
  height: 40px;
  background-color: #f56c6c;
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.3);
  transition: transform 0.3s ease;
  z-index: 10;
  border-radius: 4px;
}

.horsehead.stopped {
  background-color: #909399;
}

.horsehead.fault {
  background-color: #f56c6c;
  animation: blink 1s infinite;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.base {
  position: absolute;
  bottom: 0;
  left: 15px;
  width: 70px;
  height: 20px;
  background-color: #606266;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

.status-indicator {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
  font-size: 14px;
  color: #606266;
}

.status-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  margin-right: 8px;
  background-color: #909399;
}

.status-dot.running {
  background-color: #67c23a;
}

.status-dot.fault {
  background-color: #f56c6c;
  animation: blink 1s infinite;
}

.position-info {
  font-size: 14px;
  color: #606266;
  text-align: center;
  margin-bottom: 20px;
}

.control-buttons {
  display: flex;
  justify-content: center;
  margin-top: 10px;
}

.control-buttons .el-button {
  min-width: 100px;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .pump-model-container {
    width: 250px;
    height: 350px;
  }
  
  .pump-model {
    height: 250px;
  }
  
  .derrick {
    height: 230px;
  }
  
  .sucker-rod {
    height: 210px;
  }
}
</style>