from __future__ import annotations

from pathlib import Path


REQUIRED_BUNDLE_PATHS = (
    "lib/microsoft.web.webview2.core.dll",
    "lib/microsoft.web.webview2.winforms.dll",
    "lib/runtimes/win-x64/native/webview2loader.dll",
)


def _normalized_toc_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore").replace("\\", "/").casefold()


def main() -> int:
    """Perform an advisory TOC inspection, not the authoritative runtime test.

    PEARL 0.7.8 proved on Windows that PyInstaller's intermediate TOCs can omit
    the expanded destination names even when the one-file archive extracts the
    WebView2 payload correctly at runtime.  Treating that TOC representation as
    authoritative produced a false build failure while Pathfinder itself
    opened successfully.  The frozen PEARL.exe probe executed by build_exe.bat
    remains the release gate because it checks the actual extracted _MEIPASS
    files and renders a real local page.
    """
    build = Path("build") / "PEARL"
    toc_files = sorted(build.glob("*.toc"))
    if not toc_files:
        print("WebView2 TOC audit: AVISO, nenhum TOC do PyInstaller encontrado.")
        print("O teste real do PEARL.exe empacotado sera usado como autoridade.")
        return 0
    haystack = "\n".join(_normalized_toc_text(path) for path in toc_files)
    if "wryview" in haystack:
        print("WebView2 TOC audit: FALHOU, wryview antigo foi incluido.")
        return 1
    missing = [path for path in REQUIRED_BUNDLE_PATHS if path not in haystack]
    if missing:
        print("WebView2 TOC audit: AVISO, TOC nao expandiu todos os caminhos frozen.")
        for marker in missing:
            print("  nao visivel no TOC:", marker)
        print("Isto nao reprova a build. O probe do PEARL.exe verificara sys._MEIPASS\\lib e dom-loaded.")
        return 0
    print("WebView2 TOC audit: OK, caminhos frozen aparecem nos TOCs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
