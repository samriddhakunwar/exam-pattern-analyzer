"""Checks for subject names and the pipeline command line."""
import pytest

import run_pipeline
from src import config


@pytest.mark.parametrize("bad", ["", "../secrets", "a/b", "C:\\x", "My Subject"])
def test_bad_subject_rejected(bad):
    with pytest.raises(ValueError):
        config.raw_dir(bad)


def test_missing_subject_folder_exits(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "RAW_DIR", tmp_path)
    with pytest.raises(SystemExit):
        run_pipeline.main(["extract", "--subject", "nope"])


def test_all_runs_steps_in_order(monkeypatch, tmp_path):
    (tmp_path / "demo").mkdir()
    monkeypatch.setattr(config, "RAW_DIR", tmp_path)
    calls = []
    for module in run_pipeline.STEPS.values():
        monkeypatch.setattr(f"{module}.run", lambda subject, m=module: calls.append(m))
    assert run_pipeline.main(["all", "--subject", "demo"]) == 0
    assert calls == ["src.extract", "src.parse", "src.mapping", "src.features", "src.backtest",
                     "src.predict", "src.export"]
