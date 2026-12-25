"""KIRISAME 13（キリサメ）— 雨の林道を走るラリーワゴンの設計データ（2巡目）。
使い方（このフォルダで実行）:
    python car.py "今回何を変えたか" "なぜ"    … 全部品を作り直して checkpoint を1つ残す
    python car.py                           … 引数なしだと最終保存（6面の画像・STEP・GLB・食い込み検査）
座標は mm。+X=前、+Y=左、+Z=上、地面 Z=0、原点はホイールベース中央の真下。
配置の決定（車軸・機関・変速機・客室の位置など）は carlay.py に、決めた理由は ENGINEERING.md にある"""
import sys, os, json, time, re
ROOT = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]/"kit")); sys.path.insert(0, ROOT)
import numpy as np, cadquery as cq, rallykit as K
from OCP.BOPAlgo import BOPAlgo_Options
BOPAlgo_Options.SetParallelMode_s(False)      # 他の2人も同じPCで動くので、ブール演算は並列にせず順番に実行する（結果が一定になり、失敗も出なくなる）
import carlay as A
import cardrv as D
import carrun as R
import carpanel as PL
import carint as I
import carext as E
import fit
FITTED = []                                                   # 最後の build() で切り欠いた部品と相手（fit.py）

# ---- 配色（CONCEPT.md の「配色と使う場所」）----
VIOLET, SILVER, LIME = "#5b2da0", "#c9ced6", "#c8ff2a"      # 主色すみれ / 差し色 銀 / 差し色 蛍光ライム
DARK, GRAPH, BLACK = "#26272b", "#3a3b40", "#141416"        # ダッシュ墨 / シート濃灰 / ゴム・黒
GLASS, STEEL, WHITE, LAMPC, RED = "#9fb6c8", "#8d9299", "#f2f3f5", "#fff3c0", "#c8102e"
COL = dict(VIOLET=VIOLET, SILVER=SILVER, LIME=LIME, DARK=DARK, GRAPH=GRAPH, BLACK=BLACK, GLASS=GLASS, STEEL=STEEL, WHITE=WHITE, LAMPC=LAMPC, RED=RED)
EYE = A.EYE                                                    # 運転者の目の位置（左ハンドル）

# 作る機能の一覧。設計を少しずつ足して checkpoint を残すためにある（最終版では ALL の全部）
ALL = ["chassis", "wheels", "suspension", "panels", "liner", "seats", "harness", "cage", "dash", "steering", "pedals", "levers", "switches",
       "codriver", "mirrors", "door_trims", "electronics", "lights", "aero", "livery", "finish"]
FEATURES = ALL


def build(notch=True, brep_dir=None):
    """全部品を作る。notch=True のときは最後に fit.apply（切り欠きの一覧）を1回だけ適用する。
    切り欠きは、部品をいったん BREP ファイルに保存して8つのプロセスで引く（どの入口でも同じ経路。
    メモリ上の形のまま1プロセスで引くと、外板の後ろ側の固体などで結果が共通部分と合わずに引けないことがあった）"""
    P = []                                                   # 部品リスト
    on = lambda n: n in FEATURES
    if on("chassis"): D.chassis(K, COL, P); D.drive(K, COL, P)   # 床・骨格（工程1）と駆動系
    if on("chassis"): D.spare(K, COL, P)                             # スペアタイヤ（工程1）
    for n, x, sd in (("FL", A.AF, 1), ("FR", A.AF, -1), ("RL", A.AR, 1), ("RR", A.AR, -1)):
        if on("wheels"): R.wheel_parts(K, COL, P, x, sd, n)                # 溝付きタイヤ・リム・ブレーキ
    if on("suspension"): R.suspension(K, COL, P)              # サスペンション・ステアリングラック（工程2）
    if on("panels"): PL.panels(K, COL, P)                    # 貝殻から切り出した外板パネル（工程4）
    if any(on(n) for n in I.GROUPS): I.all_parts(K, COL, P, [n for n in I.GROUPS if on(n)])   # 内装（工程3）
    for n, fn in E.GROUPS.items():
        if on(n): fn(K, COL, P)                              # 灯火・空力（工程5）、ライバリー・仕上げ（工程6）
    global FITTED; FITTED = fit.apply(P, workers=8, brep_dir=brep_dir) if notch else []      # 全部品ができてから、切り欠く側を相手の形で挖る（3巡目）
    return P


def clashes(parts):
    """食い込み検査（3種類。1・2巡目からある）。3つとも空のリストなら食い込みなし。
    3巡目からは全部品の総当たり（clash_all.py）の結果から同じ組を選び出して返す（同じ積の計算なので2度測らない）。
    この3種類に当たる組は許可一覧の対象外で、許可した接触も含めて空であることが要件"""
    import clash_all
    pr, hit, timing, _ = clash_all.sweep(parts, 8)
    return clash_all.legacy(parts, hit)


if __name__ == "__main__":
    note = sys.argv[1] if len(sys.argv) > 1 else "最終保存"
    why = sys.argv[2] if len(sys.argv) > 2 else ""
    final = len(sys.argv) == 1
    t = time.time(); tmp = None
    if final:
        # 最終保存: 部品を作り、切り欠き（fit.py）を8つのプロセスに分けて適用する。部品は BREP ファイルに保存して渡し、
        # そのあとの総当たりも同じファイルで測る（保存と読み込みは1回だけ）
        import tempfile
        tmp = tempfile.mkdtemp(prefix="kirisame_final_")
    for attempt in (1, 2):                                                # ごくまれにブール演算が空を返すことがあるので、1回だけ作り直す
        try:
            parts = build(notch=True, brep_dir=tmp)                      # checkpoint を1つ残すときも、切り欠きは最終保存と同じ経路で行う
            break
        except Exception as e:
            import shutil; shutil.rmtree(tmp, ignore_errors=True)
            if attempt == 2: raise
            K.log(ROOT, "problem", f"部品を作っている途中でブール演算が1回失敗した（{type(e).__name__}）。最初から作り直す。")
            if final: tmp = tempfile.mkdtemp(prefix="kirisame_final_")
    print(f"{len(parts)} 部品を作った（切り欠き {len(FITTED)} 件） {time.time() - t:.1f}s", flush=True)
    if final:
        # 3巡目: 全部品の総当たり（clash_all.final）。許可一覧（allow.py）に当たる組以外に 500 mm3 を超える重なりがなく、エラーもなく、
        # 従来の3種類の食い込み検査も空で、内張りの光線・上限0 の検査も通るときだけ保存する（不合格なら RESULT FAIL で終わり、checkpoint は増えない）。
        # 検査は checkpoint の前に実行する（checkpoint が各部品を三角形に分けたあとにすると、共通部分の計算が異常に遅くなるため）
        import clash_all
        ok, A, V, E, c = clash_all.final(parts, brep_dir=tmp, notched=FITTED)
        if not ok:
            K.log(ROOT, "problem", f"最終保存の前の検査で不合格（総当たりの違反 {len(V)}・エラー {len(E)}）。checkpoint は作らなかった。")
            print("RESULT FAIL"); sys.exit(1)
        print("RESULT PASS", flush=True)
    if final: print(f"部品を作って検査するまで {time.time() - t:.0f} 秒（切り欠き {len(FITTED)} 件、取り除いた切りくず {len(fit.DROPPED)} 件、引けなかった {len(fit.FAILED)} 件）", flush=True)
    K.checkpoint(ROOT, parts, note, eye=EYE, final=final, why=why)
    if final:
        clash_all.stamp(sorted((d.name for d in os.scandir(os.path.join(ROOT, "checkpoints")) if d.is_dir() and d.name.isdigit()), key=int)[-1])
        import shutil; shutil.rmtree(tmp, ignore_errors=True)
