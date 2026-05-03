<template>
  <div class="standings-container">
    <el-tabs v-model="activeTab">
      <el-tab-pane label="团体排名" name="team">
        <el-card>
          <template #header>
            <div class="header-row">
              <span class="card-title">团体积分榜</span>
              <el-button type="primary" @click="refreshTeamStandings">
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </template>

          <el-table :data="teamStandings" style="width: 100%" v-loading="loading" stripe>
            <el-table-column prop="rank" label="排名" width="80" align="center">
              <template #default="scope">
                <span v-if="scope.row.rank <= 3" class="rank-medal">
                  <el-icon :size="24" :color="getMedalColor(scope.row.rank)">
                    <Medal />
                  </el-icon>
                </span>
                <span v-else class="rank-number">{{ scope.row.rank }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="unit" label="单位" min-width="150" />
            <el-table-column prop="total_points" label="总积分" width="100">
              <template #default="scope">
                <span class="points">{{ scope.row.total_points }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="gold_count" label="金牌" width="80" align="center">
              <template #default="scope">
                <span class="medal-count gold">{{ scope.row.gold_count }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="silver_count" label="银牌" width="80" align="center">
              <template #default="scope">
                <span class="medal-count silver">{{ scope.row.silver_count }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="bronze_count" label="铜牌" width="80" align="center">
              <template #default="scope">
                <span class="medal-count bronze">{{ scope.row.bronze_count }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="total_medals" label="奖牌总数" width="100" align="center" />
          </el-table>

          <el-empty v-if="teamStandings.length === 0 && !loading" description="暂无排名数据" />
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="奖牌榜" name="medal">
        <el-card>
          <template #header>
            <div class="header-row">
              <span class="card-title">奖牌榜</span>
            </div>
          </template>

          <el-table :data="medalCounts" style="width: 100%" v-loading="loading" stripe>
            <el-table-column prop="rank" label="排名" width="80" align="center">
              <template #default="scope">
                <span v-if="scope.row.rank <= 3" class="rank-medal">
                  <el-icon :size="24" :color="getMedalColor(scope.row.rank)">
                    <Medal />
                  </el-icon>
                </span>
                <span v-else class="rank-number">{{ scope.row.rank }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="unit" label="单位" min-width="150" />
            <el-table-column prop="gold" label="金牌" width="80" align="center">
              <template #default="scope">
                <span class="medal-count gold">{{ scope.row.gold }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="silver" label="银牌" width="80" align="center">
              <template #default="scope">
                <span class="medal-count silver">{{ scope.row.silver }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="bronze" label="铜牌" width="80" align="center">
              <template #default="scope">
                <span class="medal-count bronze">{{ scope.row.bronze }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="total" label="总计" width="80" align="center" />
          </el-table>

          <el-empty v-if="medalCounts.length === 0 && !loading" description="暂无奖牌数据" />
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="个人排名" name="athlete">
        <el-card>
          <template #header>
            <div class="header-row">
              <span class="card-title">运动员个人积分排名</span>
            </div>
          </template>

          <el-table :data="athletePoints" style="width: 100%" v-loading="loading" stripe>
            <el-table-column prop="rank" label="排名" width="80" align="center">
              <template #default="scope">
                <span v-if="scope.row.rank <= 3" class="rank-medal">
                  <el-icon :size="24" :color="getMedalColor(scope.row.rank)">
                    <Medal />
                  </el-icon>
                </span>
                <span v-else class="rank-number">{{ scope.row.rank }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="name" label="姓名" width="120" />
            <el-table-column prop="unit" label="单位" min-width="150" />
            <el-table-column prop="total_points" label="总积分" width="100">
              <template #default="scope">
                <span class="points">{{ scope.row.total_points }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="gold_count" label="金牌" width="80" align="center">
              <template #default="scope">
                <span class="medal-count gold">{{ scope.row.gold_count }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="silver_count" label="银牌" width="80" align="center">
              <template #default="scope">
                <span class="medal-count silver">{{ scope.row.silver_count }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="bronze_count" label="铜牌" width="80" align="center">
              <template #default="scope">
                <span class="medal-count bronze">{{ scope.row.bronze_count }}</span>
              </template>
            </el-table-column>
          </el-table>

          <el-empty v-if="athletePoints.length === 0 && !loading" description="暂无排名数据" />
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh, Medal } from '@element-plus/icons-vue'
import { standingsApi } from '../../api'

const activeTab = ref('team')
const loading = ref(false)
const teamStandings = ref([])
const medalCounts = ref([])
const athletePoints = ref([])

const fetchTeamStandings = async () => {
  loading.value = true
  try {
    const res = await standingsApi.getTeamStandings()
    teamStandings.value = res.data.standings
  } catch (error) {
    ElMessage.error('获取团体积分榜失败')
  } finally {
    loading.value = false
  }
}

const fetchMedalCounts = async () => {
  try {
    const res = await standingsApi.getMedalCount()
    medalCounts.value = res.data.medal_counts
  } catch (error) {
    ElMessage.error('获取奖牌榜失败')
  }
}

const fetchAthletePoints = async () => {
  try {
    const res = await standingsApi.getAthletePoints()
    athletePoints.value = res.data.athletes
  } catch (error) {
    ElMessage.error('获取个人排名失败')
  }
}

const refreshTeamStandings = async () => {
  await fetchTeamStandings()
}

const getMedalColor = (rank) => {
  const colors = {
    1: '#FFD700',
    2: '#C0C0C0',
    3: '#CD7F32'
  }
  return colors[rank] || '#909399'
}

onMounted(() => {
  fetchTeamStandings()
  fetchMedalCounts()
  fetchAthletePoints()
})
</script>

<style scoped>
.standings-container {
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

.rank-medal {
  display: flex;
  justify-content: center;
}

.rank-number {
  font-weight: bold;
  font-size: 16px;
  color: #606266;
}

.points {
  font-weight: bold;
  color: #409eff;
  font-size: 16px;
}

.medal-count {
  font-weight: bold;
  font-size: 16px;
}

.medal-count.gold {
  color: #FFD700;
}

.medal-count.silver {
  color: #C0C0C0;
}

.medal-count.bronze {
  color: #CD7F32;
}
</style>
