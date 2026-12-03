const app = getApp()
const labels = app.labels
const store = app.store

const EQUIPS = [
  { key: '', label: '全部器械' },
  { key: 'body weight', label: '自重' },
  { key: 'dumbbell', label: '哑铃' },
  { key: 'barbell', label: '杠铃' },
  { key: 'cable', label: '龙门架' },
  { key: 'kettlebell', label: '壶铃' },
  { key: 'band', label: '弹力带' },
  { key: 'leverage machine', label: '器械' },
  { key: 'smith machine', label: '史密斯架' }
]

function decorate(ex) {
  return {
    id: ex.id,
    n: ex.nzh || ex.n,
    catLabel: labels.category(ex.c),
    eqLabel: labels.equipment(ex.e),
    targetLabel: labels.muscle(ex.t)
  }
}

Page({
  data: {
    keyword: '',
    cat: '',
    equipment: '',
    favOnly: false,
    cats: [],
    equips: EQUIPS,
    list: [],
    total: 0,
    limit: 40
  },
  onLoad: function () {
    const cats = Object.keys(app.globalData.categories).map(function (key) {
      return { key: key, label: labels.category(key) }
    })
    this.setData({ cats: cats })
  },
  onShow: function () {
    const filter = app.globalData.pendingFilter
    if (filter) {
      app.globalData.pendingFilter = null
      this.setData({
        cat: filter.category || '',
        equipment: filter.equipment || '',
        favOnly: !!filter.favOnly,
        limit: 40
      })
    }
    this.recompute()
  },
  onInput: function (e) {
    this.setData({ keyword: e.detail.value, limit: 40 })
    this.recompute()
  },
  clearKeyword: function () {
    this.setData({ keyword: '', limit: 40 })
    this.recompute()
  },
  setCat: function (e) {
    this.setData({ cat: e.currentTarget.dataset.cat || '', limit: 40 })
    this.recompute()
  },
  setEquip: function (e) {
    this.setData({ equipment: e.currentTarget.dataset.equip || '', limit: 40 })
    this.recompute()
  },
  toggleFavOnly: function () {
    this.setData({ favOnly: !this.data.favOnly, limit: 40 })
    this.recompute()
  },
  recompute: function () {
    const kw = this.data.keyword.trim().toLowerCase()
    const cat = this.data.cat
    const equipment = this.data.equipment
    const favs = this.data.favOnly ? store.getFavs() : null
    const matched = app.globalData.exercises.filter(function (e) {
      if (cat && e.c !== cat) return false
      if (equipment && e.e !== equipment) return false
      if (favs && favs.indexOf(e.id) === -1) return false
      if (!kw) return true
      const hay = [e.nzh, e.n, e.c, e.e, e.t, e.m].concat(e.s || []).join(' ').toLowerCase()
      return hay.indexOf(kw) !== -1
    })
    this.setData({
      total: matched.length,
      list: matched.slice(0, this.data.limit).map(decorate)
    })
  },
  onReachBottom: function () {
    if (this.data.list.length < this.data.total) {
      this.setData({ limit: this.data.limit + 40 })
      this.recompute()
    }
  },
  onAdd: function (e) {
    store.addToPlan(e.currentTarget.dataset.id)
    wx.showToast({ title: '已加入计划', icon: 'success' })
  },
  goDetail: function (e) {
    const id = e.currentTarget.dataset.id
    const ex = app.globalData.byId[id]
    wx.navigateTo({ url: '/pkg' + (ex.p < 10 ? '0' + ex.p : ex.p) + '/pages/detail/detail?id=' + id })
  }
})
