import request from './request'

export const getWorkOrders = (params) => request.get('/work-orders', { params })
export const getWorkOrder = (id) => request.get(`/work-orders/${id}`)
export const createWorkOrder = (data) => request.post('/work-orders', data)
export const updateWorkOrder = (id, data) => request.put(`/work-orders/${id}`, data)
export const deleteWorkOrder = (id) => request.delete(`/work-orders/${id}`)
