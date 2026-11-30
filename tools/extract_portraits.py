#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从你自己购买的正版游戏副本里提取 Load 的立绘，供本 Mod 本地使用。

用法：
    pip install pillow
    python tools/extract_portraits.py --game-dir "D:\\Games\\EmptyBox-v1.0.3-win"

默认输出到 <game-dir>/game/llm/portrait_{smile,normal,shy_happy,worry,angry}.png。

注意：
- 读取的是你本机的 game/images.rpa，不会联网、不会上传。
- 提取出来的立绘版权归游戏原作者所有，仅限本地个人使用；
  不要提交到仓库、不要随 Mod 分发。
- 如果游戏以后更新了立绘尺寸，脚本会按 alpha 包围盒自适应裁剪；
  实在不对再改 CROP_FRACTION。
"""

import argparse
import io
import os
import pickle
import sys
import zlib

try:
    from PIL import Image
except ImportError:
    print("缺少 Pillow。先运行：pip install pillow")
    sys.exit(1)

WANTED = ("smile", "normal", "shy_happy", "worry", "angry")
CROP_FRACTION = 0.43  # 取立绘上半身（从 alpha 包围盒顶部往下 43%）
OUT_HEIGHT = 1000


class _SafeUnpickler(pickle.Unpickler):
    """RPA 索引只应该包含 dict/list/str/bytes/int，拒绝其他对象。"""

    def find_class(self, module, name):
        raise pickle.UnpicklingError("unexpected object in RPA index: %s.%s" % (module, name))


def read_rpa_index(f):
    header = f.read(40)
    if header[:8] != b"RPA-3.0 ":
        raise RuntimeError("只支持 RPA-3.0 归档，当前文件头：%r" % header[:16])
    offset = int(header[8:24], 16)
    key = int(header[25:33], 16)
    f.seek(offset)
    index = _SafeUnpickler(io.BytesIO(zlib.decompress(f.read()))).load()

    out = {}
    for name, segs in index.items():
        items = []
        for seg in segs:
            if len(seg) == 2:
                o, d = seg
                items.append((o ^ key, d ^ key, b""))
            else:
                o, d, start = seg
                if isinstance(start, str):
                    start = start.encode("latin-1")
                items.append((o ^ key, d ^ key, start or b""))
        out[name] = items
    return out


def read_entry(f, segs):
    buf = io.BytesIO()
    for off, dlen, start in segs:
        f.seek(off)
        buf.write(start)
        buf.write(f.read(dlen))
    return buf.getvalue()


def bust_crop(im):
    """按 alpha 包围盒裁出头部 + 上半身，保持和现有 889x1000 立绘一致的比例。"""
    bbox = im.getbbox()
    if bbox:
        left, top, right, bottom = bbox
        height = bottom - top
        crop = (left, top, right, top + int(height * CROP_FRACTION))
    else:
        # 没有 alpha 时退回固定比例
        w, h = im.size
        crop = (int(w * 0.17), int(h * 0.064), int(w * 0.83), int(h * 0.466))
    return im.crop(crop)


def main():
    ap = argparse.ArgumentParser(description="Extract Load portraits from your own Empty Box copy.")
    ap.add_argument("--game-dir", required=True, help="游戏根目录（含 EmptyBox.exe 和 game/ 的那一层）")
    ap.add_argument("--out", default=None, help="输出目录，默认 <game-dir>/game/llm")
    args = ap.parse_args()

    game_dir = os.path.abspath(args.game_dir)
    archive = os.path.join(game_dir, "game", "images.rpa")
    if not os.path.isfile(archive):
        archive = os.path.join(game_dir, "images.rpa")
    if not os.path.isfile(archive):
        print("找不到 images.rpa，请检查 --game-dir：%s" % game_dir)
        sys.exit(1)

    out_dir = os.path.abspath(args.out or os.path.join(game_dir, "game", "llm"))
    os.makedirs(out_dir, exist_ok=True)

    wanted = {"images/chars/load/front/%s.png" % n: n for n in WANTED}

    print("读取归档：%s" % archive)
    with open(archive, "rb") as f:
        index = read_rpa_index(f)
        found = 0
        for name, short in wanted.items():
            if name not in index:
                print("  [跳过] 归档里没有 %s" % name)
                continue
            data = read_entry(f, index[name])
            im = Image.open(io.BytesIO(data)).convert("RGBA")
            im = bust_crop(im)
            w = round(im.width * OUT_HEIGHT / im.height)
            im = im.resize((w, OUT_HEIGHT), Image.LANCZOS)
            dst = os.path.join(out_dir, "portrait_%s.png" % short)
            im.save(dst, optimize=True)
            found += 1
            print("  [OK] %s -> %s (%dx%d)" % (name, dst, im.width, im.height))
    print("\n完成：%d/%d 张。输出目录：%s" % (found, len(wanted), out_dir))
    print("提醒：这些立绘版权归游戏原作者，仅限本地个人使用，不要提交到仓库或分发。")


if __name__ == "__main__":
    main()
