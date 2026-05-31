export type { TableProps } from 'ant-design-vue'

export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
}

export interface User {
  id: number
  username: string
  name: string
  phone: string
  role: 'owner' | 'admin'
}

export interface Owner {
  id: number
  username: string
  name: string
  phone: string
  id_card: string
  create_time: string
  house_id?: number
  building?: string
  unit?: string
  room_number?: string
}

export interface House {
  id: number
  building: string
  unit: string
  room_number: string
  area: number
  owner_id?: number
  owner_name?: string
  owner_phone?: string
}

export interface Notice {
  id: number
  title: string
  content: string
  publisher: string
  publish_time: string
  status: string
}

export interface Repair {
  id: number
  title: string
  description: string
  type: string
  owner_id: number
  owner_name?: string
  owner_phone?: string
  building?: string
  unit?: string
  room_number?: string
  status: 'pending' | 'processing' | 'completed' | 'cancelled'
  result?: string
  create_time: string
  update_time?: string
}

export interface Complaint {
  id: number
  title: string
  content: string
  type: string
  owner_id: number
  owner_name?: string
  owner_phone?: string
  status: 'pending' | 'processing' | 'replied' | 'closed'
  reply?: string
  create_time: string
  reply_time?: string
}

export interface Payment {
  id: number
  owner_id: number
  owner_name?: string
  owner_phone?: string
  building?: string
  unit?: string
  room_number?: string
  type: string
  amount: number
  billing_month: string
  status: 'unpaid' | 'paid'
  create_time: string
  payment_time?: string
}

export interface PageResult<T> {
  list: T[]
  total: number
  page: number
  pageSize: number
}

export interface OverviewStats {
  ownerCount: number
  houseCount: number
  noticeCount: number
  repairStats: {
    pending: number
    processing: number
    completed: number
  }
  complaintStats: {
    pending: number
    processing: number
    replied: number
  }
  paymentStats: {
    unpaid: number
    paid: number
    unpaidAmount: number
    paidAmount: number
  }
}

export const statusMap: Record<string, { text: string; color: string }> = {
  pending: { text: '待处理', color: 'orange' },
  processing: { text: '处理中', color: 'blue' },
  completed: { text: '已完成', color: 'green' },
  cancelled: { text: '已取消', color: 'default' },
  replied: { text: '已回复', color: 'cyan' },
  closed: { text: '已关闭', color: 'purple' },
  unpaid: { text: '未缴费', color: 'red' },
  paid: { text: '已缴费', color: 'green' },
  published: { text: '已发布', color: 'green' },
  draft: { text: '草稿', color: 'orange' }
}

export const repairTypes = ['水电维修', '家电维修', '门窗维修', '管道疏通', '公共设施', '其他']
export const complaintTypes = ['物业服务', '邻里纠纷', '公共环境', '设施设备', '其他']
export const paymentTypes = ['物业费', '停车费', '水电费', '维修费', '其他']
