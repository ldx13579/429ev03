<template>
  <div class="announcements-container">
    <el-card>
      <template #header>
        <div class="header-row">
          <span class="card-title">公告管理</span>
          <el-button type="primary" @click="showCreateDialog = true">
            <el-icon><Plus /></el-icon>
            发布公告
          </el-button>
        </div>
      </template>

      <el-table :data="announcements" style="width: 100%" v-loading="loading" stripe>
        <el-table-column prop="title" label="标题" min-width="200">
          <template #default="scope">
            <span v-if="scope.row.is_pinned" class="pinned-badge">
              <el-tag type="danger" size="small">置顶</el-tag>
            </span>
            <span>{{ scope.row.title }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="type_text" label="类型" width="120">
          <template #default="scope">
            <el-tag :type="getTypeTagType(scope.row.type)">
              {{ scope.row.type_text }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="publisher_name" label="发布人" width="100" />
        <el-table-column prop="publish_time" label="发布时间" width="160" />
        <el-table-column prop="expire_time" label="过期时间" width="160">
          <template #default="scope">
            <span>{{ scope.row.expire_time || '永不过期' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="scope">
            <el-button type="primary" size="small" link @click="viewDetail(scope.row)">
              查看
            </el-button>
            <el-button type="primary" size="small" link @click="editAnnouncement(scope.row)">
              编辑
            </el-button>
            <el-button type="danger" size="small" link @click="deleteAnnouncement(scope.row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="announcements.length === 0 && !loading" description="暂无公告" />
    </el-card>

    <el-dialog v-model="showCreateDialog" :title="isEdit ? '编辑公告' : '发布公告'" width="600px">
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
      >
        <el-form-item label="标题" prop="title">
          <el-input v-model="formData.title" placeholder="请输入公告标题" />
        </el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="formData.type" placeholder="请选择公告类型" style="width: 100%">
            <el-option
              v-for="type in announcementTypes"
              :key="type.value"
              :label="type.label"
              :value="type.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="内容" prop="content">
          <el-input
            v-model="formData.content"
            type="textarea"
            :rows="8"
            placeholder="请输入公告内容"
          />
        </el-form-item>
        <el-form-item label="优先级" prop="priority">
          <el-select v-model="formData.priority" placeholder="请选择优先级" style="width: 150px">
            <el-option label="普通" :value="0" />
            <el-option label="重要" :value="1" />
            <el-option label="紧急" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="置顶">
          <el-switch v-model="formData.is_pinned" />
        </el-form-item>
        <el-form-item label="过期时间">
          <el-date-picker
            v-model="formData.expire_time"
            type="datetime"
            placeholder="选择过期时间（可选）"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DD HH:mm"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="推送消息">
          <el-switch v-model="formData.send_message" />
          <span class="form-hint">开启后将以站内信形式推送给相关人员</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          发布
        </el-button>
        <el-button @click="resetForm">取消</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showDetailDialog" title="公告详情" width="600px">
      <template v-if="selectedAnnouncement">
        <div class="detail-header">
          <h3>{{ selectedAnnouncement.title }}</h3>
          <div class="detail-meta">
            <el-tag :type="getTypeTagType(selectedAnnouncement.type)">
              {{ selectedAnnouncement.type_text }}
            </el-tag>
            <span v-if="selectedAnnouncement.is_pinned">
              <el-tag type="danger" size="small">置顶</el-tag>
            </span>
            <span class="meta-item">发布人：{{ selectedAnnouncement.publisher_name }}</span>
            <span class="meta-item">发布时间：{{ selectedAnnouncement.publish_time }}</span>
          </div>
        </div>
        <el-divider />
        <div class="detail-content">
          {{ selectedAnnouncement.content }}
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { announcementsApi } from '../../api'

const loading = ref(false)
const submitting = ref(false)
const announcements = ref([])
const announcementTypes = ref([])
const showCreateDialog = ref(false)
const showDetailDialog = ref(false)
const selectedAnnouncement = ref(null)
const isEdit = ref(false)
const editId = ref(null)
const formRef = ref(null)

const formData = reactive({
  title: '',
  type: 'notice',
  content: '',
  priority: 0,
  is_pinned: false,
  expire_time: '',
  send_message: false
})

const formRules = {
  title: [
    { required: true, message: '请输入公告标题', trigger: 'blur' }
  ],
  type: [
    { required: true, message: '请选择公告类型', trigger: 'change' }
  ],
  content: [
    { required: true, message: '请输入公告内容', trigger: 'blur' }
  ]
}

const fetchAnnouncements = async () => {
  loading.value = true
  try {
    const res = await announcementsApi.getAllAdmin()
    announcements.value = res.data.announcements
  } catch (error) {
    ElMessage.error('获取公告列表失败')
  } finally {
    loading.value = false
  }
}

const fetchTypes = async () => {
  try {
    const res = await announcementsApi.getTypes()
    announcementTypes.value = res.data.types
  } catch (error) {
    console.error('获取公告类型失败:', error)
  }
}

const getTypeTagType = (type) => {
  const types = {
    notice: '',
    schedule: 'warning',
    check_in: 'primary',
    result: 'success',
    emergency: 'danger'
  }
  return types[type] || 'info'
}

const viewDetail = (announcement) => {
  selectedAnnouncement.value = announcement
  showDetailDialog.value = true
}

const editAnnouncement = (announcement) => {
  isEdit.value = true
  editId.value = announcement.id
  formData.title = announcement.title
  formData.type = announcement.type
  formData.content = announcement.content
  formData.priority = announcement.priority
  formData.is_pinned = announcement.is_pinned
  formData.expire_time = announcement.expire_time || ''
  showCreateDialog.value = true
}

const deleteAnnouncement = async (announcement) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除公告「${announcement.title}」吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await announcementsApi.deleteAnnouncement(announcement.id)
    ElMessage.success('删除成功')
    await fetchAnnouncements()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        const data = {
          ...formData,
          publish_time: new Date().toISOString().slice(0, 16).replace('T', ' ')
        }

        if (isEdit.value) {
          await announcementsApi.updateAnnouncement(editId.value, data)
          ElMessage.success('更新成功')
        } else {
          await announcementsApi.createAnnouncement(data)
          ElMessage.success('发布成功')
        }

        showCreateDialog.value = false
        resetForm()
        await fetchAnnouncements()
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '操作失败')
      } finally {
        submitting.value = false
      }
    }
  })
}

const resetForm = () => {
  isEdit.value = false
  editId.value = null
  formRef.value?.resetFields()
  formData.title = ''
  formData.type = 'notice'
  formData.content = ''
  formData.priority = 0
  formData.is_pinned = false
  formData.expire_time = ''
  formData.send_message = false
  showCreateDialog.value = false
}

onMounted(() => {
  fetchTypes()
  fetchAnnouncements()
})
</script>

<style scoped>
.announcements-container {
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

.pinned-badge {
  margin-right: 8px;
}

.form-hint {
  margin-left: 12px;
  color: #909399;
  font-size: 12px;
}

.detail-header {
  margin-bottom: 16px;
}

.detail-header h3 {
  margin: 0 0 12px 0;
  font-size: 20px;
}

.detail-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
}

.meta-item {
  color: #909399;
  font-size: 14px;
}

.detail-content {
  white-space: pre-wrap;
  line-height: 1.8;
  color: #303133;
  font-size: 14px;
}
</style>
