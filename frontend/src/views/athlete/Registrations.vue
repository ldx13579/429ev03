<template>
  <div class="registrations-container">
    <el-card>
      <template #header>
        <div class="header-row">
          <span class="card-title">我的报名</span>
          <el-select v-model="statusFilter" placeholder="全部状态" clearable @change="handleFilterChange">
            <el-option label="待审核" value="pending" />
            <el-option label="已通过" value="confirmed" />
            <el-option label="已拒绝" value="rejected" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </div>
      </template>

      <el-table :data="filteredRegistrations" style="width: 100%" v-loading="loading" stripe>
        <el-table-column prop="sport_name" label="项目名称" width="150" />
        <el-table-column prop="sport_category" label="项目类别" width="120">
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
        <el-table-column prop="updated_at" label="最后更新" width="160" />
        <el-table-column label="检录状态" width="120">
          <template #default="scope">
            <template v-if="scope.row.status === 'confirmed'">
              <el-tag :type="scope.row.is_checked_in ? 'success' : 'warning'" size="small">
                {{ scope.row.is_checked_in ? '已检录' : '未检录' }}
              </el-tag>
            </template>
            <template v-else>
              <span class="text-muted">-</span>
            </template>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="scope">
            <template v-if="scope.row.status === 'pending'">
              <el-button type="primary" size="small" link @click="showModifyDialog(scope.row)">
                修改项目
              </el-button>
              <el-button type="danger" size="small" link @click="handleCancel(scope.row)">
                取消报名
              </el-button>
            </template>
            <template v-else-if="scope.row.status === 'confirmed'">
              <el-button type="primary" size="small" link @click="showRegDetail(scope.row)">
                查看详情
              </el-button>
              <el-button type="warning" size="small" link @click="showQRCode(scope.row)">
                检录二维码
              </el-button>
            </template>
            <template v-else-if="scope.row.status === 'rejected'">
              <el-button type="primary" size="small" link @click="$router.push('/athlete/sports')">
                重新报名
              </el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="filteredRegistrations.length === 0 && !loading" description="暂无报名记录" />
    </el-card>

    <el-dialog v-model="modifyDialogVisible" title="修改报名项目" width="500px">
      <el-form label-width="100px">
        <el-form-item label="当前项目">
          <el-tag>{{ modifyingReg?.sport_name }}</el-tag>
        </el-form-item>
        <el-form-item label="新的项目">
          <el-select
            v-model="newSportId"
            placeholder="请选择新项目"
            style="width: 100%"
            @change="handleSportSelect"
          >
            <el-option
              v-for="sport in availableSports"
              :key="sport.id"
              :label="`${sport.name} (${sport.current_participants}/${sport.max_participants})`"
              :value="sport.id"
              :disabled="sport.is_full || sport.is_registered"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button type="primary" :disabled="!newSportId" @click="confirmModify">
          确认修改
        </el-button>
        <el-button @click="modifyDialogVisible = false">取消</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="detailDialogVisible" title="报名详情" width="550px">
      <el-descriptions :column="1" border v-if="selectedReg">
        <el-descriptions-item label="参赛号">
          <span class="reg-number-detail">
            <el-icon><Award /></el-icon>
            {{ selectedReg.registration_number }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="运动员姓名">{{ selectedReg.athlete_name }}</el-descriptions-item>
        <el-descriptions-item label="单位">{{ selectedReg.athlete_unit }}</el-descriptions-item>
        <el-descriptions-item label="项目名称">{{ selectedReg.sport_name }}</el-descriptions-item>
        <el-descriptions-item label="项目类别">{{ selectedReg.sport_category }}</el-descriptions-item>
        <el-descriptions-item label="报名状态">
          <el-tag :type="getStatusType(selectedReg.status)">
            {{ getStatusText(selectedReg.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="检录状态">
          <template v-if="selectedReg.status === 'confirmed'">
            <el-tag :type="selectedReg.is_checked_in ? 'success' : 'warning'">
              {{ selectedReg.is_checked_in ? '已检录' : '未检录' }}
            </el-tag>
            <span v-if="selectedReg.checked_in_at" style="margin-left: 10px; color: #909399;">
              检录时间: {{ selectedReg.checked_in_at }}
            </span>
          </template>
          <span v-else class="text-muted">-</span>
        </el-descriptions-item>
        <el-descriptions-item label="报名时间">{{ selectedReg.created_at }}</el-descriptions-item>
        <el-descriptions-item label="审核时间">{{ selectedReg.updated_at }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button v-if="selectedReg?.status === 'confirmed'" type="warning" @click="showQRCode(selectedReg); detailDialogVisible = false">
          查看检录二维码
        </el-button>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="qrDialogVisible" title="检录二维码" width="400px">
      <div class="qr-dialog-content" v-if="qrReg">
        <div class="qr-header">
          <h3>{{ qrReg.sport_name }}</h3>
          <p class="athlete-info">{{ qrReg.athlete_name }} | {{ qrReg.athlete_unit }}</p>
          <p class="reg-number">参赛号: {{ qrReg.registration_number }}</p>
        </div>
        <div class="qr-code-wrapper">
          <img :src="qrCodeUrl" alt="检录二维码" class="qr-code" />
          <p class="qr-hint">请出示此二维码给检录人员扫描</p>
        </div>
        <div class="qr-footer">
          <el-tag :type="qrReg.is_checked_in ? 'success' : 'warning'" size="large">
            <el-icon style="margin-right: 5px;"><Check /></el-icon>
            {{ qrReg.is_checked_in ? '已检录' : '待检录' }}
          </el-tag>
        </div>
      </div>
      <template #footer>
        <el-button @click="qrDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Award, Check } from '@element-plus/icons-vue'
import { registrationsApi, sportsApi, checkinApi } from '../../api'

const loading = ref(false)
const registrations = ref([])
const statusFilter = ref('')
const modifyDialogVisible = ref(false)
const modifyingReg = ref(null)
const newSportId = ref(null)
const availableSports = ref([])
const detailDialogVisible = ref(false)
const selectedReg = ref(null)
const qrDialogVisible = ref(false)
const qrReg = ref(null)
const qrCodeUrl = ref('')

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
    const res = await registrationsApi.getRegistrations()
    registrations.value = res.data.registrations
      .slice()
      .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
  } catch (error) {
    console.error('获取报名记录失败:', error)
  } finally {
    loading.value = false
  }
}

const handleFilterChange = () => {
  // 过滤逻辑在 computed 中处理
}

const handleCancel = async (reg) => {
  try {
    await ElMessageBox.confirm(
      `确定要取消「${reg.sport_name}」的报名吗？`,
      '确认取消',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await registrationsApi.cancelRegistration(reg.id)
    ElMessage.success('报名已取消')
    await fetchRegistrations()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '取消失败')
    }
  }
}

const showModifyDialog = async (reg) => {
  modifyingReg.value = reg
  newSportId.value = null
  modifyDialogVisible.value = true
  
  try {
    const res = await sportsApi.getSports()
    availableSports.value = res.data.sports.filter(s => s.id !== reg.sport_id)
  } catch (error) {
    console.error('获取项目列表失败:', error)
  }
}

const handleSportSelect = () => {
  // 选择项目时的处理
}

const confirmModify = async () => {
  if (!newSportId.value) {
    ElMessage.warning('请选择新项目')
    return
  }

  try {
    await registrationsApi.updateRegistration(modifyingReg.value.id, newSportId.value)
    ElMessage.success('报名项目已修改，需要重新审核')
    modifyDialogVisible.value = false
    await fetchRegistrations()
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '修改失败')
  }
}

const showRegDetail = (reg) => {
  selectedReg.value = reg
  detailDialogVisible.value = true
}

const showQRCode = async (reg) => {
  qrReg.value = reg
  qrDialogVisible.value = true
  
  if (reg.checkin_token) {
    qrCodeUrl.value = `https://api.qrserver.com/v1/create-qr-code/?size=256x256&data=${encodeURIComponent(reg.checkin_token)}`
  }
}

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

.qr-dialog-content {
  text-align: center;
  padding: 10px;
}

.qr-header {
  margin-bottom: 20px;
}

.qr-header h3 {
  margin: 0 0 10px 0;
  font-size: 20px;
  color: #303133;
}

.qr-header .athlete-info {
  margin: 0 0 5px 0;
  color: #606266;
  font-size: 14px;
}

.qr-header .reg-number {
  margin: 0;
  color: #409eff;
  font-weight: bold;
  font-size: 16px;
}

.qr-code-wrapper {
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 20px;
}

.qr-code {
  width: 256px;
  height: 256px;
  border: 4px solid white;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.qr-hint {
  margin: 15px 0 0 0;
  color: #909399;
  font-size: 14px;
}

.qr-footer {
  display: flex;
  justify-content: center;
}
</style>
