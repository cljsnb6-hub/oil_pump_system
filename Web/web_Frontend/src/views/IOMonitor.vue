<template>
  <div class="io-monitor">
    <h2>IO监控</h2>
    <el-row :gutter="20">
      <!-- 输入点 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>输入点</span>
            </div>
          </template>
          <div class="io-grid">
            <div class="io-item" v-for="item in inputPoints" :key="item.name">
              <span class="io-name">{{ item.name }}</span>
              <span class="io-status" :class="{ 'status-green': item.value === 1 }">{{ item.value }}</span>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <!-- 输出点 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>输出点</span>
            </div>
          </template>
          <div class="io-grid">
            <div class="io-item" v-for="item in outputPoints" :key="item.name">
              <span class="io-name">{{ item.name }}</span>
              <span class="io-status" :class="{ 'status-green': item.value === 1 }">{{ item.value }}</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref } from 'vue'

// 输入点数据（严格按照图片）
const inputPoints = ref([
  { name: '启动命令', value: 0 },
  { name: '停止命令', value: 0 },
  { name: '点动上升', value: 1 }, // 默认值为1
  { name: '点动下降', value: 1 }, // 默认值为1
  { name: '加热命令', value: 0 },
  { name: '散热命令', value: 0 },
  { name: '电源命令', value: 0 },
  { name: '复位命令', value: 0 },
  { name: '急停', value: 0 },
  { name: '手动/自动模式', value: 0 },
  { name: '机械上保护', value: 0 },
  { name: '机械下保护', value: 0 }
])

// 输出点数据（严格按照图片）
const outputPoints = ref([
  { name: '抱闸输出', value: 0 },
  { name: '电源指示', value: 0 },
  { name: '故障指示', value: 0 },
  { name: '加热控制', value: 0 },
  { name: '风扇控制', value: 0 },
  { name: '变频器运行', value: 0 },
  { name: '变频器停止', value: 0 },
  { name: '上升控制', value: 0 },
  { name: '下降控制', value: 0 },
  { name: '转向控制', value: 0 },
  { name: '主接触器控制', value: 0 },
  { name: '复位输出', value: 0 }
])
</script>

<style scoped>
.io-monitor {
  height: 100%;
}

.io-monitor h2 {
  font-size: 20px;
  margin: 0 0 20px 0;
  color: #303133;
}

.card-header {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  font-size: 18px;
  font-weight: 600;
}

.io-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 5px;
}

.io-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
  padding: 5px;
}

.io-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px;
  border-bottom: 1px solid #f0f0f0;
  background-color: #f9f9f9;
  border-radius: 4px;
}

.io-name {
  font-size: 13px;
  color: #303133;
}

.io-status {
  background-color: #f56c6c;
  color: white;
  min-width: 35px;
  height: 25px;
  display: flex;
  justify-content: center;
  align-items: center;
  border-radius: 4px;
  font-weight: bold;
  font-size: 12px;
}

.status-green {
  background-color: #67c23a;
}
</style>