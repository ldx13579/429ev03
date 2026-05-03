<template>
  <div class="results-container">
    <el-card>
      <template #header>
        <div class="header-row">
          <span class="card-title">成绩录入</span>
          <div class="actions">
            <el-select
              v-model="selectedSport"
              placeholder="选择项目"
              style="width: 200px"
              @change="handleSportChange"
            >
              <el-option
                v-for="sport in sports"
                :key="sport.id"
                :label="sport.name"
                :value="sport.id"
              />
            </el-select>
          </div>
        </div>
      </template>

      <div v-if="!selectedSport" class="empty-state">
        <el-empty description="请选择一个项目开始录入成绩" />
      </div>

      <div v-else>
        <div class="action-bar">
          <el-button type="primary" @click="calculateRanks" :disabled="!hasScores">
            <el-icon><Rank /></el-icon>
            计算排名
          </el-button>
          <el-button type="success" @click="confirmAll" :disabled="!hasRanks">
            <el-icon><Check /></el-icon>
            确认所有成绩
          </el-button>
        </div>

        <el-table :data="registrations" style="width: 100%" v-loading="loading" stripe>
          <el-table-column prop="athlete_name" label="运动员" width="120" />
          <el-table-column prop="registration_number" label="参赛号" width="140" />
          <el-table-column label="成绩" width="200">
            <template #default="scope">
              <el-input
                v-model="scope.row.score"
                placeholder="输入成绩"
                size="small"
                :disabled="scope.row.result?.status === 'confirmed'"
                @blur="handleScoreChange(scope.row)"
              />
            </template>
          </el-table-column>
          <el-table-column label="数值成绩" width="150">
            <template #default="scope">
              <el-input-number
                v-model="scope.row.score_numeric"
                :min="0"
                size="small"
                :precision="2"
                placeholder="用于排序"
                style="width: 100%"
                :disabled="scope.row.result?.status === 'confirmed'"
              />
            </template>
          </el-table-column>
          <el-table-column label="破纪录" width="80">
            <template #default="scope">
              <el-switch
                v-model="scope.row.is_record"
                size="small"
                :disabled="scope.row.result?.status === 'confirmed'"
              />
            </template>
          </el-table-column>
          <el-table-column prop="result.rank" label="排名" width="80">
            <template #default="scope">
              <span v-if="scope.row.result?.rank" class="rank-number">
                <el-tag :type="getRankType(scope.row.result.rank)">
                  第{{ scope.row.result.rank }}名
                </el-tag>
              </span>
              <span v-else class="text-muted">-</span>
            </template>
          </el-table-column>
          <el-table-column prop="result.medal_type" label="奖牌" width="80">
            <template #default="scope">
              <span v-if="scope.row.result?.medal_type">
                <el-icon :size="20" :color="getMedalColor(scope.row.result.medal_type)">
                  <Medal />
                </el-icon>
              </span>
              <span v-else class="text-muted">-</span>
            </template>
          </el-table-column>
          <el-table-column prop="result.total_points" label="积分" width="80">
            <template #default="scope">
              <span v-if="scope.row.result?.total_points !== undefined" class="points">
                {{ scope.row.result.total_points }}
                <span v-if="scope.row.result?.record_bonus > 0" class="bonus">
                  (+{{ scope.row.result.record_bonus }})
                </span>
              </span>
              <span v-else class="text-muted">-</span>
            </template>
          </el-table-column>
          <el-table-column prop="result.status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="getResultStatusType(scope.row.result?.status)">
                {{ getResultStatusText(scope.row.result?.status) }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Rank, Check, Medal } from '@element-plus/icons-vue'
import { sportsApi, resultsApi } from '../../api'

const loading = ref(false)
const sports = ref([])
const selectedSport = ref(null)
const registrations = ref([])

const hasScores = computed(() => {
  return registrations.value.some(r => r.score || r.score_numeric !== null)
})

const hasRanks = computed(() => {
  return registrations.value.every(r => r.result?.rank !== undefined)
})

const fetchSports = async () => {
  try {
    const res = await sportsApi.getSports()
    sports.value = res.data.sports
  } catch (error) {
    ElMessage.error('获取项目列表失败')
  }
}

const handleSportChange = async () => {
  if (!selectedSport.value) {
    registrations.value = []
    return
  }

  loading.value = true
  try {
    const res = await resultsApi.getSportRegistrations(selectedSport.value)
    registrations.value = res.data.registrations.map(r => ({
      ...r,
      score: r.result?.score || '',
      score_numeric: r.result?.score_numeric ?? null,
      is_record: r.result?.is_record || false
    }))
  } catch (error) {
    ElMessage.error('获取运动员列表失败')
  } finally {
    loading.value = false
  }
}

const handleScoreChange = async (row) => {
  if (row.result?.status === 'confirmed') {
    ElMessage.warning('该成绩已确认，无法修改')
    return
  }

  try {
    await resultsApi.enterResult({
      registration_id: row.id,
      score: row.score,
      score_numeric: row.score_numeric,
      is_record: row.is_record
    })
    ElMessage.success('成绩已保存')
  } catch (error) {
    const errorMsg = error.response?.data?.error || '保存成绩失败'
    ElMessage.error(errorMsg)
    console.error('保存成绩失败:', error)
  }
}

const calculateRanks = async () => {
  for (const row of registrations.value) {
    try {
      await resultsApi.enterResult({
        registration_id: row.id,
        score: row.score,
        score_numeric: row.score_numeric,
        is_record: row.is_record
      })
    } catch (error) {
      console.error('保存成绩失败:', error)
    }
  }

  loading.value = true
  try {
    await resultsApi.calculateRanks(selectedSport.value)
    ElMessage.success('排名计算完成')
    await handleSportChange()
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '计算排名失败')
  } finally {
    loading.value = false
  }
}

const confirmAll = async () => {
  const pendingResults = registrations.value.filter(r => r.result?.status === 'pending')
  
  if (pendingResults.length === 0) {
    ElMessage.warning('没有待确认的成绩')
    return
  }

  try {
    await ElMessageBox.confirm(
      `确定要确认这 ${pendingResults.length} 个成绩吗？确认后将无法修改。`,
      '确认成绩',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    loading.value = true
    for (const row of pendingResults) {
      try {
        await resultsApi.confirmResult(row.result.id)
      } catch (error) {
        console.error('确认成绩失败:', error)
      }
    }
    
    ElMessage.success('成绩确认成功')
    await handleSportChange()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('确认失败')
    }
  } finally {
    loading.value = false
  }
}

const getRankType = (rank) => {
  if (rank === 1) return 'danger'
  if (rank === 2) return 'warning'
  if (rank === 3) return ''
  return 'info'
}

const getMedalColor = (medalType) => {
  const colors = {
    gold: '#FFD700',
    silver: '#C0C0C0',
    bronze: '#CD7F32'
  }
  return colors[medalType] || '#909399'
}

const getResultStatusType = (status) => {
  const types = {
    pending: 'warning',
    confirmed: 'success'
  }
  return types[status] || 'info'
}

const getResultStatusText = (status) => {
  const texts = {
    pending: '待确认',
    confirmed: '已确认'
  }
  return texts[status] || status
}

onMounted(() => {
  fetchSports()
})
</script>

<style scoped>
.results-container {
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

.action-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.empty-state {
  padding: 40px;
}

.rank-number {
  font-weight: bold;
}

.points {
  font-weight: bold;
  color: #409eff;
}

.bonus {
  color: #67c23a;
  font-size: 12px;
}

.text-muted {
  color: #909399;
}
</style>
