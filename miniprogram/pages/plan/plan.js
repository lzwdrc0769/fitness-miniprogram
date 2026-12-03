const app = getApp()
const labels = app.labels
const store = app.store

Page({
  data: {
    plan: [],
    totalSets: 0
  },
  onShow: function () {
    this.refresh()
  },
  refresh: function () {
    const plan = store.getPlan().map(function (item) {
      const ex = app.globalData.byId[item.id]
      if (!ex) return item
      return Object.assign({}, item, {
        n: ex.nzh || ex.n,
        catLabel: labels.category(ex.c),
        eqLabel: labels.equipment(ex.e)
      })
    })
    const totalSets = plan.reduce(function (sum, item) { return sum + (item.sets || 0) }, 0)
    this.setData({ plan: plan, totalSets: totalSets })
  },
  onStep: function (e) {
    const ds = e.currentTarget.dataset
    const field = ds.field
    const delta = Number(ds.delta)
    const current = store.getPlan().find(function (x) { return x.id === ds.id })
    if (!current) return
    let value = (current[field] || 0) + delta
    if (field === 'sets') value = Math.min(20, Math.max(1, value))
    if (field === 'reps') value = Math.min(100, Math.max(1, value))
    if (field === 'rest') value = Math.min(300, Math.max(0, value))
    const patch = {}; patch[field] = value
    store.updatePlanItem(ds.id, patch)
    this.refresh()
  },
  onRemove: function (e) {
    store.removeFromPlan(e.currentTarget.dataset.id)
    this.refresh()
    wx.showToast({ title: '已移除', icon: 'none' })
  },
  onClear: function () {
    const that = this
    wx.showModal({
      title: '清空计划',
      content: '确定要移除计划里的全部动作吗？',
      confirmColor: '#c8ff3d',
      success: function (res) {
        if (res.confirm) {
          store.clearPlan()
          that.refresh()
        }
      }
    })
  },
  onRandom: function () {
    const all = app.globalData.exercises
    const shuffled = all.slice()
    for (let i = shuffled.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1))
      const t = shuffled[i]; shuffled[i] = shuffled[j]; shuffled[j] = t
    }
    store.setPlan(shuffled.slice(0, 8).map(function (x) {
      return { id: x.id, sets: 3, reps: 12, rest: 60 }
    }))
    this.refresh()
    wx.showToast({ title: '已生成 8 个动作', icon: 'success' })
  },
  onStart: function () {
    wx.navigateTo({ url: '/pages/train/train' })
  },
  goDetail: function (e) {
    const id = e.currentTarget.dataset.id
    const ex = app.globalData.byId[id]
    wx.navigateTo({ url: '/pkg' + (ex.p < 10 ? '0' + ex.p : ex.p) + '/pages/detail/detail?id=' + id })
  }
})
