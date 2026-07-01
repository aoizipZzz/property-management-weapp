const { get, put, upload } = require('../../../utils/request')

/**
 * 工单详情页
 * 展示完整信息，支持接单、上传照片、填写反馈、完成工单
 * 软著版本：公建物业多项目管理应用系统 - 微信小程序端
 */
Page({
  /**
   * 页面的初始数据
   */
  data: {
    id: '',
    detail: {},
    loading: false,
    images: [],         // 本地待上传图片路径
    feedback: '',
    offline: false
  },

  /**
   * 生命周期函数--监听页面加载
   */
  onLoad(options) {
    const id = options.id
    if (!id) {
      wx.showToast({ title: '缺少工单ID', icon: 'none' })
      return wx.navigateBack()
    }
    this.setData({ id })
    this.loadDetail()
  },

  /**
   * 加载工单详情
   */
  loadDetail() {
    this.setData({ loading: true })
    return get(`/work-orders/${this.data.id}`)
      .then((res) => {
        const detail = res.data || res
        detail.status = this.mapStatus(detail.status)
        this.setData({ detail, offline: false })
      })
      .catch((err) => {
        wx.showToast({ title: err.message || '加载失败', icon: 'none' })
        this.setData({ offline: true })
      })
      .finally(() => {
        this.setData({ loading: false })
      })
  },

  /**
   * 状态映射：兼容后端中英文
   */
  mapStatus(status) {
    const map = {
      'pending': '待分配',
      'in_progress': '进行中',
      'completed': '已完成',
      '待分配': '待分配',
      '进行中': '进行中',
      '已完成': '已完成'
    }
    return map[status] || status
  },

  /**
   * 接单操作
   */
  startWork() {
    const { id } = this.data
    wx.showModal({
      title: '确认接单',
      content: '确认开始处理该工单？',
      success: (res) => {
        if (res.confirm) {
          put(`/work-orders/${id}`, { status: '进行中' })
            .then(() => {
              wx.showToast({ title: '已接单', icon: 'success' })
              this.loadDetail()
              // 刷新列表页
              const pages = getCurrentPages()
              const prev = pages[pages.length - 2]
              if (prev && prev.loadData) {
                prev.loadData(true)
              }
            })
            .catch((err) => {
              wx.showToast({ title: err.message || '操作失败', icon: 'none' })
            })
        }
      }
    })
  },

  /**
   * 选择图片（相册/相机）
   */
  chooseImage() {
    wx.chooseMedia({
      count: 9 - this.data.images.length,
      mediaType: ['image'],
      sourceType: ['album', 'camera'],
      sizeType: ['compressed'],
      success: (res) => {
        const newImages = res.tempFiles.map(f => f.tempFilePath)
        this.setData({ images: this.data.images.concat(newImages) })
      }
    })
  },

  /**
   * 预览图片
   */
  previewImage(e) {
    const url = e.currentTarget.dataset.url
    wx.previewImage({ urls: this.data.images, current: url })
  },

  /**
   * 删除待上传图片
   */
  removeImage(e) {
    const idx = e.currentTarget.dataset.index
    const images = this.data.images.slice()
    images.splice(idx, 1)
    this.setData({ images })
  },

  /**
   * 反馈输入同步
   */
  onFeedbackInput(e) {
    this.setData({ feedback: e.detail.value })
  },

  /**
   * 提交完成：上传图片 + 更新状态
   */
  submitFinish() {
    const { id, images, feedback, detail } = this.data
    if (detail.status !== '进行中') {
      return wx.showToast({ title: '当前状态不可完成', icon: 'none' })
    }
    if (!feedback.trim()) {
      return wx.showToast({ title: '请填写处理反馈', icon: 'none' })
    }

    wx.showModal({
      title: '确认完成',
      content: '提交后将标记工单为已完成，是否继续？',
      success: (res) => {
        if (!res.confirm) return

        this.setData({ loading: true })
        const uploadTask = images.length
          ? Promise.all(images.map(p => upload('/upload', p)))
          : Promise.resolve([])

        uploadTask
          .then((uploadRes) => {
            const uploadedImages = uploadRes.map(r => {
              const d = r.data || r
              return d.url || d.file_url || d.path || ''
            }).filter(Boolean)
            return put(`/work-orders/${id}`, {
              status: '已完成',
              feedback: feedback.trim(),
              images: uploadedImages
            })
          })
          .then(() => {
            wx.showToast({ title: '已完成', icon: 'success' })
            this.setData({ images: [], feedback: '' })
            this.loadDetail()
            // 尝试刷新列表页
            const pages = getCurrentPages()
            const prev = pages[pages.length - 2]
            if (prev && prev.loadData) {
              prev.loadData(true)
            }
          })
          .catch((err) => {
            wx.showToast({ title: err.message || '提交失败', icon: 'none' })
          })
          .finally(() => {
            this.setData({ loading: false })
          })
      }
    })
  },

  /**
   * 重试加载详情
   */
  retry() {
    this.loadDetail()
  }
})
