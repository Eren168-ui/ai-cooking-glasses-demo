$ErrorActionPreference = "Continue"

$Adb = Join-Path $PSScriptRoot "platform-tools\adb.exe"
if (!(Test-Path $Adb)) {
  $Adb = Join-Path (Split-Path $PSScriptRoot -Parent) "tools\platform-tools\adb.exe"
}

$OutDir = Join-Path (Split-Path $PSScriptRoot -Parent) "work\sdk_test_results"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

function Run-AdbShell {
  param(
    [string]$Name,
    [string]$Command,
    [int]$Seconds = 8,
    [string]$InputText = $null
  )

  $stdout = Join-Path $OutDir "$Name.out.txt"
  $stderr = Join-Path $OutDir "$Name.err.txt"
  $psi = New-Object System.Diagnostics.ProcessStartInfo
  $psi.FileName = $Adb
  $psi.UseShellExecute = $false
  $psi.RedirectStandardOutput = $true
  $psi.RedirectStandardError = $true
  $psi.RedirectStandardInput = $true
  $psi.Arguments = "shell " + '"' + $Command.Replace('"', '\"') + '"'
  $p = New-Object System.Diagnostics.Process
  $p.StartInfo = $psi
  $started = $p.Start()
  if ($InputText -ne $null) {
    Start-Sleep -Seconds 3
    $p.StandardInput.WriteLine($InputText)
    $p.StandardInput.Flush()
  }
  if (!$p.WaitForExit($Seconds * 1000)) {
    try { $p.Kill() } catch {}
    $status = "TIMEOUT"
  } else {
    $status = "EXIT_$($p.ExitCode)"
  }
  $out = $p.StandardOutput.ReadToEnd()
  $err = $p.StandardError.ReadToEnd()
  [System.IO.File]::WriteAllText($stdout, $out)
  [System.IO.File]::WriteAllText($stderr, $err)
  [pscustomobject]@{
    name = $Name
    status = $status
    stdout = $stdout
    stderr = $stderr
  }
}

$tests = @()

$tests += Run-AdbShell "00_preflight" "cd /userdata/sdk_examples/build && pwd && ls -l && ls -l /tmp/ai-core_audio_ctrl /tmp/ai_gpio_event_hub_broadcast /dev/shm/ai_gpio_event_hub /var/run/ai_ble.sock 2>&1 && ps | grep -E 'ai-core|bt_service' | grep -v grep" 8
$tests += Run-AdbShell "01_audio_help" "cd /userdata/sdk_examples/build && ./audio_play_example --help" 6
$tests += Run-AdbShell "02_tts_play" "cd /userdata/sdk_examples/build && ./audio_play_example -t 'SDK test from glasses' -v 70 -F" 12
$tests += Run-AdbShell "03_audio_stop" "cd /userdata/sdk_examples/build && ./audio_play_example -S" 8
$tests += Run-AdbShell "04_record_audio" "cd /userdata/sdk_examples/build && printf '\n' | ./record_audio_example; ls -l /tmp/test_record_audio 2>&1" 15
$tests += Run-AdbShell "05_camera_capture" "rm -rf /tmp/sdk_camera_test && mkdir -p /tmp/sdk_camera_test && cd /userdata/sdk_examples/build && ./camera_capture_example /tmp/sdk_camera_test" 9
$tests += Run-AdbShell "06_camera_files" "ls -l /tmp/sdk_camera_test 2>&1" 6
$tests += Run-AdbShell "07_gpio" "cd /userdata/sdk_examples/build && ./gpio_example" 8
$tests += Run-AdbShell "08_query_button_mode" "cd /userdata/sdk_examples/build && ./query_aicore_physical_actions_example" 8
$tests += Run-AdbShell "09_disable_button_mode" "cd /userdata/sdk_examples/build && ./disable_aicore_physical_actions_example" 8
$tests += Run-AdbShell "10_media_resource" "cd /userdata/sdk_examples/build && ./media_resource_control" 8
$tests += Run-AdbShell "11_ble" "cd /userdata/sdk_examples/build && ./ble_demo" 8
$tests += Run-AdbShell "12_network_state" "ifconfig 2>/dev/null; route -n 2>/dev/null; ping -c 1 -W 2 223.5.5.5 2>&1" 8
$tests += Run-AdbShell "13_http" "cd /userdata/sdk_examples/build && ./http_example" 12
$tests += Run-AdbShell "14_websocket" "cd /userdata/sdk_examples/build && ./ws_example" 12

$summary = Join-Path $OutDir "summary.tsv"
"name`tstatus`tstdout`tstderr" | Set-Content $summary
foreach ($test in $tests) {
  "$($test.name)`t$($test.status)`t$($test.stdout)`t$($test.stderr)" | Add-Content $summary
}

Get-Content $summary
