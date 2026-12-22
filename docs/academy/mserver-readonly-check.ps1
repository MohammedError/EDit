# Read-only facts about MServer, for the academy hosting study.
# Run in PowerShell on MServer. It reads only: it installs, stops, starts and writes nothing.
# It prints a short report. Copy the whole output (or screenshot it) and send it back.
# It prints no passwords. Delete any line you do not want to share before sending.

$os  = Get-CimInstance Win32_OperatingSystem
$cs  = Get-CimInstance Win32_ComputerSystem
$cpu = Get-CimInstance Win32_Processor
"== System"
"Name: $($cs.Name) | Model: $($cs.Manufacturer) $($cs.Model)"
"OS: $($os.Caption) $($os.Version) build $($os.BuildNumber)"
"Up since: $($os.LastBootUpTime) | days up: $([math]::Round(((Get-Date) - $os.LastBootUpTime).TotalDays, 1))"
"== CPU"
$cpu | ForEach-Object { "$($_.Name.Trim()) | cores $($_.NumberOfCores) | threads $($_.NumberOfLogicalProcessors) | virtualization in firmware $($_.VirtualizationFirmwareEnabled)" }
$load = (Get-Counter '\Processor(_Total)\% Processor Time' -SampleInterval 2 -MaxSamples 5).CounterSamples.CookedValue
"CPU load now, 10 second average: $([math]::Round(($load | Measure-Object -Average).Average)) percent"
"== Memory"
"Total GB: $([math]::Round($cs.TotalPhysicalMemory / 1GB, 1)) | free GB: $([math]::Round($os.FreePhysicalMemory / 1MB, 1))"
"== Disks"
Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" | ForEach-Object { "$($_.DeviceID) size GB $([math]::Round($_.Size / 1GB)) | free GB $([math]::Round($_.FreeSpace / 1GB))" }
Get-PhysicalDisk -ErrorAction SilentlyContinue | ForEach-Object { "Physical: $($_.FriendlyName) | $($_.MediaType) | $([math]::Round($_.Size / 1GB)) GB | health $($_.HealthStatus)" }
"== Biggest memory users"
Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 12 | ForEach-Object { "$($_.ProcessName) $([math]::Round($_.WorkingSet64 / 1MB)) MB" }
"== Company services (running state)"
Get-Service | Where-Object { $_.DisplayName -match 'odoo|postgres|SQL|BioTime|ZK|TSplus|Terminal|Apache|nginx|IIS|W3SVC|Docker|vmms|VMware|Backup|Veeam|APC|PowerChute|UPS' } | Sort-Object DisplayName | ForEach-Object { "$($_.Status) | $($_.DisplayName)" }
"== Virtualization"
$hv = Get-CimInstance -Namespace root\virtualization\v2 -ClassName Msvm_ComputerSystem -ErrorAction SilentlyContinue | Where-Object { $_.Caption -eq 'Virtual Machine' }
if ($hv) { $hv | ForEach-Object { "Hyper-V VM: $($_.ElementName) | state $($_.EnabledState)" } } else { "Hyper-V VMs: none found or Hyper-V not installed" }
"Hyper-V running: " + [bool](Get-Service vmms -ErrorAction SilentlyContinue | Where-Object Status -eq Running)
"VMware processes: " + ((Get-Process -Name vmware*, vmx* -ErrorAction SilentlyContinue | Select-Object -ExpandProperty ProcessName -Unique) -join ', ')
"Docker installed: " + [bool](Get-Command docker -ErrorAction SilentlyContinue)
"WSL: " + ((wsl.exe -l -v 2>$null) -join ' ').Replace("`0", '')
"== Power protection"
$ups = Get-CimInstance Win32_Battery -ErrorAction SilentlyContinue
if ($ups) { $ups | ForEach-Object { "Battery or UPS seen by Windows: $($_.Name) | charge $($_.EstimatedChargeRemaining) percent | status $($_.BatteryStatus)" } } else { "No UPS connected to Windows by USB (a UPS may still exist without a data cable)" }
"== Network"
Get-NetIPConfiguration | Where-Object IPv4Address | ForEach-Object { "$($_.InterfaceAlias) | $($_.IPv4Address.IPAddress -join ', ') | gateway $($_.IPv4DefaultGateway.NextHop -join ', ')" }
"Public address seen outside: " + (try { (Invoke-RestMethod https://api.ipify.org -TimeoutSec 10) } catch { 'no answer' })
"== The VMware address 192.168.8.20 (connection test only)"
foreach ($p in 22, 80, 443, 902, 3389, 5480, 8069) { $c = New-Object Net.Sockets.TcpClient; $ok = $c.ConnectAsync('192.168.8.20', $p).Wait(1500); "port $p open: $($ok -and $c.Connected)"; $c.Close() }
try { $t = (Invoke-WebRequest -UseBasicParsing "http://192.168.8.20/" -TimeoutSec 5).Content; if ($t -match '<title>([^<]*)</title>') { "web title: $($Matches[1])" } } catch { "no web page on port 80" }
