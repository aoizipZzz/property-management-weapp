import request from './request'

export const getOverview = (params) => request.get('/dashboard/overview', { params })
export const getProjectDashboard = (id) => request.get(`/dashboard/project/${id}`)
