<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { Card, Form, Input, Select, Button, message } from 'ant-design-vue'
import { ArrowLeftOutlined } from '@ant-design/icons-vue'
import { complaintApi } from '@/api'
import { complaintTypes } from '@/types'

const router = useRouter()
const formRef = ref()
const loading = ref(false)

const formData = ref({
  title: '',
  content: '',
  type: ''
})

async function handleSubmit() {
  try {
    await formRef.value.validate()
    loading.value = true
    await complaintApi.createComplaint(formData.value)
    message.success('提交成功')
    router.push('/owner/complaints')
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <Card class="shadow-sm max-w-2xl mx-auto">
    <template #title>
      <div class="flex items-center gap-3">
        <Button type="text" :icon="ArrowLeftOutlined" @click="router.back()" />
        <span>提交投诉建议</span>
      </div>
    </template>
    <Form
      ref="formRef"
      :model="formData"
      layout="vertical"
      @finish="handleSubmit"
    >
      <Form.Item
        label="标题"
        name="title"
        :rules="[{ required: true, message: '请输入标题' }]"
      >
        <Input v-model:value="formData.title" placeholder="请输入标题" size="large" />
      </Form.Item>
      <Form.Item
        label="投诉类型"
        name="type"
        :rules="[{ required: true, message: '请选择投诉类型' }]"
      >
        <Select
          v-model:value="formData.type"
          placeholder="请选择投诉类型"
          size="large"
        >
          <Select.Option v-for="t in complaintTypes" :key="t" :value="t">
            {{ t }}
          </Select.Option>
        </Select>
      </Form.Item>
      <Form.Item
        label="投诉内容"
        name="content"
        :rules="[{ required: true, message: '请输入投诉内容' }]"
      >
        <Input.TextArea
          v-model:value="formData.content"
          placeholder="请详细描述投诉内容"
          :rows="6"
          size="large"
        />
      </Form.Item>
      <Form.Item>
        <Button type="primary" size="large" :loading="loading" html-type="submit">
          提交
        </Button>
        <Button size="large" style="margin-left: 12px" @click="router.back()">
          取消
        </Button>
      </Form.Item>
    </Form>
  </Card>
</template>
