"""Functional tests for the onboard-dataset scripts on a synthetic bundle.

Run (CI form, see .github/workflows/ci.yml)::

    uv run --prerelease=allow --with "clio-agent @ git+https://github.com/iowarp/clio-agent@develop" \\
        --with "numpy>=1.24" --with pytest pytest plugins/data-onboarding/tests
"""

from __future__ import annotations

import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from onboarding_fixtures import FLOAT_MAX, load_script, tree_hash

SCRIPTS = "skills/onboard-dataset/scripts"
inventory = load_script(f"{SCRIPTS}/inventory.py", "onboarding_inventory")
audit_columns = load_script(f"{SCRIPTS}/audit_columns.py", "onboarding_audit_columns")
join_keys = load_script(f"{SCRIPTS}/join_keys.py", "onboarding_join_keys")
flag_check = load_script(f"{SCRIPTS}/flag_check.py", "onboarding_flag_check")
card = load_script(f"{SCRIPTS}/card.py", "onboarding_card")


def test_inventory_compares_declared_counts_and_finds_twins(bundle: Path) -> None:
    report = inventory.inventory(bundle)

    manifest = report["manifest"]
    assert manifest["identity"]["export_version"] == 6
    statuses = {c["path"]: c["status"] for c in manifest["declared_counts"]}
    assert statuses == {
        "cam/cam-features.parquet": "match",
        "cam/cam-design.parquet": "match",
        "spec/spec-signatures.parquet": "mismatch",
    }
    tables = {t["path"]: t for t in report["tables"]}
    assert tables["cam/cam-features.parquet"]["rows"] == 36
    assert tables["cam/cam-features.parquet"]["twins"] == ["cam/cam-features.csv"]
    assert "area_px" in tables["cam/cam-features.csv"]["header"]
    assert manifest["referenced_missing"] == []
    assert {d["path"] for d in report["docs"]} >= {
        "README.md",
        "docs/modalities/cam.md",
    }
    images = next(d for d in report["directories"] if d["path"] == "cam/cam-images")
    assert images["files"] == 60


def test_audit_finds_sentinel_ghosts_near_duplicates_and_twins(bundle: Path) -> None:
    features = audit_columns.audit(pq.read_table(bundle / "cam" / "cam-features.parquet"))
    f = features["findings"]
    sentinel = next(item for item in f["sentinel_columns"] if item["name"] == "score")
    assert sentinel["candidates"][0]["values"][0]["value"] == FLOAT_MAX
    assert "operator_note" in f["ghost_string_columns"]
    assert "experiment_id" in f["constant_columns"]
    assert "qc_flags" in f["list_like_columns"]

    signatures = audit_columns.audit(pq.read_table(bundle / "spec" / "spec-signatures.parquet"))
    s = signatures["findings"]
    assert set(s["all_empty_columns"]) == {"band_001_400p01nm", "band_002_401p16nm"}
    pairs = {(p["a"], p["b"]): p for p in s["near_duplicate_names"] if p["kind"] == "rounding"}
    assert ("band_001_400p00nm", "band_001_400p01nm") in pairs
    assert pairs[("band_001_400p00nm", "band_001_400p01nm")]["b_empty"] is True
    assert ("band_002_401p15nm", "band_002_401p16nm") in pairs
    # 400.01 vs 401.15 are real neighbouring bands, not a rounding twin
    assert ("band_001_400p01nm", "band_002_401p15nm") not in pairs

    design = audit_columns.audit(pq.read_table(bundle / "cam" / "cam-design.parquet"))
    assert ["treatment", "design_treatment"] in design["findings"]["identical_columns"]


def test_join_keys_reports_case_mismatch_and_component_keys(bundle: Path) -> None:
    a = pq.read_table(bundle / "cam" / "cam-features.parquet")
    b = pq.read_table(bundle / "spec" / "spec-signatures.parquet")

    report = join_keys.compare(a, b, ["sample_key"])

    assert report["overlap"]["shared_distinct_keys"] == 0
    assert any("letter case differs" in w for w in report["warnings"])
    assert any("low overlap" in w for w in report["warnings"])
    trials = {t["normalisation"]: t for t in report["normalisation_trials"]}
    assert trials["first 3 token(s) (casefolded)"]["shared_distinct"] == 36
    alternatives = [c["column"] for c in report["alternative_keys"]]
    assert {"plant_id", "round_id"} <= set(alternatives)

    composite = join_keys.compare(a, b, ["plant_id", "round_id"])
    assert composite["overlap"]["a_rows_matched"] == 36
    assert composite["warnings"] == []


def test_card_lifecycle(bundle: Path, tmp_path: Path) -> None:
    store = tmp_path / "workspace"
    before = tree_hash(bundle)
    created = card.init(bundle, store)
    assert created["ok"] is True
    directory = Path(created["dataset_dir"])
    assert directory.parent == (store / "datasets").resolve()
    assert directory.name == created["manifest_sha256"][:16]
    assert created["key_source"] == "manifest"
    text = (directory / "experiment-card.md").read_text(encoding="utf-8")
    meta = card.parse_frontmatter(text)
    assert not any(tag in text for tag in ("[stated]", "[checked]", "[inferred]"))
    assert str(bundle.resolve() / "manifest.json") in text
    assert "does not establish scientific correctness" in " ".join(text.split())
    assert meta["export_version"] == "6"
    assert meta["manifest_sha256"] == created["manifest_sha256"]
    assert meta["dataset_key"] == directory.name
    assert Path(meta["bundle_root"]) == bundle.resolve()
    for section in (
        "## Traps found",
        "## Open questions for data owners",
        "## Proposed lessons",
        "## Loader and views",
    ):
        assert section in text

    assert card.init(bundle, store)["ok"] is False  # never overwrite silently
    first = card.status(bundle, store)
    assert first["state"] == "current"
    assert first["manifest_match"] is True
    assert first["hashes"] == "not_recorded"
    assert first["dataset_dir"] == str(directory)

    views = directory / "views"
    views.mkdir()
    (directory / "loader.py").write_text("print('load')\n", encoding="utf-8")
    pq.write_table(pa.table({"unit_id": ["a"]}), views / "design.parquet")
    recorded = card.record(bundle, store)
    assert recorded["views"] == {"views/design.parquet": card._sha256(views / "design.parquet")}
    assert card.status(bundle, store)["hashes"] == "match"
    assert card.main(["verify", str(bundle), "--store", str(store)]) == 0

    pq.write_table(pa.table({"unit_id": ["b"]}), views / "design.parquet")
    drift = card.status(bundle, store)
    assert drift["hashes"] == "drift"
    assert drift["drifted"] == ["views/design.parquet"]
    assert card.main(["verify", str(bundle), "--store", str(store)]) == 1
    assert tree_hash(bundle) == before  # the export is never written
    assert not (bundle / ".clio").exists()

    manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
    manifest["generated_at"] = "later"
    (bundle / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    stale = card.status(bundle, store)
    assert stale["state"] == "stale"
    assert stale["card_exists"] is False
    assert stale["previous_cards"] == [str(directory / "experiment-card.md")]


def test_cli_entry_points_never_modify_inputs(
    bundle: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    before = tree_hash(bundle)
    out = tmp_path / "reports"
    features = str(bundle / "cam" / "cam-features.parquet")
    signatures = str(bundle / "spec" / "spec-signatures.parquet")

    assert inventory.main([str(bundle), "--out", str(out / "inv.json")]) == 0
    assert audit_columns.main([features, "--out", str(out / "cols.json")]) == 0
    assert audit_columns.main([signatures, "--sample", "5"]) == 0
    assert (
        join_keys.main(
            [
                features,
                signatures,
                "--key-column",
                "sample_key",
                "--out",
                str(out / "join.json"),
            ]
        )
        == 0
    )
    assert (
        flag_check.main(
            [
                features,
                "--flags",
                "qc_flags",
                "--signal",
                "area_px",
                "--out",
                str(out / "flags.json"),
            ]
        )
        == 0
    )

    assert tree_hash(bundle) == before
    printed = capsys.readouterr().out
    assert "SENTINEL candidate: score" in printed
    assert "UNIVERSAL flags" in printed
    for name in ("inv.json", "cols.json", "join.json", "flags.json"):
        json.loads((out / name).read_text(encoding="utf-8"))  # strict JSON
