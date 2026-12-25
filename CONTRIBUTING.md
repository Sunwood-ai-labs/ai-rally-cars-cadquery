# Contributing

Issues and pull requests are welcome in English or Japanese.

Before opening a pull request, run the checks that CI runs. They need only Python 3.12:

```bash
python scripts/validate.py
python scripts/lint_readme_polish.py --repo . --require-demo
```

If you change a car, run its `car.py` and include before and after images. Do not commit `model.step`, `model.glb` or `checkpoints/`; they are published in releases.

To see the demo locally, run `python -m http.server 8000 --bind 127.0.0.1 --directory docs` and open `http://127.0.0.1:8000`.
