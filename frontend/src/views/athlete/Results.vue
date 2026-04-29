<template>
  <div class="results-container">
    <el-card>
      <template #header>
        <div class="header-row">
          <span class="card-title">我的成绩</span>
        </div>
      </template>

      <el-table :data="results" style="width: 100%" v-loading="loading" stripe>
        <el-table-column prop="sport_name" label="项目名称" width="150" />
        <el-table-column prop="sport_category" label="项目类别" width="100">
          <template #default="scope">
            <el-tag>{{ scope.row.sport_category }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="score" label="成绩" width="150" />
        <el-table-column prop="rank" label="排名" width="100">
          <template #default="scope">
            <span v-if="scope.row.rank">
              <el-tag :type="getRankType(scope.row.rank)">
                第{{ scope.row.rank }}名
              </el-tag>
            </span>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="medal_type" label="奖牌" width="80" align="center">
          <template #default="scope">
            <span v-if="scope.row.medal_type">
              <el-icon :size="24" :color="getMedalColor(scope.row.medal_type)">
                <Medal />
              </el-icon>
            </span>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="total_points" label="积分" width="120">
          <template #default="scope">
            <span class="points">{{ scope.row.total_points }}</span>
            <span v-if="scope.row.record_bonus > 0" class="bonus">
              (+{{ scope.row.record_bonus }})
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="is_record" label="破纪录" width="80" align="center">
          <template #default="scope">
            <el-tag v-if="scope.row.is_record" type="danger" size="small">
              破纪录
            </el-tag>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="录入时间" width="160" />
      </el-table>

      <el-empty v-if="results.length === 0 && !loading" description="暂无比赛成绩" />
    </el-card>

    <el-card style="margin-top: 20px">
      <template #header>
        <div class="header-row">
          <span class="card-title">我的积分统计</span>
        </div>
      </template>

      <el-row :gutter="20">
        <el-col :span="6">
          <el-statistic title="总积分">
            <template #default>
              <span class="stat-value">{{ stats.total_points }}</span>
            </template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-statistic title="金牌数">
            <template #default>
              <span class="stat-value gold">{{ stats.gold_count }}</span>
            </template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-statistic title="银牌数">
            <template #default>
              <span class="stat-value silver">{{ stats.silver_count }}</span>
            </template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-statistic title="铜牌数">
            <template #default>
              <span class="stat-value bronze">{{ stats.bronze_count }}</span>
            </template>
          </el-statistic>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Medal } from '@element-plus/icons-vue'
import { resultsApi } from '../../api'

const loading = ref(false)
const results = ref([])

const stats = computed(() => {
  const data = results.value
  return {
    total_points: data.reduce((sum, r) => sum + (r.total_points || 0), 0),
    gold_count: data.filter(r => r.medal_type === 'gold').length,
    silver_count: data.filter(r => r.medal_type === 'silver').length,
    bronze_count: data.filter(r => r.medal_type === 'bronze').length
  }
})

const fetchResults = async () => {
  loading.value = true
  try {
    const res = await resultsApi.getMyResults()
    results.value = res.data.results
  } catch (error) {
    ElMessage.error('获取成绩失败')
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

onMounted(() => {
  fetchResults()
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

.points {
  font-weight: bold;
  color: #409eff;
  font-size: 16px;
}

.bonus {
  color: #67c23a;
  font-size: 12px;
}

.text-muted {
  color: #909399;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #409eff;
}

.stat-value.gold {
  color: #FFD700;
}

.stat-value.silver {
  color: #C0C0C0;
}

.stat-value.bronze {
  color: #CD7F32;
}
</style>
