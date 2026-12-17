# Desktop helper for Windows: read windows as text, click controls with real
# input, wait on state, place windows, and take window-only screenshots.
# Dot-source it at the top of each PowerShell call:  . .\uia-helper.ps1
# Uses only what ships with Windows: .NET UI Automation, user32, System.Drawing.

Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Drawing, System.Windows.Forms
if (-not ([System.Management.Automation.PSTypeName]'U32').Type) {
Add-Type @"
using System; using System.Runtime.InteropServices;
public static class U32 {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint x, uint y, uint d, IntPtr e);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, IntPtr e);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int w, int ht, uint f);
}
"@
}
# DPI-aware: every rectangle and click is in real desktop pixels on every
# monitor. Without it, scaled monitors report shrunken rectangles and clicks miss.
[U32]::SetProcessDPIAware() | Out-Null
# Without the Win32 client-side proxies, managed UIA reports every classic
# control (NSIS buttons, checkboxes, statics) as a Pane. Assistive tech uses
# the native proxies, so load them to see what Narrator sees.
foreach ($attempt in 1..2) {
  # The first call in a process throws a NullReferenceException while UIA
  # initializes its proxy table; the second registers.
  try {
    [System.Windows.Automation.ClientSettings]::RegisterClientSideProviderAssembly([System.Reflection.AssemblyName]::new('UIAutomationClientsideProviders, Version=4.0.0.0, Culture=neutral, PublicKeyToken=31bf3856ad364e35'))
    break
  } catch {}
}
$script:Root = [Windows.Automation.AutomationElement]::RootElement
# Where Save-Shot writes. Set $ShotDir before dot-sourcing to change it.
if (-not $script:ShotDir) { $script:ShotDir = Join-Path $env:TEMP 'desktop-shots' }
New-Item -ItemType Directory -Force $script:ShotDir | Out-Null
$TS = [Windows.Automation.TreeScope]

# Top-level window whose title matches a wildcard. Titles can carry trailing
# spaces, so always match with wildcards. Polls until it appears.
function Find-Window([string] $like, [double] $timeout = 10, [int] $processId = 0) {
  $end = (Get-Date).AddSeconds($timeout)
  do {
    $w = $script:Root.FindAll($TS::Children, [Windows.Automation.Condition]::TrueCondition) |
      Where-Object { try { $_.Current.Name -like $like -and ($processId -eq 0 -or $_.Current.ProcessId -eq $processId) } catch { $false } } |
      Select-Object -First 1
    if ($w) { return $w }
    Start-Sleep -Milliseconds 250
  } while ((Get-Date) -lt $end)
  $null
}

# Control inside a window by name (wildcard) and optional ControlType. Polls,
# so it doubles as "wait until this appears".
function Find-Child($el, [string] $name, $type = $null, [double] $timeout = 5) {
  $end = (Get-Date).AddSeconds($timeout)
  do {
    $hit = $el.FindAll($TS::Descendants, [Windows.Automation.Condition]::TrueCondition) |
      Where-Object { try { $_.Current.Name -like $name -and ($null -eq $type -or $_.Current.ControlType -eq $type) } catch { $false } } |
      Select-Object -First 1
    if ($hit) { return $hit }
    Start-Sleep -Milliseconds 250
  } while ((Get-Date) -lt $end)
  $null
}

# The whole window as text lines: [ControlType|ClassName] Name.
function Get-Texts($el) {
  $el.FindAll($TS::Descendants, [Windows.Automation.Condition]::TrueCondition) | ForEach-Object {
    try { if ($_.Current.Name) { "[$($_.Current.ControlType.ProgrammaticName -replace 'ControlType.','')|$($_.Current.ClassName)] $($_.Current.Name)" } } catch {}
  }
}

# Real left click(s) at desktop pixels. Real input, so SmartScreen, Explorer
# and installers react exactly as they do for a person.
function Click-At([int] $x, [int] $y, [int] $times = 1) {
  [U32]::SetCursorPos($x, $y) | Out-Null; Start-Sleep -Milliseconds 120
  for ($i = 0; $i -lt $times; $i++) {
    [U32]::mouse_event(2, 0, 0, 0, [IntPtr]::Zero); [U32]::mouse_event(4, 0, 0, 0, [IntPtr]::Zero)
    Start-Sleep -Milliseconds 60
  }
}

# Click the centre of a control's rectangle. -times 2 double-clicks.
function Click-Element($el, [int] $times = 1) {
  if (-not $el) { throw 'Click-Element: element not found' }
  $r = $el.Current.BoundingRectangle
  Click-At ([int]($r.X + $r.Width / 2)) ([int]($r.Y + $r.Height / 2)) $times
}

# Bring a window to the front. Windows refuses SetForegroundWindow to a
# process that did not send the last input; a synthetic Alt press counts as
# input and lifts that lock.
function Focus-Window($win) {
  $h = [IntPtr]$win.Current.NativeWindowHandle
  [U32]::ShowWindow($h, 9) | Out-Null   # SW_RESTORE: un-minimize
  [U32]::keybd_event(0x12, 0, 0, [IntPtr]::Zero); [U32]::keybd_event(0x12, 0, 2, [IntPtr]::Zero)
  [U32]::SetForegroundWindow($h) | Out-Null; Start-Sleep -Milliseconds 400
}

# Monitors in desktop pixels. A monitor left of the primary has negative X.
# WorkingArea leaves out the taskbar.
function Get-Monitors {
  [System.Windows.Forms.Screen]::AllScreens | ForEach-Object {
    [pscustomobject]@{ Name = $_.DeviceName; Primary = $_.Primary; X = $_.WorkingArea.X; Y = $_.WorkingArea.Y; Width = $_.WorkingArea.Width; Height = $_.WorkingArea.Height }
  }
}

# Move and resize a window in desktop pixels. Restores it first, because a
# maximized window ignores SetWindowPos. 0x14 = SWP_NOZORDER | SWP_NOACTIVATE.
function Set-WindowBounds($win, [int] $x, [int] $y, [int] $width, [int] $height) {
  $h = [IntPtr]$win.Current.NativeWindowHandle
  [U32]::ShowWindow($h, 9) | Out-Null
  [U32]::SetWindowPos($h, [IntPtr]::Zero, $x, $y, $width, $height, 0x14) | Out-Null
}

# Screenshot of one window only, never the full screen: the person's other
# windows must not end up in a shot. Returns the PNG path.
function Save-Shot([string] $name, $win) {
  Focus-Window $win
  $h = [IntPtr]$win.Current.NativeWindowHandle
  $r = New-Object U32+RECT; [U32]::GetWindowRect($h, [ref]$r) | Out-Null
  $bmp = New-Object System.Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size)
  $path = Join-Path $script:ShotDir "$name.png"
  $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()
  $path
}
