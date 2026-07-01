import request from './request'

export const getPatrols = (params) => request.get('/patrol/routes', { params })
export const getPatrol = (id) => request.get(`/patrol/routes/${id}`)
export const createPatrol = (data) => request.post('/patrol/routes', data)
export const updatePatrol = (id, data) => request.put(`/patrol/routes/${id}`, data)
export const deletePatrol = (id) => request.delete(`/patrol/routes/${id}`)
