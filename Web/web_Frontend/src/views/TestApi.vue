<template>
  <div class="test-api">
    <h2>API测试页面</h2>
    <el-button type="primary" @click="testDeviceAPI">测试设备API</el-button>
    <el-button type="primary" @click="testAlarmAPI">测试报警API</el-button>
    <el-button type="primary" @click="testOperationLogAPI">测试操作日志API</el-button>
    <el-button type="primary" @click="testUserParamsAPI">测试用户参数API</el-button>
    
    <el-divider></el-divider>
    
    <h3>测试结果</h3>
    <el-input type="textarea" v-model="testResult" :rows="10" readonly></el-input>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import api from '../api'

const testResult = ref('')

const addResult = (message) => {
  testResult.value += `${new Date().toLocaleString()}: ${message}\n`
}

const testDeviceAPI = async () => {
  addResult('开始测试设备API...')
  try {
    addResult('调用getDeviceList...')
    const response = await api.device.getDeviceList()
    addResult(`设备列表：${JSON.stringify(response)}`)
    addResult('设备API测试成功！')
  } catch (error) {
    addResult(`设备API测试失败：${error.message}`)
    addResult(`错误详情：${JSON.stringify(error)}`)
  }
}

const testAlarmAPI = async () => {
  addResult('开始测试报警API...')
  try {
    addResult('调用getAlarmList...')
    const response = await api.alarm.getAlarmList()
    addResult(`报警列表：${JSON.stringify(response)}`)
    addResult('报警API测试成功！')
  } catch (error) {
    addResult(`报警API测试失败：${error.message}`)
    addResult(`错误详情：${JSON.stringify(error)}`)
  }
}

const testOperationLogAPI = async () => {
  addResult('开始测试操作日志API...')
  try {
    addResult('调用getOperationLogList...')
    const response = await api.operation_logs.getOperationLogList()
    addResult(`操作日志列表：${JSON.stringify(response)}`)
    addResult('操作日志API测试成功！')
  } catch (error) {
    addResult(`操作日志API测试失败：${error.message}`)
    addResult(`错误详情：${JSON.stringify(error)}`)
  }
}

const testUserParamsAPI = async () => {
  addResult('开始测试用户参数API...')
  try {
    addResult('调用getUserParams...')
    const response = await api.user_params.getUserParams('DEV_001')
    addResult(`用户参数：${JSON.stringify(response)}`)
    addResult('用户参数API测试成功！')
  } catch (error) {
    addResult(`用户参数API测试失败：${error.message}`)
    addResult(`错误详情：${JSON.stringify(error)}`)
  }
}
</script>

<style scoped>
.test-api {
  padding: 20px;
}

.test-api h2 {
  margin-bottom: 20px;
}

.test-api .el-button {
  margin-right: 10px;
  margin-bottom: 10px;
}

.test-api .el-input {
  margin-top: 20px;
}
</style>