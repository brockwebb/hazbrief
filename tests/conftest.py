"""Suite-wide settings: upstream calls replay recorded exchanges (DN-005 section 2).

HAZBRIEF_HTTP_MODE is set before any test imports `hazbrief.config`, whose settings are
read once at import. An exported HAZBRIEF_HTTP_MODE still wins, so a deliberate live run
is possible; nothing in the suite needs one.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
import yaml

os.environ.setdefault("HAZBRIEF_HTTP_MODE", "replay")

#: A private build tool's model registry and lock, beside this checkout where it exists.
SELDON_MODELS = Path(__file__).resolve().parents[2] / "seldon" / "models"


@pytest.fixture(scope="session", autouse=True)
def _isolated_seldon_models_home(tmp_path_factory):
    """HB-33: every test, and every subprocess it starts with this environment, reads a
    temporary copy of the private build tool's model registry and lock, so no test
    changes the real ones. Where the tool is absent (a public checkout, CI), nothing is
    set."""
    registry = SELDON_MODELS / "registry.yaml"
    if not registry.is_file() or "SELDON_MODELS_HOME" in os.environ:
        yield
        return
    root = tmp_path_factory.mktemp("seldon_models")
    home = root / "models"
    home.mkdir()
    reg = yaml.safe_load(registry.read_text(encoding="utf-8"))
    reg["refresh"].update(
        auto_on_register=False,
        auto_on_dispatch=False,
        holders=[],
        holds_dir=str(root / "model-holds"),
    )
    (home / "registry.yaml").write_text(
        yaml.safe_dump(reg, sort_keys=False), encoding="utf-8"
    )
    lock = SELDON_MODELS / "models.lock.yaml"
    if lock.is_file():
        (home / lock.name).write_bytes(lock.read_bytes())
    os.environ["SELDON_MODELS_HOME"] = str(home)
    try:
        yield
    finally:
        del os.environ["SELDON_MODELS_HOME"]


#: The value a replay run holds where no Census key resolves.
REPLAY_CENSUS_KEY = "replay-placeholder"


@pytest.fixture(scope="session", autouse=True)
def _replay_census_key():
    """HB-78: replay needs no real Census key, but the Census-backed code refuses to run
    without one, exactly as live (`census.api_key`, DN-003 section 1); the recorded urls
    carry none (`utils.SECRET_QUERY_PARAMS`). A machine with a key (environment,
    `.env`, shared settings file) keeps it, so a local run is unchanged; a CI runner,
    which has none, gets the placeholder. A live
    run with no key is left to fail on the missing key, never to send a placeholder
    upstream. Session scope, because module fixtures build their brief before any
    function fixture runs; a test that
    blanks the key with its own monkeypatch gets the placeholder back when it ends."""
    from hazbrief.config import settings

    with pytest.MonkeyPatch.context() as mp:
        if settings.hazbrief_http_mode == "replay" and not settings.census_api_key:
            mp.setattr(settings, "census_api_key", REPLAY_CENSUS_KEY)
        yield


@pytest.fixture(autouse=True)
def _isolated_spend_ledger(tmp_path, monkeypatch):
    """HB-64: a script that keeps a record of its model calls writes it to a temporary
    file under every test. A test that sets its own path in a child's environment keeps
    it."""
    monkeypatch.setenv("SQUIDDY_SPEND_LEDGER", str(tmp_path / "spend_ledger.jsonl"))


#: HB-194: the mark a serial second run of the suite selects.
LOAD_SENSITIVE = "load_sensitive"


def _requires_mark(markexpr: str, mark: str) -> bool:
    """Whether every test `-m markexpr` selects must carry `mark`: the expression is a
    plain conjunction (no `or`, no parentheses) with `mark` as one of its terms. Any
    other expression answers False, so its run collects every module."""
    if not markexpr or "(" in markexpr or " or " in f" {markexpr} ":
        return False
    return mark in (t.strip() for t in markexpr.split(" and "))


def pytest_ignore_collect(collection_path, config):
    """HB-194: a run that selects only `load_sensitive` tests does not collect a test
    module that never names the mark: it holds no test the run could select."""
    if collection_path.suffix != ".py" or not collection_path.name.startswith("test_"):
        return None
    if not _requires_mark(config.getoption("markexpr") or "", LOAD_SENSITIVE):
        return None
    text = collection_path.read_text(encoding="utf-8")
    return True if f"pytest.mark.{LOAD_SENSITIVE}" not in text else None


# HB-164: a parallel run keeps its `deselected` count (tests/xdist_deselected.py).
from tests.xdist_deselected import pytest_deselected, pytest_testnodedown  # noqa: E402,F401
