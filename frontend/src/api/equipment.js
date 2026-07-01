import request from './request'

export const getEquipment = (params) => request.get('/equipment', { params })
export const getEquipmentDetail = (id) => request.get(`/equipment/${id}`)
export const createEquipment = (data) => request.post('/equipment', data)
export const updateEquipment = (id, data) => request.put(`/equipment/${id}`, data)
export const deleteEquipment = (id) => request.delete(`/equipment/${id}`)
