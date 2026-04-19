from psd_tools_app.main import main


def test_main_smoke_test_mode_exits_successfully(capsys) -> None:
    assert main(["--smoke-test"]) == 0
    assert "smoke test ok" in capsys.readouterr().out
