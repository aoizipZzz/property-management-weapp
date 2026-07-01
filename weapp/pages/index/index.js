const { get } = require('../../utils/request')

/**
 * 首页：驾驶舱概览 + 待办工单
 * 软著版本：公建物业多项目管理应用系统 - 微信小程序端
 */
Page({
  /**
   * 页面的初始数据
   */
  data: {
    userInfo: {},
    overview: {},
    pendingList: [],
    loading: false,
    offline: false,
    error: ''
  },

  /**
   * 生命周期函数--监听页面加载
   */
  onLoad() {
    this.setData({ userInfo: wx.getStorageSync('userInfo') || {} })
    this.loadAll()
  },

  /**
   * 页面相关事件处理函数--监听用户下拉动作
   */
  onPullDownRefresh() {
    this.loadAll().finally(() => {
      wx.stopPullDownRefresh()
    })
  },

  /**
   * 加载首页全部数据（概览 + 待办）
   */
  loadAll() {
    this.setData({ loading: true, error: '' })
    return Promise.all([
      this.loadOverview(),
      this.loadPending()
    ])
      .catch((err) => {
        console.error('[首页] 数据加载异常', err)
        this.setData({ error: err.message || '网络请求失败' })
        wx.showToast({ title: '加载失败', icon: 'none' })
      })
      .finally(() => {
        this.setData({ loading: false })
      })
  },

  /**
   * 获取驾驶舱统计数据
   */
  loadOverview() {
    return get('/dashboard/overview')
      .then((res) => {
        const data = res.data || res
        this.setData({ overview: data, offline: false })
      })
      .catch(() => {
        // request.js 内部已尝试返回缓存；若无缓存则进入此处
        this.setData({ offline: true })
      })
  },

  /**
   * 获取待处理工单列表（取前5条）
   */
  loadPending() {
    return get('/work-orders', { status: '待分配,进行中', page_size: 5 })
      .then((res) => {
        const data = res.data || res
        const list = Array.isArray(data) ? data : (data.list || [])
        this.setData({ pendingList: list })
      })
      .catch(() => {
        this.setData({ offline: true })
      })
  },

  /**
   * 通用页面跳转
   * 若为 TabBar 页面则使用 switchTab，否则使用 navigateTo
   */
  goTo(e) {
    const url = e.currentTarget.dataset.url
    if (!url) return
    const tabPages = [
      '/pages/index/index',
      '/pages/workorder/workorder',
      '/pages/scan/scan',
      '/pages/profile/profile'
    ]
    if (tabPages.includes(url)) {
      wx.switchTab({ url })
    } else {
      wx.navigateTo({ url })
    }
  },

  /**
   * 点击重试按钮
   */
  retry() {
    this.loadAll()
  },

  /**
   * 今日统计：展示驾驶舱核心数据汇总
   */
  showStats() {
    const { overview } = this.data
    const msg = [
      `待处理工单：${overview.pending_orders || 0} 条`,
      `今日新增：${overview.today_orders || 0} 条`,
      `设备完好率：${overview.equipment_health || '98%'}`,
      `本月完成：${overview.month_completed || 0} 条`
    ].join('\n')
    wx.showModal({
      title: '今日运营统计',
      content: msg,
      showCancel: false
    })
  }
})
