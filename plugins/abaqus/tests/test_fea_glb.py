"""Exporter tests for abaqus-visualization/scripts (numpy only, no Abaqus).

``odb_to_glb.py`` is exercised end to end against a small fake of the
``odbAccess`` / ``abaqusConstants`` API surface it uses, so the frame loop,
density lookup, and nodal averaging run without an Abaqus license.
"""

from __future__ import annotations

import importlib.util
import struct
import sys
import types
from pathlib import Path

import numpy as np
import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "abaqus-visualization" / "scripts"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


fea_glb = _load("fea_glb")

# Two C3D8R bricks sharing the face x=1, written the way Abaqus writes a flat .inp.
TWO_BRICKS_INP = """*Heading
*Node
 1, 0., 0., 0.
 2, 1., 0., 0.
 3, 1., 1., 0.
 4, 0., 1., 0.
 5, 0., 0., 1.
 6, 1., 0., 1.
 7, 1., 1., 1.
 8, 0., 1., 1.
 9, 2., 0., 0.
10, 2., 1., 0.
11, 2., 0., 1.
12, 2., 1., 1.
*Element, type=C3D8R
1, 1, 2, 3, 4, 5, 6, 7, 8
2, 2, 9, 10, 3, 6, 11, 12,
7
*Nset, nset=All, generate
1, 12, 1
"""


def _bricks(tmp_path: Path):
    path = tmp_path / "bricks.inp"
    path.write_text(TWO_BRICKS_INP)
    return fea_glb.read_inp(str(path))


def test_glb_roundtrip_with_frames_and_cell_fields(tmp_path: Path) -> None:
    node_ids, coords, elements = _bricks(tmp_path)
    mesh = fea_glb.cell_mesh(node_ids, coords, elements)
    density = np.array([[1.0, 1.0], [1.0, 0.4], [1.0, 0.1]])
    mises = np.linspace(0, 11, 12)
    out = tmp_path / "cells.glb"
    meta = fea_glb.write_glb(
        str(out),
        mesh,
        [fea_glb.Field("DENSITY", density), fea_glb.Field("S_MISES", mises)],
        stage="optimized",
        source={"kind": "t"},
        frames=["Cycle 0", "Cycle 1", "Cycle 2"],
    )
    assert meta["topology"] == "cells"
    assert [f["label"] for f in meta["frames"]] == ["Cycle 0", "Cycle 1", "Cycle 2"]
    dens = next(f for f in meta["fields"] if f["name"] == "DENSITY")
    assert (dens["location"], dens["frames"], dens["count"], dens["min"]) == (
        "cell",
        3,
        2,
        pytest.approx(0.1),
    )

    data = out.read_bytes()
    assert struct.unpack("<4sII", data[:12]) == (b"glTF", 2, len(data))
    back, fields, back_meta = fea_glb.read_glb(str(out))
    np.testing.assert_array_equal(back.cell_b, mesh.cell_b)
    np.testing.assert_array_equal(back.node_index, mesh.node_index)
    by_name = {f.name: f for f in fields}
    np.testing.assert_allclose(by_name["DENSITY"].values, density)
    np.testing.assert_allclose(by_name["S_MISES"].values[0], mises)
    assert back_meta["counts"] == {"vertices": 44, "triangles": 22, "nodes": 12, "cells": 2}
    assert back_meta["bounds"] == {"min": [0, 0, 0], "max": [2, 1, 1]}
    assert "enclosed_volume" not in back_meta, "a cells export is not a closed surface"


def test_stl_projection_uses_only_exported_surface_nodes(tmp_path: Path) -> None:
    node_ids, coords, elements = _bricks(tmp_path)
    source_mesh = fea_glb.exterior_mesh(node_ids, coords, elements)
    fe = tmp_path / "fe.glb"
    fea_glb.write_glb(
        str(fe),
        source_mesh,
        [fea_glb.Field("S_MISES", np.arange(12.0))],
        stage="optimized",
        source={},
    )
    stl = tmp_path / "s.stl"
    stl.write_text(
        "solid s\nfacet normal 0 0 1\n outer loop\n  vertex 0 0 0\n  vertex 2 0 0\n"
        "  vertex 2 1 1\n endloop\nendfacet\nendsolid s\n"
    )
    out = tmp_path / "o.glb"
    assert (
        fea_glb._main(
            ["stl", str(stl), "-o", str(out), "--stage", "optimized", "--project-from", str(fe)]
        )
        == 0
    )
    _, fields, _ = fea_glb.read_glb(str(out))
    np.testing.assert_allclose(sorted(fields[0].values[0]), [0.0, 8.0, 11.0])


# ------------------------------------------------------------- odb_to_glb


class _Value:
    def __init__(self, data, node=None, element=None):
        self.data, self.nodeLabel, self.elementLabel = data, node, element


class _Block:
    def __init__(self, node_labels, data):
        self.nodeLabels, self.data = node_labels, data


class _FieldOutput:
    def __init__(self, values=(), blocks=()):
        self.values, self.bulkDataBlocks = list(values), list(blocks)

    def getSubset(self, **_):
        return self

    def getScalarField(self, **_):
        return self


class _Frame:
    def __init__(self, frame_id, outputs):
        self.frameId, self.fieldOutputs = frame_id, outputs


def _fake_abaqus(monkeypatch, frames, instance):
    odb = types.SimpleNamespace(
        rootAssembly=types.SimpleNamespace(instances={"PART-1": instance}),
        steps={"Step-1": types.SimpleNamespace(frames=frames)},
        close=lambda: None,
    )
    odb.steps = _Steps(odb.steps)
    monkeypatch.setitem(
        sys.modules, "odbAccess", types.SimpleNamespace(openOdb=lambda *a, **k: odb)
    )
    monkeypatch.setitem(
        sys.modules, "abaqusConstants", types.SimpleNamespace(ELEMENT_NODAL="EN", MISES="MISES")
    )


class _Steps(dict):
    def keys(self):  # Abaqus returns an indexable key list
        return list(super().keys())


class _Outputs(dict):
    def keys(self):
        return list(super().keys())


def test_odb_export_reads_density_for_every_cycle(tmp_path: Path, monkeypatch) -> None:
    odb_to_glb = _load("odb_to_glb")
    node_ids, coords, elements = _bricks(tmp_path)
    instance = types.SimpleNamespace(
        name="PART-1",
        nodes=[
            types.SimpleNamespace(label=int(n), coordinates=tuple(c))
            for n, c in zip(node_ids, coords, strict=False)
        ],
        elements=[
            types.SimpleNamespace(label=i + 1, type="C3D8R", connectivity=conn)
            for i, (_, conn) in enumerate(elements)
        ],
    )
    labels = list(range(1, 13))
    frames = []
    for cycle, second in enumerate((1.0, 0.5, 0.2)):
        frames.append(
            _Frame(
                cycle,
                _Outputs(
                    {
                        "S": _FieldOutput(blocks=[_Block(labels, np.full(12, 10.0 * (cycle + 1)))]),
                        "MAT_PROP_NORMALIZED": _FieldOutput(
                            values=[_Value(1.0, element=1), _Value(second, element=2)]
                        ),
                    }
                ),
            )
        )
    _fake_abaqus(monkeypatch, frames, instance)
    out = tmp_path / "design.glb"
    assert (
        odb_to_glb.main(
            [
                "x.odb",
                "-o",
                str(out),
                "--stage",
                "optimized",
                "--cells",
                "--frames",
                "all",
                "--frame-label",
                "Cycle",
            ]
        )
        == 0
    )
    mesh, fields, meta = fea_glb.read_glb(str(out))
    assert mesh.topology == "cells"
    assert [f["label"] for f in meta["frames"]] == ["Cycle 0", "Cycle 1", "Cycle 2"]
    by_name = {f.name: f for f in fields}
    np.testing.assert_allclose(by_name["DENSITY"].values, [[1, 1], [1, 0.5], [1, 0.2]])
    np.testing.assert_allclose(by_name["S_MISES"].values[:, 0], [10, 20, 30])
