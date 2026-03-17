<template>
  <div class="email-config">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>邮件配置</span>
        </div>
      </template>
      <el-form :model="form" label-width="120px" :rules="rules" ref="formRef">
        <el-form-item label="发件人邮箱" prop="sender_email">
          <el-input v-model="form.sender_email" />
        </el-form-item>
        <el-form-item label="发件人密码" prop="sender_password">
          <el-input v-model="form.sender_password" type="password" show-password />
        </el-form-item>
        <el-form-item label="SMTP端口">
          <el-input-number v-model="form.email_port" :min="1" :max="65535" />
          <span style="margin-left: 10px; color: #909399; font-size: 12px;">默认：25</span>
        </el-form-item>
        <el-form-item label="SMTP服务器">
          <el-input v-model="form.smtp_host" placeholder="留空则自动从邮箱地址推导（smtp.域名）" />
          <span style="margin-left: 10px; color: #909399; font-size: 12px;">当前：{{ currentSmtpHost }}</span>
        </el-form-item>
        <el-form-item label="发件人名称">
          <el-input v-model="form.sender_name" />
        </el-form-item>
        <el-form-item label="邮件主题" prop="email_subject">
          <el-input v-model="form.email_subject" placeholder="例如: 生日快乐！" />
        </el-form-item>
        <el-form-item label="邮件内容" prop="email_content">
          <el-input
            v-model="form.email_content"
            type="textarea"
            :rows="5"
            placeholder="邮件正文内容，可以使用 {name} 作为姓名占位符"
          />
        </el-form-item>
        <el-form-item label="启用密送">
          <el-radio-group v-model="form.need_bcc">
            <el-radio label="0">否</el-radio>
            <el-radio label="1">是</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="密送邮箱" v-if="form.need_bcc === '1'">
          <el-input v-model="form.bcc_email" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSave">保存配置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getEmailConfig, updateEmailConfig } from '@/api'

const formRef = ref(null)
const form = ref({
  sender_email: '',
  sender_password: '',
  email_port: 25,
  smtp_host: '',
  sender_name: '上海交大图书馆',
  email_subject: '',
  email_content: '',
  need_bcc: '0',
  bcc_email: ''
})

const currentSmtpHost = ref('')

const rules = {
  sender_email: [{ required: true, message: '请输入发件人邮箱', trigger: 'blur' }],
  sender_password: [{ required: true, message: '请输入发件人密码', trigger: 'blur' }],
  email_subject: [{ required: true, message: '请输入邮件主题', trigger: 'blur' }]
}

const loadConfig = async () => {
  try {
    const res = await getEmailConfig()
    if (res.data) {
      // 映射后端字段到前端表单字段
      form.value.sender_email = res.data.emailAdr || ''
      form.value.sender_password = '' // 密码不返回，保持为空
      form.value.email_port = res.data.emailPort || 25
      form.value.smtp_host = res.data.smtpHost || ''
      form.value.sender_name = res.data.senderName || '上海交大图书馆'
      form.value.email_subject = res.data.emailSubject || ''
      form.value.email_content = res.data.emailContent || ''
      form.value.need_bcc = res.data.needBcc || '0'
      form.value.bcc_email = res.data.bccEmail || ''
      
      // 计算当前实际使用的SMTP服务器地址
      if (form.value.smtp_host) {
        currentSmtpHost.value = form.value.smtp_host
      } else if (form.value.sender_email) {
        const parts = form.value.sender_email.split('@')
        if (parts.length === 2) {
          currentSmtpHost.value = `smtp.${parts[1]}`
        } else {
          currentSmtpHost.value = '未配置'
        }
      } else {
        currentSmtpHost.value = '未配置'
      }
    }
  } catch (error) {
    console.error('加载配置失败:', error)
  }
}

const handleSave = async () => {
  try {
    await formRef.value.validate()
    // 映射前端表单字段到后端字段
    const configData = {
      emailAdr: form.value.sender_email,
      emailPort: form.value.email_port,
      smtpHost: form.value.smtp_host || '',  // 允许为空，系统会自动推导
      senderName: form.value.sender_name,
      emailSubject: form.value.email_subject,
      emailContent: form.value.email_content,
      needBcc: form.value.need_bcc,
      bccEmail: form.value.bcc_email || ''
    }
    // 只有密码不为空时才更新密码
    if (form.value.sender_password && form.value.sender_password.trim()) {
      configData.emailPwd = form.value.sender_password
    }
    await updateEmailConfig(configData)
    ElMessage.success('保存成功')
    // 保存成功后重新加载配置（密码字段会被清空）
    loadConfig()
  } catch (error) {
    if (error.message) {
      ElMessage.error(error.message)
    }
  }
}

onMounted(() => {
  loadConfig()
})
</script>

<style scoped>
.email-config {
  padding: 20px;
}
</style>

