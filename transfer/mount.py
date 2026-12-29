"""Kaggle extracts dataset archives on upload. Accept both mount formats."""
from pathlib import Path
import zipfile

class MountedPages:
    def __init__(self, root):
        self.root = root

    def read(self, name):
        return (self.root / name).read_bytes()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

def pages(folder):
    return MountedPages(folder) if Path(folder).is_dir() else zipfile.ZipFile(folder)

def locate(root):
    for m in Path(root).rglob("manifest.jsonl"):
        if m.parent.name == "openpss":
            return m.parent.parent
    return next(Path(root).rglob("pages.zip"))
