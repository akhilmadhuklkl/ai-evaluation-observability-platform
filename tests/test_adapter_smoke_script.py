from scripts.smoke_adapter import main


def test_smoke_script_is_importable() -> None:
    assert callable(main)
