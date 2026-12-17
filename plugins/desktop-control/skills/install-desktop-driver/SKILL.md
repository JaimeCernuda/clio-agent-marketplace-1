---
name: install-desktop-driver
title: Install the desktop driver
description: Use when the Cua Driver connector is wanted and its driver is not on this computer, when the driver has to be set up, checked or removed, or when the connector reports that the driver is missing or was blocked by the system. Looks for the driver first, installs it per user from its pinned release on Linux, macOS or Windows with the person's approval, and offers the connector pointing at it.
keywords:
- install
- driver
- cua
- desktop
- uninstall
---

# Install the desktop driver

Cua Driver is a program the `cua` connector starts. The connector cannot work without it,
and installing it puts a program on the person's computer that will read other
applications' windows and send them input, so the person decides, and sees exactly what
runs. The method is the one `install-kicad` follows: look first, install per user with
approval, then point the connector at the result.

What to install, pinned so that a run today and a run next month fetch the same bytes:

| Driver | Connector | Pinned release | Installed by |
| --- | --- | --- | --- |
| Cua Driver | `cua` | tag `cua-driver-rs-v0.76.3` of `trycua/cua`, version `0.76.3` | The tag's `install.sh` and two helper files (Linux, macOS), or `install.ps1` and one helper file (Windows), checked against the hashes below |

Whether the desktop is the right route at all is `drive-the-desktop`. A script run (no person to answer)
cannot install anything: the offer returns `unattended_no_person` and the agent says what
a person has to do first.

## 1. Look first

A driver already at the pinned version is used as it is. One at another version is the
person's: say which you found, and install the pinned one only if they agree or the one
there does not start. The look is a read; if the sandbox refuses a folder, run the same
look with `outside_sandbox: true` and say why in the `access_reason`.

| | Cua Driver |
| --- | --- |
| Where | `~/.local/bin/cua-driver` (Linux, macOS; on macOS it points into `/Applications/CuaDriver.app`), `%LOCALAPPDATA%\Programs\Cua\cua-driver\bin\cua-driver.exe` (Windows). Or `cua-driver` on `PATH` |
| Version | `cua-driver --version` should read `0.76.3` |
| What it lacks | `cua-driver doctor` |

Finding nothing is an answer, not a failure: end the look with `exit 0`, since a command
that exits non-zero shows the person a failed step where nothing went wrong.

## 2. Ask the person, with the exact command

Every install and removal runs through `shell_bash` with `outside_sandbox: true` and an
`access_reason`. The sandbox keeps commands inside the workspace, and this one fetches a
program and writes into the person's home. The gate shows the person the exact command and
asks. The `access_reason` says what is installed, from where, and into which folder, in
words they can judge. For example:

- "Install Cua Driver 0.76.3 from the trycua/cua tag cua-driver-rs-v0.76.3 into
  %LOCALAPPDATA%\Programs\Cua\cua-driver\ and ~\.cua-driver\. It needs no administrator
  rights and registers nothing that starts at logon. It does not change PATH or connect
  other agents, and its usage telemetry is turned off."

If a person declines they can run the exact command in their own terminal.

## 3. Install

Pass each script below as the command itself, whole, on every system. The approval card
shows the person the command, so a script given as the command is what they read and
approve; a script written to a file first leaves the card showing only
`powershell -File install.ps1`, which tells them nothing about what will run. The Windows
scripts use only what Windows PowerShell 5.1 has, so they run the same in PowerShell 7. Each fetches into a fresh temporary folder,
checks what it fetched, runs it, and removes the folder.

### Cua Driver

Its installer is the tag's own, and it reads helper files next to itself, so they are
fetched into one folder and checked against these hashes (SHA-256 of each file at the
tag) before anything runs. That keeps every byte from the pinned tag; without the helpers
beside it the installer would fetch them from another address.

| File | SHA-256 |
| --- | --- |
| `install.sh` | `c9056eea6dbbb11749059d5eb506ea800ec761d5337685ec9b307baf72399c51` |
| `_install-rust.sh` | `4d8dcebf51ce448b115f5b63110617a581898a2d808214e68156d7be78333dbf` |
| `_install-common.sh` | `cbf440c088b93666a09d9dbca1e45e32bfecd5f292299cf531e75576b2476ad6` |
| `install.ps1` | `739259a76ca6e597ce7569451fc7b76fd6bb1323440b0ea685202c69d1d6911a` |
| `_install-common.psm1` | `99f34a84ceab04d4b488b1db4d71536c7a7ac7e645ac2ec295b4fd85244085b6` |
| `uninstall.sh` | `ecb2cb7af6b40c0fc9bf218a803d6d2cb667e08f9b35739813ce9dc5481d820f` |
| `uninstall.ps1` | `1bde1d55e0220fda853c262b5732ecd9b9bd9b181c7db3ee4013ca4be70a93ce` |

Flags used, and why:

- `CUA_DRIVER_RS_VERSION=0.76.3` (Windows: `-Release 0.76.3`) pins the release. Without it
  the installer takes the newest. The installer checks every archive against that release's
  `SHA256SUMS`, and on Windows requires a valid Cua AI, Inc. Authenticode signature on the
  executables.
- `--no-connect` (Windows: `-NoConnect`) leaves Claude Code, Codex and Cursor alone. By
  default the installer edits those agents' settings to use the driver; nobody asked for
  that. On macOS it also skips the permission guide, which the person runs afterwards (below).
- `--no-modify-path` (Windows: `-NoPathUpdate`) leaves shell profiles and the user `PATH`
  alone. The connector is given the driver's full path.
- `--no-test` (Windows: `-NoTest`) skips the installer's self-test at the end, so nothing
  touches the desktop during the install. `cua-driver doctor` is the check afterwards.
- Windows only: `-NoAutoStart`. Without it the installer registers a Scheduled Task that
  runs `cua-driver serve` at every logon, at the highest run level so the driver can reach
  Store applications, and that asks Windows for approval (a UAC prompt on the person's
  screen, which is theirs to answer). A program that starts at every logon and an
  administrator prompt are more than a request to operate an application asks for, so the
  install here leaves them out. The connector works without the task, since its own
  `cua-driver mcp` process owns its runtime on Windows. What is lost is command line calls
  (they need the service the task would have started) and Store applications; leave the
  flag off only when the person wants one of those, and say in the approval text that a
  logon task and a Windows prompt come with it.
- `CUA_DRIVER_RS_TELEMETRY_ENABLED=0` for the install, then `cua-driver telemetry disable`
  once it is installed. The driver records pseudonymous installation and usage metadata
  unless it is turned off, and nobody asked for that either. The variable covers the
  install itself and the command keeps the choice for later runs. The connector sets the
  same variable for its server. A person who wants it on turns it back on with the driver's own `telemetry` command.

Linux and macOS:

```sh
set -eu
tag=cua-driver-rs-v0.76.3
raw=https://raw.githubusercontent.com/trycua/cua/$tag/libs/cua-driver/scripts
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
for f in install.sh _install-rust.sh _install-common.sh; do
  curl -fsSL -o "$dir/$f" "$raw/$f"
done
cat > "$dir/pinned.sums" <<'EOF'
c9056eea6dbbb11749059d5eb506ea800ec761d5337685ec9b307baf72399c51  install.sh
4d8dcebf51ce448b115f5b63110617a581898a2d808214e68156d7be78333dbf  _install-rust.sh
cbf440c088b93666a09d9dbca1e45e32bfecd5f292299cf531e75576b2476ad6  _install-common.sh
EOF
if command -v sha256sum >/dev/null 2>&1; then sum='sha256sum -c'; else sum='shasum -a 256 -c'; fi
(cd "$dir" && $sum pinned.sums)
CUA_DRIVER_RS_TELEMETRY_ENABLED=0 CUA_DRIVER_RS_VERSION=0.76.3 \
  bash "$dir/install.sh" --no-connect --no-modify-path --no-test
CUA_DRIVER_RS_TELEMETRY_ENABLED=0 "$HOME/.local/bin/cua-driver" telemetry disable
```

Windows:

```powershell
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
$tag = 'cua-driver-rs-v0.76.3'
$raw = "https://raw.githubusercontent.com/trycua/cua/$tag/libs/cua-driver/scripts"
$files = [ordered]@{
    'install.ps1'          = '739259a76ca6e597ce7569451fc7b76fd6bb1323440b0ea685202c69d1d6911a'
    '_install-common.psm1' = '99f34a84ceab04d4b488b1db4d71536c7a7ac7e645ac2ec295b4fd85244085b6'
}
$dir = Join-Path ([IO.Path]::GetTempPath()) ('cua-install-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $dir | Out-Null
try {
    foreach ($name in $files.Keys) {
        $path = Join-Path $dir $name
        Invoke-WebRequest -UseBasicParsing -Uri "$raw/$name" -OutFile $path
        $have = (Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash
        if ($have -ne $files[$name]) { throw "$name does not match its pinned hash (got $have)" }
    }
    $env:CUA_DRIVER_RS_TELEMETRY_ENABLED = '0'
    & (Get-Process -Id $PID).Path -NoProfile -ExecutionPolicy Bypass -File (Join-Path $dir 'install.ps1') -Release 0.76.3 -NoConnect -NoTest -NoPathUpdate -NoAutoStart
    if ($LASTEXITCODE -ne 0) { throw "the installer exited with $LASTEXITCODE" }
    & (Join-Path $env:LOCALAPPDATA 'Programs\Cua\cua-driver\bin\cua-driver.exe') telemetry disable
} finally {
    Remove-Item -Recurse -Force -LiteralPath $dir -ErrorAction SilentlyContinue
}
```

Take `-NoAutoStart` off the installer's line only for the two cases above.

The driver ends up at `~/.local/bin/cua-driver` (Linux, macOS) or
`%LOCALAPPDATA%\Programs\Cua\cua-driver\bin\cua-driver.exe` (Windows). Give the connector
the full, expanded path, never `~`. Run `cua-driver --version` and `cua-driver doctor` at
that path; `doctor` says what is missing.

**On Linux**, the driver needs X11 or XWayland with AT-SPI 2 on the desktop user's session
bus, and runs as that user; `doctor` tells which of those is missing. Native Wayland is
off unless `CUA_DRIVER_RS_ENABLE_WAYLAND=1` is in the driver's own environment (see the
driver's `LINUX.md`, section Wayland). On a Wayland session without it only XWayland
applications are reachable; check `doctor` and say what is missing.

**On macOS** the installer puts `CuaDriver.app` (`com.trycua.driver`) in `/Applications`,
and the person grants it Accessibility and Screen Recording. `cua-driver permissions grant`
opens the driver's guide and waits for them, so tell the person first, then run it.
`cua-driver permissions status --json` reads the result without prompting. The grants
survive a reinstall of the same app. They are the person's to click.

## 4. Offer the connector

Offer it with the driver's path as the value of `driver`, so the card arrives filled in
and the server never starts without it:

```
offer_plugin(plugin="cua", values={"driver": "<full path of cua-driver>"}, reason="...")
```

The `reason` is what the person reads before they press Add. It says what the driver will
do on their desktop: "Cua Driver will open the application behind your window and work on
its controls, so you can keep using your computer. I will ask before any step that needs
your keyboard focus." Set `required` when the task cannot go on without the connector.

The first tool call of a connector asks the person once whether the server may run outside
the sandbox (it reads other applications' windows and sends them input). Tell them to
expect it. The result of the offer can be:

- **The person chose Not now.** Say what cannot be done without it and stop; do not
  install again.
- **`connector_not_available_on_this_computer`.** The desktop kind rules the driver out.
  Say that this kind of desktop is not supported; `raw-desktop-control` can still try. No
  card was shown.
- **`unattended_no_person`.** A script run cannot add a connector: say what a person has
  to do first.

When the connector's server then fails to start with `blocked_by_system_policy`, the
operating system refused to run the driver's binary, and CLIO cannot override that:

- **Windows.** Smart App Control and App Control policies refuse a program that is not
  signed by a publisher the policy trusts, before it starts, with no per-application
  override. Cua Driver's Windows executables are signed by Cua AI, Inc.; if the policy
  refuses them all the same, the driver cannot run on this computer. Say so in plain
  words, and `raw-desktop-control` can still try, since it uses only what Windows itself
  provides (a policy may limit that as well). Turning such a protection off is the
  person's decision about their computer's security, not a step to propose.
- **macOS.** Gatekeeper or a quarantine refusal. Report what the system said.

## 5. Remove the driver

The driver has its own uninstaller, run through `shell_bash` with `outside_sandbox: true`
and an `access_reason` that says what is removed and from which folder. The driver is
removed when the person asks, never to tidy up. After it, the connector's `driver` value
points at nothing: a start failure names that path, and the person is told the connector
needs the driver again.

- **Cua Driver.** Fetch `uninstall.sh` or `uninstall.ps1` from the same tag, check its hash
  in the table above, and run it. It stops the driver's processes, removes the install and
  the Scheduled Task (Windows asks for approval once, the person's to answer). It keeps the
  anonymous identity and, on macOS, the permissions, so a later reinstall needs no new
  approvals; `--purge` (Windows: `$env:CUA_DRIVER_RS_UNINSTALL_PURGE = '1'`) and
  `--reset-permissions` remove them, which is the person's call. The Windows uninstaller
  asks before each deletion and, with nobody at the prompt, needs
  `$env:CUA_DRIVER_RS_UNINSTALL_FORCE = '1'` set first.
