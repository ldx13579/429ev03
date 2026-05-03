<template>
  <div class="sports-container">
    <el-card>
      <template #header>
        <div class="header-row">
          <span class="card-title">比赛项目</span>
          <div class="filter-section">
            <span class="label">项目类别：</span>
            <el-select v-model="selectedCategory" placeholder="全部类别" clearable @change="handleCategoryChange">
              <el-option v-for="cat in categories" :key="cat" :label="cat" :value="cat" />
            </el-select>
          </div>
        </div>
      </template>

      <el-table :data="sports" style="width: 100%" v-loading="loading">
        <el-table-column prop="name" label="项目名称" width="180">
          <template #default="scope">
            <div class="name-wrapper">
              <span>{{ scope.row.name }}</span>
              <el-tag v-if="scope.row.is_relay" size="small" type="primary" effect="dark" style="margin-left: 8px;">
                接力
              </el-tag>
              <el-tag v-if="scope.row.is_unpopular" size="small" effect="plain" style="margin-left: 8px; background-color: #f4f4f5; color: #909399; border-color: #dcdfe6;">
                冷门
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="category" label="项目类别" width="100">
          <template #default="scope">
            <el-tag size="small">{{ scope.row.category }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="报名情况" width="200">
          <template #default="scope">
            <div class="progress-wrapper">
              <el-progress
                :percentage="scope.row.percentage"
                :status="scope.row.is_full ? 'exception' : 'success'"
                :stroke-width="18"
              />
              <span class="progress-text" :class="{ 'text-danger': scope.row.is_full }">
                {{ scope.row.current_participants }} / {{ scope.row.max_participants }}
              </span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="event_time" label="比赛时间" width="160" />
        <el-table-column prop="location" label="比赛地点" width="120" />
        <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="scope">
            <el-button
              type="primary"
              size="small"
              :disabled="scope.row.is_full || scope.row.is_registered"
              @click="handleRegister(scope.row)"
            >
              {{ scope.row.is_registered ? '已报名' : scope.row.is_full ? '已满' : '报名' }}
            </el-button>
            <el-button
              type="primary"
              size="small"
              link
              @click="showDetail(scope.row)"
            >
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="detailVisible" title="项目详情" width="550px">
      <el-descriptions :column="1" border v-if="selectedSport">
        <el-descriptions-item label="项目名称">
          <div class="detail-name">
            <span style="font-weight: bold; font-size: 18px;">{{ selectedSport.name }}</span>
            <el-tag v-if="selectedSport.is_relay" size="small" type="primary" effect="dark" style="margin-left: 10px;">
              接力赛
            </el-tag>
            <el-tag v-if="selectedSport.is_unpopular" size="small" effect="plain" style="margin-left: 10px; background-color: #f4f4f5; color: #909399;">
              冷门项目
            </el-tag>
          </div>
        </el-descriptions-item>
        <el-descriptions-item label="项目类别">
          <el-tag>{{ selectedSport.category }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="报名情况">
          <div class="detail-progress">
            <el-progress
              :percentage="selectedSport.percentage"
              :status="selectedSport.is_full ? 'exception' : 'success'"
              :stroke-width="22"
              :format="formatPercentage"
            />
            <div class="progress-info">
              <span :class="{ 'text-danger': selectedSport.is_full }">
                已报 {{ selectedSport.current_participants }} / {{ selectedSport.max_participants }} 人
              </span>
              <span v-if="selectedSport.is_unpopular" class="unpopular-hint">
                报名人数不足30%，建议考虑
              </span>
            </div>
          </div>
        </el-descriptions-item>
        <el-descriptions-item label="比赛时间">{{ selectedSport.event_time }}</el-descriptions-item>
        <el-descriptions-item label="比赛地点">{{ selectedSport.location || '待定' }}</el-descriptions-item>
        <el-descriptions-item label="描述">{{ selectedSport.description || '暂无描述' }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button
          type="primary"
          :disabled="selectedSport?.is_full || selectedSport?.is_registered"
          @click="handleRegister(selectedSport); detailVisible = false"
        >
          {{ selectedSport?.is_registered ? '已报名' : selectedSport?.is_full ? '名额已满' : '立即报名' }}
        </el-button>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { sportsApi, registrationsApi } from '../../api'

const loading = ref(false)
const categories = ref([])
const sports = ref([])
const selectedCategory = ref('')
const detailVisible = ref(false)
const selectedSport = ref(null)

const fetchCategories = async () => {
  try {
    const res = await sportsApi.getCategories()
    categories.value = res.data.categories
  } catch (error) {
    console.error('获取分类失败:', error)
  }
}

const fetchSports = async (category = '') => {
  loading.value = true
  try {
    const res = await sportsApi.getSports(category || undefined)
    sports.value = res.data.sports
  } catch (error) {
    console.error('获取项目列表失败:', error)
  } finally {
    loading.value = false
  }
}

const handleCategoryChange = () => {
  fetchSports(selectedCategory.value)
}

const showDetail = (sport) => {
  selectedSport.value = sport
  detailVisible.value = true
}

const handleRegister = async (sport) => {
  if (sport.is_full) {
    ElMessage.warning('该项目名额已满')
    return
  }
  
  if (sport.is_registered) {
    ElMessage.warning('您已报名该项目')
    return
  }

  try {
    await ElMessageBox.confirm(
      `确定要报名「${sport.name}」吗？`,
      '确认报名',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    loading.value = true
    const res = await registrationsApi.createRegistration(sport.id)
    ElMessage.success(res.data.message)
    
    await fetchSports(selectedCategory.value)
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '报名失败')
    }
  } finally {
    loading.value = false
  }
}

const formatPercentage = (percentage) => {
  return `${percentage.toFixed(1)}%`
}

onMounted(() => {
  fetchCategories()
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

.filter-section {
  display: flex;
  align-items: center;
  gap: 10px;
}

.label {
  font-size: 14px;
  color: #606266;
}

.text-danger {
  color: #f56c6c;
  font-weight: bold;
}

.name-wrapper {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
}

.progress-wrapper {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.progress-text {
  font-size: 12px;
  text-align: center;
}

.detail-name {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
}

.detail-progress {
  width: 100%;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 8px;
}

.unpopular-hint {
  font-size: 12px;
  color: #e6a23c;
}
</style>
