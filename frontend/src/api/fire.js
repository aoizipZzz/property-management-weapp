import request from './request'

export const getFireFacilities = (params) => request.get('/fire/facilities', { params })
export const getFireFacility = (id) => request.get(`/fire/facilities/${id}`)
export const createFireFacility = (data) => request.post('/fire/facilities', data)
export const updateFireFacility = (id, data) => request.put(`/fire/facilities/${id}`, data)
export const deleteFireFacility = (id) => request.delete(`/fire/facilities/${id}`)

export const getFireDrills = (params) => request.get('/fire/drills', { params })
export const getFireDrill = (id) => request.get(`/fire/drills/${id}`)
export const createFireDrill = (data) => request.post('/fire/drills', data)
export const updateFireDrill = (id, data) => request.put(`/fire/drills/${id}`, data)
export const deleteFireDrill = (id) => request.delete(`/fire/drills/${id}`)
