<template>
  <div class="dashboard">
    <!-- 统计数据卡片 -->
    <el-card>
      <template #header>
        <div class="card-header">
          <span>系统概览</span>
        </div>
      </template>
      <el-row :gutter="20">
        <el-col :span="6">
          <div class="stat-card stat-card-primary">
            <el-statistic title="今日发送" :value="statistics.today_count || 0" />
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card stat-card-success">
            <el-statistic title="成功数量" :value="statistics.success_count || 0" />
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card stat-card-danger">
            <el-statistic title="失败数量" :value="statistics.failed_count || 0" />
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card stat-card-info">
            <el-statistic title="成功率" :value="statistics.success_rate || 0" suffix="%" />
          </div>
        </el-col>
      </el-row>
    </el-card>

    <!-- 发送日志表格 -->
    <el-card style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>邮件发送日志</span>
        </div>
      </template>
      
      <!-- 筛选条件 -->
      <el-form :inline="true" :model="queryForm" class="query-form">
        <el-form-item label="开始日期">
          <el-date-picker
            v-model="queryForm.start_date"
            type="date"
            placeholder="选择开始日期"
            format="YYYY年MM月DD日"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item label="结束日期">
          <el-date-picker
            v-model="queryForm.end_date"
            type="date"
            placeholder="选择结束日期"
            format="YYYY年MM月DD日"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="queryForm.status" placeholder="请选择状态" clearable>
            <el-option label="全部" value="" />
            <el-option label="成功" value="success" />
            <el-option label="失败" value="failed" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleQuery">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 数据表格 -->
      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="staff_name" label="员工姓名" width="120" />
        <el-table-column prop="staff_email" label="员工邮箱" width="200" />
        <el-table-column prop="birthday_date" label="生日日期" width="120">
          <template #default="{ row }">
            {{ formatBirthdayDate(row.birthday_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="send_time" label="发送时间" width="180">
          <template #default="{ row }">
            {{ formatSendTime(row.send_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'">
              {{ row.status === 'success' ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="error_message" label="错误信息" show-overflow-tooltip />
      </el-table>
      
      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.page_size"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleQuery"
        @current-change="handleQuery"
        style="margin-top: 20px; justify-content: flex-end;"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getStatistics, getLogs } from '@/api'

const statistics = ref({})
const loading = ref(false)
const tableData = ref([])
const queryForm = ref({
  start_date: '',
  end_date: '',
  status: ''
})
const pagination = ref({
  page: 1,
  page_size: 20,
  total: 0
})

const loadStatistics = async () => {
  try {
    const today = new Date().toISOString().split('T')[0]
    const res = await getStatistics({
      start_date: today,
      end_date: today
    })
    statistics.value = res.data
  } catch (error) {
    console.error('加载统计失败:', error)
  }
}

const handleQuery = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.value.page,
      page_size: pagination.value.page_size,
      ...queryForm.value
    }
    const res = await getLogs(params)
    if (res.data) {
      tableData.value = res.data.list || []
      pagination.value.total = res.data.total || 0
    }
  } catch (error) {
    console.error('查询日志失败:', error)
  } finally {
    loading.value = false
  }
}

const handleReset = () => {
  queryForm.value = {
    start_date: '',
    end_date: '',
    status: ''
  }
  pagination.value.page = 1
  handleQuery()
}

// 格式化生日日期：将 1995-08-29 或 1995.08.29 转换为 1995年08月29日
const formatBirthdayDate = (dateStr) => {
  if (!dateStr) return '-'
  // 统一处理点号和横线
  const normalized = dateStr.replace(/\./g, '-')
  // 尝试解析日期
  const parts = normalized.split('-')
  if (parts.length >= 3) {
    const year = parts[0]
    const month = parts[1].padStart(2, '0')
    const day = parts[2].padStart(2, '0')
    return `${year}年${month}月${day}日`
  }
  return dateStr
}

// 格式化发送时间：将 YYYY-MM-DD HH:mm:ss 转换为 YYYY年MM月DD日 HH:mm:ss
const formatSendTime = (timeStr) => {
  if (!timeStr) return '-'
  // 处理 ISO 格式或标准格式
  const date = new Date(timeStr)
  if (isNaN(date.getTime())) {
    // 如果不是标准格式，尝试直接使用
    return timeStr
  }
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')
  return `${year}年${month}月${day}日 ${hours}:${minutes}:${seconds}`
}

onMounted(() => {
  loadStatistics()
  handleQuery()
})
</script>

<style scoped>
.dashboard {
  padding: 20px;
}

.stat-card {
  padding: 20px;
  border-radius: 8px;
  text-align: center;
  transition: all 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.stat-card-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.stat-card-success {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
}

.stat-card-danger {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
  color: white;
}

.stat-card-info {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: white;
}

.stat-card :deep(.el-statistic__head) {
  color: rgba(255, 255, 255, 0.9);
  font-size: 14px;
  margin-bottom: 10px;
}

.stat-card :deep(.el-statistic__number) {
  color: white;
  font-size: 32px;
  font-weight: bold;
}

.query-form {
  margin-bottom: 20px;
}
</style>
