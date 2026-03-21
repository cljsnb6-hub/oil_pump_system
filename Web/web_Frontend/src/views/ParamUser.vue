<template>
  <div class="param-user">
    <h2>用户参数设置</h2>
    <el-card>
      <!-- 设备选择器 -->
      <div class="device-selector">
        <el-select 
          v-model="selectedDeviceId" 
          placeholder="请选择设备" 
          style="width: 200px; margin-bottom: 20px"
          @change="handleDeviceChange"
          :loading="deviceLoading"
        >
          <el-option 
            v-for="device in deviceList" 
            :key="device.device_id" 
            :label="device.device_name" 
            :value="device.device_id"
          />
        </el-select>
      </div>
      
      <!-- 参数表单 -->
      <el-form 
        :model="paramForm" 
        :rules="rules" 
        ref="paramFormRef" 
        label-width="120px"
        :disabled="!selectedDeviceId"
      >
        <el-form-item label="冲次设定" prop="strokeCount">
          <el-input-number v-model="paramForm.strokeCount" :min="1" :max="10" :step="0.5" />
          <span class="unit">次/分钟</span>
        </el-form-item>
        <el-form-item label="冲程设定" prop="stroke">
          <el-input-number v-model="paramForm.stroke" :min="1" :max="5" :step="0.1" />
          <span class="unit">米</span>
        </el-form-item>
        <el-form-item label="冲程中点" prop="strokeMidpoint">
          <el-input-number v-model="paramForm.strokeMidpoint" :min="1" :max="5" :step="0.1" />
          <span class="unit">米</span>
        </el-form-item>
        <el-form-item label="运行模式" prop="mode">
          <el-radio-group v-model="paramForm.mode">
            <el-radio label="empty">空</el-radio>
            <el-radio label="standard">标准</el-radio>
            <el-radio label="smart">智能</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="工况模式" prop="workingCondition">
          <el-select v-model="paramForm.workingCondition" placeholder="请选择工况模式">
            <el-option label="工况1" value="condition1" />
            <el-option label="工况2" value="condition2" />
            <el-option label="工况3" value="condition3" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="saveParams" :loading="isLoading" :disabled="!selectedDeviceId">保存参数</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 无设备提示 -->
      <div v-if="!selectedDeviceId" class="no-device">
        <el-empty description="请先选择设备" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useDeviceStore } from '../stores/device'
import { useOperationLogStore } from '../stores/operationLog'
import { ElMessage } from 'element-plus'
import deviceApi from '../api/device'
import paramApi from '../api/param'

const deviceStore = useDeviceStore()
const operationLogStore = useOperationLogStore()
const paramFormRef = ref(null)
const isLoading = ref(false)
const deviceLoading = ref(false)
const selectedDeviceId = ref('')
const deviceList = ref([])

const paramForm = reactive({
  strokeCount: 3, // 冲次设定，初始值3
  stroke: 4, // 冲程设定，初始值4
  strokeMidpoint: 3, // 冲程中点，初始值3
  mode: 'standard', // 运行模式，默认标准
  workingCondition: 'condition1' // 工况模式，默认选中工况1
})

const rules = {
  strokeCount: [{ required: true, message: '请输入冲次设定', trigger: 'blur' }],
  stroke: [{ required: true, message: '请输入冲程设定', trigger: 'blur' }],
  strokeMidpoint: [{ required: true, message: '请输入冲程中点', trigger: 'blur' }],
  mode: [{ required: true, message: '请选择运行模式', trigger: 'change' }],
  workingCondition: [{ required: true, message: '请选择工况模式', trigger: 'change' }]
}

// 获取设备列表
const fetchDeviceList = async () => {
  deviceLoading.value = true
  try {
    const devices = await deviceApi.getDeviceList()
    deviceList.value = devices
  } catch (error) {
    ElMessage.error('获取设备列表失败')
    console.error('Error fetching device list:', error)
  } finally {
    deviceLoading.value = false
  }
}

// 处理设备选择
const handleDeviceChange = async (deviceId) => {
  if (!deviceId) return
  
  isLoading.value = true
  try {
    // 获取设备参数
    const paramsList = await paramApi.getUserParams(deviceId)
    // 取第一个参数对象
    const params = paramsList.length > 0 ? paramsList[0] : {}
    // 填充表单数据（注意后端字段名称）
    paramForm.strokeCount = params.stroke_freq || 3
    paramForm.stroke = params.stroke_length || 4
    paramForm.strokeMidpoint = params.stroke_midpoint || 3
    paramForm.mode = params.run_mode || '标准'
    paramForm.workingCondition = params.work_condition || 'condition1'
  } catch (error) {
    ElMessage.error('获取设备参数失败，使用默认值')
    console.error('Error fetching user params:', error)
    // 使用默认值
    resetFormDefault()
  } finally {
    isLoading.value = false
  }
}

// 重置表单默认值
const resetFormDefault = () => {
  paramForm.strokeCount = 3
  paramForm.stroke = 4
  paramForm.strokeMidpoint = 3
  paramForm.mode = 'standard'
  paramForm.workingCondition = 'condition1'
}

// 保存参数
const saveParams = async () => {
  if (!paramFormRef.value || !selectedDeviceId.value) return
  
  await paramFormRef.value.validate(async (valid) => {
    if (valid) {
      isLoading.value = true
      try {
        // 转换为后端期望的字段名称
        const paramsData = {
          stroke_freq: paramForm.strokeCount,
          stroke_length: paramForm.stroke,
          stroke_midpoint: paramForm.strokeMidpoint,
          run_mode: paramForm.mode,
          work_condition: paramForm.workingCondition
        }
        await paramApi.saveUserParams(selectedDeviceId.value, paramsData)
        ElMessage.success('参数保存成功')
        
        // 记录操作日志
        const device = deviceList.value.find(d => d.device_id === selectedDeviceId.value)
        await operationLogStore.recordLog('修改参数', selectedDeviceId.value, device?.device_name)
      } catch (error) {
        ElMessage.error('参数保存失败')
        console.error('Error saving user params:', error)
      } finally {
        isLoading.value = false
      }
    }
  })
}

// 初始化
onMounted(async () => {
  // 获取设备列表
  await fetchDeviceList()
})
</script>

<style scoped>
.param-user {
  height: 100%;
}

.param-user h2 {
  font-size: 20px;
  margin: 0 0 20px 0;
  color: #303133;
}

.device-selector {
  margin-bottom: 20px;
}

.unit {
  margin-left: 10px;
  color: #606266;
  font-size: 14px;
}

.no-device {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 40px 0;
}

/* 表单项间距 */
.el-form-item {
  margin-bottom: 20px;
}
</style>