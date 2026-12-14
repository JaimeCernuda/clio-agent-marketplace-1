"""Does a plugin catalog's component still fit the kernel its sidecar says it implements?

A plugin catalog aliases Basic or clio-workspace components (``catalog.clio.json``
``implements``). The renderer draws the kernel, so an alias that accepts more than the
kernel lets the agent send props the renderer refuses (marketplace 0.10.1: relay's
``cells`` against ``clio.picker.v1``). Pure functions over JSON Schema dicts.
"""

from __future__ import annotations

import json
from typing import Any

NOISE = {"description", "default", "title", "examples", "$comment", "deprecated"}


def normalize(node: Any, doc: dict[str, Any], seen: tuple[str, ...] = ()) -> Any:
    """Resolve ``doc``-local ``$ref``s (once per path) and drop annotation keywords."""

    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str) and ref.startswith("#/") and ref not in seen:
            target: Any = doc
            for part in ref[2:].split("/"):
                target = target[part]
            merged = {**target, **{k: v for k, v in node.items() if k != "$ref"}}
            return normalize(merged, doc, (*seen, ref))
        return {k: normalize(v, doc, seen) for k, v in node.items() if k not in NOISE}
    if isinstance(node, list):
        return [normalize(item, doc, seen) for item in node]
    return node


def component(schema: dict[str, Any], doc: dict[str, Any]) -> dict[str, Any]:
    """A component's props as one closed object (``component`` itself left out)."""

    schema = normalize(schema, doc)
    props: dict[str, Any] = {}
    required: set[str] = set()
    for part in schema.get("allOf", [schema]):
        props.update(part.get("properties") or {})
        required |= set(part.get("required") or [])
    props.pop("component", None)
    required.discard("component")
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": props,
        "required": sorted(required),
    }


def _types(schema: dict[str, Any]) -> set[str] | None:
    kind = schema.get("type")
    return None if kind is None else {kind} if isinstance(kind, str) else set(kind)


def wider(a: dict[str, Any], k: dict[str, Any], path: str, out: list[str]) -> None:
    """Append to ``out`` every way an instance of ``a`` may fall outside ``k``."""

    if a == k or k == {}:
        return
    if str(a.get("$ref", "")).startswith("#/") or str(k.get("$ref", "")).startswith(
        "#/"
    ):
        return  # a recursion point, compared once already
    for kw in ("oneOf", "anyOf"):
        if kw in k and kw not in a:
            trials = []
            for branch in k[kw]:
                found: list[str] = []
                wider(a, branch, path, found)
                if not found:
                    return
                trials.append((branch, found))
            near = [
                t
                for b, t in trials
                if _types(b) and _types(a) and _types(b) & _types(a)
            ]
            out.extend(min(near or [t for _, t in trials], key=len))
            return
    for kw in ("oneOf", "anyOf"):
        if kw in a:
            rest = {x: y for x, y in a.items() if x != kw}
            for i, branch in enumerate(a[kw]):
                wider({**rest, **branch}, k, f"{path}|{kw}[{i}]", out)
            return
    if "allOf" in a or "allOf" in k:
        if a != k:
            out.append(f"{path}: allOf differs")
        return
    if "$ref" in k or "$ref" in a:
        if a.get("$ref") != k.get("$ref"):
            out.append(f"{path}: $ref {a.get('$ref')} vs {k.get('$ref')}")
        return
    ta, tk = _types(a), _types(k)
    if tk is not None:
        if ta is None and "enum" not in a and "const" not in a:
            out.append(f"{path}: untyped, kernel {sorted(tk)}")
        elif ta is not None and not ta <= tk | (
            {"integer"} if "number" in tk else set()
        ):
            out.append(f"{path}: type {sorted(ta)} vs {sorted(tk)}")
    values = [a["const"]] if "const" in a else a.get("enum")
    if "const" in k and values != [k["const"]]:
        out.append(f"{path}: const {values} vs {k['const']}")
    if "enum" in k:
        if values is None:
            out.append(f"{path}: open, kernel enum")
        else:
            extra = set(map(json.dumps, values)) - set(map(json.dumps, k["enum"]))
            if extra:
                out.append(f"{path}: enum adds {sorted(extra)}")
    for kw, tighter in (
        ("maxLength", min),
        ("maxItems", min),
        ("maximum", min),
        ("maxProperties", min),
        ("minLength", max),
        ("minItems", max),
        ("minimum", max),
    ):
        if kw in k and (kw not in a or tighter(a[kw], k[kw]) != a[kw]):
            out.append(f"{path}: {kw} {a.get(kw)} vs {k[kw]}")
    for kw in ("pattern", "format", "exclusiveMinimum", "exclusiveMaximum"):
        if kw in k and a.get(kw) != k[kw]:
            out.append(f"{path}: {kw} {a.get(kw)} vs {k[kw]}")
    if "properties" in k or "properties" in a or "additionalProperties" in k:
        kp, ap = k.get("properties", {}), a.get("properties", {})
        if k.get("additionalProperties", True) is False:
            if a.get("additionalProperties", True) is not False:
                out.append(f"{path}: open object, kernel closed")
            out.extend(f"{path}.{n}: not in kernel" for n in sorted(set(ap) - set(kp)))
        for n in sorted(set(ap) & set(kp)):
            wider(ap[n], kp[n], f"{path}.{n}", out)
        for n in sorted(set(k.get("required", [])) - set(a.get("required", []))):
            out.append(f"{path}.{n}: required by kernel, optional here")
    if "items" in k:
        if "items" not in a:
            out.append(f"{path}[]: items unconstrained")
        else:
            wider(a["items"], k["items"], f"{path}[]", out)
    if isinstance(k.get("additionalProperties"), dict):
        extra_a = a.get("additionalProperties")
        if isinstance(extra_a, dict):
            wider(extra_a, k["additionalProperties"], f"{path}{{}}", out)
        elif extra_a is not False:
            out.append(f"{path}{{}}: values unconstrained")


def drift(
    catalog: dict[str, Any], sidecar: dict[str, Any], kernels: list[dict[str, Any]]
) -> list[str]:
    """Every gap between ``catalog``'s aliases and their kernels in ``kernels``.

    An alias must fit at least one catalog defining its kernel. A ``clio.*`` alias
    that keeps the kernel's own name must also match it exactly (both directions).
    """

    found: list[str] = []
    for name, implementation in sorted(sidecar["implements"].items()):
        kernel = implementation["kernel"]
        alias = component(catalog["components"][name], catalog)
        best: list[str] | None = None
        for doc in kernels:
            if kernel not in doc["components"]:
                continue
            target = component(doc["components"][kernel], doc)
            for prop, value in (implementation.get("presets") or {}).items():
                target["properties"][prop] = {"const": value}
            gaps: list[str] = []
            wider(alias, target, name, gaps)
            if name == kernel and kernel.startswith("clio."):
                narrower: list[str] = []
                wider(target, alias, name, narrower)
                gaps += [f"{line} (kernel accepts, alias refuses)" for line in narrower]
            if best is None or len(gaps) < len(best):
                best = gaps
        found += [f"{name}: no kernel {kernel}"] if best is None else best
    return found
