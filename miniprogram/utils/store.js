const KEYS = {
  plan: 'fit_plan_v1',
  fav: 'fit_fav_v1',
  records: 'fit_records_v1',
  profile: 'fit_profile_v1'
}

function read(key, fallback) {
  try {
    const value = wx.getStorageSync(key)
    return value === '' || value === undefined || value === null ? fallback : value
  } catch (e) {
    return fallback
  }
}

function write(key, value) {
  try {
    wx.setStorageSync(key, value)
  } catch (e) {
    wx.showToast({ title: '本地存储失败', icon: 'none' })
  }
}

function defaultItem(id) {
  return { id: id, sets: 3, reps: 12, rest: 60 }
}

function init() {
  read(KEYS.plan, [])
  read(KEYS.fav, [])
  read(KEYS.records, [])
}

function getPlan() {
  return read(KEYS.plan, [])
}

function setPlan(plan) {
  write(KEYS.plan, plan || [])
}

function addToPlan(id, options) {
  const plan = getPlan()
  if (plan.some(function (item) { return item.id === id })) {
    return plan
  }
  plan.push(Object.assign(defaultItem(id), options || {}))
  setPlan(plan)
  return plan
}

function updatePlanItem(id, patch) {
  const plan = getPlan()
  const item = plan.find(function (x) { return x.id === id })
  if (item) {
    Object.assign(item, patch)
    setPlan(plan)
  }
  return plan
}

function removeFromPlan(id) {
  setPlan(getPlan().filter(function (item) { return item.id !== id }))
}

function clearPlan() {
  setPlan([])
}

function isFav(id) {
  return getFavs().indexOf(id) !== -1
}

function getFavs() {
  return read(KEYS.fav, [])
}

function toggleFav(id) {
  const favs = getFavs()
  const idx = favs.indexOf(id)
  if (idx === -1) {
    favs.push(id)
  } else {
    favs.splice(idx, 1)
  }
  write(KEYS.fav, favs)
  return idx === -1
}

function getRecords() {
  return read(KEYS.records, [])
}

function addRecord(record) {
  const records = getRecords()
  records.unshift(Object.assign({ date: Date.now() }, record))
  write(KEYS.records, records.slice(0, 200))
}

function clearRecords() {
  write(KEYS.records, [])
}

function stats() {
  const records = getRecords()
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime()
  const days = []
  for (let i = 6; i >= 0; i--) {
    const start = today - i * 86400000
    const end = start + 86400000
    days.push({
      label: ['日', '一', '二', '三', '四', '五', '六'][new Date(start).getDay()],
      count: records.filter(function (r) { return r.date >= start && r.date < end }).length
    })
  }
  const totalSeconds = records.reduce(function (sum, r) { return sum + (r.duration || 0) }, 0)
  const totalSets = records.reduce(function (sum, r) { return sum + (r.sets || 0) }, 0)
  const volume = records.reduce(function (sum, r) { return sum + (r.volume || 0) }, 0)
  return {
    sessions: records.length,
    minutes: Math.round(totalSeconds / 60),
    sets: totalSets,
    volume: volume,
    days: days,
    maxDay: Math.max.apply(null, days.map(function (d) { return d.count }).concat([1]))
  }
}

function clearAll() {
  Object.keys(KEYS).forEach(function (k) {
    try { wx.removeStorageSync(KEYS[k]) } catch (e) {}
  })
}

module.exports = {
  KEYS: KEYS,
  init: init,
  getPlan: getPlan,
  setPlan: setPlan,
  addToPlan: addToPlan,
  updatePlanItem: updatePlanItem,
  removeFromPlan: removeFromPlan,
  clearPlan: clearPlan,
  isFav: isFav,
  getFavs: getFavs,
  toggleFav: toggleFav,
  getRecords: getRecords,
  addRecord: addRecord,
  clearRecords: clearRecords,
  stats: stats,
  clearAll: clearAll
}
