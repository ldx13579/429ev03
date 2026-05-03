<template>
  <div class="declaration-container">
    <el-card>
      <template #header>
        <span class="card-title">参赛声明</span>
      </template>

      <div v-if="loading" class="loading-container">
        <el-skeleton :rows="10" animated />
      </div>

      <div v-else-if="declaration">
        <div v-if="declaration.is_signed" class="signed-status">
          <el-alert title="您已签署参赛声明" type="success" :closable="false>
            <template #default>
              <p>签署时间：{{ declaration.signed_time }}</p>
            </template>
          </el-alert>
        </div>

        <el-card class="declaration-card" shadow="never">
          <div class="declaration-header">
            <h2>参赛声明</h2>
          </div>
          <div class="declaration-content">
            {{ declaration.content }}
          </div>
        </el-card>

        <div class="action-area">
          <el-checkbox v-model="agreed" :disabled="declaration.is_signed">
            我已阅读并同意以上条款
          </el-checkbox>
          <el-button
            type="primary"
            size="large"
            :disabled="!agreed || declaration.is_signed"
            :loading="submitting"
            @click="handleSign"
          >
            <el-icon><EditPen /></el-icon>
            签署声明
          </el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { EditPen } from '@element-plus/icons-vue'
import { declarationsApi } from '../../api'

const loading = ref(false)
const submitting = ref(false)
const declaration = ref(null)
const agreed = ref(false)

const fetchDeclaration = async () => {
  loading.value = true
  try {
    const res = await declarationsApi.getMyDeclaration()
    declaration.value = res.data
    agreed.value = declaration.value.is_signed
  } catch (error) {
    ElMessage.error('获取参赛声明失败')
  } finally {
    loading.value = false
  }
}

const handleSign = async () => {
  if (!agreed.value) {
    ElMessage.warning('请先勾选同意条款')
    return
  }

  try {
    await ElMessageBox.confirm(
      '确定要签署参赛声明吗？签署后将无法修改。',
      '确认签署',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    submitting.value = true
    await declarationsApi.signDeclaration()
    ElMessage.success('签署成功')
    await fetchDeclaration()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('签署失败')
    }
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchDeclaration()
})
</script>

<style scoped>
.declaration-container {
  padding: 10px;
}

.card-title {
  font-weight: bold;
  font-size: 16px;
}

.loading-container {
  padding: 20px;
}

.signed-status {
  margin-bottom: 20px;
}

.declaration-card {
  border: 1px solid #dcdfe6;
  background-color: #fafafa;
}

.declaration-header {
  text-align: center;
  padding: 20px;
  border-bottom: 1px dashed #dcdfe6;
}

.declaration-header h2 {
  margin: 0;
  font-size: 20px;
  color: #303133;
}

.declaration-content {
  padding: 30px;
  white-space: pre-wrap;
  line-height: 2;
  color: #303133;
  font-size: 15px;
}

.action-area {
  margin-top: 30px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}
</style>
