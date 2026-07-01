const apiBase = 'http://192.168.31.125:8001/api/v1'

/**
 * 通用请求封装
 * @param {string} url   接口路径（不含基础地址）
 * @param {string} method HTTP 方法
 * @param {object|null} data 请求体
 * @param {object|null} params URL 查询参数
 */
function request(url, method, data = null, params = null) {
  return new Promise((resolve, reject) => {
    const token = wx.getStorageSync('token') || ''
    const fullUrl = params ? `${apiBase}${url}?${buildQuery(params)}` : `${apiBase}${url}`

    wx.request({
      url: fullUrl,
      method: method,
      data: data,
      header: {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : ''
      },
      success: (res) => {
        if (res.statusCode === 401) {
          wx.removeStorageSync('token')
          wx.removeStorageSync('userInfo')
          wx.redirectTo({ url: '/pages/login/login' })
          reject(new Error('Unauthorized'))
          return
        }
        if (res.statusCode >= 200 && res.statusCode < 300) {
          // 缓存 GET 请求成功的数据，用于离线兜底
          if (method.toUpperCase() === 'GET') {
            wx.setStorageSync(`cache:${url}`, { data: res.data, time: Date.now() })
          }
          resolve(res.data)
        } else {
          reject(new Error(res.data?.message || `Request failed with status ${res.statusCode}`))
        }
      },
      fail: (err) => {
        // 网络错误时尝试返回缓存数据
        if (method.toUpperCase() === 'GET') {
          const cached = wx.getStorageSync(`cache:${url}`)
          if (cached && cached.data) {
            resolve(cached.data)
            return
          }
        }
        reject(err)
      }
    })
  })
}

/**
 * 构建 URL 查询字符串
 */
function buildQuery(params) {
  return Object.keys(params)
    .map(key => `${encodeURIComponent(key)}=${encodeURIComponent(params[key])}`)
    .join('&')
}

function get(url, params) {
  return request(url, 'GET', null, params)
}

function post(url, data) {
  return request(url, 'POST', data)
}

function put(url, data) {
  return request(url, 'PUT', data)
}

function del(url) {
  return request(url, 'DELETE')
}

/**
 * 文件上传封装
 * @param {string} url      上传接口路径（如 /upload）
 * @param {string} filePath 本地文件临时路径
 * @param {string} name     服务端接收字段名，默认 file
 * @param {object} formData 额外表单数据
 */
function upload(url, filePath, name = 'file', formData = {}) {
  return new Promise((resolve, reject) => {
    const token = wx.getStorageSync('token') || ''
    wx.uploadFile({
      url: `${apiBase}${url}`,
      filePath,
      name,
      formData,
      header: {
        'Authorization': token ? `Bearer ${token}` : ''
      },
      success: (res) => {
        if (res.statusCode === 401) {
          wx.removeStorageSync('token')
          wx.removeStorageSync('userInfo')
          wx.redirectTo({ url: '/pages/login/login' })
          reject(new Error('Unauthorized'))
          return
        }
        let data = res.data
        try {
          data = JSON.parse(data)
        } catch (e) {
          // 保持原始字符串
        }
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(data)
        } else {
          reject(new Error(data?.message || `Upload failed with status ${res.statusCode}`))
        }
      },
      fail: (err) => {
        reject(err)
      }
    })
  })
}

module.exports = { get, post, put, del, upload }
