# StaffList.vue 语法错误修复指南

## 错误原因

错误代码：
```javascript
"onUpdate:modelValue": $event => (($setup.currentEmployee?.name) = $event)
```

**问题**：不能对可选链表达式 `?.` 进行赋值操作。可选链只能用于读取，不能用于写入。

## 修复方法

### 方法1：使用计算属性的 getter/setter（推荐）

在 `StaffList.vue` 文件中，找到使用 `v-model="currentEmployee?.name"` 的地方，改为：

```vue
<template>
  <!-- 错误写法 -->
  <!-- <el-input v-model="currentEmployee?.name" /> -->
  
  <!-- 正确写法 -->
  <el-input v-model="employeeName" />
</template>

<script setup>
import { computed } from 'vue'

// 使用计算属性的 getter/setter
const employeeName = computed({
  get: () => currentEmployee.value?.name || '',
  set: (value) => {
    if (currentEmployee.value) {
      currentEmployee.value.name = value
    }
  }
})
</script>
```

### 方法2：使用 :model-value 和 @update:model-value

```vue
<template>
  <el-input 
    :model-value="currentEmployee?.name" 
    @update:model-value="handleNameUpdate" 
  />
</template>

<script setup>
const handleNameUpdate = (value) => {
  if (currentEmployee.value) {
    currentEmployee.value.name = value
  }
}
</script>
```

### 方法3：确保 currentEmployee 始终存在（最简单）

如果业务逻辑允许，确保 `currentEmployee` 始终是一个对象：

```vue
<template>
  <el-input v-model="currentEmployee.name" />
</template>

<script setup>
// 确保 currentEmployee 始终是对象
const currentEmployee = ref({ name: '' })
// 或者在使用前初始化
if (!currentEmployee.value) {
  currentEmployee.value = { name: '' }
}
</script>
```

## 完整示例

```vue
<template>
  <div>
    <el-input 
      v-model="employeeName" 
      placeholder="请输入姓名"
    />
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const currentEmployee = ref(null)

// 使用计算属性处理可选链赋值
const employeeName = computed({
  get: () => {
    return currentEmployee.value?.name || ''
  },
  set: (newValue) => {
    if (currentEmployee.value) {
      currentEmployee.value.name = newValue
    }
  }
})

// 或者使用函数方式
const handleNameUpdate = (value) => {
  if (currentEmployee.value) {
    currentEmployee.value.name = value
  }
}
</script>
```

## 注意事项

1. **可选链 `?.` 只能用于读取**，不能用于赋值
2. 如果对象可能为 `null` 或 `undefined`，需要先检查再赋值
3. 推荐使用方法1（计算属性），代码更清晰且符合Vue 3的最佳实践


