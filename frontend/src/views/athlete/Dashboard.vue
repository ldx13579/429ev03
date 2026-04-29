<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon blue">
              <el-icon :size="32"><Trophy /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.totalSports }}</div>
              <div class="stat-label">可报项目数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon green">
              <el-icon :size="32"><Document /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.myRegistrations }}</div>
              <div class="stat-label">我已报名</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon orange">
              <el-icon :size="32"><CircleCheck /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.confirmed }}</div>
              <div class="stat-label">已通过审核</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="16">
        <el-card>
          <template #header>
            <span class="card-title">最近报名</span>
            <el-button type="primary" link @click="$router.push('/athlete/registrations')">
              查看全部
            </el-button>
          </template>
          <el-table :data="recentRegistrations" style="width: 100%" v-loading="loading">
            <el-table-column prop="sport_name" label="项目名称" />
            <el-table-column prop="sport_category" label="项目类别" />
            <el-table-column prop="status" label="状态">
              <template #default="scope">
                <el-tag :type="getStatusType(scope.row.status)">
                  {{ getStatusText(scope.row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="registration_number" label="参赛号">
              <template #default="scope">
                <span v-if="scope.row.registration_number" class="reg-number">
                  {{ scope.row.registration_number }}
                </span>
                <span v-else class="text-muted">-</span>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="报名时间" />
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>
            <span class="card-title">快捷操作</span>
          </template>
          <div class="quick-actions">
            <el-button type="primary" size="large" @click="$router.push('/athlete/sports')">
              <el-icon><Plus /></el-icon>
              报名新项目
            </el-button>
            <el-button type="primary" size="large" @click="$router.push('/athlete/registrations')">
              <el-icon><List /></el-icon>
              查看我的报名
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Trophy, Document, CircleCheck, Plus, List } from '@element-plus/icons-vue'
import { sportsApi, registrationsApi } from '../../api'

const loading = ref(false)
const stats = ref({
  totalSports: 0,
  myRegistrations: 0,
  confirmed: 0
})
const recentRegistrations = ref([])

const getStatusType = (status) => {
  const types = {
    pending: 'warning',
    confirmed: 'success',
    rejected: 'danger',
    cancelled: 'info'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    pending: '待审核',
    confirmed: '已通过',
    rejected: '已拒绝',
    cancelled: '已取消'
  }
  return texts[status] || status
}

const fetchData = async () => {
  loading.value = true
  try {
    const [sportsRes, regsRes] = await Promise.all([
      sportsApi.getSports(),
      registrationsApi.getRegistrations()
    ])
    
    stats.value.totalSports = sportsRes.data.sports.length
    stats.value.myRegistrations = regsRes.data.registrations.filter(r => r.status !== 'cancelled').length
    stats.value.confirmed = regsRes.data.registrations.filter(r => r.status === 'confirmed').length
    
    recentRegistrations.value = regsRes.data.registrations
      .slice()
      .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
      .slice(0, 5)
  } catch (error) {
    console.error('获取数据失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.dashboard {
  padding: 10px;
}

.stat-card {
  cursor: pointer;
  transition: transform 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-content {
  display: flex;
  align-items: center;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
}

.stat-icon.blue {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.stat-icon.green {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  color: #fff;
}

.stat-icon.orange {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: #fff;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}

.card-title {
  font-weight: bold;
  font-size: 16px;
}

.quick-actions {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.quick-actions .el-button {
  width: 100%;
  justify-content: center;
}

.reg-number {
  font-weight: bold;
  color: #409eff;
}

.text-muted {
  color: #909399;
}
</style>
