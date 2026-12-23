#!/usr/bin/env python3
"""把三個 repo 裡的分塊還原成 rgd1_chembl_extended.h5，並核對原作者公布的 MD5。

先把 RitS-dataset-part1、part2、part3 下載到同一個資料夾，再執行這個程式。
需要 Python 3.8 以上和 numpy。還原後的檔案有 22.1 GB，請先確認硬碟空間。
    python restore.py                # 還原到 RitS/data/，和原作者的資料夾位置相同
    python restore.py --out 資料夾    # 還原到別的資料夾
    python restore.py --jobs 2       # 記憶體不夠時，減少同時處理的行程數

不想佔用 22 GB 的話，可以在自己的程式裡逐塊讀取，不必還原：
    from restore import iter_data
    for g in iter_data():            # g["numbers"]、g["ts_coord"]…，同一批的原子數相同
        ...
"""
import argparse
import hashlib
import json
import lzma
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = 1e8                                             # 一部分座標原本就是 8 位小數
ORDERS = np.array([0.0, 1.0, 1.5, 2.0, 3.0])            # 鍵級只有這幾種
PLANES = 5
CHUNK = 2000
KEYS = ("_id", "bmat_p", "bmat_r", "charge", "numbers", "p_coord", "r_coord", "ts_coord")


# ---- 座標和整數互換 ----

def to_int(x, single):
    """單精度的座標取位元值（排成和數值相同的大小順序），其餘乘以 1e8。"""
    if single:
        i = x.astype("<f4").view("<i4").astype("<i8")
        return np.where(i < 0, -(i & 0x7FFFFFFF), i)
    return np.rint(x * SCALE).astype("<i8")


def to_float(i, single):
    if single:
        return np.where(i < 0, (-i) | 0x80000000, i).astype("<u4").view("<f4").astype("<f8")
    return i / SCALE


# ---- 用鍵結關係預測座標；只用加減乘除和開根號，每台電腦算出來都一樣 ----

def references(br, bp):
    """替每個原子 j 找三個編號比它小的參考原子 i、k、l：i 和 j 相鄰，k、l 在 i 附近。沒有就填 -1。"""
    n, a = br.shape[:2]
    r, p = br > 0, bp > 0
    adj = (r & p).astype("i1") * 2 + (r | p)            # 3：兩端都有鍵；1：只有一端有
    rows = np.arange(n)
    ref = np.full((3, a, n), -1, "i8")
    for j in range(1, a):
        i = adj[:, j, :j].argmax(1)
        ok = adj[rows, j, i] > 0
        near = adj[rows, i, :j].copy()                  # i 的鄰居
        k = near.argmax(1)
        ok_k = ok & (near[rows, k] > 0)
        near[rows, k] = 0
        m = near.argmax(1)
        ok_m = ok_k & (near[rows, m] > 0)
        far = adj[rows, k, :j].copy()                   # i 的鄰居不夠時，改找 k 的鄰居
        far[rows, i] = 0
        q = far.argmax(1)
        ok_q = ok_k & ~ok_m & (far[rows, q] > 0)
        ref[0, j] = np.where(ok, i, -1)
        ref[1, j] = np.where(ok_k, k, -1)
        ref[2, j] = np.where(ok_m, m, np.where(ok_q, -2 - q, -1))   # -2-q：l 接在 k 上
    return ref


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def frame(u, v):
    """由兩個向量建立座標系；兩個向量太接近共線時不能用。"""
    e1 = u / np.sqrt(dot(u, u))
    w = v - e1 * dot(e1, v)
    s = dot(w, w)
    e2 = w / np.sqrt(s)
    e3 = np.stack([e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]])
    return e1, e2, e3, s > 0.05


def guess_first(x, j, ref, rows, single):
    """預測過渡態的第 j 個原子：放在已知鄰居的反方向。"""
    i, k, l = ref[:, j]
    at = x[:, i, rows]
    dk = np.where(k >= 0, at - x[:, k, rows], 0.0)
    dl = np.where(l >= 0, at - x[:, l, rows], 0.0)
    return np.where(i >= 0, at, 0.0) + np.where(l >= 0, (0.7 if single else 0.4) * (dk + dl), 0.4 * dk)


def guess_next(x, y, j, ref, rows):
    """已知過渡態 x，預測反應物或產物 y 的第 j 個原子：和鄰近原子保持相同的相對位置。"""
    i, k, l = ref[:, j]
    q = np.where(l < -1, -2 - l, l)
    o = np.where(l < -1, k, i)
    d = x[:, j] - x[:, i, rows]
    base = y[:, i, rows]
    with np.errstate(all="ignore"):
        a1, a2, a3, ok_a = frame(x[:, k, rows] - x[:, i, rows], x[:, q, rows] - x[:, o, rows])
        b1, b2, b3, ok_b = frame(y[:, k, rows] - base, y[:, q, rows] - y[:, o, rows])
        turned = base + b1 * dot(a1, d) + b2 * dot(a2, d) + b3 * dot(a3, d)
    moved = np.where(i >= 0, base + d, x[:, j])
    return np.where((k >= 0) & (l != -1) & ok_a & ok_b, turned, moved)


# ---- 讀分塊 ----

class Reader:
    def __init__(self, buf):
        self.buf, self.at = buf, 0

    def take(self, n, dtype="u1"):
        a = np.frombuffer(self.buf, dtype, n, self.at)
        self.at += a.nbytes
        return a


def read_coords(rd, ref, single):
    """解出一組座標，順序是過渡態、反應物、產物，形狀都是（筆數, 原子數, 3）。"""
    a, n = ref.shape[1:]
    rows = np.arange(n)
    out = []
    for step in range(3):
        z = np.zeros(3 * a * n, "<u8")
        for _ in range(PLANES):
            z = (z << np.uint64(8)) | rd.take(3 * a * n)
        diff = ((z >> np.uint64(1)) ^ (np.uint64(0) - (z & np.uint64(1)))).view("<i8").reshape(3, a, n)
        y = np.zeros((3, a, n))
        for j in range(a):
            g = guess_next(out[0], y, j, ref, rows) if step else guess_first(y, j, ref, rows, single)
            y[:, j] = to_float(to_int(g, single) + diff[:, j], single)
        out.append(y)
    return [y.transpose(2, 1, 0) for y in out]


def read_segment(rd, a, n, width):
    """解出一段資料：n 筆、每筆 a 個原子。鍵級先以代碼存放。"""
    id_bytes, edges = (int(v) for v in rd.take(2, "<u8"))
    ids = np.array(rd.take(id_bytes).tobytes().split(b"\n"), "S%d" % width)
    charge = rd.take(n, "i1").astype("<f8")
    numbers = rd.take(n * a).reshape(n, a).astype("<i8")
    single = rd.take(n).astype(bool)
    count, step, code = rd.take(n * a), rd.take(edges), rd.take(edges)
    where = np.repeat(np.arange(n * a), count)
    row, j = where // a, where % a
    i = j - step
    codes = []
    for c in (code // 5, code % 5):
        m = np.zeros((n, a, a), "u1")
        m[row, j, i] = c
        m[row, i, j] = c
        codes.append(m)
    ref = references(*codes)
    xyz = [np.zeros((n, a, 3), "<f8") for _ in range(3)]
    for flag in (True, False):
        pick = np.flatnonzero(single == flag)
        if len(pick):
            for dst, src in zip(xyz, read_coords(rd, ref[:, :, pick], flag)):
                dst[pick] = src
    return {"_id": ids, "charge": charge, "numbers": numbers, "bmat_r": codes[0], "bmat_p": codes[1],
            "ts_coord": xyz[0], "r_coord": xyz[1], "p_coord": xyz[2]}


def read_block(path, segments, groups):
    try:
        with lzma.open(path) as f:
            rd = Reader(f.read())
    except (lzma.LZMAError, EOFError):
        raise ValueError("檔案損壞或沒有下載完整：" + path) from None
    for name, start, stop in segments:
        g = groups[name]
        yield name, start, read_segment(rd, g["atoms"], stop - start, g["id_width"])
    if rd.at != len(rd.buf):
        raise ValueError("分塊長度不符：" + path)


def load_layout():
    with open(os.path.join(HERE, "layout.json"), encoding="utf-8") as f:
        return json.load(f)


def find_blocks(lay):
    """找出每個分塊的位置：先找這個 repo 的 blocks/，再找旁邊其他資料夾的 blocks/。"""
    near = os.path.dirname(HERE)
    folders = [HERE] + sorted(os.path.join(near, d) for d in os.listdir(near))
    paths, missing = {}, []
    for block in lay["blocks"]:
        for folder in folders:
            path = os.path.join(folder, "blocks", block)
            if os.path.isfile(path):
                paths[block] = path
                break
        else:
            missing.append(block)
    if missing:
        parts = [name for name, (first, last) in lay["parts"].items() if any(first <= b <= last for b in missing)]
        sys.exit("缺少 %d 個分塊（%s … %s）。請把 %s 下載完整，和這個 repo 放在同一個資料夾：%s"
                 % (len(missing), missing[0], missing[-1], "、".join(parts), near))
    return paths


def iter_data(chunk=CHUNK):
    """依序讀出全部資料，不寫檔。每次給一批（最多 chunk 筆），欄位和原檔相同，鍵級已換回數值。"""
    lay = load_layout()
    paths = find_blocks(lay)
    for block, segments in lay["blocks"].items():
        for _, _, d in read_block(paths[block], segments, lay["groups"]):
            for s in range(0, len(d["charge"]), chunk):
                part = {k: v[s:s + chunk] for k, v in d.items()}
                part["bmat_r"], part["bmat_p"] = ORDERS[part["bmat_r"]], ORDERS[part["bmat_p"]]
                yield part


# ---- 還原整個檔案 ----

def restore_block(job):
    path, out, segments, groups = job
    with open(out, "r+b") as f:
        for name, start, d in read_block(path, segments, groups):
            g = groups[name]
            n = len(d["charge"])
            for key in KEYS:
                f.seek(g["offsets"][key] + start * (d[key][:1].nbytes if key[:4] != "bmat"
                                                    else g["atoms"] ** 2 * int(g["bond_dtype"][-1])))
                if key[:4] == "bmat":                   # 鍵級矩陣很大，分批展開
                    table = ORDERS.astype(g["bond_dtype"])
                    for s in range(0, n, CHUNK):
                        f.write(table[d[key][s:s + CHUNK]].tobytes())
                else:
                    f.write(d[key].tobytes())


def main():
    ap = argparse.ArgumentParser(description="還原 rgd1_chembl_extended.h5")
    ap.add_argument("--out", default=os.path.join(HERE, "RitS", "data"), help="輸出資料夾")
    ap.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1), help="同時處理的行程數")
    args = ap.parse_args()
    lay = load_layout()
    paths = find_blocks(lay)

    os.makedirs(args.out, exist_ok=True)
    out = os.path.join(args.out, lay["name"])
    tmp = out + ".tmp"
    with lzma.open(os.path.join(HERE, "skeleton.xz")) as src, open(tmp, "wb") as dst:
        for off, size in lay["gaps"]:                   # HDF5 的結構資訊
            dst.seek(off)
            dst.write(src.read(size))
        dst.truncate(lay["size"])

    pool = ProcessPoolExecutor(args.jobs)
    tasks = [pool.submit(restore_block, (paths[b], tmp, s, lay["groups"])) for b, s in lay["blocks"].items()]
    try:
        for i, task in enumerate(tasks, 1):
            task.result()
            print("\r還原 %d／%d" % (i, len(tasks)), end="", flush=True)
    except (ValueError, OSError) as err:
        for task in tasks:
            task.cancel()
        pool.shutdown()
        os.remove(tmp)
        sys.exit("\n還原失敗。" + str(err))
    pool.shutdown()
    with open(tmp, "r+b") as f:                         # 原檔有幾個座標是 -0.0，補回正負號
        for off in lay["negative_zeros"]:
            f.seek(off)
            f.write(np.array([-0.0], "<f8").tobytes())

    print("\n核對 MD5……", flush=True)
    digest = hashlib.md5()
    with open(tmp, "rb") as f:
        for part in iter(lambda: f.read(1 << 22), b""):
            digest.update(part)
    if digest.hexdigest() != lay["md5"]:
        os.remove(tmp)
        sys.exit("還原失敗：MD5 不符。請用各 repo 的 SHA256SUMS 檢查檔案是否下載完整。")
    os.replace(tmp, out)
    print("完成，MD5 相符：", out)


if __name__ == "__main__":
    main()
