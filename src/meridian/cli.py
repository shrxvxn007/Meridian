"""Command-line entry points for the public-data Meridian research pipeline."""

import argparse
from collections.abc import Sequence
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter
import yaml

from meridian.config import Config, load_config
from meridian.data import analysis
from meridian.data.build import build
from meridian.data.cache import exclusive, fetch, read_manifest, write_json
from meridian.report.build import report


DEPENDENCIES = {
    "build": (),
    "taylor": ("build",),
    "path": ("taylor",),
    "curves": ("build",),
    "backtest": ("path", "curves"),
    "events": ("build",),
    "report": ("backtest", "events"),
}
MODELS = {
    "taylor": analysis.taylor,
    "path": analysis.path,
    "curves": analysis.curves,
    "backtest": analysis.backtests,
    "events": analysis.events,
}


def run(cfg: Config, command: str, refresh: bool = False) -> Path | None:
    """Rebuild a requested stage and use verified, completed prerequisites when available."""
    started = perf_counter()
    times = {}
    processed = cfg.root / "data/processed"
    statefile = processed / "stage_state.json"
    with exclusive(cfg.root / "data/.pipeline.lock"):
        full = command == "all"
        paths = None
        if full or command == "fetch":
            t = perf_counter()
            paths = fetch(cfg, refresh)
            times["fetch"] = perf_counter() - t
            print(f"fetch   {len(paths)} verified inputs in {times['fetch']:.2f}s", flush=True)
            if command == "fetch":
                return None
        state = json.loads(statefile.read_text()) if statefile.exists() else {}
        settings = yaml.safe_load(cfg.source_file.read_text())
        complete = set()
        result = None

        def signature(stage: str) -> str:
            groups = {
                "build": ("macro", "sources"),
                "taylor": ("macro",),
                "path": ("macro", "curves"),
                "curves": ("curves",),
                "backtest": ("rv", "seed", "train_end"),
                "events": ("events", "macro"),
                "report": (),
            }
            material = {k: settings[k] for k in groups[stage]}
            material.update(start=str(cfg.start), end=str(cfg.end))
            material["dependencies"] = {
                k: state.get(k, {}).get("completed") for k in DEPENDENCIES[stage]
            }
            if stage == "build":
                material["manifest"] = {
                    k: v["sha256"] for k, v in read_manifest(cfg.root / "data/raw").items()
                }
                material["members"] = (cfg.config_dir / "mpc_members.yaml").read_text()
            return hashlib.sha256(json.dumps(material, sort_keys=True, default=str).encode()).hexdigest()

        def execute(stage: str) -> None:
            nonlocal paths, result
            if stage in complete:
                return
            for prior in DEPENDENCIES[stage]:
                execute(prior)
            entry = state.get(stage, {})
            if (
                not full
                and stage != command
                and entry.get("inputs") == signature(stage)
                and all((processed / name).exists() for name in entry.get("tables", []))
            ):
                complete.add(stage)
                return
            state.pop(stage, None)
            write_json(statefile, state)
            files = {p.name: p.stat().st_mtime_ns for p in processed.glob("*.parquet")}
            t = perf_counter()
            if stage == "build":
                build(cfg, paths)
            elif stage == "report":
                result = report(cfg, times if full else None, started if full else None)
            else:
                MODELS[stage](cfg)
            times[stage] = perf_counter() - t
            updated = [
                p.name for p in processed.glob("*.parquet") if files.get(p.name) != p.stat().st_mtime_ns
            ]
            state[stage] = {
                "inputs": signature(stage),
                "completed": datetime.now(timezone.utc).isoformat(),
                "tables": updated,
            }
            write_json(statefile, state)
            print(f"{stage:<9}{times[stage]:.2f}s", flush=True)
            complete.add(stage)

        if full:
            for stage in DEPENDENCIES:
                execute(stage)
        else:
            execute(command)
        if result:
            print(result)
        return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="meridian", description="Monetary policy, curves and relative-value research."
    )

    def options(p: argparse.ArgumentParser) -> None:
        p.add_argument(
            "--root",
            type=Path,
            default=argparse.SUPPRESS,
            help="Research project directory (default: current directory)",
        )
        p.add_argument("--config", type=Path, default=argparse.SUPPRESS, help="YAML settings file")

    options(parser)
    subs = parser.add_subparsers(required=True, dest="command")
    for name in ["fetch", *DEPENDENCIES, "all"]:
        p = subs.add_parser(name)
        options(p)
        if name in ("fetch", "all"):
            p.add_argument(
                "--refresh", action="store_true", help="Retrieve new versions of the public sources"
            )
    args = parser.parse_args(argv)
    try:
        config = load_config(getattr(args, "config", None), getattr(args, "root", None))
        run(config, args.command, getattr(args, "refresh", False))
    except (ValueError, OSError, KeyError) as exc:
        print(f"meridian: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
