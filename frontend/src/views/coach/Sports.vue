<template>
  <div class="sports-container">
    <el-card>
      <template #header>
        <div class="header-row">
          <span class="card-title">项目管理</span>
          <el-button type="primary" @click="showCreateDialog = true">
            <el-icon><Plus /></el-icon>
            新建项目
          </el-button>
        </div>
      </template>

      <el-table :data="sports" style="width: 100%" v-loading="loading" stripe>
        <el-table-column prop="name" label="项目名称" width="150" />
        <el-table-column prop="category" label="项目类别" width="120">
          <template #default="scope">
            <el-tag>{{ scope.row.category }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="max_participants" label="报名情况" width="150">
          <template #default="scope">
            <el-progress
              :percentage="Math.round((scope.row.current_participants / scope.row.max_participants) * 100)"
              :status="scope.row.is_full ? 'exception' : undefined"
              :stroke-width="20"
            >
              <template #default="{ percentage }">
                <span class="progress-text">
                  {{ scope.row.current_participants }} / {{ scope.row.max_participants }}
                </span>
              </template>
            </el-progress>
          </template>
        </el-table-column>
        <el-table-column prop="event_time" label="比赛时间" width="160" />
        <el-table-column prop="location" label="比赛地点" width="120" />
        <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip>
          <template #default="scope">
            <span>{{ scope.row.description || '暂无描述' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80">
          <template #default="scope">
            <el-tag :type="scope.row.is_full ? 'danger' : 'success'" size="small">
              {{ scope.row.is_full ? '已满' : '可报' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="sports.length === 0 && !loading" description="暂无比赛项目" />
    </el-card>

    <el-dialog v-model="showCreateDialog" title="新建比赛项目" width="600px">
      <el-form
        ref="createFormRef"
        :model="createForm"
        :rules="createRules"
        label-width="100px"
      >
        <el-form-item label="项目名称" prop="name">
          <el-input v-model="createForm.name" placeholder="请输入项目名称" />
        </el-form-item>
        <el-form-item label="项目类别" prop="category">
          <el-select v-model="createForm.category" placeholder="请选择项目类别" style="width: 100%">
            <el-option label="田径" value="田径" />
            <el-option label="游泳" value="游泳" />
            <el-option label="球类" value="球类" />
            <el-option label="体操" value="体操" />
            <el-option label="武术" value="武术" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="人数限制" prop="max_participants">
          <el-input-number v-model="createForm.max_participants" :min="1" :max="1000" />
        </el-form-item>
        <el-form-item label="比赛时间" prop="event_time">
          <el-date-picker
            v-model="createForm.event_time"
            type="datetime"
            placeholder="选择比赛时间"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DD HH:mm"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="比赛地点" prop="location">
          <el-input v-model="createForm.location" placeholder="请输入比赛地点" />
        </el-form-item>
        <el-form-item label="项目描述" prop="description">
          <el-input
            v-model="createForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入项目描述（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button type="primary" :loading="submitting" @click="handleCreate">
          创建
        </el-button>
        <el-button @click="resetForm">取消</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { sportsApi } from '../../api'

const loading = ref(false)
const submitting = ref(false)
const sports = ref([])
const showCreateDialog = ref(false)
const createFormRef = ref(null)

const createForm = reactive({
  name: '',
  category: '',
  max_participants: 30,
  event_time: '',
  location: '',
  description: ''
})

const createRules = {
  name: [
    { required: true, message: '请输入项目名称', trigger: 'blur' }
  ],
  category: [
    { required: true, message: '请选择项目类别', trigger: 'change' }
  ],
  max_participants: [
    { required: true, message: '请输入人数限制', trigger: 'blur' }
  ],
  event_time: [
    { required: true, message: '请选择比赛时间', trigger: 'change' }
  ],
  location: [
    { required: true, message: '请输入比赛地点', trigger: 'blur' }
  ]
}

const fetchSports = async () => {
  loading.value = true
  try {
    const res = await sportsApi.getSports()
    sports.value = res.data.sports
  } catch (error) {
    console.error('获取项目列表失败:', error)
  } finally {
    loading.value = false
  }
}

const handleCreate = async () => {
  if (!createFormRef.value) return
  
  await createFormRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        await sportsApi.createSport(createForm)
        ElMessage.success('项目创建成功')
        showCreateDialog.value = false
        resetForm()
        await fetchSports()
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '创建失败')
      } finally {
        submitting.value = false
      }
    }
  })
}

const resetForm = () => {
  createFormRef.value?.resetFields()
  createForm.name = ''
  createForm.category = ''
  createForm.max_participants = 30
  createForm.event_time = ''
  createForm.location = ''
  createForm.description = ''
  showCreateDialog.value = false
}

onMounted(() => {
  fetchSports()
})
</script>

<style scoped>
.sports-container {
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

.progress-text {
  font-size: 12px;
  color: #606266;
}
</style>
