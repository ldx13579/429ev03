<template>
  <el-container class="layout-container">
    <el-aside width="200px" class="aside">
      <div class="logo">
        <el-icon :size="24"><Trophy /></el-icon>
        <span class="logo-text">运动会报名</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        class="el-menu-vertical"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409eff"
        router
      >
        <el-menu-item index="/athlete">
          <el-icon><HomeFilled /></el-icon>
          <span>首页</span>
        </el-menu-item>
        <el-menu-item index="/athlete/declaration">
          <el-icon><EditPen /></el-icon>
          <span>参赛声明</span>
        </el-menu-item>
        <el-menu-item index="/athlete/sports">
          <el-icon><List /></el-icon>
          <span>浏览项目</span>
        </el-menu-item>
        <el-menu-item index="/athlete/registrations">
          <el-icon><Document /></el-icon>
          <span>我的报名</span>
        </el-menu-item>
        <el-menu-item index="/athlete/results">
          <el-icon><Trophy /></el-icon>
          <span>我的成绩</span>
        </el-menu-item>
        <el-menu-item index="/athlete/standings">
          <el-icon><Medal /></el-icon>
          <span>奖牌榜</span>
        </el-menu-item>
        <el-menu-item index="/athlete/announcements">
          <el-icon><Bell /></el-icon>
          <span>公告通知</span>
        </el-menu-item>
        <el-menu-item index="/athlete/messages">
          <el-icon><ChatDotRound /></el-icon>
          <span>消息中心</span>
          <el-badge :value="unreadCount" :hidden="unreadCount === 0" class="msg-badge" />
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="user-info">
          <el-icon><UserFilled /></el-icon>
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
import { Trophy, HomeFilled, List, Document, UserFilled, SwitchButton, EditPen, Medal, Bell, ChatDotRound } from '@element-plus/icons-vue'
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
  gap: 8px;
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
