"""The pdf plugin's ``work-with-pdfs`` skill's ``prepare_pdf.py`` helper does real work.

The Docling converter and page renderer are injected seams of the script itself;
every manifest field asserted is what the script wrote.
"""

from __future__ import annotations

import importlib.util
import json
from collections.abc import Callable
from pathlib import Path
from types import ModuleType

import pytest

_SKILL_DIR = Path(__file__).resolve().parents[1] / "skills" / "work-with-pdfs"


@pytest.fixture(scope="module")
def helper() -> ModuleType:
    """Import the shipped ``prepare_pdf.py`` script."""

    script = _SKILL_DIR / "scripts" / "prepare_pdf.py"
    spec = importlib.util.spec_from_file_location("builtin_prepare_pdf", script)
    assert spec is not None and spec.loader is not None, script
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _pdf(root: Path, name: str) -> Path:
    """Write a minimal PDF-signed file."""

    source = root / name
    source.write_bytes(b"%PDF-1.7\n")
    return source


def _renderer(count: int) -> Callable[[Path, Path, int, int], list[Path]]:
    """A page renderer seam that writes ``count`` page images."""

    def render(source: Path, pages: Path, max_pages: int, dpi: int) -> list[Path]:
        pages.mkdir(parents=True)
        rendered = [pages / f"page-{index:04d}.png" for index in range(1, count + 1)]
        for path in rendered:
            path.write_bytes(b"png")
        return rendered

    return render


def test_helper_records_real_outputs_from_both_stages(helper: ModuleType, tmp_path: Path) -> None:
    """A successful preparation records concrete text and page artifacts."""

    seen: dict[str, object] = {}

    def converter(source: Path, markdown: Path, structured: Path, max_pages: int) -> None:
        seen["max_pages"] = max_pages
        markdown.write_text("# Converted\n", encoding="utf-8")
        structured.write_text("{}\n", encoding="utf-8")

    def renderer(source: Path, pages: Path, max_pages: int, dpi: int) -> list[Path]:
        seen["render"] = (max_pages, dpi)
        return _renderer(2)(source, pages, max_pages, dpi)

    result = helper.prepare_pdf(
        _pdf(tmp_path, "paper.pdf"),
        tmp_path / "prepared",
        max_pages=5,
        dpi=96,
        converter=converter,
        renderer=renderer,
    )

    assert seen == {"max_pages": 5, "render": (5, 96)}
    recorded = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
    assert result["status"] == "complete"
    assert recorded["docling"]["status"] == "complete"
    assert recorded["pages"]["count"] == 2


def test_helper_preserves_a_docling_failure_when_pages_render(
    helper: ModuleType, tmp_path: Path
) -> None:
    """A fallback image set is useful without hiding the failed text conversion."""

    def converter(source: Path, markdown: Path, structured: Path, max_pages: int) -> None:
        raise RuntimeError("conversion unavailable")

    result = helper.prepare_pdf(
        _pdf(tmp_path, "scan.pdf"),
        tmp_path / "prepared",
        converter=converter,
        renderer=_renderer(1),
    )

    assert result["status"] == "partial"
    assert result["docling"]["status"] == "failed"
    assert result["pages"]["status"] == "complete"
