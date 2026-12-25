"""jobs.py CAR : 映像の全場面を、約85コマずつの描画の仕事に分けて並べる（render.sh が読む）"""
import sys, cars
from importlib import import_module

film = import_module("one_" + sys.argv[1])
shared = dict(cars.SEG)
seconds = {**shared, **{b[0]: b[2] for b in film.B}, "rethink": 9.5, "eng": 5.6}
for scene in film.ORDER:
    frames = round(seconds[scene] * 30)
    kind = "scene" if scene in shared or scene == "eng" else "story" if scene == "rethink" else "one"
    n = max(1, round(frames / 85))
    for q in range(n):
        print(kind, scene, frames * q // n, frames * (q + 1) // n - 1)
