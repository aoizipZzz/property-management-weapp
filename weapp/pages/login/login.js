/**
 * 登录页面逻辑
 * 公建物业多项目管理应用系统 - 微信小程序端核心框架
 * 
 * 功能说明：
 * 1. 提供微信一键登录入口，用户点击后触发登录流程
 * 2. 登录流程：wx.login 获取 code -> 调后端 /auth/wx-login 换取 token -> 保存 token -> 跳转首页
 * 3. 若用户已持有有效 token，页面加载时自动跳转首页，避免重复登录
 * 4. 登录过程显示加载状态，防止用户重复点击
 * 
 * @author 软件开发团队
 * @version 1.0.0
 */

Page({
  /**
   * 页面的初始数据
   */
  data: {
    /** 登录按钮加载状态，true 时禁用按钮防止重复提交 */
    loading: false
  },

  /**
   * 生命周期函数--监听页面加载
   * @param {Object} options - 页面启动参数
   */
  onLoad(options) {
    // 检查本地是否已存在有效 token
    const token = wx.getStorageSync('token')
    if (token) {
      // 已登录，直接跳转至首页 Tab 页
      wx.switchTab({ url: '/pages/index/index' })
    }
  },

  /**
   * 微信一键登录按钮点击事件
   * 触发后调用全局 wxLogin 方法完成：
   * wx.login 获取 code -> 后端 /auth/wx-login 换取 token -> 保存并跳转
   */
  onWechatLogin() {
    if (this.data.loading) return
    this.setData({ loading: true })

    // 获取全局 App 实例，调用全局封装的微信登录方法
    const app = getApp()
    app.wxLogin()
      .then(() => {
        wx.showToast({ title: '登录成功', icon: 'success', duration: 1500 })
        setTimeout(() => { wx.switchTab({ url: '/pages/index/index' }) }, 500)
      })
      .catch((err) => {
        wx.showToast({ title: err.message || '登录失败，请重试', icon: 'none' })
        this.setData({ loading: false })
      })
  },

  /**
   * 测试账号登录（开发调试用）
   * 用于在没有真实微信小程序 AppID 时，直接通过账号密码登录测试
   * 生产环境应移除此入口
   */
  onTestLogin() {
    if (this.data.loading) return
    this.setData({ loading: true })
    const app = getApp()
    const { post } = require('../../utils/request')
    post('/auth/login', { username: 'admin', password: 'admin123' })
      .then((res) => {
        const token = res.access_token
        const user = res.user
        if (token) {
          wx.setStorageSync('token', token)
          wx.setStorageSync('userInfo', user)
          app.globalData.token = token
          app.globalData.userInfo = user
          wx.showToast({ title: '登录成功', icon: 'success', duration: 1500 })
          setTimeout(() => { wx.switchTab({ url: '/pages/index/index' }) }, 500)
        } else {
          throw new Error('登录失败')
        }
      })
      .catch((err) => {
        console.error('测试登录失败:', err)
        wx.showToast({ title: err.message || '测试登录失败', icon: 'none' })
        this.setData({ loading: false })
      })
  }
})
