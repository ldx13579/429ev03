<template>
  <div class="announcements-container">
    <el-card>
      <template #header>
        <span class="card-title">公告通知</span>
      </template>

      <div v-if="loading" class="loading-container">
        <el-skeleton :rows="5" animated />
      </div>

      <div v-else-if="announcements.length === 0">
        <el-empty description="暂无公告通知" />
      </div>

      <div v-else class="announcement-list">
        <div
          v-for="announcement in announcements"
          :key="announcement.id"
          class="announcement-item"
          @click="viewAnnouncement(announcement)"
        >
          <div class="announcement-header">
            <div class="announcement-tags">
              <el-tag v-if="announcement.is_pinned" type="danger" size="small" effect="dark">
                置顶
              </el-tag>
              <el-tag :type="getTypeTagType(announcement.type)" size="small">
                {{ announcement.type_text }}
              </el-tag>
            </div>
            <span class="announcement-time">{{ announcement.publish_time }}</span>
          </div>
          <h3 class="announcement-title">{{ announcement.title }}</h3>
          <p class="announcement-summary">
            {{ announcement.content.substring(0, 100) }}{{ announcement.content.length > 100 ? '...' : '' }}
          </p>
          <div class="announcement-footer">
            <span>发布人：{{ announcement.publisher_name || '系统' }}</span>
          </div>
        </div>
      </div>
    </el-card>

    <el-dialog v-model="showDetailDialog" title="公告详情" width="600px">
      <template v-if="selectedAnnouncement">
        <div class="detail-header">
          <div class="detail-tags">
            <el-tag v-if="selectedAnnouncement.is_pinned" type="danger" size="small" effect="dark">
              置顶
            </el-tag>
            <el-tag :type="getTypeTagType(selectedAnnouncement.type)" size="small">
              {{ selectedAnnouncement.type_text }}
            </el-tag>
          </div>
        </div>
        <h2 class="detail-title">{{ selectedAnnouncement.title }}</h2>
        <div class="detail-meta">
          <span>发布人：{{ selectedAnnouncement.publisher_name || '系统' }}</span>
          <span>发布时间：{{ selectedAnnouncement.publish_time }}</span>
        </div>
        <el-divider />
        <div class="detail-content">
          {{ selectedAnnouncement.content }}
        </div>
      </template>
      <template #footer>
        <el-button @click="showDetailDialog = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { announcementsApi } from '../../api'

const loading = ref(false)
const announcements = ref([])
const showDetailDialog = ref(false)
const selectedAnnouncement = ref(null)

const fetchAnnouncements = async () => {
  loading.value = true
  try {
    const res = await announcementsApi.getAnnouncements()
    announcements.value = res.data.announcements
  } catch (error) {
    ElMessage.error('获取公告列表失败')
  } finally {
    loading.value = false
  }
}

const viewAnnouncement = (announcement) => {
  selectedAnnouncement.value = announcement
  showDetailDialog.value = true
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

onMounted(() => {
  fetchAnnouncements()
})
</script>

<style scoped>
.announcements-container {
  padding: 10px;
}

.card-title {
  font-weight: bold;
  font-size: 16px;
}

.loading-container {
  padding: 20px;
}

.announcement-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.announcement-item {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 16px;
  cursor: pointer;
  transition: all 0.3s;
}

.announcement-item:hover {
  border-color: #409eff;
  box-shadow: 0 2px 12px rgba(64, 158, 255, 0.1);
}

.announcement-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.announcement-tags {
  display: flex;
  gap: 8px;
}

.announcement-time {
  color: #909399;
  font-size: 14px;
}

.announcement-title {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #303133;
  font-weight: bold;
}

.announcement-summary {
  margin: 0 0 12px 0;
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
}

.announcement-footer {
  color: #909399;
  font-size: 13px;
}

.detail-header {
  margin-bottom: 12px;
}

.detail-tags {
  display: flex;
  gap: 8px;
}

.detail-title {
  margin: 12px 0;
  font-size: 20px;
  color: #303133;
}

.detail-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  color: #909399;
  font-size: 14px;
}

.detail-content {
  white-space: pre-wrap;
  line-height: 1.8;
  color: #303133;
  font-size: 15px;
}
</style>
