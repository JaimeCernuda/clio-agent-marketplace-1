"""The hdf5-ptc server end to end: whole-array reads and NetCDF subsets."""

from __future__ import annotations

import base64
import json
from pathlib import Path

import h5netcdf
import h5py
import numpy as np
import pytest
from fastmcp import Client

from hdf5_ptc.server import mcp

FILL = np.float32(9.999e20)


def _meta(session: str, via: str = "code") -> dict:
    return {"ai.iowarp.clio/caller": {"session": session, "root": session, "via": via}}


@pytest.fixture()
def era5_like(tmp_path: Path) -> Path:
    """A small NetCDF-4 file shaped like an ERA5 pressure-level file."""
    path = tmp_path / "pl.nc"
    rng = np.random.default_rng(3)
    data = rng.random((4, 5, 12, 16), dtype=np.float32) * 300
    data[1, 2, 3, 4] = FILL
    data[2, 0, 7, 9] = -5.0  # the minimum
    with h5netcdf.File(path, "w") as nc:
        nc.dimensions = {"time": 4, "level": 5, "latitude": 12, "longitude": 16}
        nc.create_variable("time", ("time",), data=np.arange(4, dtype=np.int32) * 6).attrs[
            "units"
        ] = "hours since 2024-09-26 00:00:00"
        nc.create_variable("level", ("level",), data=np.array([1000, 850, 500, 250, 100.0]))
        nc.create_variable("latitude", ("latitude",), data=np.linspace(35, 15, 12))
        nc.create_variable("longitude", ("longitude",), data=np.linspace(260, 290, 16))
        var = nc.create_variable(
            "T",
            ("time", "level", "latitude", "longitude"),
            data=data,
            chunks=(1, 5, 12, 16),
            compression="gzip",
            fillvalue=FILL,
        )
        var.attrs["units"] = "K"
        var.attrs["long_name"] = "Temperature"
        var.attrs["maximum_value"] = np.float32(300.0)
    return path


def _data(result) -> dict:
    return result.structured_content


async def test_a_script_gets_the_whole_array_and_the_model_a_summary(era5_like: Path) -> None:
    async with Client(mcp) as c:
        opened = _data(await c.call_tool("open_file", {"path": str(era5_like)}, meta=_meta("s1")))
        h = opened["handle"]
        args = {"file": h, "path": "/T", "start": [0, 0, 0, 0], "count": [4, 5, 12, 16]}
        summary = await c.call_tool("read", args, meta=_meta("s1", "direct"))
        assert "array" not in _data(summary)
        assert "First 24 of 3,840 values" in summary.content[0].text
        full = _data(await c.call_tool("read", {**args, "values": "array"}, meta=_meta("s1")))
        enc = full["array"]
        got = np.frombuffer(base64.b64decode(enc["data"]), dtype=enc["dtype"]).reshape(enc["shape"])
        with h5py.File(era5_like) as f:
            expected = f["T"][()].astype(np.float32)
        expected[expected == FILL] = np.nan
        np.testing.assert_array_equal(np.isnan(got), np.isnan(expected))
        np.testing.assert_allclose(got[~np.isnan(got)], expected[~np.isnan(expected)])


async def test_write_subset_netcdf_keeps_coordinates_and_provenance(era5_like, tmp_path) -> None:
    out = tmp_path / "box.nc"
    async with Client(mcp) as c:
        h = _data(await c.call_tool("open_file", {"path": str(era5_like)}, meta=_meta("s6")))[
            "handle"
        ]
        await c.call_tool(
            "write_subset",
            {
                "file": h,
                "items": [{"path": "/T", "start": [0, 0, 2, 2], "count": [2, 5, 4, 4]}],
                "out_path": str(out),
            },
            meta=_meta("s6"),
        )
    with h5netcdf.File(out, "r") as nc:
        assert nc.variables["T"].shape == (2, 5, 4, 4)
        assert list(nc.variables["latitude"][:]) == list(np.linspace(35, 15, 12)[2:6])
        assert json.loads(nc.variables["T"].attrs["source_selection"])["start"] == [0, 0, 2, 2]
        assert nc.attrs["source"] == "pl.nc"
