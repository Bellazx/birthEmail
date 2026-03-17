<template>
  <div class="image-config">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>图片配置</span>
            </div>
          </template>
          
          <!-- 当前背景图缩略图 -->
          <div v-if="backgroundImageUrl" class="background-thumbnail">
            <h4>当前背景图</h4>
            <div class="thumbnail-container">
              <img :src="backgroundImageUrl" alt="背景图" class="thumbnail-image" />
            </div>
          </div>
          
          <el-divider />
          
          <!-- 上传背景图片 -->
          <el-upload
            class="upload-demo"
            :action="uploadUrl"
            :headers="uploadHeaders"
            :on-success="handleUploadSuccess"
            :before-upload="beforeUpload"
            :show-file-list="false"
          >
            <el-button type="primary">上传背景图片</el-button>
            <template #tip>
              <div class="el-upload__tip">支持 jpg/png/gif 格式，大小不超过10MB</div>
            </template>
          </el-upload>
          
          <el-divider />
          
          <!-- 字体配置 -->
          <h3>字体设置</h3>
          <el-form :model="form" label-width="120px">
            <el-form-item label="姓名字体">
              <el-input v-model="form.mFont" placeholder="例如: fonts/FZXSLKJT.TTF" />
              <span style="margin-left: 10px; color: #909399; font-size: 12px;">当前：{{ form.mFont || '未配置' }}</span>
            </el-form-item>
            <el-form-item label="落款字体">
              <el-input v-model="form.dateFont" placeholder="例如: fonts/FZCSJW.TTF" />
              <span style="margin-left: 10px; color: #909399; font-size: 12px;">当前：{{ form.dateFont || '未配置' }}</span>
            </el-form-item>
          </el-form>
          
          <el-divider />
          
          <!-- 姓名配置 -->
          <h3>姓名设置</h3>
          <el-form :model="form" label-width="120px">
            <el-form-item label="字体大小">
              <el-input-number v-model="form.name.fontSize" :min="12" :max="200" />
            </el-form-item>
            <el-form-item label="字体颜色">
              <el-color-picker v-model="form.name.fontColor" />
            </el-form-item>
            <el-form-item label="旋转角度">
              <el-input-number v-model="form.name.angle" :min="0" :max="360" />
            </el-form-item>
          </el-form>
          
          <el-divider />
          
          <!-- 姓名位置配置（根据姓名长度） -->
          <h3>姓名位置配置（根据姓名长度）</h3>
          <el-form :model="form" label-width="120px">
            <el-form-item label="2个字">
              <el-input-number v-model="form.name.positionConfig['2'].x" :min="0" style="width: 120px;" />
              <span style="margin: 0 10px;">X</span>
              <el-input-number v-model="form.name.positionConfig['2'].y" :min="0" style="width: 120px;" />
              <span style="margin-left: 10px;">Y</span>
            </el-form-item>
            <el-form-item label="3个字">
              <el-input-number v-model="form.name.positionConfig['3'].x" :min="0" style="width: 120px;" />
              <span style="margin: 0 10px;">X</span>
              <el-input-number v-model="form.name.positionConfig['3'].y" :min="0" style="width: 120px;" />
              <span style="margin-left: 10px;">Y</span>
            </el-form-item>
            <el-form-item label="4个字">
              <el-input-number v-model="form.name.positionConfig['4'].x" :min="0" style="width: 120px;" />
              <span style="margin: 0 10px;">X</span>
              <el-input-number v-model="form.name.positionConfig['4'].y" :min="0" style="width: 120px;" />
              <span style="margin-left: 10px;">Y</span>
            </el-form-item>
            <el-form-item label="5个字">
              <el-input-number v-model="form.name.positionConfig['5'].x" :min="0" style="width: 120px;" />
              <span style="margin: 0 10px;">X</span>
              <el-input-number v-model="form.name.positionConfig['5'].y" :min="0" style="width: 120px;" />
              <span style="margin-left: 10px;">Y</span>
            </el-form-item>
          </el-form>
          
          <el-divider />
          
          <!-- 落款配置 -->
          <h3>落款设置</h3>
          <el-form :model="form" label-width="120px">
            <el-form-item label="X坐标">
              <el-input-number v-model="form.signature.x" :min="0" />
            </el-form-item>
            <el-form-item label="Y坐标">
              <el-input-number v-model="form.signature.y" :min="0" />
            </el-form-item>
            <el-form-item label="字体大小">
              <el-input-number v-model="form.signature.fontSize" :min="12" :max="200" />
            </el-form-item>
            <el-form-item label="字体颜色">
              <el-color-picker v-model="form.signature.fontColor" />
            </el-form-item>
            <el-form-item label="旋转角度">
              <el-input-number v-model="form.signature.angle" :min="0" :max="360" />
            </el-form-item>
          </el-form>
          
          <el-divider />
          
          <!-- 藏头诗配置 -->
          <h3>藏头诗设置</h3>
          <el-alert
            title="说明"
            type="info"
            :closable="false"
            style="margin-bottom: 15px;"
          >
            <template #default>
              <div style="font-size: 12px;">
                配置藏头诗在图片上的显示位置、字体、大小、颜色等。藏头诗内容需要在"员工列表"页面为每个员工单独配置。
              </div>
            </template>
          </el-alert>
          <el-form :model="form" label-width="120px">
            <el-form-item label="X坐标">
              <el-input-number v-model="form.poem.x" :min="0" />
            </el-form-item>
            <el-form-item label="Y坐标">
              <el-input-number v-model="form.poem.y" :min="0" />
              <span style="margin-left: 10px; color: #909399; font-size: 12px;">（第一行的Y坐标）</span>
            </el-form-item>
            <el-form-item label="字体大小">
              <el-input-number v-model="form.poem.fontSize" :min="12" :max="200" />
            </el-form-item>
            <el-form-item label="字体颜色">
              <el-color-picker v-model="form.poem.fontColor" />
            </el-form-item>
            <el-form-item label="旋转角度">
              <el-input-number v-model="form.poem.angle" :min="0" :max="360" />
            </el-form-item>
            <el-form-item label="是否加粗">
              <el-switch v-model="form.poem.bold" />
            </el-form-item>
            <el-form-item label="行间距">
              <el-input-number v-model="form.poem.lineSpacing" :min="1" :max="3" :step="0.1" :precision="1" />
              <span style="margin-left: 10px; color: #909399; font-size: 12px;">（行间距倍数，建议1.2-2.0）</span>
            </el-form-item>
            <el-form-item label="字体路径">
              <el-input v-model="form.poem.font" placeholder="例如: fonts/FZCSJW.TTF" />
            </el-form-item>
          </el-form>
          
          <el-form-item>
            <el-button type="primary" @click="handleSave">保存配置</el-button>
          </el-form-item>
          
          <el-divider />
          
          <!-- 不合成名字配置 -->
          <h3>不合成名字配置</h3>
          <el-alert
            title="说明"
            type="info"
            :closable="false"
            style="margin-bottom: 15px;"
          >
            <template #default>
              <div style="font-size: 12px;">
                当员工姓名在此列表中时，系统将使用管理员手动上传的背景图（图片名称 = 员工姓名.jpg），<br/>
                并自动添加日期落款后发送邮件。请确保对应的图片已上传到对应文件夹。
              </div>
            </template>
          </el-alert>
          <el-form :model="form" label-width="120px">
            <el-form-item label="姓名列表">
              <el-input
                v-model="noSynthesizeNamesText"
                type="textarea"
                :rows="5"
                placeholder="每行输入一个姓名，例如：&#10;张三&#10;李四&#10;王五"
                @blur="handleNoSynthesizeNamesChange"
              />
              <div style="margin-top: 10px; color: #909399; font-size: 12px;">
                当前已配置 {{ noSynthesizeNames.length }} 个姓名
              </div>
            </el-form-item>
          </el-form>
          <el-form-item>
            <el-button type="primary" @click="handleSaveNoSynthesizeNames">保存不合成名字列表</el-button>
          </el-form-item>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>预览</span>
            </div>
          </template>
          <div class="preview-container">
            <div v-if="previewImage" class="preview-image">
              <img :src="previewImage" alt="预览" />
            </div>
            <div v-else class="preview-placeholder">
              <el-empty description="请先上传背景图片并点击预览按钮" />
            </div>
          </div>
          <el-form-item label="预览姓名">
            <el-input v-model="previewName" placeholder="输入姓名预览效果" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handlePreview" :loading="previewLoading">生成预览</el-button>
          </el-form-item>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getImageConfig, updateImageConfig, generatePreview, getNoSynthesizeNames, updateNoSynthesizeNames } from '@/api'

const form = ref({
  backgroundImagePath: '',
  mFont: '',
  dateFont: '',
  name: {
    x: null,
    y: null,
    fontSize: null,
    fontColor: '#000000',
    angle: 0,
    positionConfig: {
      '2': { x: null, y: null },
      '3': { x: null, y: null },
      '4': { x: null, y: null },
      '5': { x: null, y: null }
    }
  },
  signature: {
    x: null,
    y: null,
    text: '',
    fontSize: null,
    fontColor: '#8e693a',
    angle: 0
  },
  poem: {
    x: 200,
    y: 400,
    fontSize: 32,
    fontColor: '#000000',
    angle: 0,
    bold: false,
    lineSpacing: 1.5,
    font: 'fonts/FZCSJW.TTF'
  }
})

const previewImage = ref('')
const previewName = ref('张三')
const previewLoading = ref(false)
const backgroundImageUrl = ref('')
const uploadUrl = '/birth-email/api/config/image/upload'
const uploadHeaders = {}
const noSynthesizeNames = ref([])
const noSynthesizeNamesText = ref('')

// 根据图片路径生成URL
const getImageUrl = (imagePath) => {
  if (!imagePath) return ''
  
  // 如果是绝对路径（包含盘符或/开头），需要特殊处理
  if (imagePath.includes(':\\') || imagePath.startsWith('/')) {
    // 绝对路径，提取文件名
    const filename = imagePath.split(/[/\\]/).pop()
    return `/birth-email/api/static/images/${filename}`
  } else {
    // 相对路径，直接使用
    return `/birth-email/api/static/images/${imagePath}`
  }
}

// 根据当前日期获取季节图片
const getCurrentSeasonImage = () => {
  const month = new Date().getMonth() + 1  // getMonth() 返回 0-11，所以+1
  let season = 'spring'
  if (month >= 3 && month <= 5) {
    season = 'spring'
  } else if (month >= 6 && month <= 8) {
    season = 'summer'
  } else if (month >= 9 && month <= 11) {
    season = 'autumn'
  } else {
    season = 'winter'
  }
  return `${season}.jpg`
}

const loadConfig = async () => {
  try {
    const res = await getImageConfig()
    if (res.data) {
      // 正确映射配置结构
      form.value.backgroundImagePath = res.data.backgroundImagePath || ''
      form.value.mFont = res.data.mFont || ''
      form.value.dateFont = res.data.dateFont || ''
      
      // 更新背景图缩略图URL
      // 如果配置中没有背景图，根据当前日期显示对应季节的图片
      if (form.value.backgroundImagePath) {
        backgroundImageUrl.value = getImageUrl(form.value.backgroundImagePath)
      } else {
        // 根据当前日期显示季节图片
        const seasonImage = getCurrentSeasonImage()
        backgroundImageUrl.value = getImageUrl(seasonImage)
      }
      
      if (res.data.name) {
        form.value.name = {
          x: res.data.name.x ?? null,
          y: res.data.name.y ?? null,
          fontSize: res.data.name.fontSize ?? null,
          fontColor: res.data.name.fontColor || '#000000',
          angle: res.data.name.angle ?? 0,
          positionConfig: res.data.name.positionConfig || {
            '2': { x: null, y: null },
            '3': { x: null, y: null },
            '4': { x: null, y: null },
            '5': { x: null, y: null }
          }
        }
        // 确保positionConfig中每个长度都有x和y属性
        for (let len of ['2', '3', '4', '5']) {
          if (!form.value.name.positionConfig[len]) {
            form.value.name.positionConfig[len] = { x: null, y: null }
          } else {
            if (form.value.name.positionConfig[len].x === undefined) {
              form.value.name.positionConfig[len].x = null
            }
            if (form.value.name.positionConfig[len].y === undefined) {
              form.value.name.positionConfig[len].y = null
            }
          }
        }
      }
      if (res.data.signature) {
        form.value.signature = {
          x: res.data.signature.x ?? null,
          y: res.data.signature.y ?? null,
          text: res.data.signature.text || '',
          fontSize: res.data.signature.fontSize ?? 24,
          fontColor: res.data.signature.fontColor || '#8e693a',
          angle: res.data.signature.angle ?? 0
        }
      }
      
      // 加载藏头诗配置
      if (res.data.poem) {
        form.value.poem = {
          x: res.data.poem.x ?? 200,
          y: res.data.poem.y ?? 400,
          fontSize: res.data.poem.fontSize ?? 32,
          fontColor: res.data.poem.fontColor || '#000000',
          angle: res.data.poem.angle ?? 0,
          bold: res.data.poem.bold ?? false,
          lineSpacing: res.data.poem.lineSpacing ?? 1.5,
          font: res.data.poem.font || 'fonts/FZCSJW.TTF'
        }
      }
      // 加载配置后不自动预览，让用户手动点击预览按钮
    }
  } catch (error) {
    console.error('加载配置失败:', error)
  }
}

const beforeUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt10M = file.size / 1024 / 1024 < 10
  
  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  if (!isLt10M) {
    ElMessage.error('图片大小不能超过10MB!')
    return false
  }
  return true
}

const handleUploadSuccess = (response) => {
  if (response.code === 200) {
    // 从返回的路径中提取文件名（相对路径）
    const imagePath = response.data.image_path
    // 提取文件名
    const filename = imagePath.split(/[/\\]/).pop()
    form.value.backgroundImagePath = filename
    
    // 更新背景图缩略图URL
    backgroundImageUrl.value = getImageUrl(filename)
    
    ElMessage.success('上传成功')
    // 上传成功后不清除预览，让用户手动点击预览按钮
  } else {
    ElMessage.error(response.message || '上传失败')
  }
}

const handlePreview = async () => {
  // 移除背景图片路径的验证，因为系统会根据当前日期自动选择季节图片
  // if (!form.value.backgroundImagePath) {
  //   ElMessage.warning('请先上传背景图片')
  //   return
  // }
  
  if (!previewName.value || !previewName.value.trim()) {
    ElMessage.warning('请输入预览姓名')
    return
  }
  
  previewLoading.value = true
  try {
    const res = await generatePreview({
      previewName: previewName.value.trim(),  // 姓名字符串
      name: form.value.name,  // 姓名配置对象（x, y, fontSize等）
      signature: form.value.signature,  // 落款配置对象
      poem: form.value.poem  // 藏头诗配置对象
    })
    if (res.data && res.data.image) {
      previewImage.value = res.data.image
      ElMessage.success('预览生成成功')
    } else {
      ElMessage.error('预览生成失败')
    }
  } catch (error) {
    console.error('生成预览失败:', error)
    ElMessage.error(error.message || '生成预览失败')
  } finally {
    previewLoading.value = false
  }
}

const handleSave = async () => {
  try {
    await updateImageConfig(form.value)
    ElMessage.success('保存成功')
  } catch (error) {
    ElMessage.error(error.message || '保存失败')
  }
}

const loadNoSynthesizeNames = async () => {
  try {
    const res = await getNoSynthesizeNames()
    if (res.data && Array.isArray(res.data)) {
      noSynthesizeNames.value = res.data
      noSynthesizeNamesText.value = res.data.join('\n')
    }
  } catch (error) {
    console.error('加载不合成名字列表失败:', error)
  }
}

const handleNoSynthesizeNamesChange = () => {
  // 将文本转换为数组，过滤空行
  const lines = noSynthesizeNamesText.value.split('\n')
  noSynthesizeNames.value = lines.map(line => line.trim()).filter(line => line)
}

const handleSaveNoSynthesizeNames = async () => {
  try {
    handleNoSynthesizeNamesChange()
    await updateNoSynthesizeNames({
      names: noSynthesizeNames.value
    })
    ElMessage.success('保存成功')
  } catch (error) {
    ElMessage.error(error.message || '保存失败')
  }
}

onMounted(() => {
  loadConfig()
  loadNoSynthesizeNames()
})
</script>

<style scoped>
.image-config {
  padding: 20px;
}

.preview-container {
  min-height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px dashed #dcdfe6;
  border-radius: 4px;
  margin-bottom: 20px;
}

.preview-image img {
  max-width: 100%;
  max-height: 500px;
}

.preview-placeholder {
  width: 100%;
  height: 400px;
}

.background-thumbnail {
  margin-bottom: 20px;
}

.background-thumbnail h4 {
  margin-bottom: 10px;
  color: #606266;
  font-size: 14px;
}

.thumbnail-container {
  border: 1px dashed #dcdfe6;
  border-radius: 4px;
  padding: 10px;
  background-color: #fafafa;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 150px;
}

.thumbnail-image {
  max-width: 100%;
  max-height: 200px;
  border-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}
</style>

