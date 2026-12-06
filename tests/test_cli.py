import os

from cli import expand_inputs, main


def test_expand_folder_and_wildcard(tmp_path):
    for name in ["a.png", "b.JPG", "notes.txt"]:
        (tmp_path / name).write_bytes(b"x")
    folder = expand_inputs([str(tmp_path)])
    assert [os.path.basename(p) for p in folder] == ["a.png", "b.JPG"]
    # Windows cmd.exe passes wildcards through unexpanded
    wild = expand_inputs([str(tmp_path / "*.png")])
    assert [os.path.basename(p) for p in wild] == ["a.png"]
    missing = str(tmp_path / "*.gif")
    assert expand_inputs([missing]) == [missing]


def test_exit_codes_rules_only(capsys):
    assert main(["--rules-only", "--text", "Fresh bread daily."]) == 0
    assert main(["--rules-only", "--text", "Clinically proven formula."]) == 1
    assert main(["--rules-only", "--text", "Lose 10 kg in 7 days!"]) == 2
    assert main(["--rules-only", "missing-file.png"]) == 3
