const { get, put, upload } = require('../../utils/request')

/**
 * 工单列表页
 * 支持 Tab 切换、分页加载、接单、完成（拍照上传）
 * 软著版本：公建物业多项目管理应用系统 - 微信小程序端
 */
Page({
  /**
   * 页面的初始数据
   */
  data: {
    activeTab: 'pending', // pending=待处理(待分配+进行中) done=已完成
    list: [],
    page: 1,
    pageSize: 10,
    loading: false,
    hasMore: true,
    offline: false,
    error: ''
  },

  /**
   * 生命周期函数--监听页面加载
   */
  onLoad() {
    this.loadData(true)
  },

  /**
   * 页面相关事件处理函数--监听用户下拉动作
   */
  onPullDownRefresh() {
    this.loadData(true).finally(() => {
      wx.stopPullDownRefresh()
    })
  },

  /**
   * 页面上拉触底事件的处理函数
   */
  onReachBottom() {
    if (this.data.loading || !this.data.hasMore) return
    this.loadData(false)
  },

  /**
   * 切换 Tab
   */
  switchTab(e) {
    const tab = e.currentTarget.dataset.tab
    if (tab === this.data.activeTab) return
    this.setData({ activeTab: tab, list: [], page: 1, hasMore: true, error: '' })
    this.loadData(true)
  },

  /**
   * 加载工单列表
   * @param {boolean} reset 是否重置分页
   */
  loadData(reset = false) {
    const { activeTab, pageSize } = this.data
    const currentPage = reset ? 1 : this.data.page

    this.setData({ loading: true, error: '' })

    const params = {
      page: currentPage,
      page_size: pageSize,
      status: activeTab === 'pending' ? '待分配,进行中' : '已完成'
    }

    return get('/work-orders', params)
      .then((res) => {
        const data = res.data || res
        const fetched = Array.isArray(data) ? data : (data.list || data.results || [])
        const total = data.total || data.count || fetched.length

        // 统一状态映射（兼容英文/中文）
        fetched.forEach(item => {
          item.status = normalizeStatus(item.status)
        })

        const merged = reset ? fetched : this.data.list.concat(fetched)
        this.setData({
          list: merged,
          page: currentPage + 1,
          hasMore: merged.length < total,
          offline: false
        })
      })
      .catch((err) => {
        console.error('[工单列表] 加载失败', err)
        this.setData({ error: err.message || '加载失败', offline: true })
        wx.showToast({ title: '加载失败', icon: 'none' })
      })
      .finally(() => {
        this.setData({ loading: false })
      })
  },

  /**
   * 跳转工单详情
   */
  goDetail(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/workorder/detail/detail?id=${id}` })
  },

  /**
   * 接单：状态改为进行中
   */
  startWork(e) {
    const id = e.currentTarget.dataset.id
    wx.showModal({
      title: '确认接单',
      content: '开始处理该工单？',
      success: (res) => {
        if (res.confirm) {
          put(`/work-orders/${id}`, { status: '进行中' })
            .then(() => {
              wx.showToast({ title: '已接单', icon: 'success' })
              this.loadData(true)
            })
            .catch((err) => {
              wx.showToast({ title: err.message || '操作失败', icon: 'none' })
            })
        }
      }
    })
  },

  /**
   * 完成工单：确认 -> 拍照 -> 上传 -> 更新状态
   */
  finishWork(e) {
    const id = e.currentTarget.dataset.id
    wx.showModal({
      title: '确认完成',
      content: '请拍摄现场照片以完成工单',
      success: (res) => {
        if (!res.confirm) return
        wx.chooseImage({
          count: 3,
          sizeType: ['compressed'],
          sourceType: ['camera', 'album'],
          success: (imgRes) => {
            const paths = imgRes.tempFilePaths
            wx.showLoading({ title: '上传中...' })
            Promise.all(paths.map(p => upload('/upload', p)))
              .then((uploadRes) => {
                const imageUrls = uploadRes.map(r => {
                  const d = r.data || r
                  return d.url || d.file_url || d.path || ''
                }).filter(Boolean)
                return put(`/work-orders/${id}`, { status: '已完成', images: imageUrls })
              })
              .then(() => {
                wx.hideLoading()
                wx.showToast({ title: '已完成', icon: 'success' })
                this.loadData(true)
              })
              .catch((err) => {
                wx.hideLoading()
                wx.showToast({ title: err.message || '操作失败', icon: 'none' })
              })
          },
          fail: () => {
            wx.showToast({ title: '未选择照片', icon: 'none' })
          }
        })
      }
    })
  },

  /**
   * 点击重试
   */
  retry() {
    this.loadData(true)
  }
})

/**
 * 状态映射：兼容后端中英文状态
 */
function normalizeStatus(status) {
  const map = {
    'pending': '待分配',
    'in_progress': '进行中',
    'completed': '已完成',
    '待分配': '待分配',
    '进行中': '进行中',
    '已完成': '已完成'
  }
  return map[status] || status
}
