"""Validate a Gemma 4 Developer Agent submission archive."""

from __future__ import annotations

import argparse
import posixpath
import stat
import zipfile
from pathlib import Path, PurePosixPath

import yaml


ALLOWED_MODELS = {
    "gemma-4-31b-it-qat-w4a16-ct",
    "gemma-4-12b-it-qat-w4a16-ct",
    "gemma-4-e4b-it-qat-w4a16-ct",
    "gemma-4-e2b-it-qat-w4a16-ct",
}


class IncludeLoader(yaml.SafeLoader):
    pass


class IncludeReference(str):
    pass


IncludeLoader.add_constructor(
    "!include", lambda loader, node: IncludeReference(loader.construct_scalar(node))
)


def check_includes(value, filename: str, files: set[str]) -> None:
    if isinstance(value, IncludeReference):
        if not value or "\\" in value or PurePosixPath(value).is_absolute():
            raise ValueError(f"Unsafe include in {filename}: {value}")
        target = posixpath.normpath(str(PurePosixPath(filename).parent / value))
        if target == ".." or target.startswith("../"):
            raise ValueError(f"Include escapes archive in {filename}: {value}")
        if target not in files:
            raise ValueError(f"Missing include in {filename}: {value}")
    elif isinstance(value, dict):
        for child in value.values():
            check_includes(child, filename, files)
    elif isinstance(value, list):
        for child in value:
            check_includes(child, filename, files)


def validate(path: Path) -> None:
    if not path.is_file():
        raise ValueError(f"Archive not found: {path}")
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        names = [info.filename for info in infos]
        files = {info.filename for info in infos if not info.is_dir()}
        if "agent.yaml" not in files:
            raise ValueError("agent.yaml must be at archive root")
        if len(names) != len(set(names)):
            raise ValueError("Duplicate archive paths")

        for info in infos:
            name = PurePosixPath(info.filename)
            if name.is_absolute() or ".." in name.parts or "\\" in info.filename:
                raise ValueError(f"Unsafe archive path: {info.filename}")
            mode = info.external_attr >> 16
            if stat.S_ISLNK(mode):
                raise ValueError(f"Symlink is not allowed: {info.filename}")

        root = yaml.load(archive.read("agent.yaml"), Loader=IncludeLoader)
        if not isinstance(root, dict):
            raise ValueError("agent.yaml must contain a mapping")
        if root.get("model") not in ALLOWED_MODELS:
            raise ValueError(f"Unsupported model: {root.get('model')}")
        if not root.get("instruction") or not root.get("tools"):
            raise ValueError("agent.yaml must define instruction and tools")

        for filename in files:
            if Path(filename).suffix in {".yaml", ".yml"}:
                value = yaml.load(archive.read(filename), Loader=IncludeLoader)
                check_includes(value, filename, files)

    print(f"validated {path}: {len(files)} files, {path.stat().st_size} bytes")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    validate(args.archive)


if __name__ == "__main__":
    main()
