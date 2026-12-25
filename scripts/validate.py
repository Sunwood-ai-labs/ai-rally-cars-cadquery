"""コード・設計の記録・デモのデータがそろっているかを、標準ライブラリだけで調べる"""
import ast, json, re, struct, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARS = {"kagari86": 480, "hitokobu41": 606, "kirisame13": 491}
bad = []


def check(ok, text):
    print(("OK  " if ok else "NG  ") + text)
    if not ok:
        bad.append(text)


files = [p for p in ROOT.rglob("*") if p.is_file() and not {".git", ".venv", "checkpoints", "__pycache__"} & set(p.parts)]
sources = [p for p in files if p.suffix == ".py"]
for p in sources:
    ast.parse(p.read_text(encoding="utf-8"), str(p))
check(True, f"Python の構文 {len(sources)} ファイル")

private = re.compile(r"[A-Z]:[/\\]Prj|/d/Prj|[A-Z]:[/\\]Users|AIza[0-9A-Za-z_-]{30}", re.I)
hits = [p.relative_to(ROOT).as_posix() for p in files
        if p.suffix in {".py", ".sh", ".md", ".json", ".jsonl", ".js", ".html", ".toml", ".yml"} and p.name != "validate.py" and private.search(p.read_text(encoding="utf-8"))]
check(not hits, f"特定のPCのパスや鍵が残っていない {hits}")

for car, count in CARS.items():
    d = ROOT / "cars" / car
    check(all((d / f).is_file() for f in ("car.py", "CONCEPT.md", "ENGINEERING.md", "REVIEW.md", "README.md", "worklog.jsonl")), f"{car}: コードと設計の記録")
    check(json.loads((d / "engineering_check.json").read_text(encoding="utf-8"))["ok"], f"{car}: 数字の検査の記録が合格")
    check(json.loads((d / "verify.json").read_text(encoding="utf-8"))["parts"] == count, f"{car}: 記録の部品数 {count}")
    glb = (ROOT / "docs/data" / f"{car}.glb").read_bytes()
    nodes = {n.get("name") for n in json.loads(glb[20:20 + struct.unpack("<I", glb[12:16])[0]])["nodes"]}
    data = json.loads((ROOT / "docs/data" / f"{car}.json").read_text(encoding="utf-8"))
    names = {p[0] for p in data["parts"]}
    check(len(data["parts"]) == count and names <= nodes, f"{car}: デモの3Dモデルに全 {count} 部品がある")
    check(data["revisions"][-1][1] == count, f"{car}: 途中の版 {len(data['revisions'])} 件、最後の版が完成形")
    check((ROOT / "docs/media" / f"{car}-making.mp4").stat().st_size < 50e6, f"{car}: デモの動画")

sys.exit(f"{len(bad)} 件の不備" if bad else 0)
