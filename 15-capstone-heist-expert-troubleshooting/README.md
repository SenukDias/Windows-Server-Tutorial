---
title: "Mission 15: Expert Diagnostics & The Capstone Heist"
nav_order: 17
---

![Mission 15 Banner](../images/chapters/ch15-banner.svg)

# 🏆 Mission 15: Expert Kernel & Wire Diagnostics (`dtrace`, Sysinternals, `pktmon`) & *The Leonida Reserve Heist*

> 🌴 **GTA VI Syndicate Briefing — 03:42 AM: All Alarms Red Across Leonida**
>
> *"Wake up! Somebody inside the building triggered a seven-layer sabotage across `ad.leonida.vc` twenty minutes before Boobie's waterfront escrow closes and Real Dimez drops their album stream! Event Viewer alone won't cut it at Tier-3—tonight you trace live syscalls inside the Windows Server 2025 kernel with native `dtrace`, hunt poisoned registry handles in `ProcMon`, pull raw `pktmon` wire captures straight into Wireshark, and clear all seven outages without peeking at the mole's script. Fix all seven layers, hit `7 / 7 [PASS]`, and the crown of Leonida is yours."*
> — **Cal Hampton** (`c.hampton`), **Lucia Caminos** (`adm-lucia`), **Jason Duval** (`adm-jason`), & **Raul Bautista** (`r.bautista`) — Full Syndicate War Room
>
> * ⏱️ **Estimated Mission Time:** 120–150 Minutes
> * 🎯 **Target Lab Nodes:** Full `ad.leonida.vc` Fleet (`VC-DC01`, `VC-DC02-CORE`, `VC-WAC01`, `VC-FS01`, `VC-WEB01`, `VC-PAW01`, `KEYS-RODC01`)
> * 📘 **Official Microsoft Learn References:**
>   * [DTrace on Windows (Native Inbox Tool in Windows Server 2025)](https://learn.microsoft.com/en-us/windows-hardware/drivers/devtest/dtrace)
>   * [What's New in Windows Server 2025 — Native DTrace Integration](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-in-windows-server-2025)
>   * [Packet Monitor (`pktmon`) Architecture & Wireshark Conversion](https://learn.microsoft.com/en-us/windows-server/networking/technologies/pktmon/pktmon)
>   * [Windows Sysinternals Administrator Reference (`ProcMon`, `ProcExp`, `TCPView`, `PsExec`)](https://learn.microsoft.com/en-us/sysinternals/)

---

## 🏗️ Tier-3 Forensic Escalation Ladder & Capstone Pipeline

When standard MMC consoles show green lights yet production apps still fail, Kingpin-level engineers drop below the GUI to inspect **live syscalls**, **Win32 object handles**, and **raw network frames**:

```mermaid
flowchart LR
    subgraph TOOLS["🔬 Windows Server 2025 Deep Forensics Stack"]
        DT["1. Native dtrace.exe\nRing-0 Syscall & Process Probes"]
        SYS["2. Sysinternals Suite\nProcMon • ProcExp • TCPView • PsExec -s"]
        PKT["3. Inbox pktmon.exe\nNIC + vSwitch Drop Capture -> .pcapng"]
    end

    subgraph HEIST["🔥 Capstone: The Leonida Reserve Heist"]
        INJ["Invoke-LeonidaChaos.ps1\n7 Hidden Enterprise Faults"]
        TRI["Blind Tri-Mode Triage\nDesktop GUI + WAC v2 + PowerShell"]
        GRD["Test-LeonidaHealth.ps1\nAutomated 7 / 7 Scorecard"]
    end

    DT --> TRI
    SYS --> TRI
    PKT --> TRI
    INJ -->|"7-Star Outage"| TRI
    TRI -->|"Remediate & Re-Test"| GRD
```

---

## 15.1 Native `dtrace` on Windows Server 2025 (Real-Time Kernel & Syscall Tracing)

Originally pioneered on Solaris/BSD and ported by Microsoft engineers, **`dtrace.exe` is now compiled natively into `C:\Windows\System32\dtrace.exe` in Windows Server 2025**—zero external MSI downloads or Windows SDK installations required!

With `dtrace`, Cal Hampton can dynamically instrument **system calls (`syscall:::`)**, **process creation (`proc:::`)**, **kernel ETW events (`etw:::`)**, and **non-VBS Function Boundary Tracing (`fbt:::`)** in production using safe, read-only C/AWK-style `D` one-liners that aggregate histograms right inside kernel memory!

### 🔧 Hands-On Lab: Enabling BCD `dtrace` & Running Live Syscall One-Liners

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Correlate Kernel Tracing with Performance & Resource Monitor (`VC-DC01` / `VC-FS01`)**:
   * Enable the BCD `dtrace` boot flag once (via an elevated terminal: `bcdedit /set dtrace on`) and restart the target server.
   * Open **Resource Monitor (`resmon.exe`) → CPU & Disk** tabs alongside **Performance Monitor (`perfmon.exe`) → Data Collector Sets → Event Trace Sessions** to observe active kernel ETW/DTrace instrumentation sessions visually.
   * Launch an elevated **Windows Terminal** on Desktop Experience to run bounded `dtrace.exe` probes side-by-side while watching `resmon.exe` handle activity!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> ⚠️ **Honest WAC Engineering Note:** Always attach a self-terminating timer probe (`tick-10sec { exit(0); }`) when running `dtrace.exe` inside WAC's browser **PowerShell** console or `Invoke-Command`, because an unbounded `dtrace` loop waits forever for `Ctrl + C`!

1. **Spot Runaway Syscall Spikes on Headless `VC-WEB01`**:
   * Browse to `https://vc-wac01.ad.leonida.vc` → select **`VC-WEB01.ad.leonida.vc`** → open **Performance Monitor** in the left **Tools** blade.
   * Plot **Processor → `% Privileged Time`** (kernel-mode CPU time!). Whenever `% Privileged Time` spikes above `30%`, switch to WAC's **PowerShell** blade and execute a 10-second `dtrace` syscall frequency aggregation to unmask the exact offending executable!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Confirm native inbox dtrace.exe binary in Windows Server 2025 System32
Get-Command C:\Windows\System32\dtrace.exe | Select-Object Name, Source, Version

# 2. Enable the Windows Kernel DTrace Driver in Boot Configuration Data (requires 1 reboot)
bcdedit.exe /set "{current}" dtrace on
bcdedit.exe /enum "{current}" | Select-String 'dtrace'
# Restart-Computer -Force

# 3. After reboot, list available Windows DTrace providers & probes (syscall, proc, etw, profile)
dtrace.exe -l | Select-Object -First 25

# 4. One-Liner #1: Rank top processes hammering the Windows Server 2025 kernel by syscall count over 10 seconds!
dtrace.exe -n 'syscall:::entry { @[execname] = count(); } tick-10sec { printa(@); exit(0); }'

# 5. One-Liner #2: Catch every short-lived child process spawned on the server in real time (15-second window)
dtrace.exe -n 'proc:::exec-success { printf("%Y -> PID %d launched: %s\n", walltimestamp, pid, curpsinfo->pr_psargs); } tick-15sec { exit(0); }'

# 6. One-Liner #3: Build a power-of-2 nanosecond latency histogram of NtCreateFile syscalls for lsass.exe / w3wp.exe!
dtrace.exe -n 'syscall::NtCreateFile:entry { self->ts = timestamp; } syscall::NtCreateFile:return /self->ts/ { @latency[execname] = quantize(timestamp - self->ts); self->ts = 0; } tick-10sec { exit(0); }'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> 🚨 **Incident Report:** Cal runs `dtrace.exe -l` on `VC-WEB01`, and it immediately exits with **`dtrace: failed to initialize dtrace: DTrace device not available`**—OR `syscall:::` probes work great, yet low-level `fbt:nt::` (Function Boundary Tracing) probes return `0` matches!
>
> * **🔎 Root Causes & Diagnostics:**
>   1. **Pending Reboot After `bcdedit /set dtrace on`:** The kernel `dtrace.sys` driver only initializes during early boot when the BCD `dtrace = Yes` flag is active.
>   2. **VBS / HVCI Protects Kernel Code Pages from FBT Patching:** Remember [Mission 12.1](../12-zero-trust-hardening-secured-core/README.md#121-secured-core-server-vbs-hvci--credential-guard)! When **HVCI** is running (`VTL1`), hypervisor page tables forbid dynamically rewriting instructions inside `ntoskrnl.exe` (`W^X`), intentionally disabling invasive `fbt:::` instruction patching while keeping **`syscall:::`**, **`proc:::`**, **`profile:::`**, and **`etw:::`** probes safe! Never disable HVCI in production—use `syscall:::` and `etw:::` on Secured-Core hosts, and reserve raw `fbt:::` kernel debugging for isolated crash-lab clones!
> * **🖥️ Desktop GUI Fix:** Check `msinfo32.exe` (*Virtualization-based security*) and verify reboot completion in Task Manager → **Performance → Up time**.
> * **🌐 WAC Web Fix:** Open `VC-WEB01` → **PowerShell** and run `bcdedit /enum "{current}"` to verify `dtrace Yes`, then trigger **Overview → Restart** if the host hasn't rebooted since enabling BCD `dtrace`.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # Verify whether the dtrace kernel driver service is loaded & running
>   Get-CimInstance -ClassName Win32_SystemDriver -Filter "Name='dtrace'" |
>       Select-Object Name, State, Status, StartMode
>   ```

---

## 15.2 Sysinternals Masterclass (`ProcMon`, `ProcExp`, `TCPView` & `PsExec -s`)

When a service crashes silently with `Access is denied` or a hidden registry lock blocks an application, **Microsoft Sysinternals** exposes every registry query, file `CreateFile` result, DLL handle, socket owner, and `SYSTEM` token on the box:

* **Process Monitor (`ProcMon64.exe`)**: Filter **`Result is ACCESS DENIED`** or **`Result is NAME NOT FOUND`** to pinpoint broken NTFS/Registry ACLs or rogue configuration keys in under 10 seconds—even headlessly on **Server Core** via `/BackingFile`!
* **Process Explorer (`ProcExp64.exe`)**: Press `Ctrl + F` to find which PID holds an exclusive lock on a studio `.wav` file or `.dll` without rebooting `VC-FS01`.
* **TCPView (`tcpview64.exe`)**: Live visual table of every `TCP` and `UDP` endpoint (`UDP/443` `SMB over QUIC`, `TCP/22` `sshd.exe`, `TCP/88` `lsass.exe`).
* **`PsExec64.exe -i -s`**: Spawns a shell as **`NT AUTHORITY\SYSTEM`** so Jason can test exactly what a computer startup GPO, Scheduled Task, or `dMSA` sees on the network!

### 🔧 Hands-On Lab: Hunting `ACCESS DENIED` & Hidden Registry Locks

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI](../images/screenshots/ch15/desktop.svg)

1. **Install Sysinternals Suite via Native WS 2025 `winget` (`VC-DC01` / `VC-PAW01`)**:
   * Open Windows Terminal and run `winget install --id Microsoft.Sysinternals --accept-package-agreements --accept-source-agreements` *(or launch directly via `\\live.sysinternals.com\tools` if internet-connected)*.
2. **Hunt Hidden Failures in Process Monitor (`ProcMon64.exe`)**:
   * Launch **`Procmon64.exe`** → click **Filter → Drop Filtered Events** *(critical on busy servers so filtered-out noise doesn't eat RAM!)*.
   * Press `Ctrl + L` to open **Process Monitor Filter** and add two laser-focused rules:
     * `[Result] [is] [ACCESS DENIED] → [Include]` → click **Add**.
     * `[Path] [contains] [LeonidaChaos] → [Include]` → click **Add** → click **OK**.
   * Reproduce the failing service start or vault check: `ProcMon` immediately highlights the exact `RegOpenKey` or `CreateFile` path, user impersonation SID, and call stack!
3. **Inspect Live Sockets & File Locks (`tcpview64.exe` & `procexp64.exe`)**:
   * Open **`tcpview64.exe`** on `VC-FS01` / `VC-DC01` to verify active `TCP/88` (Kerberos), `TCP/22` (`sshd.exe`), and `UDP/443` (QUIC) listeners.
   * Open **`procexp64.exe` → Find → Find Handle or DLL (`Ctrl + F`)** and search `StudioDrops` to see which process holds an open SMB file handle.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web](../images/screenshots/ch15/wac.svg)

1. **Find Locked File Handles on Headless Server Core (`Processes` Blade)**:
   * Windows Admin Center v2 builds `ProcExp`'s handle hunter straight into the browser! Connect to **`VC-WEB01.ad.leonida.vc`** (or **`VC-FS01`**) → click **Processes**.
   * Click the **Find Handles** tab at the top, type a locked path or `.dll` name (e.g., `portal` or `w3wp`), and inspect or terminate the locking process without RDP!
2. **Inspect & Edit Remote Registry Hives in Browser (`Registry` Blade)**:
   * Click **Registry** in the left **Tools** blade on `VC-DC01` and expand **`HKEY_LOCAL_MACHINE\SOFTWARE`** to hunt or delete rogue keys (keep this tool memorized for *The Leonida Reserve Heist* in Section 15.4!).

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI](../images/screenshots/ch15/cli.svg)

```powershell
# 1. Headless Server Core ProcMon Capture Pattern (Disk-backed .pml — NEVER exhausts server RAM!)
# Captures 15 seconds of kernel/registry/file activity on headless VC-WEB01, then cleanly stops & unloads:
$PmlPath = 'C:\Temp\VC-WEB01-BootTrace.pml'
New-Item -Path 'C:\Temp' -ItemType Directory -Force | Out-Null

if (Get-Command Procmon64.exe -ErrorAction SilentlyContinue) {
    Start-Process -FilePath 'Procmon64.exe' -ArgumentList "/AcceptEula /Quiet /Minimized /BackingFile `"$PmlPath`""
    Start-Sleep -Seconds 15
    Start-Process -FilePath 'Procmon64.exe' -ArgumentList '/Terminate' -Wait
    Write-Host "[OK] Saved headless trace to $PmlPath — copy to VC-PAW01 to filter visually in ProcMon GUI!" -ForegroundColor Green
}

# 2. Step into NT AUTHORITY\SYSTEM (VC-FS01$ machine identity) via PsExec to test machine-context share/cert access
if (Get-Command PsExec64.exe -ErrorAction SilentlyContinue) {
    PsExec64.exe -accepteula -s pwsh.exe -NoProfile -Command "whoami; klist"
}

# 3. Native PowerShell TCPView Equivalent: Map listening ports directly to Process Name & Service!
Get-NetTCPConnection -State Listen |
    Where-Object LocalPort -in 22, 53, 80, 88, 389, 443, 445, 636, 3389, 5985 |
    Select-Object LocalAddress, LocalPort, OwningProcess,
        @{N='ProcessName'; E={(Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue).ProcessName}} |
    Sort-Object LocalPort | Format-Table -AutoSize
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> 🚨 **Incident Report:** An intern opened `Procmon64.exe` over RDP on `VC-FS01`, disconnected their RDP session without closing it, and two hours later `VC-FS01` froze with **99% RAM & `pagefile.sys` exhaustion**!
>
> * **🔎 Root Cause & Diagnostics:**
>   * By default, `ProcMon` stores millions of captured events in **Virtual Memory (`pagefile.sys`)** and retains even filtered-out events unless **Filter → Drop Filtered Events** is checked! On a busy file server or Domain Controller generating 80,000 events/sec, an unattended GUI session fills RAM + Pagefile in minutes!
> * **🖥️ Desktop GUI Fix:** Before starting long captures in `ProcMon`, ALWAYS click **File → Backing Files... → Use file named:** `D:\Temp\Trace.pml` AND enable **Filter → Drop Filtered Events**!
> * **🌐 WAC Web Fix:** Connect to `VC-FS01` via `https://vc-wac01.ad.leonida.vc` → **Processes**, sort by **Memory (Working Set)** descending, select `Procmon64.exe`, and click **End process**.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # Gracefully ask a runaway ProcMon instance to flush & exit, or force-kill if unresponsive
>   Invoke-Command -ComputerName 'VC-FS01' -ScriptBlock {
>       if (Get-Process -Name 'Procmon64' -ErrorAction SilentlyContinue) {
>           Stop-Process -Name 'Procmon64' -Force
>       }
>   }
>   ```

---

## 15.3 Inbox Network Packet Capture with `pktmon` & Wireshark Forensics

Packets never lie. When Kerberos rejects a ticket, DNS returns a poisoned IP, or a hidden firewall rule silently drops `UDP/443` **SMB over QUIC** datagrams, **inbox Packet Monitor (`pktmon.exe`)** captures the exact wire truth on any Windows Server 2025 Desktop or Server Core node—**without installing risky third-party NDIS packet drivers**!

Even better, `pktmon` hooks multiple layers of the Windows networking stack simultaneously (physical NIC → Switch Embedded Team → Hyper-V vSwitch → Windows Filtering Platform firewall!), explicitly recording **why** a packet was dropped (`--drop-only`) and converting `.etl` captures straight to **Wireshark `.pcapng`** (`pktmon etl2pcap`)!

### 🔧 Hands-On Lab: Capturing Wire Traffic & Decoding `.pcapng` in Wireshark

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Install Wireshark on Your Admin Workstation (`VC-PAW01`)**:
   * On `VC-PAW01` *(not on your Domain Controllers!)*, install Wireshark via `winget install WiresharkFoundation.Wireshark`.
2. **Analyze Exported `.pcapng` Captures Using Cal Hampton's 4 Golden Filters**:
   * Open the `.pcapng` file exported from WAC Packet Monitoring (Mode B) or `pktmon etl2pcap` (Mode C) in **Wireshark** and test these four surgical display filters:
     * **`kerberos.error_code`** → Instantly reveals `KRB5KRB_AP_ERR_SKEW (37)` (clock drift / `W32Time` dead!), `KDC_ERR_PREAUTH_REQUIRED (25)` (normal step 1), or `KDC_ERR_CLIENT_REVOKED (18)` (disabled/locked AD user like `b.ike`!).
     * **`dns && dns.qry.name contains "leonida.vc"`** → Inspect exact DNS `A`/`SRV` answers returned by `10.60.10.10` (`VC-DC01`).
     * **`quic || udp.port == 443`** → Verify TLS 1.3 `Client Hello` (`ALPN: smb`) for **SMB over QUIC**—if you see outbound `Client Hello` packets with zero replies, check `pktmon` drop logs on `VC-FS01`!
     * **`tcp.port == 22 && tcp.flags.reset == 1`** → Proves the target host is reachable at Layer-3 IP, but `sshd.exe` is stopped (`TCP RST, ACK`).

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. **Run a Browser-Driven Packet Capture on `VC-DC01` or `VC-FS01`**:
   * Browse to `https://vc-wac01.ad.leonida.vc` → select **`VC-DC01.ad.leonida.vc`** → click **Packet Monitoring** in the left **Tools** blade.
   * Click **New capture** and configure surgical filters so you only capture relevant syndicate protocols:
     * **IP Addresses:** `10.60.10.10`, `10.60.10.20`, `10.60.20.10` *(optional; leave blank to capture all peers)*
     * **Protocols & Ports:** `53` (DNS), `88` (Kerberos), `389` (LDAP), `443` (HTTPS / SMB over QUIC), `445` (SMB)
   * Click **Start**, reproduce the failing logon/DNS/SMB request, and click **Stop**.
2. **1-Click Wireshark `.pcapng` Download**:
   * WAC immediately displays top talkers, protocols, and **Dropped Packets** right inside the browser table! Click **Download → `.pcapng` (Wireshark format)** to pull the converted capture straight onto `VC-PAW01`!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Always clear any leftover pktmon filters before starting a fresh forensic capture
pktmon.exe filter remove

# 2. Define surgical kernel-level capture filters (DNS, Kerberos, SSH, HTTPS/SMB-QUIC, SMB)
pktmon.exe filter add Leonida-DNS      -p 53
pktmon.exe filter add Leonida-Kerberos -p 88
pktmon.exe filter add Leonida-SSH      -p 22
pktmon.exe filter add Leonida-QUIC     -t UDP -p 443
pktmon.exe filter add Leonida-SMB      -t TCP -p 445
pktmon.exe filter list

# 3. Capture full-payload packets (--pkt-size 0) into a circular buffer, reproduce issue, then stop!
New-Item -Path 'C:\Temp' -ItemType Directory -Force | Out-Null
pktmon.exe start --capture --pkt-size 0 --file-name 'C:\Temp\LeonidaHeist.etl'

Write-Host 'Capturing wire frames + firewall drop reasons for 10 seconds...' -ForegroundColor Cyan
Start-Sleep -Seconds 10

pktmon.exe stop

# 4. Convert native Windows .etl directly into Wireshark .pcapng!
pktmon.exe etl2pcap 'C:\Temp\LeonidaHeist.etl' --out 'C:\Temp\LeonidaHeist.pcapng'

# 5. Bonus Superpower: Print human-readable dropped packets (e.g., silent Windows Firewall blocks!) straight to CLI:
pktmon.exe etl2txt 'C:\Temp\LeonidaHeist.etl' --out 'C:\Temp\LeonidaDrops.txt'
Select-String -Path 'C:\Temp\LeonidaDrops.txt' -Pattern 'Drop' | Select-Object -First 10

# Clean up filters when done
pktmon.exe filter remove
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> 🚨 **Incident Report:** Lucia opened `LeonidaHeist.pcapng` in Wireshark on `VC-PAW01`, but every Kerberos `AS-REQ` and DNS response says **`[Packet size limited during capture: Kerberos truncated]`**—OR `pktmon start` fails with **`Packet Monitor is already running`**!
>
> * **🔎 Root Causes & Fixes:**
>   1. **128-Byte Default Snaplen Truncation:** By default, `pktmon start --capture` truncates every frame at **`128` bytes** (enough for Ethernet + IP + TCP/UDP headers, *not* enough for large Kerberos PAC tickets, LDAP queries, or TLS certificate chains!). Pass **`--pkt-size 0`** whenever you need Wireshark to decode full application-layer payloads!
>   2. **Orphaned Capture Session:** An earlier remote session disconnected before running `pktmon stop`.
> * **🖥️ Desktop GUI Fix:** In Wireshark, verify `Frame X: N bytes on wire == N bytes captured`; re-export after capturing with full packet size.
> * **🌐 WAC Web Fix:** Open **Packet Monitoring** in WAC → click **Stop** / **Delete** on any active stale session, and check **Capture entire packet** under Advanced options before starting a deep Kerberos capture.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # Stop any orphaned session, reset counters, and unload the pktmon ETW driver cleanly
>   pktmon.exe stop
>   pktmon.exe filter remove
>   pktmon.exe unload
>   ```

---

## 15.4 🏆 FINAL CAPSTONE MISSION: *"THE LEONIDA RESERVE HEIST"* (7-Layer Chaos Drill)

Everything you built from **Mission 00 through Mission 15** comes down to this night.

### 📜 Rules of Engagement
1. **No Peeking at the Injector Source!** Run [`../scripts/15-chaos-drill/Invoke-LeonidaChaos.ps1`](../scripts/15-chaos-drill/Invoke-LeonidaChaos.ps1) inside your isolated `ad.leonida.vc` lab (`VC-DC01`) without reading its code first! *(Safety Guardrail: The script refuses to run outside `ad.leonida.vc` and requires the explicit `-IConfirmThisIsAnIsolatedLab` switch.)*
2. **Run the Automated Scorecard:** Execute [`../scripts/15-chaos-drill/Test-LeonidaHealth.ps1`](../scripts/15-chaos-drill/Test-LeonidaHealth.ps1) to view your live 7-layer telemetry status (`0 / 7` at the start of the heist).
3. **Triage Across All Three Modes:** Use your Desktop MMC consoles, Windows Admin Center v2 (`https://vc-wac01.ad.leonida.vc`), PowerShell 7, `dtrace`, `ProcMon`, and `pktmon` to diagnose and repair every broken layer.
4. **Progressive Spoiler System:** Try solving all 7 outages on your own first! If you get stuck on any layer, expand **🕵️ Cal Hampton's Field Clue** first; only open **🔓 Kingpin Solution Walkthrough** when you want to verify your remediation across all three management planes.

### 🔧 Step 1: Detonate the 7-Star Chaos Injector & Run Initial Triage

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Snapshot & Trigger the Outage**:
   * *(Optional)* Take a quick Hyper-V checkpoint of `VC-DC01` before starting.
   * Open an elevated terminal on `VC-DC01` to trigger `Invoke-LeonidaChaos.ps1 -IConfirmThisIsAnIsolatedLab` (see Mode C), then close the script window and open your Mode A War Room consoles on `VC-DC01` or `VC-PAW01`:
     * **Server Manager → Local Server → Services & Events**
     * **DNS Manager (`dnsmgmt.msc`)**
     * **Active Directory Users and Computers (`dsa.msc`)**
     * **Group Policy Management (`gpmc.msc`)**
     * **Windows Defender Firewall with Advanced Security (`wf.msc`)**
     * **Sysinternals Process Monitor (`Procmon64.exe`) / Registry Editor (`regedit.exe`)**

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. **Sweep the Sabotaged Node from Browser (`https://vc-wac01.ad.leonida.vc`)**:
   * Connect to **`VC-DC01.ad.leonida.vc`** inside Windows Admin Center v2 and perform a systematic Tier-3 triage sweep across these 6 tools:
     1. **DNS** → Inspect `ad.leonida.vc` Forward Lookup Zone records.
     2. **Services** → Sort by `Status` / `Startup Type` to spot stopped or disabled infrastructure daemons.
     3. **Active Directory** → Check VIP executive account states in `OU=Executive_Board`.
     4. **Firewall** → Inspect **Inbound rules** for suspicious newly planted `Block` rules.
     5. **Packet Monitoring** → Check dropped `UDP/443` or `TCP/22` packets.
     6. **Registry** → Inspect `HKEY_LOCAL_MACHINE\SOFTWARE` for unauthorized lockdown markers.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Detonate the 7-Layer Syndicate Sabotage Drill on VC-DC01 (isolated ad.leonida.vc lab ONLY!)
Set-Location C:\Windows-Server-Tutorial
.\scripts\15-chaos-drill\Invoke-LeonidaChaos.ps1 -IConfirmThisIsAnIsolatedLab

# 2. Run the Automated 7-Layer Health Grader to see your initial 0 / 7 Wanted Level report!
.\scripts\15-chaos-drill\Test-LeonidaHealth.ps1

# 3. After fixing each outage below, re-run Test-LeonidaHealth.ps1 until you hit 7 / 7 [PASS]!
```

</details>

---

### 🧩 Step 2: Hunt & Neutralize All 7 Syndicate Outages

#### 🔴 Outage Layer 1 — *Only Raw Records* Portal Blackhole (`1. DNS`)
> **📻 Incoming Panic Call from Dre'Quan Priest (`d.priest`):** *"Real Dimez's pre-save stream goes live in ten minutes and nobody in Vice City can load `portal.ad.leonida.vc`! `VC-WEB01` (`10.60.10.25`) is up and IIS is humming, so why is every browser timing out?!"*

<details markdown="1">
<summary>🕵️ Cal Hampton's Field Clue — Layer 1: Portal Name Resolution</summary>

Query `portal.ad.leonida.vc` and compare the returned IPv4 address against the canonical IP for `VC-WEB01` in the [GTA VI Lore & Directory Map](../appendices/gtavi-lore-directory-map.md) (`10.60.10.25`). Somebody poisoned the `A` record inside the `ad.leonida.vc` forward lookup zone to point at a dead blackhole IP (`10.60.10.254`)!

</details>

<details markdown="1">
<summary>🔓 Kingpin Solution Walkthrough — Layer 1: Portal Name Resolution</summary>

* **🖥️ Desktop Fix (`dnsmgmt.msc`):** Open **DNS Manager** → expand `VC-DC01 → Forward Lookup Zones → ad.leonida.vc` → double-click the **`portal`** Host (`A`) record → change IP address from `10.60.10.254` back to **`10.60.10.25`** → click **OK**, then flush local cache (`ipconfig /flushdns`).
* **🌐 Browser Gateway Fix:** Open `VC-DC01` → **DNS → Forward lookup zones → `ad.leonida.vc`**, select the `portal` `A` record (`10.60.10.254`), edit or recreate it pointing to **`10.60.10.25`**.
* **⚡ Terminal Fix:**
  ```powershell
  Remove-DnsServerResourceRecord -ZoneName 'ad.leonida.vc' -RRType 'A' -Name 'portal' -Force
  Add-DnsServerResourceRecordA   -ZoneName 'ad.leonida.vc' -Name 'portal' -IPv4Address '10.60.10.25'
  Clear-DnsClientCache
  Resolve-DnsName -Name 'portal.ad.leonida.vc' -Type A
  ```

</details>

---

#### 🔴 Outage Layer 2 — Kerberos Time-Bomb (`2. Time Sync`)
> **📻 Incoming Alert from Cal Hampton (`c.hampton`):** *"My PDC Emulator NTP monitor just went dark! If `VC-DC01`'s clock drifts past five minutes, every Kerberos ticket from Ocean Beach to Brian Heder's boatyard dies with `KRB_AP_ERR_SKEW`!"*

<details markdown="1">
<summary>🕵️ Cal Hampton's Field Clue — Layer 2: Authoritative Time Sync</summary>

Inspect the **Windows Time (`W32Time`)** service state AND its **Startup Type**! Simply starting a service isn't enough for `Test-LeonidaHealth.ps1` if the mole also set its Startup Type to `Disabled`!

</details>

<details markdown="1">
<summary>🔓 Kingpin Solution Walkthrough — Layer 2: Authoritative Time Sync</summary>

* **🖥️ Desktop Fix (`services.msc`):** Open **Services (`services.msc`)** → double-click **Windows Time (`W32Time`)** → change **Startup type** from `Disabled` to **`Automatic`** → click **Apply** → click **Start** → **OK**.
* **🌐 Browser Gateway Fix:** Open `VC-DC01` → **Services** → select **`W32Time` (Windows Time)** → click **Settings** → set **Startup type: `Automatic (Delayed Start)` or `Automatic`** → **Save**, then click **Start**.
* **⚡ Terminal Fix:**
  ```powershell
  Set-Service  -Name 'W32Time' -StartupType Automatic
  Start-Service -Name 'W32Time'
  w32tm.exe /resync /rediscover
  ```

</details>

---

#### 🔴 Outage Layer 3 — Midnight Escrow Lockout (`3. AD Identity`)
> **📻 Incoming Rage Call from Boobie Ike (`b.ike`):** *"I'm sitting at the *Jack of Hearts* VIP table trying to sign a \$14 million Ocean Drive deed and Windows says my account is disabled! Fix my login right now!"*

<details markdown="1">
<summary>🕵️ Cal Hampton's Field Clue — Layer 3: Boobie Ike Midnight Lockout</summary>

Security Event `4625` (`0xC0000072`) / `4725` on `VC-DC01` confirms someone explicitly disabled `b.ike` inside `OU=Executive_Board,OU=ViceCity,DC=ad,DC=leonida,DC=vc`.

</details>

<details markdown="1">
<summary>🔓 Kingpin Solution Walkthrough — Layer 3: Boobie Ike Midnight Lockout</summary>

* **🖥️ Desktop Fix (`dsa.msc` / `dsac.exe`):** Open **Active Directory Users and Computers (`dsa.msc`)** → `ad.leonida.vc → ViceCity → Executive_Board` → right-click **Boobie Ike (`b.ike`)** → click **Enable Account**.
* **🌐 Browser Gateway Fix:** Open `VC-DC01` → **Active Directory** → search **`b.ike`**, select **Boobie Ike**, and click **Enable**.
* **⚡ Terminal Fix:**
  ```powershell
  Enable-ADAccount -Identity 'b.ike'
  Get-ADUser -Identity 'b.ike' -Properties Enabled | Select-Object SamAccountName, Enabled
  ```

</details>

---

#### 🔴 Outage Layer 4 — Leonida Keys Maritime QUIC Blackout (`4. SMB over QUIC`)
> **📻 Incoming Radio Call from Brian Heder (`b.heder`):** *"Boatyard's cut off! My Keys laptop can resolve `vc-fs01.ad.leonida.vc`, TLS cert is valid, VPN-less **SMB over QUIC** worked fine at dusk—now every `UDP/443` handshake vanishes into thin air!"*

<details markdown="1">
<summary>🕵️ Cal Hampton's Field Clue — Layer 4: Keys Maritime QUIC Blackout</summary>

Remember: explicit **Block** rules in Windows Defender Firewall always override **Allow** rules! Run `pktmon` drop capture or inspect inbound `UDP` port `443` firewall rules for a rogue rule starting with `CHAOS-...`.

</details>

<details markdown="1">
<summary>🔓 Kingpin Solution Walkthrough — Layer 4: Keys Maritime QUIC Blackout</summary>

* **🖥️ Desktop Fix (`wf.msc`):** Open **Windows Defender Firewall with Advanced Security (`wf.msc`) → Inbound Rules**, sort by **Action (`Block`)** or **Local Port (`443`)**, right-click **`CHAOS-Block-QUIC-443`**, and click **Delete** (or **Disable Rule**).
* **🌐 Browser Gateway Fix:** Open `VC-DC01` (where the drill ran) → **Firewall → Inbound rules**, search **`CHAOS-Block-QUIC-443`**, and click **Disable** or **Delete**.
* **⚡ Terminal Fix:**
  ```powershell
  Get-NetFirewallRule -DisplayName 'CHAOS-Block-QUIC-443' -ErrorAction SilentlyContinue |
      Remove-NetFirewallRule
  ```

</details>

---

#### 🔴 Outage Layer 5 — Vice City Security Baseline Drift (`5. Group Policy`)
> **📻 Incoming Alert from Lucia Caminos (`adm-lucia`):** *"Servers in `OU=ViceCity` just dropped our baseline policy settings during background refresh! The GPO object `GPO-ViceCity-Baseline` still exists in SYSVOL—why isn't `OU=ViceCity` applying it?"*

<details markdown="1">
<summary>🕵️ Cal Hampton's Field Clue — Layer 5: Vice City Baseline Policy Drift</summary>

A GPO wasn't deleted—its **GPO Link (`Link Enabled`)** on `OU=ViceCity,DC=ad,DC=leonida,DC=vc` was toggled to `No` (`false`)!

</details>

<details markdown="1">
<summary>🔓 Kingpin Solution Walkthrough — Layer 5: Vice City Baseline Policy Drift</summary>

* **🖥️ Desktop Fix (`gpmc.msc`):** Open **Group Policy Management (`gpmc.msc`)** → expand `Forest: ad.leonida.vc → Domains → ad.leonida.vc → ViceCity` → right-click the **`GPO-ViceCity-Baseline`** link → click **Link Enabled** (restoring the checkmark!).
* **🌐 Browser Gateway Fix:** *(Recall our WAC Engineering Matrix: `gpmc.msc` or WAC's remote terminal is required for GPO Link management!)* Open `VC-DC01` → remote console tool and run the `Set-GPLink` command below.
* **⚡ Terminal Fix:**
  ```powershell
  if (Get-GPO -Name 'GPO-ViceCity-Baseline' -ErrorAction SilentlyContinue) {
      Set-GPLink -Name 'GPO-ViceCity-Baseline' -Target 'OU=ViceCity,DC=ad,DC=leonida,DC=vc' -LinkEnabled Yes
  }
  gpupdate.exe /force
  ```

</details>

---

#### 🔴 Outage Layer 6 — Remote OpenSSH Access Severed (`6. Remote SSH Access`)
> **📻 Incoming Call from Jason Duval (`svc-ops-jason`):** *"My automation pipeline from `VC-PAW01` just threw `Connection refused` on port `TCP/22`! Native Windows Server 2025 OpenSSH (`sshd`) isn't answering!"*

<details markdown="1">
<summary>🕵️ Cal Hampton's Field Clue — Layer 6: Remote OpenSSH Daemon Down</summary>

A quick `TCPView` or `pktmon` capture on port `22` shows `TCP RST` because no process is listening on `TCP/22`. Check the **`sshd` (OpenSSH SSH Server)** Windows service!

</details>

<details markdown="1">
<summary>🔓 Kingpin Solution Walkthrough — Layer 6: Remote OpenSSH Daemon Down</summary>

* **🖥️ Desktop Fix (`services.msc`):** Open **Services (`services.msc`)** → locate **OpenSSH SSH Server (`sshd`)** → set **Startup type** to **`Automatic`** and click **Start**.
* **🌐 Browser Gateway Fix:** Open `VC-DC01` → **Services** → select **`sshd` (OpenSSH SSH Server)** → click **Start** (and confirm Startup type is `Automatic`).
* **⚡ Terminal Fix:**
  ```powershell
  Set-Service   -Name 'sshd' -StartupType Automatic
  Start-Service -Name 'sshd'
  Get-Service   -Name 'sshd'
  ```

</details>

---

#### 🔴 Outage Layer 7 — Hidden Vault Registry Lockdown (`7. Vault Registry & Replication`)
> **📻 Incoming Encrypted Signal from Raul Bautista (`r.bautista`):** *"One last tripwire. The mole planted a kill-switch registry key under `HKLM\SOFTWARE` keeping the reserve vault locked in tamper mode. Sweep it with `ProcMon` or the Registry blade, neutralize it, and verify AD replication is 100% clean!"*

<details markdown="1">
<summary>🕵️ Cal Hampton's Field Clue — Layer 7: Hidden Vault Registry Tampering</summary>

Filter `ProcMon` for `Path contains LeonidaChaos` (or browse `HKEY_LOCAL_MACHINE\SOFTWARE\LeonidaChaos`) to find the `DWORD` value `VaultLockdownActive = 1`. Delete the rogue key (or set `VaultLockdownActive` to `0`)!

</details>

<details markdown="1">
<summary>🔓 Kingpin Solution Walkthrough — Layer 7: Hidden Vault Registry Tampering</summary>

* **🖥️ Desktop Fix (`regedit.exe`):** Press `Win + R` → `regedit.exe` → navigate to **`HKEY_LOCAL_MACHINE\SOFTWARE\LeonidaChaos`** → delete the `LeonidaChaos` key (or double-click `VaultLockdownActive` and set its value data to **`0`**).
* **🌐 Browser Gateway Fix:** Open `VC-DC01` → **Registry** → expand **`HKEY_LOCAL_MACHINE → SOFTWARE → LeonidaChaos`** → set `VaultLockdownActive` to `0` or delete the key!
* **⚡ Terminal Fix:**
  ```powershell
  Remove-Item -Path 'HKLM:\SOFTWARE\LeonidaChaos' -Recurse -Force -ErrorAction SilentlyContinue
  repadmin.exe /replsummary
  ```

</details>

---

### 🏆 Step 3: Claim the *Kingpin of Leonida* Crown (`7 / 7 [PASS]`)

Once all seven layers are remediated, execute [`../scripts/15-chaos-drill/Test-LeonidaHealth.ps1`](../scripts/15-chaos-drill/Test-LeonidaHealth.ps1) one final time:

```text
🌴 === LEONIDA SYNDICATE INFRASTRUCTURE HEALTH SCORECARD === 🌴
  [PASS] 1. DNS (portal.ad.leonida.vc -> 10.60.10.25)
  [PASS] 2. Time Sync (W32Time Running & Auto)
  [PASS] 3. AD Identity (Boobie Ike b.ike Enabled)
  [PASS] 4. SMB over QUIC (UDP/443 Unblocked)
  [PASS] 5. Group Policy (ViceCity GPO Link Active)
  [PASS] 6. Remote SSH Access (sshd Running)
  [PASS] 7. Vault Registry & Replication Clean

Score: 7 / 7
🏆 0 WANTED STARS! CONGRATULATIONS — YOU ARE KINGPIN OF LEONIDA!
```

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐⭐)

> 🚨 **Incident Report:** You fixed Layer 1 (`portal.ad.leonida.vc` -> `10.60.10.25`) or Layer 6 (`sshd`), yet `Test-LeonidaHealth.ps1` still reports `[FAIL]` on that check—OR `Invoke-LeonidaChaos.ps1` threw a **`SAFETY BLOCK`** exception on launch!
>
> * **🔎 Common Capstone Edge Cases & Rapid Fixes:**
>   1. **`SAFETY BLOCK` Exception:** `Invoke-LeonidaChaos.ps1` verifies two safeguards so nobody ever runs it on a real corporate network: you must pass `-IConfirmThisIsAnIsolatedLab` AND run it on a Domain Controller / domain member joined to `ad.leonida.vc`.
>   2. **Negative / Stale DNS Client Cache (`10.60.10.254`):** Windows caches the old `10.60.10.254` A record locally until its TTL expires! Run `Clear-DnsClientCache` (`ipconfig /flushdns`) before re-running `Test-LeonidaHealth.ps1`.
>   3. **Missing `sshd` or `b.ike` Baseline From Earlier Missions:** If you jumped straight to Mission 15 on a fresh VM without running Mission 02 (`OpenSSH.Server~~~~0.0.1.0`) or Mission 03 ([`Import-LeonidaSyndicateAD.ps1`](../scripts/03-ad-syndicate/Import-LeonidaSyndicateAD.ps1)), install OpenSSH Server and import the GTA VI AD cast first!
> * **🖥️ Desktop GUI Fix:** In `dnsmgmt.msc`, right-click `VC-DC01 → Clear Cache`, and in `dsa.msc` confirm `OU=ViceCity` contains the full Syndicate cast.
> * **🌐 WAC Web Fix:** Check **Roles & features** in WAC to confirm **OpenSSH Server** is installed if `sshd` wasn't listed under **Services**.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # Ensure OpenSSH Server & GTA VI AD Accounts exist if starting Mission 15 on a newly rebuilt VM:
>   Add-WindowsCapability -Online -Name 'OpenSSH.Server~~~~0.0.1.0' -ErrorAction SilentlyContinue
>   Clear-DnsClientCache
>   .\scripts\15-chaos-drill\Test-LeonidaHealth.ps1
>   ```

---

## 👑 Graduation Dossier — Welcome to the Top of Vice City

Take a moment to look back at what you engineered from **Mission 00** to **Mission 15**:
* **Multi-Site Active Directory (`ad.leonida.vc`)** spanning *Vice City HQ*, *Leonida Keys (`KEYS-RODC01`)*, *Port Gellhorn (`PG-CLUST01`)*, and *Grassrivers (`GR-EDGE01/02`)*—upgraded to **Windows Server 2025's 32 KB Database Page Size** and **Delegated MSAs (dMSAs)**.
* **Next-Gen Storage & Networking** powered by **ReFS Native Deduplication**, **SMB over QUIC (TLS 1.3 UDP/443)**, **2-Tier Enterprise PKI (`VC-CA01`)**, **DNSSEC**, **HA DHCP**, **S2D**, **Network ATC**, and **Hyper-V GPU-P**.
* **Zero-Trust & Hybrid Cloud Mastery** featuring **Secured-Core Server**, **Credential Guard**, **Windows LAPS 2025 Passphrases**, **Tier-0 Authentication Policy Silos**, **Azure Arc Zero-Reboot Hotpatching**, **Entra Cloud Sync**, **Azure File Sync**, and **native `dtrace` + `pktmon`** forensics—all mastered across **Desktop GUI**, **Windows Admin Center v2**, and **PowerShell 7**!

> 🎯 *Don't forget to click **"🎯 Mark Mission Complete"** at the top of the web portal (`ws2025.senukdias.tech`) to lock in **16 / 16 (100%) Syndicate Rank**!*

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../14-disaster-recovery-migration-upgrades/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Tri-Mode Rosetta Stone](../images/buttons/tri-mode-rosetta.svg)](../appendices/tri-mode-rosetta-stone.md)
