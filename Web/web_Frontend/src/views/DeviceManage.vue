<template>
  <div class="device-manage">
    <h2>设备管理</h2>
    <el-card>
      <!-- 顶部操作栏 -->
      <div class="operation-bar">
        <div class="left-buttons">
          <el-button type="primary" @click="handleAdd">新增设备</el-button>
          <el-button 
            type="danger" 
            :disabled="selectedRows.length === 0" 
            @click="handleBatchDelete"
          >
            批量删除
          </el-button>
        </div>
        <div class="right-search">
          <el-input 
            v-model="searchQuery" 
            placeholder="搜索设备" 
            clearable 
            style="width: 200px" 
            @keyup.enter="handleSearch"
            @clear="handleClearSearch"
          />
        </div>
      </div>
      
      <el-table 
        :data="filteredDevices" 
        style="width: 100%"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column prop="device_id" label="设备ID" width="120" />
        <el-table-column prop="device_name" label="设备名称" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'running' ? 'success' : (scope.row.status === 'stopped' ? 'info' : 'danger')">
              {{ scope.row.status === 'running' ? '运行中' : (scope.row.status === 'stopped' ? '已停止' : '故障') }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="180">
          <template #default="scope">
            {{ formatDate(scope.row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="location" label="设备位置" width="180" align="left">
          <template #default="scope">
            {{ scope.row.location || '请添加位置' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280">
          <template #default="scope">
            <el-button 
              type="primary" 
              size="small" 
              @click="handleEdit(scope.row)"
            >
              编辑
            </el-button>
            <el-button 
              type="danger" 
              size="small" 
              @click="handleDelete(scope.row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 新增/编辑设备对话框 -->
    <el-dialog 
      v-model="dialogVisible" 
      :title="dialogType === 'add' ? '新增设备' : '编辑设备'"
      width="500px"
    >
      <el-form :model="currentDevice" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="设备ID" v-if="dialogType === 'edit'" label-position="left">
          <el-text type="info" style="font-weight: bold">{{ currentDevice.device_id }}</el-text>
        </el-form-item>
        <el-form-item v-if="dialogType === 'edit'">
          <div class="form-tip">设备ID不支持修改，如需变更请删除后重新添加</div>
        </el-form-item>
        <el-form-item label="设备ID" prop="device_id" v-else>
          <el-input v-model="currentDevice.device_id" placeholder="请输入设备ID" />
        </el-form-item>
        <el-form-item label="设备名称" label-position="left">
          <el-input 
            v-model="currentDevice.device_name" 
            placeholder="请输入设备名称" 
            clearable 
          />
        </el-form-item>
        <el-form-item label="设备位置" label-position="left">
          <el-input 
            v-model="currentDevice.location" 
            placeholder="请输入设备位置" 
            clearable 
          />
        </el-form-item>
        <el-form-item label="状态" v-if="dialogType === 'edit'" label-position="left">
          <el-tag :type="currentDevice.status === 'running' ? 'success' : (currentDevice.status === 'stopped' ? 'info' : 'danger')">
            {{ currentDevice.status === 'running' ? '运行中' : (currentDevice.status === 'stopped' ? '已停止' : '故障') }}
          </el-tag>
        </el-form-item>
        <el-form-item label="状态" prop="status" v-else label-position="left">
          <el-select v-model="currentDevice.status" disabled>
            <el-option label="运行中" value="running" />
            <el-option label="已停止" value="stopped" />
            <el-option label="故障" value="fault" />
          </el-select>
        </el-form-item>
        <el-form-item label="创建时间" v-if="dialogType === 'edit'" label-position="left">
          <el-text type="info">{{ formatDate(currentDevice.create_time) }}</el-text>
        </el-form-item>
        <el-form-item label="创建时间" prop="create_time" v-else label-position="left">
          <el-input v-model="currentDevice.create_time" disabled />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="saveDevice">保存</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, ref, reactive, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useDeviceStore } from '../stores/device'
import { useOperationLogStore } from '../stores/operationLog'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../utils/request'

const deviceStore = useDeviceStore()
const operationLogStore = useOperationLogStore()
const router = useRouter()

// 状态管理
const selectedRows = ref([])
const dialogVisible = ref(false)
const dialogType = ref('add')
const searchQuery = ref('')
const formRef = ref(null)
const originalDeviceId = ref('')

// 过滤后的设备列表
const filteredDevices = computed(() => {
  if (!searchQuery.value) {
    return deviceStore.deviceList
  }
  const query = searchQuery.value.toLowerCase()
  return deviceStore.deviceList.filter(device => 
    device.device_name.toLowerCase().includes(query) ||
    device.device_id.toLowerCase().includes(query)
  )
})

// 处理搜索
const handleSearch = () => {
  // 搜索逻辑已经在computed属性中实现
  console.log('Searching for:', searchQuery.value)
}

// 处理清空搜索
const handleClearSearch = () => {
  searchQuery.value = ''
  console.log('Search cleared')
}

const currentDevice = reactive({
  device_id: '',
  device_name: '',
  location: '',
  status: 'stopped',
  create_time: new Date().toISOString()
})

// 表单验证规则
const rules = {
  device_id: [
    { required: true, message: '请输入设备ID', trigger: 'blur' }
  ]
}

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return 'N/A'
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// 处理选择变化
const handleSelectionChange = (selection) => {
  selectedRows.value = selection
}

// 新增设备
const handleAdd = () => {
  dialogType.value = 'add'
  Object.assign(currentDevice, {
    device_id: '',
    device_name: '',
    status: 'stopped',
    create_time: new Date().toISOString(),
    update_time: new Date().toISOString()
  })
  dialogVisible.value = true
}

// 编辑设备
const handleEdit = (row) => {
  dialogType.value = 'edit'
  originalDeviceId.value = row.device_id
  Object.assign(currentDevice, {
    device_id: row.device_id,
    device_name: row.device_name,
    location: row.location || '',
    status: row.status,
    create_time: row.create_time
  })
  dialogVisible.value = true
}

// 删除设备
const handleDelete = (row) => {
  ElMessageBox.confirm(
    `确定要删除设备 ${row.device_name} 吗？`,
    '警告',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    await deviceStore.deleteDevice(row.device_id)
    // 记录操作日志
    await operationLogStore.recordLog('删除设备', row.device_id, `删除设备: ${row.device_name}`)
    // 检查并更新当前设备
    deviceStore.checkAndUpdateCurrentDevice(row.device_id)
    // 重新获取设备列表
    await fetchDevices()
  }).catch(() => {
    // 取消删除
  })
}

// 批量删除
const handleBatchDelete = () => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请选择要删除的设备')
    return
  }
  
  ElMessageBox.confirm(
    `确定要删除选中的 ${selectedRows.value.length} 个设备吗？`,
    '警告',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    const deletedDeviceIds = selectedRows.value.map(row => row.device_id)
    const deletedDeviceNames = selectedRows.value.map(row => row.device_name).join(', ')
    for (const row of selectedRows.value) {
      await deviceStore.deleteDevice(row.device_id)
      // 记录每个设备的删除操作
      await operationLogStore.recordLog('删除设备', row.device_id, `删除设备: ${row.device_name}`)
    }
    // 检查并更新当前设备
    deviceStore.checkAndUpdateCurrentDevice(deletedDeviceIds)
    selectedRows.value = []
    // 重新获取设备列表
    await fetchDevices()
  }).catch(() => {
    // 取消删除
  })
}

// 保存设备
const saveDevice = async () => {
  formRef.value.validate(async (valid) => {
    if (valid) {
      if (dialogType.value === 'add') {
        // 使用表单中填写的设备ID，如果为空则生成默认值
        const deviceId = currentDevice.device_id || `DEV_${Date.now()}`
        const success = await deviceStore.createDevice({
          ...currentDevice,
          device_id: deviceId
        })
        if (success) {
          // 记录操作日志
          console.log('Recording operation log for new device:', deviceId, currentDevice.device_name)
          await operationLogStore.recordLog('新增设备', deviceId, `新增设备: ${currentDevice.device_name}`)
          console.log('Operation log recorded successfully')
          dialogVisible.value = false
          // 重新获取设备列表
          await fetchDevices()
        }
      } else {
        // 更新现有设备 - 只提交可编辑字段
        const updateData = {
          device_name: currentDevice.device_name,
          location: currentDevice.location
        }
        const success = await deviceStore.updateDevice(originalDeviceId.value, updateData)
        if (success) {
          // 记录操作日志
          await operationLogStore.recordLog('编辑设备', originalDeviceId.value, `编辑设备: ${currentDevice.device_name}`)
          dialogVisible.value = false
          // 重新获取设备列表
          await fetchDevices()
        }
      }
    } else {
      return false
    }
  })
}

// 从deviceStore获取设备列表
const fetchDevices = async () => {
  console.log('fetchDevices called')
  await deviceStore.getDeviceList()
  console.log('Devices fetched:', deviceStore.deviceList)
  console.log('Device list length:', deviceStore.deviceList.length)
}

// 初始化设备列表
onMounted(() => {
  console.log('onMounted called')
  fetchDevices()
})
</script>

<style scoped>
.device-manage {
  height: 100%;
}

.device-manage h2 {
  font-size: 20px;
  margin: 0 0 20px 0;
  color: #303133;
}

.operation-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding: 0 10px;
}

.left-buttons {
  display: flex;
  gap: 10px;
}

.right-search {
  display: flex;
  align-items: center;
}

/* 表格样式 */
.el-table {
  margin-top: 10px;
}

/* 对话框样式 */
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

/* 表单提示样式 */
.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
  line-height: 1.4;
}
</style>