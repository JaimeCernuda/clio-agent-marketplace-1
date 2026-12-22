"""The teardown plugin's geometry and page do what its skills promise."""

from __future__ import annotations

import importlib
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

PLUGIN = Path(__file__).resolve().parents[1]
SCRIPTS = PLUGIN / "skills" / "exploded-teardown" / "scripts"
sys.path.insert(0, str(SCRIPTS))

geo = importlib.import_module("teardown_geometry")
build_teardown = importlib.import_module("build_teardown")


def _first_group(pattern: str, text: str) -> str:
    match = re.search(pattern, text, re.S)
    assert match is not None, pattern
    return match.group(1)


def _doc_example() -> dict:
    text = (PLUGIN / "skills" / "exploded-teardown" / "references" / "spec.md").read_text(encoding="utf-8")
    block = text.split("## A small complete example", 1)[1]
    return json.loads(_first_group(r"```json\n(.*?)```", block))


def _assembly(spec: dict) -> Any:
    return geo.build_assembly(spec, PLUGIN)


class SpecTests(unittest.TestCase):
    def test_documented_example_builds_with_no_overlap_when_exploded(self) -> None:
        assembly = _assembly(_doc_example())
        self.assertEqual(geo.overlaps(assembly, 1.0), [])
        self.assertEqual([p.id for p in assembly.parts if p.id.startswith("bolt")], [f"bolt-{i}" for i in range(1, 7)])
        self.assertEqual(assembly.notes, [])


class PageTests(unittest.TestCase):
    def test_page_inlines_three_its_licence_and_the_model(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pkg = Path(tmp)
            (pkg / "package.json").write_text(json.dumps({"name": "three", "version": "0.0.0-test"}), encoding="utf-8")
            for key, rel in build_teardown.THREE_FILES.items():
                (pkg / rel).parent.mkdir(parents=True, exist_ok=True)
                (pkg / rel).write_text("THREE LICENSE TEXT" if key == "license" else f"/* {key} */", encoding="utf-8")
            page = build_teardown.build_html(_assembly(_doc_example()), build_teardown.three_sources(str(pkg), None))
        self.assertIn("THREE LICENSE TEXT", page)
        self.assertIn('id="td-mesh"', page)
        self.assertNotRegex(page, r'<script[^>]+src="https?:')
        meta = json.loads(_first_group(r'id="td-meta">(.*?)</script>', page).replace("<\\/", "</"))
        self.assertEqual(meta["title"], "Spur gear reducer")


if __name__ == "__main__":
    unittest.main()
