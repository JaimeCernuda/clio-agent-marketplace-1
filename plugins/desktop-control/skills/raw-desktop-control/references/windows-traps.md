# Windows: the SmartScreen prompt and the traps

What to know before driving classic Windows windows (installer pages, Explorer, SmartScreen,
UAC) with `uia-helper.ps1`, which sits beside this file.

SmartScreen is a nameless `ApplicationFrameWindow` owned by Explorer, so it is found by its text:

```powershell
$ss = $Root.FindAll($TS::Children, [Windows.Automation.Condition]::TrueCondition) |
  Where-Object { $_.Current.ClassName -eq 'ApplicationFrameWindow' -and (Find-Child $_ 'Windows protected your PC' $null 0) } |
  Select-Object -First 1
Click-Element (Find-Child $ss 'More info')
Click-Element (Find-Child $ss 'Run anyway' ([Windows.Automation.ControlType]::Button))
```

| Trap | Why | What to do |
| --- | --- | --- |
| Every classic control reads as `Pane` | Managed UI Automation lacks the Win32 proxies that Narrator uses | Register the client-side providers. The first call in a process throws, so try twice |
| Rectangles are too small and clicks miss | A process that is not DPI-aware gets scaled coordinates | Call `SetProcessDPIAware` before reading anything |
| A window refuses to come to the front | Windows only lets the process that sent the last input take focus | Send an Alt press, then `SetForegroundWindow` |
| Clicks on the second monitor look wrong | A monitor left of the primary has negative X | Nothing. Desktop pixels already cover both monitors, so do not clamp to positive values |
| A title match fails | Some titles carry a trailing space | Match with wildcards |
| A second click on the same spot launches the app | After a page change, Next becomes Finish | Find each button again by name on every page |
| SmartScreen cannot be found by title | It is a nameless `ApplicationFrameWindow` owned by Explorer | Find it by its text |
| UAC cannot be read or captured | It runs on the secure desktop, which no user process can see | Leave it to the person, and say so |
| `SetWindowPos` does nothing | A maximized window ignores it | Restore first |
| A screenshot shows the person's mail | Full-screen capture takes everything | Capture only the target window, look at every shot, and delete any that show the person's own windows |
