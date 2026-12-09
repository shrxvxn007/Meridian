from dataclasses import replace

import pandas as pd
import pytest

from meridian import cli
from meridian.config import load_config, resource_path
from meridian.data.build import save


def test_installed_defaults_outside_project(tmp_path):
    cfg = load_config(root=tmp_path)
    assert cfg.root == tmp_path and cfg.macro.window == 120
    assert (cfg.config_dir / "mpc_members.yaml").is_file()
    assert resource_path(tmp_path, "docs/METHODS.md").is_file()
    override = tmp_path / "docs/METHODS.md"
    override.parent.mkdir()
    override.write_text("Local study methods")
    assert resource_path(tmp_path, "docs/METHODS.md") == override


def test_stage_reuse_and_retry(config, tmp_path, monkeypatch):
    cfg = replace(config, root=tmp_path)
    calls = []
    observations = pd.DataFrame({"rate_pct": [3.0]})

    def build(c, paths):
        calls.append("build")
        save(c, "input", observations)

    def events(c):
        calls.append("events")
        save(c, "output", observations)

    monkeypatch.setattr(cli, "build", build)
    monkeypatch.setitem(cli.MODELS, "events", events)
    cli.run(cfg, "events")
    cli.run(cfg, "events")
    assert calls == ["build", "events", "events"]
    (tmp_path / "data/processed/input.parquet").unlink()

    def interrupted(c):
        raise ValueError("interrupted fit")

    monkeypatch.setitem(cli.MODELS, "events", interrupted)
    with pytest.raises(ValueError, match="interrupted"):
        cli.run(cfg, "events")
    monkeypatch.setitem(cli.MODELS, "events", events)
    cli.run(cfg, "events")
    assert calls == ["build", "events", "events", "build", "events"]
