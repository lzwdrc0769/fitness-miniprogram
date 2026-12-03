"""把英文动作名转换为便于阅读的中文名（纯本地规则，不依赖网络）。"""
import re

PHRASES = [
    ("skull crusher", "碎颅式"),
    ("bent over", "俯身"),
    ("cross body", "交叉"),
    ("bottoms up", "壶底朝上"),
    ("figure 8", "8字"),
    ("anti gravity", "反重力"),
    ("get up", "起身"),
    ("all fours", "四点跪"),
    ("back and forth", "前后"),
    ("throw down", "下抛"),
    ("rectus femoris", "股直肌"),
    ("prone lying", "俯卧"),
    ("side lying", "侧卧"),
    ("range of motion", "全幅度"),
    ("full range", "全幅度"),
    ("arm blaster", "臂托"),
    ("stability ball", "健身球"),
    ("exercise ball", "健身球"),
    ("bosu ball", "波速球"),
    ("medicine ball", "药球"),
    ("resistance band", "弹力带"),
    ("smith machine", "史密斯"),
    ("leverage machine", "器械"),
    ("one arm", "单臂"),
    ("single arm", "单臂"),
    ("one leg", "单腿"),
    ("single leg", "单腿"),
    ("two arm", "双臂"),
    ("two legs", "双腿"),
    ("wide grip", "宽握"),
    ("close grip", "窄握"),
    ("narrow grip", "窄握"),
    ("neutral grip", "对握"),
    ("reverse grip", "反握"),
    ("hammer grip", "锤握"),
    ("parallel grip", "对握"),
    ("behind neck", "颈后"),
    ("behind head", "颈后"),
    ("behind back", "背后"),
    ("internal rotation", "内旋"),
    ("external rotation", "外旋"),
    ("good morning", "早安式"),
    ("russian twist", "俄罗斯转体"),
    ("mountain climber", "登山跑"),
    ("front lever", "前水平"),
    ("back lever", "后水平"),
    ("full planche", "全俄式挺身"),
    ("muscle up", "引体向上"),
    ("chin up", "引体向上"),
    ("pull up", "引体向上"),
    ("push up", "俯卧撑"),
    ("lat pulldown", "高位下拉"),
    ("pulldown", "下拉"),
    ("bench press", "卧推"),
    ("shoulder press", "肩推"),
    ("overhead press", "过顶推举"),
    ("military press", "军事推举"),
    ("front raise", "前平举"),
    ("lateral raise", "侧平举"),
    ("rear lateral raise", "后侧平举"),
    ("rear delt raise", "后束抬起"),
    ("rear delt row", "后束划船"),
    ("reverse fly", "反向飞鸟"),
    ("bent over row", "俯身划船"),
    ("seated row", "坐姿划船"),
    ("t bar row", "T杠划船"),
    ("triceps extension", "臂屈伸"),
    ("triceps pushdown", "臂下压"),
    ("biceps curl", "弯举"),
    ("hammer curl", "锤式弯举"),
    ("wrist curl", "腕弯举"),
    ("preacher curl", "牧师凳弯举"),
    ("concentration curl", "集中弯举"),
    ("hyperextension", "挺身"),
    ("back extension", "背部伸展"),
    ("leg press", "腿举"),
    ("leg curl", "腿弯举"),
    ("leg extension", "腿屈伸"),
    ("leg raise", "抬腿"),
    ("knee raise", "抬膝"),
    ("hip raise", "抬髋"),
    ("hip thrust", "臀推"),
    ("calf raise", "提踵"),
    ("step up", "登阶"),
    ("reverse crunch", "反向卷腹"),
    ("sit up", "仰卧起坐"),
    ("crunch", "卷腹"),
    ("plank", "平板支撑"),
    ("shrug", "耸肩"),
    ("stretch", "拉伸"),
    ("windmill", "风车"),
    ("burpee", "波比跳"),
    ("mountain climber", "登山跑"),
    ("jump rope", "跳绳"),
    ("clean and jerk", "翻挺"),
    ("sumo", "相扑"),
    ("overhead", "过顶"),
    ("incline", "上斜"),
    ("decline", "下斜"),
    ("seated", "坐姿"),
    ("standing", "站姿"),
    ("lying", "仰卧"),
    ("supine", "仰卧"),
    ("prone", "俯卧"),
    ("kneeling", "跪姿"),
    ("hanging", "悬垂"),
    ("suspended", "悬吊"),
    ("alternate", "交替"),
    ("alternating", "交替"),
    ("reverse", "反向"),
    ("revers", "反向"),
    ("underhand", "反握"),
    ("overhand", "正握"),
    ("side", "侧"),
    ("front", "前"),
    ("rear", "后"),
    ("lateral", "侧"),
    ("full", "全"),
    ("half", "半"),
    ("quarter", "四分之一"),
    ("stiff leg", "直腿"),
    ("straight leg", "直腿"),
    ("bent knee", "屈膝"),
    ("straight arm", "直臂"),
    ("bent arm", "屈臂"),
    ("wide", "宽"),
    ("narrow", "窄"),
    ("low", "低"),
    ("high", "高"),
    ("middle", "中"),
    ("one", "单"),
    ("two", "双"),
    ("male", "男"),
    ("female", "女"),
]

WORDS = {
    "dumbbell": "哑铃", "dumbbells": "哑铃", "barbell": "杠铃", "barbells": "杠铃",
    "cable": "绳索", "band": "弹力带", "bands": "弹力带", "lever": "器械",
    "machine": "器械", "smith": "史密斯", "ez": "EZ", "bar": "杆", "v": "V",
    "kettlebell": "壶铃", "bodyweight": "自重", "weighted": "负重", "assisted": "助力",
    "curl": "弯举", "curls": "弯举", "press": "推举", "raise": "抬起", "raises": "抬起",
    "row": "划船", "fly": "飞鸟", "flyes": "飞鸟", "squat": "深蹲", "squats": "深蹲",
    "deadlift": "硬拉", "lunge": "弓步", "lunges": "弓步", "pullover": "上拉",
    "pull": "拉", "push": "推", "pulloff": "下拉", "kickback": "后屈伸", "kickbacks": "后屈伸",
    "pushdown": "下压", "dip": "臂屈伸", "dips": "臂屈伸", "extension": "伸展", "extensions": "伸展",
    "flexion": "屈曲", "rollerout": "滚动", "wheel": "轮", "hyperextension": "挺身",
    "biceps": "肱二头肌", "bicep": "肱二头肌", "triceps": "肱三头肌", "tricep": "肱三头肌",
    "chest": "胸部", "pectoralis": "胸大肌", "shoulder": "肩部", "shoulders": "肩部",
    "delt": "三角肌", "deltoid": "三角肌", "deltoids": "三角肌", "back": "背部",
    "lat": "背阔肌", "lats": "背阔肌", "quads": "股四头肌", "quadriceps": "股四头肌",
    "hamstring": "腘绳肌", "hamstrings": "腘绳肌", "glute": "臀部", "glutes": "臀部",
    "gluteus": "臀肌", "calf": "小腿", "calves": "小腿", "abs": "腹部",
    "abdominal": "腹部", "oblique": "腹斜肌", "obliques": "腹斜肌", "hip": "髋部",
    "hips": "髋部", "wrist": "手腕", "wrists": "手腕", "ankle": "脚踝", "ankles": "脚踝",
    "neck": "颈部", "forearm": "前臂", "forearms": "前臂", "finger": "手指", "fingers": "手指",
    "toe": "脚趾", "toes": "脚趾", "knee": "膝盖", "knees": "膝盖", "leg": "腿部",
    "legs": "腿部", "arm": "手臂", "arms": "手臂", "hand": "手", "hands": "手",
    "head": "头部", "face": "面部", "sternum": "胸骨", "piriformis": "梨状肌",
    "peroneals": "腓骨肌", "tibialis": "胫骨肌", "rectus": "股直肌", "femoris": "",
    "adductor": "内收肌", "adductors": "内收肌", "abductor": "外展肌", "abductors": "外展肌",
    "trapezius": "斜方肌", "rhomboids": "菱形肌", "spine": "脊柱", "pelvic": "骨盆",
    "groin": "腹股沟", "core": "核心", "waist": "腰部", "chestpress": "卧推",
    "ball": "球", "rope": "绳索", "towel": "毛巾", "strap": "训练带", "pad": "垫",
    "zottman": "佐特曼", "arnold": "阿诺德", "bradford": "布拉德福德",
    "frankenstein": "弗兰肯斯坦", "gironda": "吉隆达", "thibaudeau": "蒂博",
    "kayak": "皮划艇", "pallof": "帕洛夫", "cuban": "古巴", "judo": "柔道",
    "scapula": "肩胛", "scapular": "肩胛", "isometric": "等长", "negative": "离心",
    "dynamic": "动态", "static": "静态", "plyo": "爆发式", "power": "爆发",
    "speed": "快速", "quick": "快速", "slow": "慢速", "full": "全", "half": "半",
    "quarter": "四分之一", "round": "绕环", "circle": "绕环", "circles": "绕环",
    "rotation": "旋转", "twist": "转体", "twisting": "转体", "twisted": "转体",
    "hypertension": "高血压", "good": "标准", "morning": "早安式", "bike": "自行车",
    "bicycle": "自行车", "crunch": "卷腹", "crunches": "卷腹", "sit": "坐",
    "bridge": "臀桥", "plank": "平板支撑", "planche": "俄式挺身", "flag": "旗式",
    "handstand": "倒立", "lever": "杠杆", "sphinx": "狮身式", "cobra": "眼镜蛇式",
    "yoga": "瑜伽", "pose": "姿势", "reps": "次数", "walk": "步行", "walking": "步行",
    "run": "跑步", "running": "跑步", "sprint": "冲刺", "sprints": "冲刺",
    "jump": "跳", "jumps": "跳", "jumping": "跳跃", "hop": "跳", "hops": "跳",
    "kick": "踢腿", "kicks": "踢腿", "march": "踏步", "climb": "攀爬", "crawl": "爬行",
    "swing": "摆荡", "snatch": "抓举", "clean": "翻站", "jerk": "挺举",
    "thruster": "推蹲", "windmill": "风车", "burpee": "波比跳", "roll": "滚动",
    "exercise": "", "up": "", "down": "", "on": "", "off": "", "in": "", "out": "",
    "to": "", "from": "", "with": "", "without": "", "the": "", "a": "", "an": "",
    "and": "", "or": "", "of": "", "at": "", "by": "", "for": "", "through": "",
    "against": "", "between": "", "into": "", "over": "", "under": "", "around": "",
    "male": "男", "female": "女", "pov": "视角", "back": "背部", "side": "侧",
    "front": "前", "rear": "后", "left": "左", "right": "右", "one": "单", "two": "双",
    "v": "V", "t": "T", "l": "L", "s": "S", "sz": "SZ", "ez": "EZ",
    "attachment": "附件", "fixed": "固定", "close": "近", "far": "远",
    "inner": "内侧", "outer": "外侧", "ab": "腹肌", "roller": "泡沫轴",
    "air": "空中", "all": "全", "apart": "分开", "archer": "射手", "astride": "跨坐",
    "bend": "屈", "circular": "环形", "forth": "前后", "fours": "四点", "heel": "脚跟",
    "major": "", "motion": "动作", "pec": "胸肌", "slingers": "摆动", "squad": "深蹲",
    "step": "踏步", "straight": "直", "throw": "抛", "touch": "触", "touchers": "触",
    "hop": "跳", "skip": "跳", "stepmill": "登山机", "elliptical": "椭圆机",
    "ergometer": "功率车", "stationary": "固定", "treadmill": "跑步机",
    "staircase": "台阶", "platform": "平台", "box": "箱体", "bench": "凳",
    "floor": "地面", "wall": "墙", "ceiling": "天花板", "straps": "吊带",
    "stirrups": "吊环", "rings": "吊环", "parallel": "双杠", "cage": "架",
    "smith": "史密斯", "hack": "哈克", "zercher": "泽奇", "pendlay": " Pendlay",
    "guillotine": "断头台式", "jefferson": "杰斐逊", "cambered": "曲杆",
    "thigh": "大腿", "calf": "小腿", "glute": "臀部", "ham": "腿后侧",
    "quad": "股四头肌", "hip": "髋部", "pelvis": "骨盆", "lower": "下",
    "upper": "上", "bottom": "底部", "top": "顶部", "wide": "宽", "grip": "握",
    "stance": "站距", "palm": "掌心", "palms": "掌心", "hand": "手", "hands": "手",
    "single": "单", "double": "双", "alternating": "交替", "alternate": "交替",
    "supported": "支撑", "support": "支撑", "assisted": "助力", "self": "自我",
    "weight": "负重", "loaded": "负重", "light": "轻", "heavy": "大重量",
    "butterfly": "蝴蝶", "reversed": "反向",
    "abduction": "外展", "above": "上方", "across": "交叉", "adduction": "内收",
    "advanced": "高级", "angle": "角度", "angled": "斜角", "anti": "反",
    "backward": "后", "balance": "平衡", "bars": "杠", "basic": "基础",
    "battling": "战绳", "bear": "熊", "benches": "凳", "bends": "屈",
    "bent": "屈", "big": "大", "board": "板", "body": "身体",
    "both": "双", "bottoms": "底部", "bowling": "保龄球式", "boxing": "拳击",
    "breeding": "训练", "bug": "虫式", "butt": "臀部", "can": "罐",
    "captains": "队长椅", "carry": "负重行走", "caster": "施法者", "cat": "猫式",
    "catch": "接球", "chair": "椅", "chin": "下巴", "clap": "拍手",
    "clasped": "交握", "clock": "时钟", "closer": "近", "cocoons": "茧式",
    "concentration": "集中", "contralateral": "对侧", "cossack": "哥萨克",
    "crab": "螃蟹", "cross": "交叉", "crossbody": "交叉", "crossover": "交叉",
    "crossovers": "交叉", "crusher": "碎颅式", "curtsey": "屈膝礼",
    "cycle": "单车", "dead": "死虫", "deep": "深", "degrees": "度",
    "depresor": "下沉", "depth": "深度", "diagonal": "对角", "diamond": "钻石",
    "dog": "犬式", "donkey": "驴", "drag": "拖拽", "drive": "驱动",
    "drop": "下落", "elbow": "肘", "elevated": "抬高", "elevator": "电梯式",
    "equipment": "器械", "extended": "伸展", "external": "外", "facing": "面向",
    "fallout": "挺身", "farmers": "农夫", "feet": "脚", "femoral": "股骨",
    "figure": "8字", "flat": "平", "flexor": "屈肌", "flip": "翻转",
    "flutter": "摆动", "forward": "前", "french": "法国式", "frog": "蛙式",
    "get": "起", "goblet": "高脚杯", "gorilla": "大猩猩", "gravity": "重力",
    "greatest": "最佳", "gripless": "无握", "gripper": "握力器",
    "ground": "地面", "hammer": "锤", "handle": "手柄", "hang": "悬垂",
    "hindu": "印度式", "hook": "勾拳", "horizontal": "水平", "hug": "抱",
    "hyper": "过度", "impossible": "极限", "inchworm": "尺蠖",
    "inside": "内侧", "intermediate": "中级", "inverse": "反向",
    "inverted": "反向", "iron": "铁", "jack": "杰克", "jackknife": "折刀",
    "janda": "扬达", "jm": "JM", "kipping": "摆动", "knife": "刀",
    "korean": "韩国式", "landmine": "地雷式", "lean": "倾斜", "legged": "腿",
    "lift": "提", "lifting": "提", "london": "伦敦", "maltese": "马耳他式",
    "mixed": "混合", "modified": "改良", "monster": "怪物", "multiple": "多次",
    "neutral": "中立", "olympic": "奥运", "otis": "奥蒂斯", "outside": "外侧",
    "outstretched": "伸展", "pass": "传递", "pike": "屈体", "pin": "架",
    "pirate": "海盗", "pistol": "手枪式", "plus": "Plus", "point": "点",
    "position": "姿势", "posterior": "后侧", "potty": "如厕式",
    "preacher": "牧师凳", "presses": "推举", "prisoner": "囚徒",
    "pro": "专业", "pronate": "旋前", "pronated": "旋前", "pronation": "旋前",
    "pulley": "滑轮", "pyramid": "金字塔", "rack": "架", "raised": "抬高",
    "range": "幅度", "reach": "伸展", "reclining": "斜躺", "release": "释放",
    "renegade": "叛军式", "response": "反应", "retractor": "后缩",
    "reversee": "反向", "reverseed": "反向", "ring": "吊环", "rocking": "摇摆",
    "rocky": "洛基", "romanian": "罗马尼亚", "ropes": "战绳",
    "rotary": "旋转", "rotate": "旋转", "rotational": "旋转",
    "runners": "跑者", "russian": "俄罗斯", "saw": "锯式", "scissor": "剪刀",
    "scott": "斯科特", "seesaw": "跷跷板", "semi": "半", "sequence": "序列",
    "short": "短", "sissy": "女生式", "skater": "滑冰", "ski": "滑雪",
    "skier": "滑雪机", "skin": "皮肤", "skull": "颅骨",
    "skullcrusher": "碎颅式", "slam": "砸地", "sled": "雪橇机",
    "sledge": "大锤", "slide": "滑", "spell": "咒语", "spider": "蜘蛛",
    "split": "分腿", "squatting": "深蹲", "squeeze": "挤压",
    "stabilization": "稳定", "stalder": "斯塔尔德", "star": "星",
    "stepbox": "踏板", "stork": "鹤式", "straddle": "分腿", "stride": "步幅",
    "style": "式", "superman": "超人", "supinated": "旋后", "supination": "旋后",
    "svend": "斯文", "swimmer": "游泳", "tap": "触", "tate": "泰特",
    "tennis": "网球", "three": "三", "thrusts": "推", "tilt": "倾斜",
    "tire": "轮胎", "trainer": "训练器", "trap": "陷阱", "tuck": "屈腿",
    "turkish": "土耳其", "twin": "双", "twists": "转体", "unilateral": "单侧",
    "upright": "直立", "ups": "向上", "upward": "向上", "variation": "变式",
    "vertical": "垂直", "w": "W", "waiter": "侍者", "wind": "风",
    "wipers": "雨刷", "world": "世界", "y": "Y",
}

FILLERS = {"with", "on", "the", "a", "an", "of", "to", "from", "at", "by", "for",
           "and", "or", "in", "out", "off", "over", "under", "through", "against",
           "between", "into", "around", "up", "down", "without"}

UNKNOWN = set()


def normalize(name):
    text = name.lower()
    text = text.replace("в°", "°").replace("в", "v")
    text = text.replace("-", " ")
    text = re.sub(r"\brevers\b", "reverse", text)
    text = text.replace("peacher", "preacher")
    text = text.replace("sitted", "seated")
    text = text.replace("rollerer", "roller")
    text = text.replace("hyght", "light")
    text = text.replace("keens", "knees")
    text = text.replace("supper", "support")
    return text


def translate_parts(text):
    for phrase, zh in PHRASES:
        text = re.sub(r"\b" + re.escape(phrase) + r"\b", zh, text)
    tokens = re.findall(r"[\u4e00-\u9fff]+|[a-z0-9°/]+", text)
    result = []
    for token in tokens:
        if re.match(r"^[\u4e00-\u9fff]", token):
            result.append(token)
            continue
        if token in FILLERS:
            continue
        if token in WORDS:
            value = WORDS[token]
            if value:
                result.append(value)
            continue
        if re.fullmatch(r"[0-9/°]+", token):
            result.append(token)
            continue
        UNKNOWN.add(token)
        result.append(token)
    return "".join(result)


def translate_name(name):
    text = normalize(name)
    def sub_paren(match):
        inner = match.group(1)
        if re.search(r"\bv\s*\.?\s*[0-9]\b", inner):
            return re.sub(r"\bv\s*\.?\s*([0-9])\b", r"\1", inner)
        zh = translate_parts(inner)
        return zh
    text = re.sub(r"\(([^)]*)\)", sub_paren, text)
    return translate_parts(text)


if __name__ == "__main__":
    import json
    s = open(r"c:\Users\111\CodeBuddy\20261201110819\miniprogram\data\exercises.js", encoding="utf-8").read()
    data = json.loads(s[len("module.exports = "):].strip().rstrip(";"))
    for item in data[:40]:
        print(item["n"], "=>", translate_name(item["n"]))
    print("UNKNOWN", len(UNKNOWN), sorted(UNKNOWN))
