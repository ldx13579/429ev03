<template>
  <div class="registrations-container">
    <el-card>
      <template #header>
        <div class="header-row">
          <span class="card-title">报名审核</span>
          <div class="actions">
            <el-select v-model="statusFilter" placeholder="全部状态" clearable style="width: 120px">
              <el-option label="待审核" value="pending" />
              <el-option label="已通过" value="confirmed" />
              <el-option label="已拒绝" value="rejected" />
              <el-option label="已取消" value="cancelled" />
            </el-select>
            <el-button type="success" @click="handleExport">
              <el-icon><Download /></el-icon>
              导出汇总表
            </el-button>
          </div>
        </div>
      </template>

      <el-table :data="filteredRegistrations" style="width: 100%" v-loading="loading" stripe>
        <el-table-column prop="athlete_name" label="运动员姓名" width="120" />
        <el-table-column prop="athlete_unit" label="单位" width="120" />
        <el-table-column prop="sport_name" label="项目名称" width="120" />
        <el-table-column prop="sport_category" label="项目类别" width="100">
          <template #default="scope">
            <el-tag>{{ scope.row.sport_category }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="报名状态" width="120">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="registration_number" label="参赛号" width="160">
          <template #default="scope">
            <span v-if="scope.row.registration_number" class="reg-number">
              <el-icon><Award /></el-icon>
              {{ scope.row.registration_number }}
            </span>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="报名时间" width="160" />
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="scope">
            <template v-if="scope.row.status === 'pending'">
              <el-button type="success" size="small" @click="handleApprove(scope.row)">
                通过
              </el-button>
              <el-button type="danger" size="small" @click="handleReject(scope.row)">
                拒绝
              </el-button>
              <el-button type="primary" size="small" link @click="showChangeSportDialog(scope.row)">
                调整项目
              </el-button>
            </template>
            <template v-else>
              <el-button type="primary" size="small" link @click="showDetail(scope.row)">
                查看
              </el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="filteredRegistrations.length === 0 && !loading" description="暂无报名记录" />
    </el-card>

    <el-dialog v-model="changeSportVisible" title="调整报名项目" width="500px">
      <el-form label-width="100px">
        <el-form-item label="当前项目">
          <el-tag>{{ modifyingReg?.sport_name }}</el-tag>
        </el-form-item>
        <el-form-item label="运动员">
          <span>{{ modifyingReg?.athlete_name }}</span>
        </el-form-item>
        <el-form-item label="调整到">
          <el-select
            v-model="newSportId"
            placeholder="请选择新项目"
            style="width: 100%"
          >
            <el-option
              v-for="sport in availableSports"
              :key="sport.id"
              :label="`${sport.name} (${sport.current_participants}/${sport.max_participants})`"
              :value="sport.id"
              :disabled="sport.is_full"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button type="primary" :disabled="!newSportId" @click="confirmChangeSport">
          确认调整
        </el-button>
        <el-button @click="changeSportVisible = false">取消</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="detailVisible" title="报名详情" width="500px">
      <el-descriptions :column="1" border v-if="selectedReg">
        <el-descriptions-item label="运动员姓名">{{ selectedReg.athlete_name }}</el-descriptions-item>
        <el-descriptions-item label="单位">{{ selectedReg.athlete_unit }}</el-descriptions-item>
        <el-descriptions-item label="项目名称">{{ selectedReg.sport_name }}</el-descriptions-item>
        <el-descriptions-item label="项目类别">{{ selectedReg.sport_category }}</el-descriptions-item>
        <el-descriptions-item label="报名状态">
          <el-tag :type="getStatusType(selectedReg.status)">
            {{ getStatusText(selectedReg.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="参赛号">
          <span v-if="selectedReg.registration_number" class="reg-number-detail">
            <el-icon><Award /></el-icon>
            {{ selectedReg.registration_number }}
          </span>
          <span v-else class="text-muted">-</span>
        </el-descriptions-item>
        <el-descriptions-item label="报名时间">{{ selectedReg.created_at }}</el-descriptions-item>
        <el-descriptions-item label="最后更新">{{ selectedReg.updated_at }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Download, Award } from '@element-plus/icons-vue'
import { coachApi, sportsApi } from '../../api'

const loading = ref(false)
const registrations = ref([])
const statusFilter = ref('')
const changeSportVisible = ref(false)
const modifyingReg = ref(null)
const newSportId = ref(null)
const availableSports = ref([])
const detailVisible = ref(false)
const selectedReg = ref(null)

const filteredRegistrations = computed(() => {
  if (!statusFilter.value) {
    return registrations.value
  }
  return registrations.value.filter(r => r.status === statusFilter.value)
})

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

const fetchRegistrations = async () => {
  loading.value = true
  try {
    const res = await coachApi.getRegistrations()
    registrations.value = res.data.registrations
      .slice()
      .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
  } catch (error) {
    console.error('获取报名记录失败:', error)
  } finally {
    loading.value = false
  }
}

const handleApprove = async (reg) => {
  try {
    await ElMessageBox.confirm(
      `确定要通过「${reg.athlete_name}」的「${reg.sport_name}」报名申请吗？`,
      '确认通过',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    loading.value = true
    await coachApi.approveRegistration(reg.id)
    ElMessage.success('审核通过')
    await fetchRegistrations()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '操作失败')
    }
  } finally {
    loading.value = false
  }
}

const handleReject = async (reg) => {
  try {
    await ElMessageBox.confirm(
      `确定要拒绝「${reg.athlete_name}」的「${reg.sport_name}」报名申请吗？`,
      '确认拒绝',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    loading.value = true
    await coachApi.rejectRegistration(reg.id)
    ElMessage.success('已拒绝')
    await fetchRegistrations()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '操作失败')
    }
  } finally {
    loading.value = false
  }
}

const showChangeSportDialog = async (reg) => {
  modifyingReg.value = reg
  newSportId.value = null
  changeSportVisible.value = true
  
  try {
    const res = await sportsApi.getSports()
    availableSports.value = res.data.sports.filter(s => s.id !== reg.sport_id)
  } catch (error) {
    console.error('获取项目列表失败:', error)
  }
}

const confirmChangeSport = async () => {
  if (!newSportId.value) {
    ElMessage.warning('请选择新项目')
    return
  }

  try {
    loading.value = true
    await coachApi.changeSport(modifyingReg.value.id, newSportId.value)
    ElMessage.success('项目已调整，需要重新审核')
    changeSportVisible.value = false
    await fetchRegistrations()
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '调整失败')
  } finally {
    loading.value = false
  }
}

const showDetail = (reg) => {
  selectedReg.value = reg
  detailVisible.value = true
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

watch(statusFilter, () => {
  // 过滤逻辑在 computed 中处理
})

onMounted(() => {
  fetchRegistrations()
})
</script>

<style scoped>
.registrations-container {
  padding: 10px;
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

.actions {
  display: flex;
  gap: 12px;
}

.reg-number {
  color: #409eff;
  font-weight: bold;
  display: flex;
  align-items: center;
  gap: 4px;
}

.reg-number-detail {
  color: #409eff;
  font-weight: bold;
  font-size: 18px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.text-muted {
  color: #909399;
}
</style>
