---
name: build-marimo-app
title: Build a marimo app
description: Use to lay a marimo notebook out as an app the person reads and operates - controls in a sidebar, views in tabs, results that say where they came from - to show work that takes minutes or hours as a stored result the app follows live, and to turn the app into a web page the person can put on a site or send, which runs in the reader's browser without CLIO.
keywords:
- marimo
- app
- dashboard
- interactive app
- sidebar
- export
- web page
- website
- share
- html-wasm
- slow cell
---

# Build a marimo app

A marimo notebook opened with `marimo run` is an app: the code is hidden and the person
sees what the cells display. `use-marimo` covers starting the server and opening the
page in app presentation. This skill is about what the notebook contains so that the
app reads as a finished result, for any subject.

## Layout

- **Controls go in the sidebar**, `mo.sidebar([...])`, grouped under the name of what
  they drive. A person looking at a figure called "Fitted decay" finds its controls
  under "Fitted decay", so the group's heading and the figure's heading are the same
  words. On a narrow screen marimo folds the sidebar behind a button, which keeps the
  figure usable on a phone.
- **Separate views go in tabs**, `mo.ui.tabs({"Name": content, ...})`. A comparison goes
  in two columns, `mo.hstack([left, right], widths="equal")`, with matching headings so
  the eye can go across. `mo.vstack` stacks rows inside a column.
- **Each number says where it came from**: computed when the app opened or a control
  moved, or read from a stored result, and for a stored result when it was produced. A
  short line under the number carries it ("computed now from 600 readings", "stored
  result, produced 14:02 on 3 May").
- **Text is short** and says what the person is looking at and what moving a control
  does. The app's title is the notebook's: `marimo.App(app_title="...")`.
- **No code is shown.** An app does not send its code to the page. A person who wants
  the code gets the same notebook opened for pairing.
- A cell displays its last expression. A control is defined in one cell and its
  `.value` read in another, which is the cell that reruns when the person moves it.

## Review it as the person sees it

The app is done when it has been looked at, at the width of a desktop and of a phone.
`await page.screenshot(full_page=True, width=1440)` lays the page out at a desktop's
width for the shot and `width=390` at a phone's; without `width` the shot is at the size
the person has the Browser tab. The screenshot
method is the one `use-marimo` gives: scroll the output into view, screenshot it, read
it with `view_image`. Things a screenshot shows that the code does not: a control
whose label is cut off, a chart with no axis title, two figures whose headings do not
match their controls, a place left empty by a cell that failed. Where the `visuals`
plugin is present, `review-visual-presentation` applies to the screenshots.

Operating one control and reading the screenshot again shows that the figure and the
numbers follow it.

## Slow cells: a task writes, the app reads

An app opens as fast as its slowest cell that runs on open. A computation that takes
longer than a person waits for a page does not belong in a cell that runs on open. It
runs as a task, writes its result to a file in the workspace, and the notebook reads
that file:

- **The task** is whatever fits the computation: a background `run_python`, a
  background shell command, or a relay run on another machine. It writes the result with
  the time it was produced, to a temporary name that is then renamed over the result
  file (`os.replace`), so the app reads a whole result and not half of one.
- **The result file** sits in `public/` beside the notebook when the app may be
  exported, since that is the folder an export carries (see Export).
- **The notebook** watches the file with `mo.watch.file`, so the cell that reads it
  reruns when the task writes again and the open app shows the new result, with no
  reload. Until the first result exists the app says so, and after that it shows the
  last result with its time while a newer one is being computed.

A worked pair of cells. The watch is made in one cell and read in another: the cell
that reads is the one that reruns, and returning the watch keeps it alive.

```python
@app.cell
def _(mo, sys):
    result_at = mo.notebook_location() / "public" / "bootstrap.json"
    in_export = sys.platform == "emscripten"   # the WebAssembly export has no file watch
    watched = None if in_export else mo.watch.file(result_at)
    return in_export, result_at, watched


@app.cell
def _(in_export, json, result_at, urllib, watched):
    if in_export:   # the export reads public/ over HTTP, once
        try:
            stored = json.loads(urllib.request.urlopen(str(result_at)).read())
        except (OSError, ValueError):   # a single-file export carries no public/
            stored = None
    else:           # a live kernel reruns this cell whenever the task writes
        stored = json.loads(watched.read_text()) if watched.exists() else None
    return (stored,)
```

(`json`, `sys`, `urllib.request` and `marimo as mo` are imported in the notebook's
import cell.) A cell that displays the result reads `stored`, shows
`stored["produced_at"]` beside the numbers, and shows a line such as "no stored result
yet" while `stored` is `None`.

A recomputation cheap enough to wait for sits behind a button instead:
`run = mo.ui.run_button(label="Recompute")` in one cell, and `mo.stop(not run.value)`
at the top of the cell that computes. Which side of that line a computation falls on is
a judgement about this notebook, its data and the person's patience, made each time.

## Export: a page for outside CLIO

Inside CLIO an app always runs on a live kernel. An export is for a reader who does not
have CLIO: it runs the notebook in their browser on WebAssembly (Pyodide), with no
server. Two forms, run with the same `"$CLIO_UV" run --no-project --python
"$CLIO_PYTHON" --with "marimo>=0.21.1"` prefix as the server:

| Form | Command | The reader needs |
| --- | --- | --- |
| A folder to host | `marimo export html-wasm NOTEBOOK.py -o DIR --mode run` | Any static web host. It does not open from disk: a browser refuses to start the runtime from a `file://` page |
| One file to send | `marimo export html-wasm NOTEBOOK.py -o FILE.html --mode run --single-file` | A browser with network access; the file opens from disk and loads the runtime from the network |

`--offline` on a folder export downloads the runtime and the notebook's packages into
the folder, for a host whose readers have no network; it still needs an HTTP server.
`-f` overwrites an earlier export.

- **Stored results travel in `public/`.** A folder export copies the `public/` folder
  beside the notebook, so results the app reads from there show in the exported app.
  A single-file export cannot carry them: that app opens without its stored results,
  and the person is told so when they are handed the file.
- **What cannot run in a browser.** A cell that calls a CLIO tool, reaches a relay site,
  reads a workspace file outside `public/`, or imports a package Pyodide does not have
  cannot run in the export. Such a cell reads its stored result instead when it runs in
  the export, so one notebook serves both: `sys.platform == "emscripten"` is true only
  there. `mo.app_meta().mode` does not tell the export apart, since an export reports
  `edit` even when made with `--mode run`; it does tell an app (`run`) from pairing
  (`edit`) on a live kernel.
- **Packages.** The export installs what the notebook imports when it opens. Pure-Python
  packages and the ones Pyodide builds (numpy, pandas, scipy, matplotlib, altair among
  them) load; a package with compiled code that Pyodide does not build does not.
- **Checked before it is handed over.** The folder is served by a local HTTP server on
  this computer only, as a background task,
  `"$CLIO_PYTHON" -m http.server PORT --bind 127.0.0.1 --directory DIR`, and opened in
  the shared browser. The first load downloads the runtime, so the app's first heading
  is waited for. Then one control is operated and a screenshot read, the same as for
  the live app. A cell's place left empty, or a package named in the page's errors,
  shows what the export could not load; the person is told which package and what it
  was needed for. The server is cancelled afterwards.
- **What the person is told.** For a folder: where it is, that it goes on any static web
  host as it is, and that it does not open by double-clicking `index.html`. For a single
  file: that it needs network access to open and does not carry the stored results.
  Where an export is published is the person's choice.
