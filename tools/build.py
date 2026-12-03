"""从 assets-source 生成本地资源、精简数据、分包与分包详情页。"""
import io
import json
import os
import shutil

from PIL import Image, ImageSequence

from translate_names import translate_name

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets-source")
DST = os.path.join(ROOT, "miniprogram")
MAX_PKG_BYTES = 1_600_000
GIF_SIZE = 168
GIF_COLORS = 16
FRAME_STEP = 2
THUMB_SIZE = 80

DETAIL_WXML = """<view class="page">
  <view class="hero">
    <image class="gif" src="/__PKG__/media/gif/{{ex.id}}.gif" mode="aspectFit" wx:if="{{ex}}" />
    <view class="hero-shade"></view>
    <view class="hero-badge">动作演示</view>
  </view>
  <view class="body" wx:if="{{ex}}">
    <view class="name">{{ex.nzh || ex.n}}</view>
    <view class="tags">
      <text class="tag" wx:for="{{tags}}" wx:key="*this">{{item}}</text>
    </view>
    <view class="section">动作步骤</view>
    <view class="steps">
      <view class="step" wx:for="{{ex.z}}" wx:for-item="step" wx:key="*this">
        <view class="step-no">{{index + 1}}</view>
        <view class="step-text">{{step}}</view>
      </view>
    </view>
    <view class="muscles">
      <view class="muscle-row"><text class="muscle-key">目标肌群</text><text class="muscle-val">{{targetLabel}}</text></view>
      <view class="muscle-row"><text class="muscle-key">协同肌群</text><text class="muscle-val">{{secondLabel}}</text></view>
    </view>
    <view class="actions">
      <view class="btn primary" bindtap="addToPlan">加入今日计划</view>
      <view class="btn ghost" bindtap="toggleFav">{{fav ? '已收藏' : '收藏动作'}}</view>
    </view>
    <view class="attribution">演示素材 © Gym visual — https://gymvisual.com/</view>
  </view>
</view>
"""

DETAIL_WXSS = """.page { min-height: 100vh; background: #0b0e13; }
.hero { position: relative; width: 100%; height: 520rpx; background: #121822; display: flex; align-items: center; justify-content: center; overflow: hidden; }
.gif { width: 100%; height: 100%; }
.hero-shade { position: absolute; left: 0; right: 0; bottom: 0; height: 160rpx; background: linear-gradient(to top, #0b0e13, transparent); }
.hero-badge { position: absolute; top: 28rpx; left: 28rpx; padding: 10rpx 22rpx; border-radius: 999rpx; background: rgba(200,255,61,.14); color: #c8ff3d; font-size: 22rpx; font-weight: 600; }
.body { padding: 16rpx 32rpx 60rpx; }
.name { font-size: 44rpx; font-weight: 700; line-height: 1.25; color: #f4f7f9; }
.tags { display: flex; flex-wrap: wrap; margin-top: 20rpx; }
.tag { padding: 10rpx 20rpx; margin: 0 14rpx 14rpx 0; border-radius: 12rpx; background: #171e28; color: #9fb0c0; font-size: 24rpx; }
.section { margin: 36rpx 0 20rpx; font-size: 30rpx; font-weight: 700; color: #f4f7f9; }
.steps { background: #121822; border: 1rpx solid #202936; border-radius: 24rpx; padding: 12rpx 24rpx; }
.step { display: flex; align-items: flex-start; padding: 22rpx 0; border-bottom: 1rpx solid #1c2532; }
.step:last-child { border-bottom: none; }
.step-no { flex: none; width: 44rpx; height: 44rpx; margin-right: 20rpx; border-radius: 12rpx; background: rgba(200,255,61,.12); color: #c8ff3d; font-size: 24rpx; font-weight: 700; text-align: center; line-height: 44rpx; }
.step-text { flex: 1; font-size: 28rpx; line-height: 1.65; color: #d6dee6; }
.muscles { margin-top: 28rpx; background: #121822; border-radius: 24rpx; padding: 8rpx 24rpx; }
.muscle-row { display: flex; justify-content: space-between; align-items: center; padding: 22rpx 0; border-bottom: 1rpx solid #1c2532; }
.muscle-row:last-child { border-bottom: none; }
.muscle-key { font-size: 26rpx; color: #7f8d9e; }
.muscle-val { font-size: 26rpx; color: #e6edf3; max-width: 70%; text-align: right; }
.actions { display: flex; margin-top: 40rpx; }
.actions .btn:first-child { margin-right: 20rpx; }
.btn { flex: 1; height: 92rpx; line-height: 92rpx; text-align: center; border-radius: 20rpx; font-size: 30rpx; font-weight: 600; }
.primary { background: #c8ff3d; color: #101510; }
.ghost { background: #171e28; color: #c3ced9; border: 1rpx solid #263241; }
.attribution { margin-top: 40rpx; font-size: 22rpx; color: #566374; text-align: center; }
"""

DETAIL_JS = """const app = getApp()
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
    return ex ? { title: (ex.nzh || ex.n) + ' · 健身动作演示', path: '/__PKG__/pages/detail/detail?id=' + ex.id } : {}
  }
})
"""

DETAIL_JSON = """{
  "navigationBarTitleText": "动作详情",
  "usingComponents": {}
}
"""


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def remove_dir(path):
    if not os.path.exists(path):
        return
    for root, dirs, files in os.walk(path, topdown=False):
        for name in files:
            os.remove(os.path.join(root, name))
        for name in dirs:
            os.rmdir(os.path.join(root, name))
    os.rmdir(path)


def compress_gif(src_path):
    im = Image.open(src_path)
    frames = []
    for frame in ImageSequence.Iterator(im):
        rgb = frame.convert("RGB")
        rgb.info = {}
        frames.append(rgb)
    duration = (im.info.get("duration") or 100) * FRAME_STEP
    selected = frames[::FRAME_STEP] or frames[:1]
    quantized = []
    for frame in selected:
        q = frame.resize((GIF_SIZE, GIF_SIZE), Image.Resampling.LANCZOS).quantize(
            colors=GIF_COLORS, method=Image.Quantize.FASTOCTREE
        )
        q.info = {}
        quantized.append(q)
    out = io.BytesIO()
    quantized[0].save(
        out,
        format="GIF",
        save_all=True,
        append_images=quantized[1:],
        duration=max(50, duration),
        loop=0,
        optimize=True,
        disposal=2,
    )
    return out.getvalue()


def compress_gif_fallback(src_path):
    im = Image.open(src_path)
    im.seek(0)
    rgb = im.convert("RGB")
    rgb.info = {}
    q = rgb.resize((GIF_SIZE, GIF_SIZE), Image.Resampling.LANCZOS).quantize(
        colors=GIF_COLORS, method=Image.Quantize.FASTOCTREE
    )
    q.info = {}
    out = io.BytesIO()
    q.save(out, format="GIF", optimize=True)
    return out.getvalue()


def make_thumb(src_path):
    im = Image.open(src_path)
    im.seek(0)
    im = im.convert("RGB").resize((THUMB_SIZE, THUMB_SIZE), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    im.save(out, format="WEBP", quality=48, method=6)
    return out.getvalue()


def write_detail_pages(pkg_name):
    base = os.path.join(DST, pkg_name, "pages", "detail")
    ensure_dir(base)
    files = {
        "detail.wxml": DETAIL_WXML,
        "detail.wxss": DETAIL_WXSS,
        "detail.js": DETAIL_JS,
        "detail.json": DETAIL_JSON,
    }
    for name, content in files.items():
        with open(os.path.join(base, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(content.replace("__PKG__", pkg_name))


def main():
    data = json.load(open(os.path.join(SRC, "data", "exercises.json"), encoding="utf-8"))
    ensure_dir(os.path.join(DST, "data"))
    thumb_dir = os.path.join(DST, "assets", "thumb")
    remove_dir(thumb_dir)
    ensure_dir(thumb_dir)

    for old in os.listdir(DST):
        if old.startswith("pkg") and os.path.isdir(os.path.join(DST, old)):
            remove_dir(os.path.join(DST, old))

    gif_bytes = {}
    total_thumb = 0
    for i, ex in enumerate(data, 1):
        eid = ex["id"]
        src_gif = os.path.join(SRC, ex["gif_url"].replace("/", os.sep))
        if not os.path.exists(src_gif):
            src_gif = os.path.join(SRC, "videos", os.path.basename(ex["gif_url"]))
        try:
            gif_bytes[eid] = compress_gif(src_gif)
        except Exception as exc:
            print("gif fallback", eid, exc, flush=True)
            gif_bytes[eid] = compress_gif_fallback(src_gif)
        thumb = make_thumb(src_gif)
        total_thumb += len(thumb)
        with open(os.path.join(thumb_dir, eid + ".webp"), "wb") as f:
            f.write(thumb)
        if i % 200 == 0:
            print("processed", i, "of", len(data), flush=True)

    shards = []
    for ex in sorted(data, key=lambda e: -len(gif_bytes[e["id"]])):
        eid = ex["id"]
        size = len(gif_bytes[eid])
        target = None
        for shard in shards:
            if shard["size"] + size <= MAX_PKG_BYTES:
                target = shard
                break
        if target is None:
            target = {"items": [], "size": 0}
            shards.append(target)
        target["items"].append(eid)
        target["size"] += size

    pkg_of = {}
    for idx, shard in enumerate(shards, 1):
        pkg_name = "pkg%02d" % idx
        gif_dir = os.path.join(DST, pkg_name, "media", "gif")
        ensure_dir(gif_dir)
        for eid in shard["items"]:
            pkg_of[eid] = idx
            with open(os.path.join(gif_dir, eid + ".gif"), "wb") as f:
                f.write(gif_bytes[eid])
        write_detail_pages(pkg_name)

    slim = []
    for ex in data:
        slim.append({
            "id": ex["id"],
            "n": ex["name"],
            "nzh": translate_name(ex["name"]),
            "c": ex["category"],
            "e": ex["equipment"],
            "t": ex["target"],
            "m": ex["muscle_group"],
            "s": ex["secondary_muscles"],
            "z": ex["instruction_steps"].get("zh", []),
            "p": pkg_of[ex["id"]],
        })
    with open(os.path.join(DST, "data", "exercises.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("module.exports = " + json.dumps(slim, ensure_ascii=False, separators=(",", ":")) + "\n")

    subpackages = [
        {"root": "pkg%02d" % i, "name": "p%02d" % i, "pages": ["pages/detail/detail"]}
        for i in range(1, len(shards) + 1)
    ]
    app_json = {
        "pages": [
            "pages/index/index",
            "pages/library/library",
            "pages/plan/plan",
            "pages/mine/mine",
            "pages/train/train",
        ],
        "subpackages": subpackages,
        "window": {
            "navigationBarBackgroundColor": "#0B0E13",
            "navigationBarTextStyle": "white",
            "navigationBarTitleText": "练起来",
            "backgroundColor": "#0B0E13",
            "backgroundTextStyle": "light",
            "enablePullDownRefresh": False,
        },
        "tabBar": {
            "color": "#7E8B9B",
            "selectedColor": "#C8FF3D",
            "backgroundColor": "#0E131A",
            "borderStyle": "black",
            "list": [
                {"pagePath": "pages/index/index", "text": "首页"},
                {"pagePath": "pages/library/library", "text": "动作库"},
                {"pagePath": "pages/plan/plan", "text": "计划"},
                {"pagePath": "pages/mine/mine", "text": "我的"},
            ],
        },
        "style": "v2",
        "sitemapLocation": "sitemap.json",
    }
    with open(os.path.join(DST, "app.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(app_json, f, ensure_ascii=False, indent=2)

    report = {
        "exercises": len(data),
        "gifs": len(gif_bytes),
        "shards": len(shards),
        "max_shard_bytes": max(s["size"] for s in shards),
        "total_gif_bytes": sum(len(v) for v in gif_bytes.values()),
        "total_thumb_bytes": total_thumb,
        "shard_sizes": [s["size"] for s in shards],
    }
    with open(os.path.join(ROOT, "tools", "build-report.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
