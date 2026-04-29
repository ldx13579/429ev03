<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon blue">
              <el-icon :size="32"><User /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.totalAthletes }}</div>
              <div class="stat-label">本单位运动员</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon yellow">
              <el-icon :size="32"><Clock /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.pending }}</div>
              <div class="stat-label">待审核报名</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon green">
              <el-icon :size="32"><CircleCheck /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.confirmed }}</div>
              <div class="stat-label">已通过审核</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon red">
              <el-icon :size="32"><Close /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.rejected }}</div>
              <div class="stat-label">已拒绝</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="header-row">
              <span class="card-title">待审核报名</span>
              <el-button type="primary" link @click="$router.push('/coach/registrations')">
                去审核
              </el-button>
            </div>
          </template>
          <el-table :data="pendingRegistrations" style="width: 100%" v-loading="loading" size="small">
            <el-table-column prop="athlete_name" label="运动员" width="100" />
            <el-table-column prop="sport_name" label="项目" width="120" />
            <el-table-column prop="sport_category" label="类别" width="100">
              <template #default="scope">
                <el-tag size="small">{{ scope.row.sport_category }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="报名时间" />
          </el-table>
          <el-empty v-if="pendingRegistrations.length === 0 && !loading" description="暂无待审核报名" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span class="card-title">快捷操作</span>
          </template>
          <div class="quick-actions">
            <el-button type="primary" size="large" @click="$router.push('/coach/registrations')">
              <el-icon><DocumentChecked /></el-icon>
              审核报名
            </el-button>
            <el-button type="success" size="large" @click="handleExport">
              <el-icon><Download /></el-icon>
              导出汇总表
            </el-button>
            <el-button type="primary" size="large" @click="$router.push('/coach/sports')">
              <el-icon><Plus /></el-icon>
              新建项目
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { User, Clock, CircleCheck, Close, DocumentChecked, Download, Plus } from '@element-plus/icons-vue'
import { coachApi } from '../../api'

const loading = ref(false)
const stats = ref({
  totalAthletes: 0,
  pending: 0,
  confirmed: 0,
  rejected: 0
})
const pendingRegistrations = ref([])

const fetchData = async () => {
  loading.value = true
  try {
    const [regsRes, athletesRes] = await Promise.all([
      coachApi.getRegistrations(),
      coachApi.getAthletes()
    ])
    
    const allRegs = regsRes.data.registrations
    stats.value = {
      totalAthletes: athletesRes.data.athletes.length,
      pending: allRegs.filter(r => r.status === 'pending').length,
      confirmed: allRegs.filter(r => r.status === 'confirmed').length,
      rejected: allRegs.filter(r => r.status === 'rejected').length
    }
    
    pendingRegistrations.value = allRegs
      .filter(r => r.status === 'pending')
      .slice(0, 5)
  } catch (error) {
    console.error('获取数据失败:', error)
  } finally {
    loading.value = false
  }
}

const handleExport = async () => {
  try {
    const res = await coachApi.exportRegistrations()
    const blob = new Blob([res.data], {
      type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `报名汇总表_${new Date().toISOString().slice(0, 10)}.xlsx`
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (error) {
    ElMessage.error('导出失败')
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

.stat-icon.yellow {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: #fff;
}

.stat-icon.green {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  color: #fff;
}

.stat-icon.red {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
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

.header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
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
</style>
