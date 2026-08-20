from pathlib import Path

from app.update_manager import (
    GITHUB_RELEASES_URL,
    extract_release_highlights,
    is_newer_version,
    parse_release_tag,
    preferred_local_executable,
    select_latest_stable_release,
)

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_version_and_network_identity_are_060():
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_stable_updater_only_accepts_exact_v_semver_tags():
    assert parse_release_tag("v0.6.0") == (0, 6, 0)
    assert parse_release_tag("PEARL_0.5.3") is None
    assert parse_release_tag("PEA_v0.5.3") is None
    assert parse_release_tag("v0.6.1-beta.1") is None


def test_release_selection_ignores_historical_tags_drafts_and_prereleases():
    releases = [
        {"tag_name": "PEARL_9.9.9", "html_url": "https://github.com/a/b/releases/tag/x"},
        {"tag_name": "v0.6.1", "html_url": "https://github.com/a/b/releases/tag/v0.6.1", "prerelease": True},
        {"tag_name": "v0.6.2", "html_url": "https://github.com/a/b/releases/tag/v0.6.2", "draft": True},
        {"tag_name": "v0.6.0", "html_url": "https://github.com/a/b/releases/tag/v0.6.0"},
        {"tag_name": "v0.8.0", "html_url": "https://github.com/a/b/releases/tag/v0.8.0"},
    ]
    latest = select_latest_stable_release(releases)
    assert latest is not None
    assert latest.version == "0.8.0"
    assert latest.tag == "v0.8.0"


def test_version_comparison_is_numeric_not_lexical():
    assert is_newer_version("0.10.0", "0.9.9")
    assert not is_newer_version("0.6.0", "0.6.0")
    assert not is_newer_version("0.5.9", "0.6.0")


def test_local_handoff_only_selects_existing_newer_exe(tmp_path: Path):
    current = tmp_path / "old" / "PEARL.exe"
    current.parent.mkdir()
    current.write_bytes(b"old")
    newer = tmp_path / "new" / "PEARL.exe"
    newer.parent.mkdir()
    newer.write_bytes(b"new")
    state = {
        "latest_local_version": "0.6.2",
        "latest_local_executable": str(newer),
    }
    assert preferred_local_executable("0.6.0", current, state=state) == newer
    assert preferred_local_executable("0.8.0", current, state=state) is None


def test_ui_and_build_are_wired_for_fixed_pearl_exe_and_github_release_page():
    main = source("app/main_window.py")
    spec = source("PEARL.spec")
    build = source("build_exe.bat")
    entry = source("main.py")
    assert "check_for_app_update" in main
    assert "update_available_title" in source("app/translations.py")
    assert 'name="PEARL"' in spec
    assert "dist\\PEARL.exe" in build
    assert "redirect_to_newer_local_build" in entry
    assert GITHUB_RELEASES_URL == "https://github.com/Uncode7/Plunder-s-Escalation-Alert---PEA/releases"


def test_teamwork_059_features_are_preserved_in_060():
    widget = source("app/teamwork_widget.py")
    ledger = source("app/teamwork_ledger.py")
    assert "finish_current_run" in widget
    assert "settle_selected_runs" in widget
    assert "copy_sale_payouts" in widget
    assert "payout_preview" in ledger
    assert "teamwork_backups" in source("app/app_paths.py")


def test_release_highlights_are_explicit_and_compact():
    body = """## PEARL 0.9.9\n\n### Update highlights\n- Jump Freighter skill level added\n- CLR circles are now white\n- Suggested routes stay stable\n\n### Details\n- This should not be shown in the popup\n"""
    assert extract_release_highlights(body) == (
        "Jump Freighter skill level added",
        "CLR circles are now white",
        "Suggested routes stay stable",
    )
    assert extract_release_highlights("- random release bullet") == ()
