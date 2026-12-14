from sec_env_drift import compare
from sec_env_drift.cli import main


def test_drift(tmp_path):
    (tmp_path / ".env.example").write_text("HOST=\nPORT=\nUNUSED=\n")
    src = tmp_path / "src"
    src.mkdir()
    (src / "app.py").write_text("import os\nx = os.getenv('HOST')\ny = os.environ['TOKEN']\n")
    report = compare(tmp_path / ".env.example", src)
    assert report.undocumented_references == ("TOKEN",)
    assert "UNUSED" in report.unused_documented
    assert not report.ok


def test_runtime_missing(tmp_path):
    (tmp_path / ".env.example").write_text("HOST=\nPORT=\n")
    src = tmp_path / "src"
    src.mkdir()
    (src / "app.py").write_text("import os\nos.getenv('HOST')\n")
    report = compare(tmp_path / ".env.example", src, runtime={"HOST": "x"})
    assert report.missing_at_runtime == ("PORT",)


def test_cli(tmp_path, capsys):
    (tmp_path / ".env.example").write_text("HOST=\n")
    src = tmp_path / "src"
    src.mkdir()
    (src / "app.py").write_text("import os\nos.getenv('HOST')\n")
    assert (
        main(
            [
                "--example",
                str(tmp_path / ".env.example"),
                "--source-dir",
                str(src),
                "--format",
                "json",
            ]
        )
        == 0
    )
    assert '"ok": true' in capsys.readouterr().out
