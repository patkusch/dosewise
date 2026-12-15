from dosewise.cli import main

CATALOG = "data/catalog.json"
BASELINE = "data/baseline.json"


def run(capsys, *args):
    try:
        code = main(["--catalog", CATALOG, "--baseline", BASELINE, *args])
    except SystemExit as e:
        code = e.code
    out, err = capsys.readouterr()
    return code, out, err


def test_a_since_file_that_is_not_valid_json_is_a_plain_message(capsys, tmp_path):
    bad = tmp_path / "old.json"
    bad.write_text("{not json")
    code, _, err = run(capsys, "--since", str(bad))
    assert code == 2
    assert f"dosewise: {bad} is not valid JSON" in err


def test_top_must_be_at_least_one(capsys):
    for n in ("0", "-1"):
        code, out, err = run(capsys, "--top", n)
        assert code == 2 and out == ""
        assert "dosewise: --top must be 1 or more" in err


def test_only_reads_bands_in_any_case_and_with_spaces_and_refuses_unknown_ones(capsys):
    _, wanted, _ = run(capsys, "--only", "Act,Monitor")
    _, loose, _ = run(capsys, "--only", "act, monitor")
    assert loose == wanted
    code, out, err = run(capsys, "--only", "Acts")
    assert code == 2 and out == ""
    assert "dosewise: --only takes Act, Monitor or No Action, not Acts" in err
