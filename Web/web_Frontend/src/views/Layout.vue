<template>
  <div class="layout-container">
    <!-- 顶部导航栏 -->
    <el-header height="60px" class="header">
      <div class="header-left">
        <h1>抽油机远程监控系统</h1>
      </div>
      <div class="header-right">
        <el-dropdown @command="handleUserCommand">
          <span class="user-avatar-trigger">
            <el-icon><User /></el-icon>
            {{ authStore.user?.username || '用户' }}
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">个人中心</el-dropdown-item>
              <el-dropdown-item divided command="logout" style="color: var(--el-color-error);">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </el-header>
    
    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 左侧菜单栏 -->
      <el-aside width="200px" class="sidebar">
        <el-menu
          :default-active="activeMenu"
          class="el-menu-vertical-demo"
          @select="handleMenuSelect"
        >
          <el-menu-item index="/dashboard/device-manage">
            <el-icon><Monitor /></el-icon>
            <span>设备管理</span>
          </el-menu-item>
          <el-menu-item index="/dashboard">
            <el-icon><House /></el-icon>
            <span>设备监控</span>
          </el-menu-item>
          <el-menu-item index="/dashboard/param-user">
            <el-icon><Setting /></el-icon>
            <span>用户参数设置</span>
          </el-menu-item>
          <el-menu-item index="/dashboard/alarm">
            <el-icon><Bell /></el-icon>
            <span>故障报警处理</span>
          </el-menu-item>
          <el-menu-item index="/dashboard/operation-log">
            <el-icon><Document /></el-icon>
            <span>操作日志</span>
          </el-menu-item>
          <el-menu-item index="/dashboard/io-monitor">
            <el-icon><Connection /></el-icon>
            <span>IO监控</span>
          </el-menu-item>

        </el-menu>
      </el-aside>
      
      <!-- 右侧内容 -->
      <el-main class="content">
        <router-view />
      </el-main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useDeviceStore } from '../stores/device'
import { ElMessage } from 'element-plus'
import { House, Monitor, Setting, Lock, Connection, Document, Bell, User } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const deviceStore = useDeviceStore()

// 当前激活的菜单
const activeMenu = computed(() => {
  return route.path
})

// 处理菜单选择
const handleMenuSelect = (key) => {
  router.push(key)
}

// 处理用户命令
const handleUserCommand = async (command) => {
  switch (command) {
    case 'profile':
      // 个人中心功能，暂未实现
      ElMessage.info('个人中心功能开发中')
      break
    case 'logout':
      await authStore.logout()
      ElMessage.success('退出登录成功')
      router.replace('/login')
      break
    default:
      break
  }
}

// 初始化设备列表
onMounted(() => {
  deviceStore.getDeviceList()
})
</script>

<style scoped>
.layout-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background-color: #409eff;
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.header-left h1 {
  font-size: 18px;
  margin: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.user-info {
  font-size: 14px;
}

.main-content {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.sidebar {
  background-color: #f5f7fa;
  border-right: 1px solid #e4e7ed;
}

.content {
  background-color: #f5f7fa;
  padding: 20px;
  overflow-y: auto;
}

.el-menu-vertical-demo {
  height: 100%;
  border-right: none;
}
</style>