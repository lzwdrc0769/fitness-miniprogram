const app = getApp()
const labels = app.labels
const store = app.store

Page({
  data: {
    ex: null,
    tags: [],
    fav: false,
    targetLabel: '',
    secondLabel: ''
  },
  onLoad(options) {
    const ex = app.globalData.byId[options.id]
    if (!ex) {
      wx.showToast({ title: '动作不存在', icon: 'none' })
      return
    }
    const tags = [labels.category(ex.c), labels.equipment(ex.e), labels.muscle(ex.t)]
    this.setData({
      ex,
      tags,
      fav: store.isFav(ex.id),
      targetLabel: labels.muscle(ex.t),
      secondLabel: ex.s && ex.s.length ? ex.s.map(labels.muscle).join('、') : '—'
    })
    wx.setNavigationBarTitle({ title: ex.nzh || ex.n })
  },
  addToPlan() {
    store.addToPlan(this.data.ex.id)
    wx.showToast({ title: '已加入今日计划', icon: 'success' })
  },
  toggleFav() {
    const fav = store.toggleFav(this.data.ex.id)
    this.setData({ fav })
    wx.showToast({ title: fav ? '已收藏' : '已取消收藏', icon: 'none' })
  },
  onShareAppMessage() {
    const ex = this.data.ex
    return ex ? { title: (ex.nzh || ex.n) + ' · 健身动作演示', path: '/pkg07/pages/detail/detail?id=' + ex.id } : {}
  }
})
