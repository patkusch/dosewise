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
