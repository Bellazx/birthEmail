<template>
  <div class="staff-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>员工列表</span>
          <div>
            <el-button type="success" @click="handleBatchGeneratePoems" :loading="batchGenerating">
              批量生成藏头诗
            </el-button>
            <el-button type="primary" @click="loadStaffList" style="margin-left: 10px">刷新</el-button>
          </div>
        </div>
      </template>
      
      <!-- 筛选条件 -->
      <el-form :inline="true" :model="queryForm" class="query-form">
        <el-form-item label="筛选">
          <el-radio-group v-model="queryForm.filter" @change="handleFilterChange">
            <el-radio-button label="all">全部员工</el-radio-button>
            <el-radio-button label="today">今天过生日</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item>
          <el-input
            v-model="queryForm.keyword"
            placeholder="搜索姓名或邮箱"
            clearable
            @input="handleSearch"
            style="width: 300px"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-form-item>
      </el-form>
      
      <!-- 数据表格 -->
      <el-table :data="filteredTableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="80" :index="indexMethod" />
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="gender" label="性别" width="80" />
        <el-table-column prop="depart" label="部门" width="150" />
        <el-table-column prop="email" label="邮箱" width="250" />
        <el-table-column prop="birth" label="生日" width="150" />
        <el-table-column label="今天生日" width="100" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.is_today_birthday" type="success">是</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="藏头诗" width="300" show-overflow-tooltip>
          <template #default="{ row }">
            <div v-if="row.poem" style="max-width: 300px; white-space: pre-line; font-size: 12px; line-height: 1.5;">
              {{ row.poem }}
            </div>
            <el-tag v-else-if="row.poem_status === 'pending'" type="warning" size="small">生成中...</el-tag>
            <el-tag v-else-if="row.poem_status === 'failed'" type="danger" size="small">生成失败</el-tag>
            <span v-else style="color: #909399;">未生成</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              size="small"
              :disabled="!row.email || !row.is_today_birthday"
              :loading="sendingMap[row.id]"
              @click="handleSendEmail(row)"
              style="margin-right: 5px"
            >
              {{ sendingMap[row.id] ? '发送中...' : '发送邮件' }}
            </el-button>
            <el-button
              type="info"
              size="small"
              @click="handleEditPoem(row)"
            >
              藏头诗
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 统计信息 -->
      <div class="statistics" style="margin-top: 20px">
        <el-alert
          :title="`共 ${tableData.length} 位员工，其中 ${todayBirthdayCount} 位今天过生日`"
          type="info"
          :closable="false"
        />
      </div>
    </el-card>
    
    <!-- 藏头诗配置对话框 -->
    <el-dialog
      v-model="poemDialogVisible"
      :title="`为 ${currentEmployee?.name} 配置藏头诗`"
      width="600px"
    >
      <el-form :model="poemForm" label-width="100px">
        <el-form-item label="员工姓名">
          <el-input :value="currentEmployee?.name || ''" disabled />
        </el-form-item>
        <el-form-item label="藏头诗内容">
          <el-input
            v-model="poemForm.poem"
            type="textarea"
            :rows="6"
            placeholder="请输入藏头诗，每行一句，用换行分隔。例如：&#10;张灯结彩庆生辰&#10;三生有幸遇良人&#10;生日快乐永安康"
          />
          <div style="margin-top: 5px; color: #909399; font-size: 12px">
            提示：每行一句，系统会自动分行显示在图片上
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="poemDialogVisible = false">取消</el-button>
        <el-button type="warning" @click="handleRegeneratePoem" :loading="poemRegenerating">重新生成</el-button>
        <el-button type="primary" @click="handleSavePoem" :loading="poemSaving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { getStaffList, sendEmailManually, setEmployeePoem, regenerateEmployeePoem, getRegenerateStatus, batchGeneratePoems, getBatchGenerateStatus } from '@/api'

const loading = ref(false)
const tableData = ref([])
const queryForm = ref({
  filter: 'all',  // 'all' 或 'today'，默认显示全部，不自动跳转到今天过生日
  keyword: ''
})
const sendingMap = ref({})  // 记录正在发送的员工ID

// 藏头诗配置相关
const poemDialogVisible = ref(false)
const currentEmployee = ref(null)
const poemForm = ref({
  poem: ''
})
const poemSaving = ref(false)
const poemRegenerating = ref(false)
const batchGenerating = ref(false)

const todayBirthdayCount = computed(() => {
  return tableData.value.filter(item => item.is_today_birthday).length
})

// 序号计算方法（从1开始）
const indexMethod = (index) => {
  return index + 1
}

const filteredTableData = computed(() => {
  let data = tableData.value
  
  // 按筛选条件过滤
  if (queryForm.value.filter === 'today') {
    data = data.filter(item => item.is_today_birthday)
  }
  
  // 按关键词搜索
  if (queryForm.value.keyword) {
    const keyword = queryForm.value.keyword.toLowerCase()
    data = data.filter(item => 
      (item.name && item.name.toLowerCase().includes(keyword)) ||
      (item.email && item.email.toLowerCase().includes(keyword))
    )
  }
  
  return data
})

const loadStaffList = async () => {
  loading.value = true
  try {
    const res = await getStaffList()
    if (res.data) {
      tableData.value = res.data.list || []
    }
  } catch (error) {
    ElMessage.error(error.message || '加载员工列表失败')
  } finally {
    loading.value = false
  }
}

const handleFilterChange = () => {
  // 筛选条件改变时，自动刷新（如果需要）
}

const handleSearch = () => {
  // 搜索功能由computed属性自动处理
}

const handleSendEmail = async (row) => {
  if (!row.email) {
    ElMessage.warning('该员工没有邮箱地址')
    return
  }
  
  if (!row.is_today_birthday) {
    ElMessage.warning('该员工今天不过生日')
    return
  }
  
  try {
    await ElMessageBox.confirm(
      `确定要发送生日祝福邮件给 ${row.name} (${row.email}) 吗？`,
      '确认发送',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    
    sendingMap.value[row.id] = true
    
    const res = await sendEmailManually({
      staff_id: row.id,
      staff_name: row.name,
      staff_email: row.email,
      birth: row.birth
    })
    
    if (res.code === 200) {
      ElMessage.success(res.message || '发送成功')
    } else {
      ElMessage.error(res.message || '发送失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '发送失败')
    }
  } finally {
    sendingMap.value[row.id] = false
  }
}

const handleEditPoem = async (row) => {
  currentEmployee.value = row
  poemForm.value.poem = row.poem || ''
  poemDialogVisible.value = true
}

const handleRegeneratePoem = async () => {
  if (!currentEmployee.value) {
    return
  }
  
  // 保存员工信息到局部变量，避免弹窗关闭后currentEmployee被清空
  const employeeId = currentEmployee.value.id
  const employeeName = currentEmployee.value.name
  
  poemRegenerating.value = true
  try {
    // 启动后台任务（立即返回）
    const res = await regenerateEmployeePoem({
      staff_id: employeeId,
      name: employeeName
    })
    
    if (res.code === 200) {
      ElMessage.success(`${employeeName} 的重新生成任务已启动，正在后台处理中，请稍后查看结果`)
      // 关闭弹窗
      poemDialogVisible.value = false
      poemRegenerating.value = false
      
      // 启动定时查询任务状态（最多等待300秒）
      // 只在任务完成（success或failed）时刷新列表，不频繁刷新
      const maxWaitTime = 300000  // 300秒
      const checkInterval = 3000  // 每3秒查询一次状态（不刷新列表）
      const startTime = Date.now()
      let hasRefreshed = false  // 标记是否已刷新过列表
      
      const statusInterval = setInterval(async () => {
        try {
          // 检查是否超时
          if (Date.now() - startTime > maxWaitTime) {
            clearInterval(statusInterval)
            if (!hasRefreshed) {
              ElMessage.warning(`${employeeName} 的藏头诗生成超时，请稍后手动刷新查看结果`)
              await loadStaffList()
              hasRefreshed = true
            }
            return
          }
          
          // 使用局部变量而不是currentEmployee.value，确保查询的是正确的员工
          const statusRes = await getRegenerateStatus({
            staff_id: employeeId,
            name: employeeName
          })
          
          if (statusRes.code === 200) {
            const status = statusRes.data.status
            if (status === 'success') {
              // 生成成功，停止查询并更新界面（只刷新一次）
              clearInterval(statusInterval)
              if (!hasRefreshed) {
                ElMessage.success(`${employeeName} 的藏头诗重新生成成功`)
                await loadStaffList()
                hasRefreshed = true
              }
            } else if (status === 'failed') {
              // 生成失败，停止查询（只刷新一次）
              clearInterval(statusInterval)
              if (!hasRefreshed) {
                ElMessage.error(`${employeeName} 的藏头诗重新生成失败：${statusRes.data.error_message || '未知错误'}`)
                await loadStaffList()
                hasRefreshed = true
              }
            }
            // pending状态继续等待，不刷新列表
          }
        } catch (error) {
          console.error('查询生成状态失败:', error)
        }
      }, checkInterval)
      
      // 300秒后自动停止查询（避免无限查询）
      setTimeout(() => {
        clearInterval(statusInterval)
        if (!hasRefreshed) {
          loadStaffList()  // 只在超时且未刷新过时才刷新列表
          hasRefreshed = true
        }
      }, maxWaitTime)
      
    } else {
      ElMessage.error(res.message || '启动重新生成失败')
      poemRegenerating.value = false
    }
  } catch (error) {
    ElMessage.error(error.message || '启动重新生成失败')
    poemRegenerating.value = false
  }
}

const handleSavePoem = async () => {
  if (!currentEmployee.value) {
    return
  }
  
  poemSaving.value = true
  try {
    const res = await setEmployeePoem({
      staff_id: currentEmployee.value.id,
      name: currentEmployee.value.name,
      poem: poemForm.value.poem
    })
    
    if (res.code === 200) {
      ElMessage.success('藏头诗保存成功')
      poemDialogVisible.value = false
      // 刷新员工列表以更新藏头诗显示
      await loadStaffList()
    } else {
      ElMessage.error(res.message || '保存失败')
    }
  } catch (error) {
    ElMessage.error(error.message || '保存失败')
  } finally {
    poemSaving.value = false
  }
}

const handleBatchGeneratePoems = async () => {
  try {
    await ElMessageBox.confirm(
      '批量生成藏头诗将为所有在职员工使用AI生成藏头诗并保存到数据库。\n\n' +
      '注意：\n' +
      '- 生成过程在后台执行，可能需要较长时间\n' +
      '- 已存在的藏头诗将被跳过（不覆盖）\n' +
      '- 生成完成后请刷新页面查看结果',
      '批量生成藏头诗',
      {
        confirmButtonText: '开始生成',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    
    batchGenerating.value = true
    
    // 启动后台任务（立即返回）
    const res = await batchGeneratePoems({
      overwrite: false  // 默认不覆盖已存在的
    })
    
    if (res.code === 200) {
      ElMessage.success('批量生成任务已启动，正在后台处理中，请稍后刷新页面查看结果')
      
      // 启动定时查询任务状态
      const statusInterval = setInterval(async () => {
        try {
          const statusRes = await getBatchGenerateStatus()
          if (statusRes.code === 200) {
            const status = statusRes.data
            const pending = status.pending || 0
            if (pending === 0) {
              // 所有任务完成，停止查询并刷新列表
              clearInterval(statusInterval)
              ElMessage.success('批量生成完成，请查看结果')
              await loadStaffList()
              batchGenerating.value = false
            }
          }
        } catch (error) {
          console.error('查询生成状态失败:', error)
        }
      }, 3000)  // 每3秒查询一次
      
      // 30秒后自动停止查询（避免无限查询）
      setTimeout(() => {
        clearInterval(statusInterval)
        batchGenerating.value = false
        loadStaffList()  // 刷新列表
      }, 30000)
    } else {
      ElMessage.error(res.message || '批量生成失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '批量生成失败')
    }
  } finally {
    batchGenerating.value = false
  }
}

onMounted(() => {
  loadStaffList()
})
</script>

<style scoped>
.staff-list {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.query-form {
  margin-bottom: 20px;
}

.statistics {
  margin-top: 20px;
}
</style>

