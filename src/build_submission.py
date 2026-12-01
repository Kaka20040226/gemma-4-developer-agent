"""Build a reproducible submission ZIP from a versioned agent bundle."""

import argparse
import zipfile
from pathlib import Path

from validate_submission import validate


ROOT = Path(__file__).resolve().parents[1]
VERSIONS = tuple(f"v{number}" for number in range(1, 11)) + ("starter_v1",)
NOISE = {".DS_Store", "__pycache__", ".ipynb_checkpoints"}


def build(version: str = "v6", output: Path | None = None, force: bool = False) -> Path:
    if version not in VERSIONS:
        raise ValueError(f"Unknown version: {version}")
    bundle = version if version == "starter_v1" else f"baseline_{version}"
    source = ROOT / "agent" / bundle
    output = Path(output) if output is not None else ROOT / "submissions" / bundle / "submission.zip"
    if output.exists() and not force:
        raise FileExistsError(f"Archive already exists: {output}; choose --output or --force")
    if not source.is_dir() or source.is_symlink():
        raise ValueError(f"Missing or linked bundle directory: {source}")

    files = []
    for path in sorted(source.rglob("*")):
        relative = path.relative_to(source)
        if path.is_symlink():
            raise ValueError(f"Symlink is not allowed: {relative}")
        if any(part in NOISE for part in relative.parts) or path.is_dir():
            continue
        allowed = relative.as_posix() in {"agent.yaml", "eval_config.yaml"}
        allowed |= relative.parts[0] == "prompts" and path.suffix == ".md"
        allowed |= relative.parts[0] in {"configs", "sub_agents"} and path.suffix in {".yaml", ".yml"}
        if not path.is_file() or not allowed:
            raise ValueError(f"Unexpected bundle file: {relative}")
        files.append((relative.as_posix(), path))

    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w" if force else "x") as archive:
        for name, path in files:
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes())
    validate(output)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", choices=VERSIONS, default="v6")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--force", action="store_true", help="Overwrite an existing output archive")
    args = parser.parse_args()
    try:
        build(args.version, args.output, args.force)
    except (ValueError, FileExistsError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
