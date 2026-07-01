const { get, upload } = require('../../utils/request')

/**
 * 扫码页面
 * 识别设备编码或工单号，支持查询与拍照记录
 * 软著版本：公建物业多项目管理应用系统 - 微信小程序端
 */
Page({
  /**
   * 页面的初始数据
   */
  data: {
    result: '',
    type: '',       // equipment | workorder
    info: null,
    images: [],
    offline: false
  },

  /**
   * 调用微信扫码
   */
  scanCode() {
    wx.scanCode({
      success: (res) => {
        const result = res.result.trim()
        this.setData({ result, info: null, type: '', images: [], offline: false })
        this.parseResult(result)
      },
      fail: () => {
        wx.showToast({ title: '扫码失败', icon: 'none' })
      }
    })
  },

  /**
   * 根据扫码内容识别类型并处理
   */
  parseResult(result) {
    // 以 WO 开头视为工单号，否则视为设备编码
    if (/^WO\d+$/i.test(result)) {
      this.setData({ type: 'workorder' })
      wx.navigateTo({ url: `/pages/workorder/detail/detail?id=${result}` })
    } else {
      this.loadEquipment(result)
    }
  },

  /**
   * 查询设备详情
   */
  loadEquipment(code) {
    get('/equipments', { code })
      .then((res) => {
        const data = res.data || res
        const info = Array.isArray(data) ? data[0] : data
        if (!info || !info.id) {
          wx.showToast({ title: '未找到设备信息', icon: 'none' })
          return
        }
        this.setData({ type: 'equipment', info, offline: false })
      })
      .catch((err) => {
        wx.showToast({ title: err.message || '查询失败', icon: 'none' })
        this.setData({ offline: true })
      })
  },

  /**
   * 拍照记录
   */
  takePhoto() {
    wx.chooseImage({
      count: 3,
      sizeType: ['compressed'],
      sourceType: ['camera'],
      success: (res) => {
        const paths = res.tempFilePaths
        this.setData({ images: this.data.images.concat(paths) })
      }
    })
  },

  /**
   * 上传已拍照片
   */
  uploadPhotos() {
    const { images } = this.data
    if (!images.length) {
      return wx.showToast({ title: '请先拍照', icon: 'none' })
    }
    wx.showLoading({ title: '上传中...' })
    Promise.all(images.map(p => upload('/upload', p)))
      .then((res) => {
        wx.hideLoading()
        const urls = res.map(r => {
          const d = r.data || r
          return d.url || d.file_url || d.path || ''
        }).filter(Boolean)
        wx.showToast({ title: '上传成功', icon: 'success' })
        this.setData({ images: [] })
      })
      .catch((err) => {
        wx.hideLoading()
        wx.showToast({ title: err.message || '上传失败', icon: 'none' })
      })
  },

  /**
   * 预览图片
   */
  previewImage(e) {
    const url = e.currentTarget.dataset.url
    wx.previewImage({ urls: this.data.images, current: url })
  }
})
