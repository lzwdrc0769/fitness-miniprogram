const app = getApp()
const store = app.store

function pad(n) { return n < 10 ? '0' + n : String(n) }

Page({
  data: {
    stats: { sessions: 0, minutes: 0, sets: 0, days: [], maxDay: 1 },
    favCount: 0,
    records: []
  },
  onShow: function () {
    this.refresh()
  },
  refresh: function () {
    const records = store.getRecords().slice(0, 20).map(function (r) {
      const d = new Date(r.date)
      return Object.assign({}, r, {
        dateText: (d.getMonth() + 1) + '月' + d.getDate() + '日 ' + pad(d.getHours()) + ':' + pad(d.getMinutes()),
        minutes: Math.max(1, Math.round((r.duration || 0) / 60))
      })
    })
    this.setData({
      stats: store.stats(),
      favCount: store.getFavs().length,
      records: records
    })
  },
  goFav: function () {
    app.globalData.pendingFilter = { favOnly: true }
    wx.switchTab({ url: '/pages/library/library' })
  },
  onClear: function () {
    const that = this
    wx.showModal({
      title: '清空本地数据',
      content: '将删除计划、收藏和全部训练记录，此操作不可恢复',
      confirmColor: '#ff8a65',
      success: function (res) {
        if (res.confirm) {
          store.clearAll()
          that.refresh()
          wx.showToast({ title: '已清空', icon: 'success' })
        }
      }
    })
  }
})
