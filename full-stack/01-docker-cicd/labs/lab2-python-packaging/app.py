import os
import sys
from pathlib import Path

from fastapi import FastAPI

app = FastAPI(title="Lab 2 - Python Packaging Demo")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/")
def info() -> dict:
    models_dir = Path(os.getenv("MODELS_DIR", "/models"))
    model_files = sorted(p.name for p in models_dir.iterdir()) if models_dir.exists() else []
    return {
        "python_version": sys.version.split()[0],
        "mode": os.getenv("RUN_MODE", "immutable-image"),
        "app_file": str(Path(__file__).resolve()),
        "models_mounted": model_files,
        "tip": "如果使用 env-mount 模式，直接改本文件文字即可热更新生效！",
    }
