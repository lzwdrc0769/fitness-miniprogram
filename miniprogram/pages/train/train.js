const app = getApp()
const labels = app.labels
const store = app.store

Page({
  data: {
    plan: [],
    current: 0,
    ex: null,
    item: {},
    doneSets: 0,
    resting: false,
    restLeft: 0,
    elapsedText: '00:00',
    percent: 0,
    finished: false,
    summary: null
  },
  onLoad: function () {
    const plan = store.getPlan()
    if (!plan.length) {
      wx.showToast({ title: '计划为空', icon: 'none' })
      setTimeout(function () { wx.navigateBack() }, 800)
      return
    }
    this.planRaw = plan
    this.startTs = Date.now()
    this.setData({ plan: plan })
    this.setCurrent(0)
    const that = this
    this.timer = setInterval(function () {
      const s = Math.floor((Date.now() - that.startTs) / 1000)
      const mm = String(Math.floor(s / 60)).padStart(2, '0')
      const ss = String(s % 60).padStart(2, '0')
      that.setData({ elapsedText: mm + ':' + ss })
    }, 1000)
  },
  onUnload: function () {
    this.clearRest()
    if (this.timer) clearInterval(this.timer)
  },
  setCurrent: function (idx) {
    const raw = this.planRaw[idx]
    const ex = app.globalData.byId[raw.id]
    if (!ex) return
    this.clearRest()
    this.setData({
      current: idx,
      item: raw,
      doneSets: 0,
      resting: false,
      restLeft: 0,
      percent: Math.round(idx / this.planRaw.length * 100),
      ex: {
        id: ex.id,
        n: ex.nzh || ex.n,
        catLabel: labels.category(ex.c),
        eqLabel: labels.equipment(ex.e)
      }
    })
  },
  completeSet: function () {
    const done = this.data.doneSets + 1
    const item = this.data.item
    this.setData({ doneSets: done })
    if (done >= item.sets) {
      if (this.data.current < this.planRaw.length - 1) {
        this.startRest(item.rest, true)
      } else {
        this.finish()
      }
    } else {
      this.startRest(item.rest, false)
    }
  },
  startRest: function (seconds, advance) {
    this.clearRest()
    this.restAdvance = advance
    if (!seconds) {
      if (advance) this.next()
      return
    }
    const that = this
    this.setData({ resting: true, restLeft: seconds })
    this.restTimer = setInterval(function () {
      const left = that.data.restLeft - 1
      if (left <= 0) {
        that.clearRest()
        that.setData({ resting: false, restLeft: 0 })
        if (advance) that.next()
      } else {
        that.setData({ restLeft: left })
      }
    }, 1000)
  },
  clearRest: function () {
    if (this.restTimer) {
      clearInterval(this.restTimer)
      this.restTimer = null
    }
  },
  skipRest: function () {
    const advance = this.restAdvance
    this.clearRest()
    this.setData({ resting: false, restLeft: 0 })
    if (advance) this.next()
  },
  next: function () {
    if (this.data.current < this.planRaw.length - 1) {
      this.setCurrent(this.data.current + 1)
    } else {
      this.finish()
    }
  },
  askFinish: function () {
    const that = this
    wx.showModal({
      title: '结束训练',
      content: '现在结束会保存已训练的数据',
      confirmColor: '#c8ff3d',
      success: function (res) {
        if (res.confirm) that.finish()
      }
    })
  },
  finish: function () {
    this.clearRest()
    if (this.timer) clearInterval(this.timer)
    const duration = Math.max(1, Math.floor((Date.now() - this.startTs) / 1000))
    const sets = this.planRaw.reduce(function (sum, item) { return sum + (item.sets || 0) }, 0)
    const volume = this.planRaw.reduce(function (sum, item) { return sum + (item.sets || 0) * (item.reps || 0) }, 0)
    store.addRecord({ duration: duration, sets: sets, exercises: this.planRaw.length, volume: volume })
    store.clearPlan()
    this.setData({
      finished: true,
      summary: {
        exercises: this.planRaw.length,
        sets: sets,
        minutes: Math.max(1, Math.round(duration / 60))
      }
    })
  },
  goDetail: function () {
    const ex = app.globalData.byId[this.data.item.id]
    wx.navigateTo({ url: '/pkg' + (ex.p < 10 ? '0' + ex.p : ex.p) + '/pages/detail/detail?id=' + ex.id })
  },
  goMine: function () {
    wx.switchTab({ url: '/pages/mine/mine' })
  }
})
