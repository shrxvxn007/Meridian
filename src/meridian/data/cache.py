"""Checksum-verified downloads and imports. A manifest always points to complete files."""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
from zipfile import is_zipfile

import requests
from meridian.config import Config, Source


@contextmanager
def exclusive(path: Path) -> Iterator[None]:
    """Serialise local writers. The operating system releases the lock after a crash."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt

            if handle.tell() == 0:
                handle.write(b"0")
                handle.flush()
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle, fcntl.LOCK_EX)
            yield


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as tmp:
        tmp_path = Path(tmp.name)
        try:
            json.dump(value, tmp, indent=2)
            tmp.write("\n")
        except BaseException:
            tmp.close()
            tmp_path.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp_path, path)
    finally:
        tmp_path.unlink(missing_ok=True)


def read_manifest(raw: Path) -> dict:
    path = raw / "manifest.json"
    return json.loads(path.read_text()) if path.exists() else {}


def get(raw: Path, key: str, source: Source, refresh: bool = False) -> Path:
    group, name, url = source.group, source.filename, source.url
    folder = raw / group
    folder.mkdir(parents=True, exist_ok=True)
    with exclusive(raw / ".manifest.lock"):
        manifest = read_manifest(raw)
        prior = manifest.get(key, {})
        manual = folder / name
        # FRED may provide either a single combined CSV or a ZIP of CSVs.
        if key == "us_rates" and not manual.exists() and manual.with_suffix(".csv").exists():
            manual = manual.with_suffix(".csv")
        manual_hash = digest(manual) if manual.exists() else None
        changed_manual = (
            manual_hash is not None
            and prior.get(
                "manual_sha256", prior.get("sha256") if prior.get("method") == "manual" else None
            )
            != manual_hash
        )
        if not refresh and prior.get("url") == url and not changed_manual:
            path = raw / prior["file"]
            if path.is_file() and digest(path) == prior["sha256"]:
                return path
            if manual_hash != prior["sha256"] and path.is_file():
                raise ValueError(f"Checksum mismatch for {path}. Restore {manual} or refresh {url}")
        use_manual = manual.is_file() and (not refresh or changed_manual)
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as temp:
            tmp = Path(temp.name)
        try:
            if use_manual:
                shutil.copyfile(manual, tmp)
            else:
                try:
                    with requests.get(
                        url,
                        timeout=(10, 100),
                        stream=True,
                        headers={"User-Agent": "Meridian rates research/0.1"},
                    ) as response:
                        response.raise_for_status()
                        with tmp.open("wb") as stream:
                            for block in response.iter_content(262144):
                                stream.write(block)
                except requests.RequestException as exc:
                    raise OSError(
                        f"{url}\nPlace the official file at {manual} and rerun without --refresh."
                    ) from exc
            with tmp.open("rb") as stream:
                head = stream.read(200).strip().lower()
            csv_rates = key == "us_rates" and (b"observation_date," in head or head.startswith(b"date,"))
            if (
                not head
                or b"<html" in head
                or b"<!doctype html" in head
                or (name.endswith((".zip", ".xlsx")) and not csv_rates and not is_zipfile(tmp))
            ):
                raise ValueError(f"Invalid payload from {url}. Place the official file at {manual}.")
            now = datetime.now(timezone.utc)
            ext = ".csv" if csv_rates else Path(name).suffix
            stem = Path(name).stem
            checksum = digest(tmp)
            dest = folder / f"{stem}_{now:%Y%m%d}{ext}"
            if dest.exists() and digest(dest) != checksum:
                dest = folder / f"{stem}_{checksum[:12]}_{now:%Y%m%d}{ext}"
            os.replace(tmp, dest)
            manifest[key] = {
                "url": url,
                "file": str(dest.relative_to(raw)),
                "retrieved": now.isoformat(),
                "sha256": checksum,
                "method": "manual" if use_manual else "http",
                "manual_sha256": manual_hash,
            }
            write_json(raw / "manifest.json", manifest)
            return dest
        finally:
            tmp.unlink(missing_ok=True)


def fetch(cfg: Config, refresh: bool = False) -> dict[str, Path]:
    paths, errors = {}, []
    for key, source in cfg.sources.items():
        if key == "shadow" and cfg.macro.elb_handling != "shadow":
            continue
        try:
            paths[key] = get(cfg.root / "data/raw", key, source, refresh)
        except (OSError, ValueError) as exc:
            errors.append(f"{key}: {exc}")
    if errors:
        raise ValueError("\n".join(errors))
    return paths
