"""校验本地资源完整性、分包配置与包体积。"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets-source")
DST = os.path.join(ROOT, "miniprogram")


def dir_size(path):
    total = 0
    for root, _, files in os.walk(path):
        for name in files:
            total += os.path.getsize(os.path.join(root, name))
    return total


def main():
    problems = []
    data_js = open(os.path.join(DST, "data", "exercises.js"), encoding="utf-8").read()
    exercises = json.loads(data_js[len("module.exports = "):].strip().rstrip(";"))
    app = json.load(open(os.path.join(DST, "app.json"), encoding="utf-8"))
    subs = app["subpackages"]

    original_gifs = [f for f in os.listdir(os.path.join(SRC, "videos")) if f.lower().endswith(".gif")]
    thumbs = [f for f in os.listdir(os.path.join(DST, "assets", "thumb")) if f.lower().endswith(".webp")]
    print("原始 GIF 数量:", len(original_gifs))
    print("本地缩略图数量:", len(thumbs))
    print("精简动作数量:", len(exercises))
    print("分包数量:", len(subs))

    if len(original_gifs) != 1324:
        problems.append("原始 GIF 数量不足 1324")
    if len(thumbs) != 1324:
        problems.append("缩略图数量不足 1324")
    if len(exercises) != 1324:
        problems.append("精简动作数量不足 1324")

    expected = {}
    for i, sub in enumerate(subs, 1):
        root = sub["root"]
        if root != "pkg%02d" % i:
            problems.append("分包命名不连续: " + root)
        gif_dir = os.path.join(DST, root, "media", "gif")
        gifs = [f for f in os.listdir(gif_dir) if f.lower().endswith(".gif")] if os.path.isdir(gif_dir) else []
        for name in gifs:
            expected[name[:-4]] = i
        detail = os.path.join(DST, root, "pages", "detail")
        for name in ("detail.js", "detail.json", "detail.wxml", "detail.wxss"):
            if not os.path.exists(os.path.join(detail, name)):
                problems.append("缺少分包页面: " + root + "/" + name)

    if len(expected) != 1324:
        problems.append("分包 GIF 总数不为 1324: %d" % len(expected))

    missing_zh = 0
    missing_name_zh = 0
    for ex in exercises:
        eid = ex["id"]
        if not os.path.exists(os.path.join(DST, "assets", "thumb", eid + ".webp")):
            problems.append("缺少缩略图: " + eid)
        if expected.get(eid) != ex["p"]:
            problems.append("分包映射不一致: " + eid)
        if not ex["z"]:
            missing_zh += 1
        if not re.search(r"[\u4e00-\u9fff]", ex.get("nzh", "")):
            missing_name_zh += 1

    main_size = 0
    for name in os.listdir(DST):
        path = os.path.join(DST, name)
        if name.startswith("pkg") and os.path.isdir(path):
            continue
        if os.path.isfile(path):
            main_size += os.path.getsize(path)
        elif os.path.isdir(path):
            main_size += dir_size(path)

    pkg_sizes = []
    for sub in subs:
        pkg_sizes.append(dir_size(os.path.join(DST, sub["root"])))

    print("主包体积: %.2f MB" % (main_size / 1024 / 1024))
    print("最大分包体积: %.2f MB" % (max(pkg_sizes) / 1024 / 1024))
    print("总体积: %.2f MB / 20MB 上限" % ((main_size + sum(pkg_sizes)) / 1024 / 1024))
    print("缺失中文步骤的动作:", missing_zh)
    print("缺失中文名称的动作:", missing_name_zh)

    if main_size >= 2 * 1024 * 1024:
        problems.append("主包超过 2MB")
    if max(pkg_sizes) >= 2 * 1024 * 1024:
        problems.append("单个分包超过 2MB")
    if main_size + sum(pkg_sizes) >= 20 * 1024 * 1024:
        problems.append("总包超过 20MB")
    if missing_zh:
        problems.append("存在缺失中文步骤的动作")
    if missing_name_zh:
        problems.append("存在缺失中文名称的动作")

    json_files = []
    for root, _, files in os.walk(DST):
        for name in files:
            if name.endswith(".json"):
                json_files.append(os.path.join(root, name))
    for path in json_files:
        try:
            json.load(open(path, encoding="utf-8"))
        except Exception as exc:
            problems.append("JSON 解析失败 %s: %s" % (os.path.relpath(path, DST), exc))
    print("JSON 文件校验:", len(json_files), "个")

    if problems:
        print("校验失败:")
        for p in problems[:20]:
            print(" -", p)
        raise SystemExit(1)
    print("全部校验通过")


if __name__ == "__main__":
    main()
