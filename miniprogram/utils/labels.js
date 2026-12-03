const CATEGORY = {
  'waist': '腰部',
  'upper legs': '大腿',
  'lower legs': '小腿',
  'back': '背部',
  'chest': '胸部',
  'upper arms': '上臂',
  'lower arms': '前臂',
  'shoulders': '肩部',
  'cardio': '有氧',
  'neck': '颈部'
}

const EQUIPMENT = {
  'body weight': '自重',
  'dumbbell': '哑铃',
  'barbell': '杠铃',
  'ez barbell': 'EZ 杠铃',
  'olympic barbell': '奥杠',
  'cable': '龙门架',
  'leverage machine': '器械',
  'smith machine': '史密斯架',
  'kettlebell': '壶铃',
  'band': '弹力带',
  'resistance band': '弹力带',
  'stability ball': '健身球',
  'bosu ball': '波速球',
  'medicine ball': '药球',
  'weighted': '负重',
  'assisted': '助力器械',
  'rope': '绳索',
  'roller': '滚轮',
  'wheel roller': '健腹轮',
  'sled machine': '雪橇机',
  'trap bar': '六角杠',
  'tire': '轮胎',
  'hammer': '锤',
  'skierg machine': '滑雪机',
  'stationary bike': '动感单车',
  'elliptical machine': '椭圆机',
  'stepmill machine': '登山机',
  'upper body ergometer': '上肢功率车',
  'other': '其他'
}

const MUSCLE = {
  'abs': '腹肌',
  'obliques': '腹斜肌',
  'lower back': '下背部',
  'upper back': '上背部',
  'latissimus dorsi': '背阔肌',
  'trapezius': '斜方肌',
  'rhomboids': '菱形肌',
  'chest': '胸部',
  'pectorals': '胸大肌',
  'shoulders': '肩部',
  'deltoids': '三角肌',
  'biceps': '肱二头肌',
  'triceps': '肱三头肌',
  'forearms': '前臂',
  'quadriceps': '股四头肌',
  'hamstrings': '腘绳肌',
  'glutes': '臀部',
  'calves': '小腿三头肌',
  'hip flexors': '髋屈肌',
  'adductors': '内收肌',
  'abductors': '外展肌',
  'neck': '颈部',
  'cardiovascular system': '心肺系统',
  'full body': '全身',
  'upper arms': '上臂',
  'upper legs': '大腿',
  'lower arms': '前臂',
  'lower legs': '小腿',
  'waist': '腰部',
  'back': '背部'
}

function pretty(key) {
  if (!key) return '—'
  return String(key).replace(/(^|[\s-])\w/g, function (m) { return m.toUpperCase() }).trim()
}

function lookup(map, key) {
  if (!key) return '—'
  if (map[key]) return map[key]
  const lower = String(key).toLowerCase()
  return map[lower] || pretty(key)
}

module.exports = {
  CATEGORY: CATEGORY,
  EQUIPMENT: EQUIPMENT,
  MUSCLE: MUSCLE,
  category: function (key) { return lookup(CATEGORY, key) },
  equipment: function (key) { return lookup(EQUIPMENT, key) },
  muscle: function (key) { return lookup(MUSCLE, key) }
}
