import request from './request'

export const getVisitors = (params) => request.get('/visitors', { params })
export const getVisitor = (id) => request.get(`/visitors/${id}`)
export const createVisitor = (data) => request.post('/visitors', data)
export const updateVisitor = (id, data) => request.put(`/visitors/${id}`, data)
export const deleteVisitor = (id) => request.delete(`/visitors/${id}`)

export const getVehicles = (params) => request.get('/vehicles', { params })
export const getVehicle = (id) => request.get(`/vehicles/${id}`)
export const createVehicle = (data) => request.post('/vehicles', data)
export const updateVehicle = (id, data) => request.put(`/vehicles/${id}`, data)
export const deleteVehicle = (id) => request.delete(`/vehicles/${id}`)
