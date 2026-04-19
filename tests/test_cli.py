from psd_tools_app.cli import build_parser


def test_cli_parser_accepts_psd_and_output_paths() -> None:
    args = build_parser().parse_args(["fixtures/1.psd", "export.zip"])

    assert args.psd.name == "1.psd"
    assert args.output.name == "export.zip"
