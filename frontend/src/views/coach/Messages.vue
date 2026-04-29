<template>
  <div class="messages-container">
    <el-card>
      <template #header>
        <div class="header-row">
          <span class="card-title">消息中心</span>
          <div class="actions">
            <el-button type="primary" link @click="handleMarkAllRead" :disabled="unreadCount === 0">
              全部已读
            </el-button>
          </div>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <el-tab-pane label="全部消息" name="all">
          <el-table
            :data="allMessages"
            style="width: 100%"
            v-loading="loading"
            stripe
            @row-click="viewMessage"
            :row-class-name="getRowClassName"
          >
            <el-table-column prop="is_read" label="状态" width="60" align="center">
              <template #default="scope">
                <el-icon v-if="!scope.row.is_read" class="unread-dot">
                  <Dot />
                </el-icon>
              </template>
            </el-table-column>
            <el-table-column prop="type" label="类型" width="80">
              <template #default="scope">
                <el-tag :type="getMessageTagType(scope.row.type)" size="small">
                  {{ getMessageTypeText(scope.row.type) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="title" label="标题" min-width="200">
              <template #default="scope">
                <span :class="{ 'unread-text': !scope.row.is_read }">
                  {{ scope.row.title }}
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="sender_name" label="发送者" width="100" />
            <el-table-column prop="created_at" label="时间" width="160" />
            <el-table-column label="操作" width="100">
              <template #default="scope">
                <el-button type="danger" size="small" link @click.stop="deleteMessage(scope.row)">
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <el-tab-pane label="未读消息" name="unread">
          <el-table
            :data="unreadMessages"
            style="width: 100%"
            v-loading="loading"
            stripe
            @row-click="viewMessage"
            row-class-name="unread-row"
          >
            <el-table-column prop="type" label="类型" width="80">
              <template #default="scope">
                <el-tag :type="getMessageTagType(scope.row.type)" size="small">
                  {{ getMessageTypeText(scope.row.type) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="title" label="标题" min-width="200">
              <template #default="scope">
                <span class="unread-text">{{ scope.row.title }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="sender_name" label="发送者" width="100" />
            <el-table-column prop="created_at" label="时间" width="160" />
            <el-table-column label="操作" width="100">
              <template #default="scope">
                <el-button type="danger" size="small" link @click.stop="deleteMessage(scope.row)">
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>

      <el-empty v-if="allMessages.length === 0 && !loading" description="暂无消息" />
    </el-card>

    <el-dialog v-model="showDetailDialog" title="消息详情" width="600px">
      <template v-if="selectedMessage">
        <div class="message-header">
          <div class="message-title">{{ selectedMessage.title }}</div>
          <div class="message-meta">
            <el-tag :type="getMessageTagType(selectedMessage.type)" size="small">
              {{ getMessageTypeText(selectedMessage.type) }}
            </el-tag>
            <span>发送者：{{ selectedMessage.sender_name }}</span>
            <span>发送时间：{{ selectedMessage.created_at }}</span>
            <span v-if="selectedMessage.read_time">已读时间：{{ selectedMessage.read_time }}</span>
          </div>
        </div>
        <el-divider />
        <div class="message-content">
          {{ selectedMessage.content }}
        </div>
      </template>
      <template #footer>
        <el-button @click="showDetailDialog = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Dot } from '@element-plus/icons-vue'
import { messagesApi } from '../../api'

const loading = ref(false)
const activeTab = ref('all')
const allMessages = ref([])
const unreadMessages = ref([])
const unreadCount = ref(0)
const showDetailDialog = ref(false)
const selectedMessage = ref(null)

const fetchMessages = async () => {
  loading.value = true
  try {
    const res = await messagesApi.getMessages()
    allMessages.value = res.data.messages
    unreadMessages.value = allMessages.value.filter(m => !m.is_read)
  } catch (error) {
    ElMessage.error('获取消息列表失败')
  } finally {
    loading.value = false
  }
}

const fetchUnreadCount = async () => {
  try {
    const res = await messagesApi.getUnreadCount()
    unreadCount.value = res.data.unread_count
  } catch (error) {
    console.error('获取未读消息数失败:', error)
  }
}

const viewMessage = async (row) => {
  selectedMessage.value = row
  showDetailDialog.value = true

  if (!row.is_read) {
    try {
      await messagesApi.markAsRead(row.id)
      await fetchMessages()
      await fetchUnreadCount()
    } catch (error) {
      console.error('标记已读失败:', error)
    }
  }
}

const deleteMessage = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除这条消息吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await messagesApi.deleteMessage(row.id)
    ElMessage.success('删除成功')
    await fetchMessages()
    await fetchUnreadCount()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const handleMarkAllRead = async () => {
  try {
    await messagesApi.markAllAsRead()
    ElMessage.success('已全部标记为已读')
    await fetchMessages()
    await fetchUnreadCount()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const getRowClassName = ({ row }) => {
  return !row.is_read ? 'unread-row' : ''
}

const getMessageTagType = (type) => {
  const types = {
    system: 'primary',
    private: ''
  }
  return types[type] || 'info'
}

const getMessageTypeText = (type) => {
  const texts = {
    system: '系统消息',
    private: '私信'
  }
  return texts[type] || type
}

onMounted(() => {
  fetchMessages()
  fetchUnreadCount()
})
</script>

<style scoped>
.messages-container {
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

.unread-dot {
  color: #f56c6c;
  font-size: 12px;
}

.unread-text {
  font-weight: bold;
  color: #303133;
}

.unread-row {
  background-color: #fafafa;
  cursor: pointer;
}

.message-header {
  margin-bottom: 16px;
}

.message-title {
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 12px;
}

.message-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  color: #909399;
  font-size: 14px;
}

.message-content {
  white-space: pre-wrap;
  line-height: 1.8;
  color: #303133;
  font-size: 14px;
}
</style>
