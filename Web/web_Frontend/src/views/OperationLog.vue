<template>
  <div class="operation-log">
    <div class="page-header">
      <h2>操作日志</h2>
      <div class="system-tip">系统提示：操作日志仅保留最近1小时的记录</div>
    </div>
    <el-card>
      <div class="log-filter">
        <el-select v-model="selectedDeviceId" placeholder="选择设备" style="width: 150px; margin-right: 10px">
          <el-option label="全部设备" value="" />
          <el-option
            v-for="device in deviceStore.deviceList"
            :key="device.device_id"
            :label="device.device_name"
            :value="device.device_id"
          />
        </el-select>
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          style="width: 300px; margin-right: 10px"
        />
        <el-input v-model="keyword" placeholder="搜索关键词" style="width: 200px; margin-right: 10px" />
        <el-button type="primary" @click="searchLog">搜索</el-button>
        <el-button @click="resetSearch">重置</el-button>
      </div>
      <el-table :data="logList" style="width: 100%" border v-loading="loading">
        <el-table-column prop="id" label="日志ID" width="80" />
        <el-table-column prop="operator" label="操作人" width="120" />
        <el-table-column prop="action" label="操作内容" />
        <el-table-column label="设备" width="120">
          <template #default="scope">
            {{ getDeviceName(scope.row.device_id) }}
          </template>
        </el-table-column>
        <el-table-column prop="operation_time" label="操作时间" width="180">
          <template #default="scope">
            {{ formatDate(scope.row.operation_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="detail" label="操作详情" />
      </el-table>
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        :total="total"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
        style="margin-top: 20px"
        :disabled="loading"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useDeviceStore } from '../stores/device'
import { useOperationLogStore } from '../stores/operationLog'
import dayjs from 'dayjs'

const deviceStore = useDeviceStore()
const operationLogStore = useOperationLogStore()
const selectedDeviceId = ref('')
const dateRange = ref([])
const keyword = ref('')
const logList = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const loading = ref(false)

// 格式化日期
const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// 根据设备ID获取设备名称
const getDeviceName = (deviceId) => {
  if (!deviceId) return '-'
  const device = deviceStore.deviceList.find(d => d.device_id === deviceId)
  if (device) {
    return device.device_name
  } else {
    return `${deviceId} (设备已删除)`
  }
}

// 获取操作日志列表
const fetchOperationLogs = async () => {
  loading.value = true
  try {
    const params = {
      device_id: selectedDeviceId.value || undefined,
      start_time: dateRange.value[0] ? dayjs(dateRange.value[0]).format('YYYY-MM-DD HH:mm:ss') : undefined,
      end_time: dateRange.value[1] ? dayjs(dateRange.value[1]).format('YYYY-MM-DD HH:mm:ss') : undefined,
      keyword: keyword.value || undefined,
      page: currentPage.value,
      page_size: pageSize.value
    }
    const result = await operationLogStore.getOperationLogList(params)
    logList.value = result.items
    total.value = result.total
  } catch (error) {
    ElMessage.error('获取操作日志失败')
    console.error('Error fetching operation logs:', error)
  } finally {
    loading.value = false
  }
}

// 搜索日志
const searchLog = () => {
  currentPage.value = 1
  fetchOperationLogs()
}

// 重置搜索
const resetSearch = () => {
  selectedDeviceId.value = ''
  dateRange.value = []
  keyword.value = ''
  currentPage.value = 1
  fetchOperationLogs()
}

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  fetchOperationLogs()
}

const handleCurrentChange = (current) => {
  currentPage.value = current
  fetchOperationLogs()
}

// 初始化
onMounted(async () => {
  // 获取设备列表
  await deviceStore.getDeviceList()
  // 获取操作日志列表
  await fetchOperationLogs()
})
</script>

<style scoped>
.operation-log {
  height: 100%;
}

.operation-log .page-header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 20px;
}

.operation-log h2 {
  font-size: 20px;
  margin: 0;
  color: #303133;
}

.operation-log .system-tip {
  font-size: 14px;
  color: #909399;
  margin-left: 20px;
}

.log-filter {
  margin-bottom: 20px;
  display: flex;
  align-items: center;
}
</style>