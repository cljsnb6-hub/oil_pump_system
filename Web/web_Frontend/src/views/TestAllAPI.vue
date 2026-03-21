<template>
  <div class="test-all-api">
    <h2>综合API测试页面</h2>
    
    <!-- 设备管理测试 -->
    <el-card class="test-section">
      <template #header>
        <div class="card-header">
          <span>设备管理测试</span>
          <el-button type="primary" size="small" @click="testDeviceList">获取设备列表</el-button>
          <el-button type="primary" size="small" @click="showAddDeviceDialog">新增设备</el-button>
        </div>
      </template>
      <el-table :data="deviceList" style="width: 100%">
        <el-table-column prop="device_id" label="设备ID" width="120" />
        <el-table-column prop="device_name" label="设备名称" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'running' ? 'success' : (scope.row.status === 'stopped' ? 'info' : 'danger')">
              {{ scope.row.status === 'running' ? '运行中' : (scope.row.status === 'stopped' ? '已停止' : '故障') }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="180" />
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <el-button type="danger" size="small" @click="deleteDevice(scope.row.device_id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 报警处理测试 -->
    <el-card class="test-section" style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>报警处理测试</span>
          <el-button type="primary" size="small" @click="testAlarmList">获取报警列表</el-button>
        </div>
      </template>
      <el-table :data="alarmList" style="width: 100%">
        <el-table-column prop="alarm_id" label="报警ID" width="120" />
        <el-table-column prop="device_id" label="设备ID" width="120" />
        <el-table-column prop="alarm_content" label="报警内容" />
        <el-table-column prop="alarm_time" label="报警时间" width="180" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'unprocessed' ? 'danger' : 'success'">
              {{ scope.row.status === 'unprocessed' ? '未处理' : '已处理' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 操作日志测试 -->
    <el-card class="test-section" style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>操作日志测试</span>
          <el-button type="primary" size="small" @click="testOperationLogList">获取操作日志</el-button>
          <el-button type="primary" size="small" @click="testRecordLog">记录操作日志</el-button>
        </div>
      </template>
      <el-table :data="operationLogList" style="width: 100%">
        <el-table-column prop="id" label="日志ID" width="100" />
        <el-table-column prop="operator" label="操作人" width="120" />
        <el-table-column prop="action" label="操作类型" width="120" />
        <el-table-column prop="device_id" label="设备ID" width="120" />
        <el-table-column prop="detail" label="操作详情" />
        <el-table-column prop="create_time" label="操作时间" width="180" />
      </el-table>
    </el-card>
    
    <!-- 测试结果 -->
    <el-card class="test-section" style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>测试结果</span>
        </div>
      </template>
      <el-input type="textarea" v-model="testResult" :rows="10" readonly></el-input>
    </el-card>
    
    <!-- 新增设备对话框 -->
    <el-dialog
      v-model="addDeviceDialogVisible"
      title="新增设备"
      width="500px"
    >
      <el-form :model="newDevice" :rules="deviceRules" ref="deviceFormRef" label-width="100px">
        <el-form-item label="设备ID" prop="device_id">
          <el-input v-model="newDevice.device_id" placeholder="请输入设备ID"></el-input>
        </el-form-item>
        <el-form-item label="设备名称" prop="device_name">
          <el-input v-model="newDevice.device_name" placeholder="请输入设备名称"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="addDeviceDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="addDevice">保存</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import api from '../api'
import { ElMessage } from 'element-plus'

const deviceList = ref([])
const alarmList = ref([])
const operationLogList = ref([])
const testResult = ref('')
const addDeviceDialogVisible = ref(false)
const deviceFormRef = ref(null)

const newDevice = reactive({
  device_id: '',
  device_name: ''
})

const deviceRules = {
  device_id: [{ required: true, message: '请输入设备ID', trigger: 'blur' }],
  device_name: [{ required: true, message: '请输入设备名称', trigger: 'blur' }]
}

const addResult = (message) => {
  testResult.value += `${new Date().toLocaleString()}: ${message}\n`
}

// 测试设备列表
const testDeviceList = async () => {
  addResult('开始测试设备列表API...')
  try {
    const response = await api.device.getDeviceList()
    deviceList.value = response
    addResult(`设备列表获取成功，共 ${response.length} 个设备`)
    addResult('设备列表：' + JSON.stringify(response))
  } catch (error) {
    addResult(`设备列表API测试失败：${error.message}`)
    addResult(`错误详情：${JSON.stringify(error)}`)
  }
}

// 显示新增设备对话框
const showAddDeviceDialog = () => {
  newDevice.device_id = ''
  newDevice.device_name = ''
  addDeviceDialogVisible.value = true
}

// 新增设备
const addDevice = async () => {
  if (!deviceFormRef.value) return
  
  try {
    await deviceFormRef.value.validate()
    addResult('开始测试创建设备API...')
    const response = await api.device.createDevice(newDevice)
    addResult('设备创建成功：' + JSON.stringify(response))
    ElMessage.success('设备创建成功')
    addDeviceDialogVisible.value = false
    // 重新获取设备列表
    await testDeviceList()
  } catch (error) {
    addResult(`创建设备API测试失败：${error.message}`)
    addResult(`错误详情：${JSON.stringify(error)}`)
  }
}

// 删除设备
const deleteDevice = async (deviceId) => {
  addResult(`开始测试删除设备API，设备ID：${deviceId}...`)
  try {
    await api.device.deleteDevice(deviceId)
    addResult('设备删除成功')
    ElMessage.success('设备删除成功')
    // 重新获取设备列表
    await testDeviceList()
  } catch (error) {
    addResult(`删除设备API测试失败：${error.message}`)
    addResult(`错误详情：${JSON.stringify(error)}`)
  }
}

// 测试报警列表
const testAlarmList = async () => {
  addResult('开始测试报警列表API...')
  try {
    const response = await api.alarm.getAlarmList()
    alarmList.value = response
    addResult(`报警列表获取成功，共 ${response.length} 个报警`)
    addResult('报警列表：' + JSON.stringify(response))
  } catch (error) {
    addResult(`报警列表API测试失败：${error.message}`)
    addResult(`错误详情：${JSON.stringify(error)}`)
  }
}

// 测试操作日志列表
const testOperationLogList = async () => {
  addResult('开始测试操作日志列表API...')
  try {
    const response = await api.operation_logs.getOperationLogList()
    operationLogList.value = response
    addResult(`操作日志列表获取成功，共 ${response.length} 条日志`)
    addResult('操作日志列表：' + JSON.stringify(response))
  } catch (error) {
    addResult(`操作日志列表API测试失败：${error.message}`)
    addResult(`错误详情：${JSON.stringify(error)}`)
  }
}

// 测试记录操作日志
const testRecordLog = async () => {
  addResult('开始测试记录操作日志API...')
  try {
    const logData = {
      operator: 'admin',
      action: '测试操作',
      device_id: 'DEV_001',
      detail: '测试记录操作日志功能'
    }
    await api.operation_logs.createOperationLog(logData)
    addResult('操作日志记录成功')
    // 重新获取操作日志列表
    await testOperationLogList()
  } catch (error) {
    addResult(`记录操作日志API测试失败：${error.message}`)
    addResult(`错误详情：${JSON.stringify(error)}`)
  }
}

// 页面加载时自动测试所有API
const initTest = async () => {
  addResult('页面加载完成，开始自动测试所有API...')
  await testDeviceList()
  await testAlarmList()
  await testOperationLogList()
  addResult('自动测试完成')
}

// 初始化测试
initTest()
</script>

<style scoped>
.test-all-api {
  padding: 20px;
}

.test-section {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>