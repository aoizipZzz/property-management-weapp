App({
  globalData: {
    apiBase: 'http://192.168.31.125:8001/api/v1',
    token: '',
    isConnected: true,
    userInfo: null
  },

  onLaunch() {
    console.log('App launched')
    const token = wx.getStorageSync('token')
    if (token) {
      this.globalData.token = token
    }
  },

  wxLogin() {
    return new Promise((resolve, reject) => {
      const { post } = require('./utils/request')
      wx.login({
        success: (res) => {
          if (res.code) {
            post('/auth/wx-login', { code: res.code })
              .then((data) => {
                if (data.access_token) {
                  wx.setStorageSync('token', data.access_token)
                  if (data.user) {
                    wx.setStorageSync('userInfo', data.user)
                    this.globalData.userInfo = data.user
                  }
                  this.globalData.token = data.access_token
                  resolve(data)
                } else {
                  reject(new Error(data.message || '登录失败'))
                }
              })
              .catch(reject)
          } else {
            reject(new Error('获取微信登录凭证失败'))
          }
        },
        fail: reject
      })
    })
  }
})
