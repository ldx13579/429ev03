<template>
  <div class="checkin-container">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="header-row">
              <span class="card-title">项目检录管理</span>
              <el-select
                v-model="selectedSportId"
                placeholder="选择项目"
                style="width: 250px"
                @change="handleSportChange"
                clearable
              >
                <el-option
                  v-for="sport in availableSports"
                  :key="sport.id"
                  :label="`${sport.name} (${sport.checked_in_count}/${sport.current_participants} 已检录)`"
                  :value="sport.id"
                />
              </el-select>
            </div>
          </template>

          <el-row :gutter="20" v-if="selectedSport">
            <el-col :span="6">
              <el-card class="stat-card">
                <div class="stat-item">
                  <div class="stat-value">{{ selectedSport.current_participants }}</div>
                  <div class="stat-label">总报名数</div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card class="stat-card checked">
                <div class="stat-item">
                  <div class="stat-value">{{ selectedSport.checked_in_count }}</div>
                  <div class="stat-label">已检录</div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card class="stat-card pending">
                <div class="stat-item">
                  <div class="stat-value">{{ selectedSport.current_participants - selectedSport.checked_in_count }}</div>
                  <div class="stat-label">未检录</div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card class="stat-card">
                <div class="stat-item">
                  <div class="stat-value">{{ checkinPercentage }}%</div>
                  <div class="stat-label">检录完成率</div>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="header-row">
              <span class="card-title">扫码检录</span>
            </div>
          </template>
          <div class="scan-section">
            <el-input
              v-model="scanToken"
              placeholder="请扫描运动员二维码或输入检录令牌"
              size="large"
              @keyup.enter="handleScan"
              clearable
            >
              <template #append>
                <el-button type="primary" @click="handleScan" :loading="scanLoading">
                  检录
                </el-button>
              </template>
            </el-input>
            <div class="scan-hint">
              <el-icon :size="16"><InfoFilled /></el-icon>
              <span>使用扫码枪扫描运动员检录二维码，或手动输入检录令牌</span>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="header-row">
              <span class="card-title">检录状态</span>
              <el-select v-model="statusFilter" placeholder="全部" clearable style="width: 100px">
                <el-option label="已检录" value="checked_in" />
                <el-option label="未检录" value="not_checked" />
              </el-select>
            </div>
          </template>
          <el-table
            :data="filteredRegistrations"
            style="width: 100%"
            v-loading="loading"
            max-height="400"
            stripe
          >
            <el-table-column prop="athlete_name" label="运动员" width="100" />
            <el-table-column prop="athlete_unit" label="单位" width="120" />
            <el-table-column prop="registration_number" label="参赛号" width="120" />
            <el-table-column prop="is_checked_in" label="状态" width="100">
              <template #default="scope">
                <el-tag :type="scope.row.is_checked_in ? 'success' : 'warning'" size="small">
                  {{ scope.row.is_checked_in ? '已检录' : '未检录' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="checked_in_at" label="检录时间" width="160">
              <template #default="scope">
                {{ scope.row.checked_in_at || '-' }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120" fixed="right">
              <template #default="scope">
                <template v-if="!scope.row.is_checked_in">
                  <el-button
                    type="primary"
                    size="small"
                    @click="handleManualCheckin(scope.row)"
                  >
                    手动检录
                  </el-button>
                </template>
                <template v-else>
                  <el-button
                    type="danger"
                    size="small"
                    link
                    @click="handleCancelCheckin(scope.row)"
                  >
                    取消
                  </el-button>
                </template>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="recentCheckinVisible" title="检录结果" width="400px" :close-on-click-modal="false">
      <div class="checkin-result" :class="recentCheckinResult?.success ? 'success' : 'error'">
        <el-icon :size="60">
          <SuccessFilled v-if="recentCheckinResult?.success" />
          <WarningFilled v-else />
        </el-icon>
        <h3>{{ recentCheckinResult?.message }}</h3>
        <div v-if="recentCheckinResult?.data" class="checkin-info">
          <p><strong>运动员：</strong>{{ recentCheckinResult.data.athlete_name }}</p>
          <p><strong>单位：</strong>{{ recentCheckinResult.data.athlete_unit }}</p>
          <p><strong>参赛号：</strong>{{ recentCheckinResult.data.registration_number }}</p>
          <p><strong>检录时间：</strong>{{ recentCheckinResult.data.checked_in_at }}</p>
        </div>
      </div>
      <template #footer>
        <el-button type="primary" @click="recentCheckinVisible = false">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { InfoFilled, SuccessFilled, WarningFilled } from '@element-plus/icons-vue'
import { checkinApi, sportsApi } from '../../api'

const loading = ref(false)
const scanLoading = ref(false)
const availableSports = ref([])
const selectedSportId = ref(null)
const selectedSport = ref(null)
const registrations = ref([])
const statusFilter = ref('')
const scanToken = ref('')
const recentCheckinVisible = ref(false)
const recentCheckinResult = ref(null)

const checkinPercentage = computed(() => {
  if (!selectedSport.value) return 0
  const total = selectedSport.value.current_participants || 0
  const checked = selectedSport.value.checked_in_count || 0
  if (total === 0) return 0
  return Math.round((checked / total) * 1000) / 10
})

const filteredRegistrations = computed(() => {
  if (!statusFilter.value) {
    return registrations.value
  }
  return registrations.value.filter(r => {
    if (statusFilter.value === 'checked_in') return r.is_checked_in
    if (statusFilter.value === 'not_checked') return !r.is_checked_in
    return true
  })
})

const fetchSports = async () => {
  try {
    const res = await sportsApi.getSports()
    availableSports.value = res.data.sports
      .filter(s => s.checkin_required)
      .map(s => ({
        ...s,
        checked_in_count: s.checked_in_count || 0
      }))
  } catch (error) {
    console.error('获取项目列表失败:', error)
  }
}

const handleSportChange = async (sportId) => {
  if (!sportId) {
    selectedSport.value = null
    registrations.value = []
    return
  }

  loading.value = true
  try {
    const sport = availableSports.value.find(s => s.id === sportId)
    selectedSport.value = sport

    const res = await checkinApi.getSportRegistrations(sportId)
    registrations.value = res.data.registrations || []
  } catch (error) {
    console.error('获取检录列表失败:', error)
    ElMessage.error('获取检录列表失败')
  } finally {
    loading.value = false
  }
}

const handleScan = async () => {
  if (!scanToken.value.trim()) {
    ElMessage.warning('请输入检录令牌')
    return
  }

  scanLoading.value = true
  try {
    const res = await checkinApi.scanCheckin(scanToken.value.trim())
    recentCheckinResult.value = {
      success: true,
      message: '检录成功！',
      data: res.data.registration
    }
    recentCheckinVisible.value = true
    scanToken.value = ''
    
    if (selectedSportId.value) {
      await handleSportChange(selectedSportId.value)
    }
    await fetchSports()
  } catch (error) {
    recentCheckinResult.value = {
      success: false,
      message: error.response?.data?.error || '检录失败'
    }
    recentCheckinVisible.value = true
  } finally {
    scanLoading.value = false
  }
}

const handleManualCheckin = async (reg) => {
  try {
    await ElMessageBox.confirm(
      `确定要为「${reg.athlete_name}」手动检录吗？`,
      '确认检录',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    const res = await checkinApi.manualCheckin(reg.id)
    ElMessage.success('检录成功')
    recentCheckinResult.value = {
      success: true,
      message: '检录成功！',
      data: res.data.registration
    }
    recentCheckinVisible.value = true
    
    if (selectedSportId.value) {
      await handleSportChange(selectedSportId.value)
    }
    await fetchSports()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '检录失败')
    }
  }
}

const handleCancelCheckin = async (reg) => {
  try {
    await ElMessageBox.confirm(
      `确定要取消「${reg.athlete_name}」的检录吗？`,
      '确认取消',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await checkinApi.cancelCheckin(reg.id)
    ElMessage.success('已取消检录')
    
    if (selectedSportId.value) {
      await handleSportChange(selectedSportId.value)
    }
    await fetchSports()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '取消失败')
    }
  }
}

onMounted(() => {
  fetchSports()
})
</script>

<style scoped>
.checkin-container {
  padding: 0;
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

.stat-card {
  text-align: center;
}

.stat-card.checked {
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
}

.stat-card.pending {
  background: linear-gradient(135deg, #e6a23c 0%, #ebb563 100%);
}

.stat-card.checked .stat-value,
.stat-card.checked .stat-label,
.stat-card.pending .stat-value,
.stat-card.pending .stat-label {
  color: white;
}

.stat-item {
  padding: 10px 0;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #409eff;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.scan-section {
  padding: 20px;
}

.scan-hint {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 15px;
  color: #909399;
  font-size: 13px;
}

.checkin-result {
  text-align: center;
  padding: 20px;
}

.checkin-result.success {
  color: #67c23a;
}

.checkin-result.error {
  color: #f56c6c;
}

.checkin-result h3 {
  margin: 15px 0;
  font-size: 20px;
}

.checkin-info {
  text-align: left;
  background-color: #f5f7fa;
  padding: 15px;
  border-radius: 8px;
  margin-top: 15px;
}

.checkin-info p {
  margin: 8px 0;
  color: #606266;
}
</style>
