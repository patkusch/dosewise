"""Catalogs, baselines and settings with something odd in them: each gets a plain message, not a Python error."""
import json

from dosewise.cli import main


def run(tmp_path, capsys, catalog, baseline, *args):
    (tmp_path / "c.json").write_text(json.dumps(catalog))
    (tmp_path / "b.json").write_text(json.dumps(baseline))
    try:
        code = main(["--catalog", str(tmp_path / "c.json"), "--baseline", str(tmp_path / "b.json"), *args])
    except SystemExit as e:
        code = e.code
    out, err = capsys.readouterr()
    return code, out, err


def table(tid, schema, **more):
    return {"id": tid, "schema": schema, **more}


SIMPLE = ({"assets": [table("a", {"x": "int"})], "edges": []}, {"a": {"x": "int", "y": "int"}})

def test_a_table_with_no_columns_before_is_scored(tmp_path, capsys):
    code, out, err = run(tmp_path, capsys, {"assets": [table("a", {"x": "int"})], "edges": []}, {"a": {}})
    assert code == 0, err
    assert "column_added" in out or "column added" in out

def test_usage_that_is_not_a_number_is_refused(tmp_path, capsys):
    cat = {"assets": [table("a", {"x": "int"}, usage={"queries_30d": "lots"})], "edges": []}
    code, _, err = run(tmp_path, capsys, cat, {"a": {"x": "int"}})
    assert code == 2
    assert "a: queries_30d must be a number" in err

def test_a_baseline_entry_that_is_not_a_column_map_is_refused(tmp_path, capsys):
    code, _, err = run(tmp_path, capsys, {"assets": [table("a", {"x": "int"})], "edges": []}, {"a": ["x", "y"]})
    assert code == 2
    assert "the baseline for a must be a map of column name to type" in err

def test_a_setting_that_is_not_a_number_is_refused(tmp_path, capsys):
    (tmp_path / "cfg.json").write_text(json.dumps({"hop_decay": "half"}))
    code, _, err = run(tmp_path, capsys, *SIMPLE, "--config", str(tmp_path / "cfg.json"))
    assert code == 2
    assert "hop_decay must be a number" in err

def test_a_sensitivity_that_is_not_a_number_is_named(tmp_path, capsys):
    cat = {"assets": [table("a", {"x": "int"}), table("b", {"x": "int"}, sensitivity="high")], "edges": [{"from": "a", "to": "b"}]}
    code, _, err = run(tmp_path, capsys, cat, {"a": {"x": "int", "y": "int"}})
    assert code == 2
    assert "b: sensitivity must be a number" in err

def test_an_empty_only_is_refused(tmp_path, capsys):
    code, _, err = run(tmp_path, capsys, *SIMPLE, "--only", " , ")
    assert code == 2
    assert "--only needs at least one band" in err

def test_a_report_into_a_missing_folder_gets_a_plain_message(tmp_path, capsys):
    for option in ("--json", "--html", "--csv", "--write-baseline"):
        code, _, err = run(tmp_path, capsys, *SIMPLE, option, str(tmp_path / "no" / "such" / "file"))
        assert code == 2, option
        assert "dosewise: could not write" in err, option

def test_a_catalog_that_is_not_an_object_with_assets_is_refused(tmp_path, capsys):
    for catalog in ([], {"edges": []}, {"assets": {}}):
        code, _, err = run(tmp_path, capsys, catalog, {})
        assert code == 2, catalog
        assert "the catalog must be an object with a list of assets" in err

def test_a_since_file_that_is_not_an_earlier_result_is_refused(tmp_path, capsys):
    (tmp_path / "old.json").write_text(json.dumps({"a": 1}))
    code, _, err = run(tmp_path, capsys, *SIMPLE, "--since", str(tmp_path / "old.json"))
    assert code == 2
    assert "is not an earlier --json result" in err

def test_a_min_risk_that_is_not_a_real_number_is_refused(tmp_path, capsys):
    for value in ("nan", "inf"):
        code, _, err = run(tmp_path, capsys, *SIMPLE, "--min-risk", value)
        assert code == 2, value
        assert "--min-risk must be an ordinary number" in err
