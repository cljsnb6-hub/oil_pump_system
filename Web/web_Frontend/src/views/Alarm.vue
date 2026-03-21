<template>
  <div class="alarm">
    <h2>故障报警</h2>
    <el-card>
      <div class="alarm-filter">
        <el-select v-model="selectedDeviceId" placeholder="选择设备" style="width: 150px; margin-right: 10px">
          <el-option label="全部设备" value="" />
          <el-option
            v-for="device in deviceStore.deviceList"
            :key="device.device_id"
            :label="device.device_name"
            :value="device.device_id"
          />
        </el-select>
        <el-select v-model="alarmLevel" placeholder="报警级别" style="width: 150px; margin-right: 10px">
          <el-option label="全部" value="" />
          <el-option label="紧急" value="emergency" />
          <el-option label="重要" value="important" />
          <el-option label="一般" value="normal" />
        </el-select>
        <el-select v-model="alarmStatus" placeholder="处理状态" style="width: 150px; margin-right: 10px">
          <el-option label="全部" value="" />
          <el-option label="未处理" value="unprocessed" />
          <el-option label="已处理" value="processed" />
        </el-select>
        <el-button type="primary" @click="searchAlarm">搜索</el-button>
        <el-button @click="resetSearch">重置</el-button>
      </div>
      <el-table :data="filteredAlarmList" style="width: 100%" border v-loading="loading">
        <el-table-column prop="id" label="报警ID" width="80" />
        <el-table-column label="设备" width="120">
          <template #default="scope">
            {{ getDeviceName(scope.row.device_id) }}
          </template>
        </el-table-column>
        <el-table-column prop="alarm_content" label="报警内容" />
        <el-table-column prop="level" label="级别" width="100">
          <template #default="scope">
            <el-tag :type="getLevelType(scope.row.level)">
              {{ getLevelText(scope.row.level) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'unprocessed' ? 'info' : 'success'">
              {{ scope.row.status === 'unprocessed' ? '未处理' : '已处理' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="alarm_time" label="报警时间" width="180">
          <template #default="scope">
            {{ formatDate(scope.row.alarm_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="processor" label="处理人" width="120" />
        <el-table-column prop="process_time" label="处理时间" width="180">
          <template #default="scope">
            {{ scope.row.process_time ? formatDate(scope.row.process_time) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <el-button 
              type="primary" 
              size="small" 
              @click="processAlarm(scope.row)"
              :loading="loading"
            >
              {{ scope.row.status === 'unprocessed' ? '处理' : '查看' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 处理报警对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogType === 'process' ? '处理报警' : '查看详情'"
      width="500px"
    >
      <template v-if="dialogType === 'process'">
        <el-form :model="formData" :rules="rules" ref="formRef" label-width="100px">
          <el-form-item label="处理人" prop="handler">
            <el-input v-model="formData.handler" placeholder="请输入处理人" />
          </el-form-item>
          <el-form-item label="处理操作" prop="operation">
            <el-input 
              v-model="formData.operation" 
              type="textarea" 
              placeholder="请输入处理操作" 
              rows="4"
            />
          </el-form-item>
        </el-form>
      </template>
      <template v-else>
        <div class="view-info">
          <div class="info-item">
            <label>处理人：</label>
            <span>{{ formData.handler || '-' }}</span>
          </div>
          <div class="info-item">
            <label>处理操作：</label>
            <div class="operation-content">{{ formData.operation || '-' }}</div>
          </div>
        </div>
      </template>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitForm" v-if="dialogType === 'process'">提交</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElLoading } from 'element-plus'
import { useDeviceStore } from '../stores/device'
import { useOperationLogStore } from '../stores/operationLog'
import alarmApi from '../api/alarm'

const deviceStore = useDeviceStore()
const operationLogStore = useOperationLogStore()
const selectedDeviceId = ref('')
const alarmLevel = ref('')
const alarmStatus = ref('')
const alarmList = ref([])
const dialogVisible = ref(false)
const dialogType = ref('process') // 'process' 或 'view'
const formRef = ref(null)
const currentAlarm = ref(null)
const loading = ref(false)

// 表单数据
const formData = ref({
  handler: '',
  operation: ''
})

// 表单验证规则
const rules = {
  handler: [{ required: true, message: '请输入处理人', trigger: 'blur' }],
  operation: [{ required: true, message: '请输入处理操作', trigger: 'blur' }]
}

// 过滤后的报警列表
const filteredAlarmList = computed(() => {
  return alarmList.value
})

// 获取级别类型
const getLevelType = (level) => {
  switch (level) {
    case 'emergency': return 'danger'
    case 'important': return 'warning'
    case 'normal': return 'info'
    default: return 'info'
  }
}

// 获取级别文本
const getLevelText = (level) => {
  switch (level) {
    case 'emergency': return '紧急'
    case 'important': return '重要'
    case 'normal': return '一般'
    default: return '一般'
  }
}

// 格式化日期
const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// 根据设备ID获取设备名称
const getDeviceName = (deviceId) => {
  if (!deviceId) return '-'
  const device = deviceStore.deviceList.find(d => d.device_id === deviceId)
  return device ? device.device_name : '-'
}

// 获取报警列表
const fetchAlarmList = async () => {
  loading.value = true
  try {
    const params = {
      device_id: selectedDeviceId.value || undefined,
      level: alarmLevel.value || undefined,
      status: alarmStatus.value || undefined
    }
    const response = await alarmApi.getAlarmList(params)
    alarmList.value = response.data
  } catch (error) {
    ElMessage.error('获取报警列表失败')
    console.error('Error fetching alarm list:', error)
  } finally {
    loading.value = false
  }
}

// 搜索报警
const searchAlarm = () => {
  fetchAlarmList()
}

// 重置搜索
const resetSearch = () => {
  selectedDeviceId.value = ''
  alarmLevel.value = ''
  alarmStatus.value = ''
  fetchAlarmList()
}

// 处理报警
const processAlarm = (alarm) => {
  currentAlarm.value = alarm
  if (alarm.status === 'unprocessed') {
    dialogType.value = 'process'
    formData.value = {
      handler: '',
      operation: ''
    }
  } else {
    dialogType.value = 'view'
    formData.value = {
      handler: alarm.processor || '',
      operation: alarm.process_action || ''
    }
  }
  dialogVisible.value = true
}

// 提交表单
const submitForm = async () => {
  formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const processData = {
          status: 'processed',
          processor: formData.value.handler,
          process_action: formData.value.operation
        }
        await alarmApi.processAlarm(currentAlarm.value.id, processData)
        ElMessage.success('处理成功')
        dialogVisible.value = false
        // 刷新报警列表
        fetchAlarmList()
      } catch (error) {
        ElMessage.error('处理报警失败')
        console.error('Error processing alarm:', error)
      } finally {
        loading.value = false
      }
    } else {
      return false
    }
  })
}

// 初始化
onMounted(async () => {
  // 获取设备列表
  await deviceStore.getDeviceList()
  // 获取报警列表
  await fetchAlarmList()
})
</script>

<style scoped>
.alarm {
  height: 100%;
}

.alarm h2 {
  font-size: 20px;
  margin: 0 0 20px 0;
  color: #303133;
}

.alarm-filter {
  margin-bottom: 20px;
  display: flex;
  align-items: center;
}

.view-info {
  padding: 10px 0;
}

.info-item {
  margin-bottom: 16px;
  display: flex;
  flex-direction: column;
}

.info-item label {
  font-weight: 500;
  margin-bottom: 4px;
  color: #303133;
}

.operation-content {
  padding: 10px;
  background-color: #f5f7fa;
  border-radius: 4px;
  min-height: 80px;
  white-space: pre-wrap;
}
</style>