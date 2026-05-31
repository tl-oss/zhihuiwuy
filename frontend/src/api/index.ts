import request from './request'
import type {
  User,
  Owner,
  House,
  Notice,
  Repair,
  Complaint,
  Payment,
  PageResult,
  OverviewStats,
  ApiResponse
} from '@/types'

export const authApi = {
  ownerLogin: (username: string, password: string) =>
    request.post<ApiResponse<{ token: string; user: User }>>('/api/auth/login', { username, password }),
  adminLogin: (username: string, password: string) =>
    request.post<ApiResponse<{ token: string; user: User }>>('/api/auth/admin/login', { username, password })
}

export const noticeApi = {
  getNotices: (params?: { page?: number; pageSize?: number; keyword?: string }) =>
    request.get<ApiResponse<PageResult<Notice>>>('/api/notices', { params }),
  getNotice: (id: number) =>
    request.get<ApiResponse<Notice>>(`/api/notices/${id}`),
  createNotice: (data: Partial<Notice>) =>
    request.post<ApiResponse>('/api/notices', data),
  updateNotice: (id: number, data: Partial<Notice>) =>
    request.put<ApiResponse>(`/api/notices/${id}`, data),
  deleteNotice: (id: number) =>
    request.delete<ApiResponse>(`/api/notices/${id}`)
}

export const repairApi = {
  getRepairs: (params?: { page?: number; pageSize?: number; status?: string; keyword?: string }) =>
    request.get<ApiResponse<PageResult<Repair>>>('/api/repairs', { params }),
  getRepair: (id: number) =>
    request.get<ApiResponse<Repair>>(`/api/repairs/${id}`),
  createRepair: (data: Partial<Repair>) =>
    request.post<ApiResponse>('/api/repairs', data),
  updateRepair: (id: number, data: Partial<Repair>) =>
    request.put<ApiResponse>(`/api/repairs/${id}`, data),
  updateStatus: (id: number, data: { status: string; result?: string }) =>
    request.put<ApiResponse>(`/api/repairs/${id}/status`, data),
  deleteRepair: (id: number) =>
    request.delete<ApiResponse>(`/api/repairs/${id}`)
}

export const complaintApi = {
  getComplaints: (params?: { page?: number; pageSize?: number; status?: string; keyword?: string }) =>
    request.get<ApiResponse<PageResult<Complaint>>>('/api/complaints', { params }),
  getComplaint: (id: number) =>
    request.get<ApiResponse<Complaint>>(`/api/complaints/${id}`),
  createComplaint: (data: Partial<Complaint>) =>
    request.post<ApiResponse>('/api/complaints', data),
  updateComplaint: (id: number, data: Partial<Complaint>) =>
    request.put<ApiResponse>(`/api/complaints/${id}`, data),
  updateStatus: (id: number, data: { status: string; reply?: string }) =>
    request.put<ApiResponse>(`/api/complaints/${id}/status`, data),
  deleteComplaint: (id: number) =>
    request.delete<ApiResponse>(`/api/complaints/${id}`)
}

export const ownerApi = {
  getOwnerHouse: () =>
    request.get<ApiResponse<House>>('/api/owners/house'),
  getOwnerPayments: (params?: { page?: number; pageSize?: number; status?: string }) =>
    request.get<ApiResponse<PageResult<Payment>>>('/api/owners/payments', { params }),
  getOwners: (params?: { page?: number; pageSize?: number; keyword?: string }) =>
    request.get<ApiResponse<PageResult<Owner>>>('/api/owners', { params }),
  createOwner: (data: Partial<Owner> & { password?: string; house_id?: number }) =>
    request.post<ApiResponse>('/api/owners', data),
  updateOwner: (id: number, data: Partial<Owner> & { password?: string; house_id?: number }) =>
    request.put<ApiResponse>(`/api/owners/${id}`, data),
  deleteOwner: (id: number) =>
    request.delete<ApiResponse>(`/api/owners/${id}`)
}

export const houseApi = {
  getHouses: (params?: { page?: number; pageSize?: number; keyword?: string; unassigned?: string }) =>
    request.get<ApiResponse<PageResult<House>>>('/api/houses', { params }),
  createHouse: (data: Partial<House>) =>
    request.post<ApiResponse>('/api/houses', data),
  updateHouse: (id: number, data: Partial<House>) =>
    request.put<ApiResponse>(`/api/houses/${id}`, data),
  deleteHouse: (id: number) =>
    request.delete<ApiResponse>(`/api/houses/${id}`)
}

export const paymentApi = {
  getPayments: (params?: { page?: number; pageSize?: number; status?: string; keyword?: string }) =>
    request.get<ApiResponse<PageResult<Payment>>>('/api/payments', { params }),
  getPayment: (id: number) =>
    request.get<ApiResponse<Payment>>(`/api/payments/${id}`),
  createPayment: (data: Partial<Payment>) =>
    request.post<ApiResponse>('/api/payments', data),
  updatePayment: (id: number, data: Partial<Payment>) =>
    request.put<ApiResponse>(`/api/payments/${id}`, data),
  markPaid: (id: number) =>
    request.put<ApiResponse>(`/api/payments/${id}/paid`),
  deletePayment: (id: number) =>
    request.delete<ApiResponse>(`/api/payments/${id}`)
}

export const statsApi = {
  getOverview: () =>
    request.get<ApiResponse<OverviewStats>>('/api/stats/overview')
}
