const { get } = require('../../utils/request')

/**
 * 个人中心页
 * 获取当前用户信息、退出登录
 * 软著版本：公建物业多项目管理应用系统 - 微信小程序端
 */
Page({
  /**
   * 页面的初始数据
   */
  data: {
    userInfo: {},
    loading: false,
    offline: false
  },

  /**
   * 生命周期函数--监听页面加载
   */
  onLoad() {
    this.loadUser()
  },

  /**
   * 生命周期函数--监听页面显示
   */
  onShow() {
    this.loadUser()
  },

  /**
   * 获取当前登录用户信息
   */
  loadUser() {
    this.setData({ loading: true })
    return get('/auth/me')
      .then((res) => {
        const user = res.data || res
        this.setData({ userInfo: user, offline: false })
        wx.setStorageSync('userInfo', user)
      })
      .catch((err) => {
        // 网络异常时使用本地缓存，并标记离线
        const cached = wx.getStorageSync('userInfo') || {}
        this.setData({ userInfo: cached, offline: true })
        wx.showToast({ title: '网络异常，使用缓存数据', icon: 'none' })
      })
      .finally(() => {
        this.setData({ loading: false })
      })
  },

  /**
   * 跳转我的工单（TabBar 页面）
   */
  goMyOrders() {
    wx.switchTab({ url: '/pages/workorder/workorder' })
  },

  /**
   * 退出登录：清除缓存并返回登录页
   */
  logout() {
    wx.showModal({
      title: '提示',
      content: '确认退出登录？',
      success: (res) => {
        if (res.confirm) {
          wx.clearStorageSync()
          wx.showToast({ title: '已退出', icon: 'success' })
          setTimeout(() => {
            wx.redirectTo({ url: '/pages/login/login' })
          }, 800)
        }
      }
    })
  }
})
