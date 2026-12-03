const app = getApp()
const labels = app.labels
const store = app.store

const COLORS = ['#c8ff3d', '#ff8a65', '#7cc4ff', '#c792ea', '#ffd166', '#5eead4', '#ff8fab', '#a3e635', '#82aaff', '#f78c6c']

const QUICK = [
  { key: 'body', icon: '⚡', name: '自重全身', desc: '无需器械 · 8 分钟' },
  { key: 'upper', icon: '💪', name: '上肢塑形', desc: '胸背肩臂 · 12 分钟' },
  { key: 'lower', icon: '🦵', name: '下肢力量', desc: '腿臀训练 · 12 分钟' },
  { key: 'core', icon: '🔥', name: '核心燃脂', desc: '腰腹激活 · 8 分钟' }
]

function shuffle(arr) {
  const a = arr.slice()
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    const t = a[i]; a[i] = a[j]; a[j] = t
  }
  return a
}

Page({
  data: {
    dateText: '',
    stats: { sessions: 0, minutes: 0, sets: 0 },
    quick: QUICK,
    categories: [],
    recommend: []
  },
  onLoad: function () {
    const now = new Date()
    const week = ['日', '一', '二', '三', '四', '五', '六'][now.getDay()]
    const cats = Object.keys(app.globalData.categories).map(function (key, i) {
      return {
        key: key,
        label: labels.category(key),
        count: app.globalData.categories[key],
        color: COLORS[i % COLORS.length]
      }
    }).sort(function (a, b) { return b.count - a.count })

    const exercises = app.globalData.exercises
    const recommend = shuffle(exercises).slice(0, 8).map(function (e) {
      return {
        id: e.id,
        n: e.nzh || e.n,
        catLabel: labels.category(e.c),
        eqLabel: labels.equipment(e.e)
      }
    })
    this.setData({
      dateText: (now.getMonth() + 1) + '月' + now.getDate() + '日 · 星期' + week,
      categories: cats,
      recommend: recommend
    })
  },
  onShow: function () {
    this.setData({ stats: store.stats() })
  },
  onQuick: function (e) {
    const type = e.currentTarget.dataset.type
    const all = app.globalData.exercises
    let pool
    let count
    if (type === 'body') {
      pool = all.filter(function (x) { return x.e === 'body weight' })
      count = 8
    } else if (type === 'upper') {
      const keys = ['chest', 'back', 'shoulders', 'upper arms']
      pool = all.filter(function (x) { return keys.indexOf(x.c) !== -1 })
      count = 8
    } else if (type === 'lower') {
      const keys = ['upper legs', 'lower legs']
      pool = all.filter(function (x) { return keys.indexOf(x.c) !== -1 })
      count = 7
    } else {
      pool = all.filter(function (x) { return x.c === 'waist' })
      count = 6
    }
    store.setPlan(shuffle(pool).slice(0, count).map(function (x) {
      return { id: x.id, sets: 3, reps: 12, rest: 60 }
    }))
    wx.showToast({ title: '计划已生成', icon: 'success' })
    setTimeout(function () {
      wx.switchTab({ url: '/pages/plan/plan' })
    }, 500)
  },
  goCategory: function (e) {
    app.globalData.pendingFilter = { category: e.currentTarget.dataset.key }
    wx.switchTab({ url: '/pages/library/library' })
  },
  goLibrary: function () {
    wx.switchTab({ url: '/pages/library/library' })
  },
  goDetail: function (e) {
    const id = e.currentTarget.dataset.id
    const ex = app.globalData.byId[id]
    wx.navigateTo({ url: '/pkg' + (ex.p < 10 ? '0' + ex.p : ex.p) + '/pages/detail/detail?id=' + id })
  }
})
