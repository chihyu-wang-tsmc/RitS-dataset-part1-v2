# RitS 訓練資料（第 1／3 個）

過渡態資料集：1,687,236 個反應，每筆都有反應物、過渡態、產物的座標，以及反應前後的鍵級。計算方法是 GFN2-xTB。這是 [RitS](https://github.com/isayevlab/RitS)（從反應式直接生成過渡態結構的模型）的訓練資料。

內容來自 KiltHub [10.1184/R1/35166532.v1](https://doi.org/10.1184/R1/35166532.v1)（2026-12-01，CC BY 4.0）。主檔 `rgd1_chembl_extended.h5` 有 22.1 GB，超過 GitHub 的上限，所以無損壓縮成 1.29 GB，切成 39 塊，再分到三個 repo，方便有大小限制的環境下載：

| Repo | 內容 | 大小 |
|---|---|---:|
| **RitS-dataset-part1**（這裡） | 說明、還原程式、含矽小檔、原作者的其他檔案、第 0 到 11 塊 | 430 MB |
| [RitS-dataset-part2](https://github.com/chihyu-wang-tsmc/RitS-dataset-part2) | 第 12 到 24 塊 | 451 MB |
| [RitS-dataset-part3](https://github.com/chihyu-wang-tsmc/RitS-dataset-part3) | 第 25 到 38 塊 | 461 MB |

只看含矽的反應，下載這個 repo 就夠；要完整資料，三個都要下載。

## 還原完整資料

需要 Python 3.8 以上、`numpy`，以及 22.1 GB 的硬碟空間。把三個 repo 下載到同一個資料夾：

```bash
git clone --depth 1 https://github.com/chihyu-wang-tsmc/RitS-dataset-part1
git clone --depth 1 https://github.com/chihyu-wang-tsmc/RitS-dataset-part2
git clone --depth 1 https://github.com/chihyu-wang-tsmc/RitS-dataset-part3
python RitS-dataset-part1/restore.py
```

程式會自己到旁邊的資料夾找其他分塊，資料夾改過名字也沒關係。

檔案會寫到這個 repo 的 `RitS/data/rgd1_chembl_extended.h5`。程式會核對原作者公布的 MD5（`12b9f4284ec46e40a9e633c47889527a`），不符就不產生檔案。實測 4 個行程約 1 分半，每個行程最多用 560 MB 記憶體；記憶體不夠時加上 `--jobs 1`。

要還原到別的硬碟，加上 `--out 資料夾`。

## 不還原也能讀

以下範例都在這個 repo 的資料夾裡執行。

**只要含矽的反應：** `silicon.h5`（1.7 MB）收錄全部 701 筆，是從主檔抽出來的，格式和主檔相同：

```python
import h5py

with h5py.File("silicon.h5", "r") as f:
    for atoms, g in f.items():              # 依原子數分組，例如 "028"
        for i in range(len(g["charge"])):
            print(atoms, g["_id"][i].decode(), g["numbers"][i], g["ts_coord"][i])
```

**要全部資料，但不想佔 22 GB：** 三個 repo 都下載後，可以逐塊讀取，只需要 `numpy`，從頭到尾約 3 分鐘：

```python
from restore import iter_data

total = 0
for g in iter_data():                       # 每批最多 2,000 筆，同一批的原子數相同
    total += len(g["ts_coord"])             # 欄位名稱和主檔相同
print(total)                                # 1687236
```

## 資料格式

主檔依原子數分組（`004` 到 `051`，沒有的原子數就沒有那一組）。每組有 N 筆，每筆 A 個原子：

| 名稱 | 形狀 | 內容 |
|---|---|---|
| `_id` | (N,) | 來源編號 |
| `numbers` | (N, A) | 原子序，氫也列出 |
| `charge` | (N,) | 總電荷 |
| `r_coord`、`ts_coord`、`p_coord` | (N, A, 3) | 反應物、過渡態、產物的座標（Å） |
| `bmat_r`、`bmat_p` | (N, A, A) | 反應物、產物的鍵級；0 是沒有鍵，1.5 是芳香鍵 |

同一筆資料的原子順序都相同。

| 來源 | 筆數 |
|---|---:|
| RGD1 | 121,085 |
| 從 ChEMBL3D 列舉的反應 | 302,952 |
| 用模型找到的反應 | 1,263,199 |

- 原子數 4 到 51，重原子 3 到 35。電荷 −4 到 +2，其中 1,061,741 筆是中性。
- 含有各元素的筆數：C 1,687,018、H 1,685,274、O 1,545,565、N 1,480,490、S 795,996、Cl 568,042、Br 349,876、F 256,973、I 77,720、P 44,279、B 10,322、Si 701。

## 使用前要注意

- **沒有能量，也沒有能障。** 只有結構和鍵級，不能直接拿來訓練或比較能障。
- **說明檔沒寫怎麼確認過渡態**，沒提到虛頻或 IRC。需要可靠的過渡態時，請自己驗證。
- **含矽的很少，和 tsfinder 同型的更少。** 701 筆裡，矽真的參與斷鍵或成鍵的有 299 筆。Si–C 和 O–H 換成 Si–O 和 C–H 的只有 4 筆（含逆反應）；從 Si–Cl 或 Si–N 換的一筆都沒有。
- **自己切訓練集和測試集時，要依 `_id` 分組。** 有 22,455 個編號出現 2 到 3 次，鍵級多半不同，不是單純的重複。主檔沒有附分割，作者的前處理程式是隨機切，同一個編號可能分到兩邊。
- **編號裡的 `B2F2`、`B3F3` 不是實際的斷鍵、成鍵數。** 有這種標記的 1,235,278 筆裡，只有 14% 和鍵級算出來的相同。要分類請用 `bmat_r` 和 `bmat_p`。
- **有 20,649 筆（1.2%）的連接方式沒有變**，只有鍵級改變。
- **有 12,542 筆的反應物或產物散得很開**，跨距超過 25 Å，最遠的座標到 257 Å。

以上數字都是直接從檔案數出來的；來源那張表取自原作者的說明。

## 檔案

| 路徑 | 內容 |
|---|---|
| `restore.py` | 還原程式 |
| `blocks/`、`layout.json`、`skeleton.xz` | 壓縮後的主檔；`blocks/` 只有第 0 到 11 塊，其餘在 part2 和 part3 |
| `silicon.h5` | 含矽的 701 筆 |
| `RitS/data/ts1x/processed/` | TSDiff/Grambow 基準的訓練、驗證、測試集（前處理後的 `.pt`），作者用來微調 |
| `RitS/data/Transition1x/wb97xd3/` | 上述基準的原始結構和反應式。資料夾名稱沿用作者的，但**內容不是 Transition1x** |
| `RitS/data/reactions/` | 25 個範例反應的輸入和參考結構 |
| `RitS/data/` 的其他檔案、`readme.txt` | 原作者的說明和校驗碼 |
| `SHA256SUMS` | 這個 repo 各檔案的 SHA-256，用 `sha256sum -c SHA256SUMS` 核對 |

- `.pt` 和 `feat_dict.pkl` 是 pickle 格式，開啟時可以執行程式碼。收錄前檢查過，裡面只有 PyTorch、PyTorch Geometric 和 RDKit 的資料型別。
- `RitS/data/SHA256SUMS` 是原作者的清單，也列了下面沒有收錄的檔案，核對時會顯示找不到。

## 沒有收錄

這些不是訓練資料，需要時請到 [KiltHub](https://doi.org/10.1184/R1/35166532.v1) 下載：

- 三個模型權重：`rits.ckpt`（364 MB）、`rits_finetuned.ckpt`（364 MB）、`rits_tsdiff.ckpt`（291 MB）
- `selectivity/uma_results.tar.gz`（41 MB）：用 UMA 重算的選擇性結果

## 壓縮方式

鍵級只存有鍵的原子對。座標在原檔裡佔 64 位元，實際只有單精度或 8 位小數，先轉成整數，再依鍵結關係從鄰近原子預測位置，只存誤差，最後用 xz 壓縮。還原後每個位元都和原檔相同。

## 來源與授權

- **資料：** Nikitin, F.; Anstine, D. M.; Isayev, O. *RitS: Transition-State Dataset, Pretrained Models, and Reaction Pathway Data.* Carnegie Mellon University, 2026. https://doi.org/10.1184/R1/35166532.v1 。授權是 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)（見 `LICENSE`），使用時請註明原作者。這裡改了存放格式，另外抽出 `silicon.h5`，資料內容沒有改動。
- **論文：** Nikitin, F.; Anstine, D. M.; Isayev, O. *Right into the Saddle: Stereochemistry-Aware Generation of Molecular Transition States.* JACS Au (2026). https://doi.org/10.1021/jacsau.6c01298
- **其中的 RGD1：** Zhao, Q. 等人，*Comprehensive exploration of graphically defined reaction spaces.* Scientific Data 10, 145 (2023). https://doi.org/10.1038/s41597-023-02043-z
- **作者的程式碼：** https://github.com/isayevlab/RitS
