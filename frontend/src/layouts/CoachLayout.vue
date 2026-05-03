<template>
  <el-container class="layout-container">
    <el-aside width="200px" class="aside">
      <div class="logo">
        <el-icon :size="24"><Trophy /></el-icon>
        <span class="logo-text">运动会管理</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        class="el-menu-vertical"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409eff"
        router
      >
        <el-menu-item index="/coach">
          <el-icon><HomeFilled /></el-icon>
          <span>首页</span>
        </el-menu-item>
        <el-menu-item index="/coach/registrations">
          <el-icon><DocumentChecked /></el-icon>
          <span>报名审核</span>
        </el-menu-item>
        <el-menu-item index="/coach/results">
          <el-icon><Edit /></el-icon>
          <span>成绩录入</span>
        </el-menu-item>
        <el-menu-item index="/coach/checkin">
          <el-icon><Tickets /></el-icon>
          <span>检录管理</span>
        </el-menu-item>
        <el-menu-item index="/coach/standings">
          <el-icon><Medal /></el-icon>
          <span>奖牌榜</span>
        </el-menu-item>
        <el-menu-item index="/coach/sports">
          <el-icon><List /></el-icon>
          <span>项目管理</span>
        </el-menu-item>
        <el-menu-item index="/coach/announcements">
          <el-icon><Bell /></el-icon>
          <span>公告管理</span>
        </el-menu-item>
        <el-menu-item index="/coach/messages">
          <el-icon><ChatDotRound /></el-icon>
          <span>消息中心</span>
          <el-badge :value="unreadCount" :hidden="unreadCount === 0" class="msg-badge" />
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="user-info">
          <el-tag type="warning">教练/领队</el-tag>
          <span class="user-name">{{ userInfo?.name }}</span>
          <span class="user-unit">({{ userInfo?.unit }})</span>
        </div>
        <el-button type="text" @click="handleLogout">
          <el-icon><SwitchButton /></el-icon>
          退出登录
        </el-button>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Trophy, HomeFilled, DocumentChecked, List, SwitchButton, Edit, Medal, Bell, ChatDotRound, Tickets } from '@element-plus/icons-vue'
import { authApi, messagesApi } from '../api'

const route = useRoute()
const router = useRouter()

const userInfo = ref(null)
const unreadCount = ref(0)
let unreadTimer = null

const activeMenu = computed(() => route.path)

const fetchUnreadCount = async () => {
  try {
    const res = await messagesApi.getUnreadCount()
    unreadCount.value = res.data.unread_count
  } catch (e) {
    console.error('获取未读消息数失败:', e)
  }
}

onMounted(() => {
  const storedUser = localStorage.getItem('user')
  if (storedUser) {
    userInfo.value = JSON.parse(storedUser)
  }
  fetchUnreadCount()
  unreadTimer = setInterval(fetchUnreadCount, 30000)
})

onUnmounted(() => {
  if (unreadTimer) {
    clearInterval(unreadTimer)
  }
})

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await authApi.logout()
    localStorage.removeItem('user')
    ElMessage.success('已退出登录')
    router.push('/login')
  } catch (error) {
    if (error !== 'cancel') {
      console.error(error)
    }
  }
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
}

.aside {
  background-color: #304156;
  overflow: hidden;
}

.logo {
  display: flex;
  align-items: center;
  padding: 20px;
  color: #fff;
  font-size: 18px;
  font-weight: bold;
  border-bottom: 1px solid #3a4a5b;
}

.logo-text {
  margin-left: 10px;
}

.el-menu-vertical {
  border-right: none;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background-color: #fff;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  padding: 0 20px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-name {
  font-weight: bold;
}

.user-unit {
  color: #909399;
  font-size: 14px;
}

.main {
  background-color: #f0f2f5;
  padding: 20px;
}

.msg-badge {
  position: absolute;
  top: 8px;
  right: 20px;
}
</style>
