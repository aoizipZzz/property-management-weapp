/**
 * 本地存储封装模块
 * 公建物业多项目管理应用系统 - 微信小程序端核心框架
 * 
 * 功能说明：
 * 1. 基于微信小程序 Storage API 进行二次封装
 * 2. 支持设置缓存过期时间，自动清理过期数据
 * 3. 支持离线场景下的数据持久化与读取
 * 4. 统一异常处理，防止存储读写失败导致业务中断
 * 
 * @author 软件开发团队
 * @version 1.0.0
 */

const storage = {
  /**
   * 写入本地缓存
   * @param {string} key - 缓存键名
   * @param {*} value - 缓存值，支持任意可序列化类型
   * @param {number} [expireMinutes] - 过期时间（单位：分钟），不传入则永不过期
   */
  set(key, value, expireMinutes) {
    const data = {
      value,
      // 若传入过期时间，计算当前时间戳 + 分钟对应的毫秒数
      expire: expireMinutes ? Date.now() + expireMinutes * 60 * 1000 : null,
      createTime: Date.now()
    }
    try {
      wx.setStorageSync(key, data)
    } catch (e) {
      console.error('本地存储写入失败：', e)
    }
  },

  /**
   * 读取本地缓存
   * @param {string} key - 缓存键名
   * @returns {*} 返回缓存的原始值；若已过期或不存在则返回 null
   */
  get(key) {
    try {
      const data = wx.getStorageSync(key)
      // 兼容旧版本直接存储的值（非对象格式）
      if (!data || typeof data !== 'object') return null
      // 检查是否已过期，过期则自动清理
      if (data.expire && Date.now() > data.expire) {
        wx.removeStorageSync(key)
        return null
      }
      return data.value
    } catch (e) {
      console.error('本地存储读取失败：', e)
      return null
    }
  },

  /**
   * 移除指定本地缓存
   * @param {string} key - 缓存键名
   */
  remove(key) {
    try {
      wx.removeStorageSync(key)
    } catch (e) {
      console.error('本地存储删除失败：', e)
    }
  },

  /**
   * 清空所有本地缓存
   * 慎用：通常用于用户退出登录或数据重置场景
   */
  clear() {
    try {
      wx.clearStorageSync()
    } catch (e) {
      console.error('本地存储清空失败：', e)
    }
  }
}

// 导出存储模块
module.exports = storage
