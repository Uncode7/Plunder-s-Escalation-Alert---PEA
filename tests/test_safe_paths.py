from pathlib import Path

import pytest

from app import safe_paths


def test_safe_temp_directory_requires_root_prefix_and_marker(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(safe_paths.tempfile, "gettempdir", lambda: str(tmp_path))
    target = safe_paths.create_app_temp_dir("pea_test_")
    assert target.parent == (tmp_path / "PEARL").resolve()
    safe_paths.safe_remove_app_temp_dir(target, "pea_test_")
    assert not target.exists()


def test_safe_temp_delete_rejects_unrelated_directory(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(safe_paths.tempfile, "gettempdir", lambda: str(tmp_path))
    unrelated = tmp_path / "documents"
    unrelated.mkdir()
    with pytest.raises(ValueError):
        safe_paths.safe_remove_app_temp_dir(unrelated, "pea_test_")
    assert unrelated.exists()
