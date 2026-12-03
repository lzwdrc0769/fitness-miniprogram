const exercises = require('./data/exercises.js')
const labels = require('./utils/labels.js')
const store = require('./utils/store.js')

const byId = {}
const categories = {}
exercises.forEach(function (e) {
  byId[e.id] = e
  categories[e.c] = (categories[e.c] || 0) + 1
})

App({
  globalData: {
    exercises: exercises,
    byId: byId,
    categories: categories
  },
  labels: labels,
  store: store,
  onLaunch: function () {
    store.init()
  }
})
