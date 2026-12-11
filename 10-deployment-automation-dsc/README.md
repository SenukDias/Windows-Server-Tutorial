---
title: "Mission 10: Fleet Automation — Autounattend, PowerShell DSC & JEA"
nav_order: 12
---

![Mission 10 Banner](../images/chapters/ch10-banner.svg)

# 🤖 Mission 10: Fleet Automation — Autounattend, PowerShell DSC & JEA

> **🌴 LEONIDA SYNDICATE BRIEFING — OPERATION GHOST ASSEMBLY**
> - **Mission Handlers**: **Jason Duval** (*Zero-Touch Operations & Automation Lead*), **Lucia Caminos** (*Lead Infrastructure Architect*), & **Cal Hampton** (*SecOps Audit & Telemetry Analyst*)
> - **Difficulty Tier**: 🟡 **Tier 2 — Syndicate Boss (Intermediate)** | **Wanted Risk**: `★★★☆☆`
> - **Estimated Time**: 75–105 Minutes
> - **Lab Targets**:
>   - `VC-PAW01` (`10.60.10.50`) — Automation Authoring Station (`WSIM`, PowerShell 7, DSC MOF Compiler)
>   - `VC-CORE-AUTO01` *(Ephemeral Gen 2 Test VM)* — Zero-Touch `autounattend.xml` Bare-Metal Server Core Target
>   - `VC-WEB01` (`10.60.10.25`) — PowerShell DSC Drift-Remediation Node & Constrained JEA Endpoint (`LeonidaJuniorOps`)
>   - `VC-DC01` (`10.60.10.10`) & `VC-DC02-CORE` (`10.60.10.11`) — Staggered Maintenance Window Targets
> - **Official Microsoft Learn Authorities**:
>   - 📘 [Answer Files (`unattend.xml` / `autounattend.xml`) & Windows Setup Configuration Passes](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/update-windows-settings-and-scripts-create-your-own-answer-file-sxs)
>   - 📘 [PowerShell Desired State Configuration (DSC) Overview](https://learn.microsoft.com/en-us/powershell/dsc/overview)
>   - 📘 [Just Enough Administration (JEA) Overview & Role Capabilities](https://learn.microsoft.com/en-us/powershell/scripting/learn/remoting/jea/overview)
>   - 📘 [Manage Windows Updates & SConfig in Windows Server](https://learn.microsoft.com/en-us/windows-server/administration/server-core/server-core-sconfig)

> *"Clicking 'Next, Next, Finish' works when you own two servers. When Lucia wants ten fresh Server Core nodes spun up before sunrise—and Dre'Quan's studio techs keep begging for Local Admin on `VC-WEB01` just to restart an IIS pool—manual admin work becomes a liability. Automate bare-metal installs with `autounattend.xml`, enforce self-healing configuration baselines with DSC, lock junior operators inside constrained JEA endpoints, and stagger our patch reboots so Vice City never goes dark."*
> — **Jason Duval**, *Zero-Touch Operations Briefing*

---

## 🏗️ Architectural Blueprint: The Four Pillars of Zero-Touch Server Lifecycle

Across **Mission 10**, you transition from clicking individual server wizards ("pets") to managing declarative, self-healing, least-privilege infrastructure ("cattle"):

```mermaid
flowchart LR
    subgraph BUILD["1️⃣ Zero-Touch Provisioning"]
        ISO["WS 2025 ISO + autounattend.xml\nwindowsPE -> GPT Disk & Core Index\nspecialize -> Hostname & OpenSSH\noobeSystem -> Silent FirstLogon"]
    end

    subgraph STATE["2️⃣ Declarative Drift Healing (DSC)"]
        MOF["LeonidaWebBaseline.mof\nLCM: ApplyAndAutoCorrect (15m)\nIIS + sshd = Present/Running\nSMB1 + Telnet = Absent"]
    end

    subgraph ACCESS["3️⃣ Constrained Delegation (JEA)"]
        JEA["Endpoint: LeonidaJuniorOps\nRole: LeonidaHelpdesk.psrc\nVirtual Admin Account (Zero Local Admin!)\nFull Transcript + Event ID 4104 Audit"]
    end

    subgraph PATCH["4️⃣ Staggered Maintenance Windows"]
        MW["Wave 1 (Sun 02:00): VC-DC01 + Pre-Snapshot\nWave 2 (Sun 03:30): VC-DC02-CORE\nWave 3 (Sun 04:30): VC-WEB01 / VC-FS01"]
    end

    BUILD ==>|"Boots Ready in 4 Mins"| STATE
    STATE ==>|"Protects VC-WEB01"| ACCESS
    ACCESS ==>|"Maintained Safely"| PATCH
```

---

## 10.1 Zero-Touch Windows Server 2025 Deployments (`autounattend.xml`)

In [Mission 00](../00-prologue-leonida-lab-setup/README.md), you built a Sysprep Golden Parent VHDX for fast Hyper-V cloning. In bare-metal datacenters, cloud image pipelines (Packer), and clean compliance builds where installing directly from an unmodified Microsoft ISO is mandatory, Windows Setup automatically searches the root of every attached drive (USB, virtual floppy, secondary DVD ISO, or FAT32 volume) for **`autounattend.xml`**.

### Understanding the 3 Essential Windows Setup Passes
1. **`windowsPE`**: Sets setup UI locale, accepts the EULA, wipes Disk `0` into a modern **UEFI GPT** layout (`260 MB` EFI System Partition + `16 MB` Microsoft Reserved MSR + remaining space NTFS `OS`), and selects the exact WIM image name (e.g., `Windows Server 2025 SERVERDATACENTERCORE`).
2. **`specialize`**: Injects machine-specific identity (`ComputerName`, `TimeZone = Eastern Standard Time`, static IP or DHCP, and firewall rules enabling OpenSSH / WinRM).
3. **`oobeSystem`**: Suppresses all interactive Out-Of-Box Experience prompts, sets the initial local `Administrator` passphrase, and runs `FirstLogonCommands`.

### Hands-On Execution: Authoring `autounattend.xml`, Packaging an Answer ISO & Booting Hands-Free

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Validate Answer Files Visually with Windows System Image Manager (WSIM)**:
   - On **`VC-PAW01`** (with the **Windows Assessment and Deployment Kit — Windows ADK** installed), launch **Windows System Image Manager (`imgmgr.exe`)**.
   - Mount your Windows Server 2025 ISO → In WSIM, right-click **Select a Windows Image or Catalog file** → Select `D:\sources\install.wim` → Choose **`Windows Server 2025 SERVERDATACENTERCORE`** (click **Yes** to generate the `.clg` catalog file).
   - Click **File** → **Open Answer File** → Open `C:\LeonidaLab\Unattend\autounattend.xml` (created in Mode C).
   - Click **Tools** → **Validate Answer File** and verify the **Messages** pane at the bottom reports **`0 Warnings / 0 Errors`** across `1 windowsPE`, `4 specialize`, and `7 oobeSystem`!
2. **Attach Dual Media in Hyper-V Manager (`virtmgmt.msc`)**:
   - Create a Generation 2 VM **`VC-CORE-AUTO01`** (`2048 MB` RAM, Secure Boot `Microsoft Windows`).
   - Under **SCSI Controller**, attach the Windows Server 2025 Evaluation/Retail ISO to **DVD Drive 1**, and attach your generated **`Leonida-Unattend.iso`** (or small FAT32 `unattend.vhdx`) to **DVD Drive 2 / Hard Drive 2**.
   - Click **Start** → **Connect**: press one key to boot from DVD (or set DVD Drive 1 first in **Firmware** boot order) and take your hands off the keyboard—in ~4 minutes `VC-CORE-AUTO01` lands directly at the `SConfig` / login prompt named **`VC-CORE-AUTO01`** with OpenSSH active!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Connect to your **Hyper-V Host** (or `pg-hv01.ad.leonida.vc`) in Windows Admin Center v2 (`https://vc-wac01.ad.leonida.vc`).
2. Navigate to **Virtual machines** → **Inventory** → Click **+ New**:
   - **Name**: `VC-CORE-AUTO01` | **Generation**: **Generation 2 (UEFI)** | **Memory**: `2 GB` | **Virtual Switch**: `Leonida-Internal`.
   - Under **Storage**, create a `40 GB` dynamic OS disk, attach the Windows Server 2025 ISO, and attach the `Leonida-Unattend.vhdx` answer volume.
3. Select **`VC-CORE-AUTO01`** → **Power** → **Start**, then click **Connect** (browser VMConnect console) to watch Windows Server 2025 partition GPT disks and complete `specialize` + `oobeSystem` completely unattended!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# 1. CHECK EXACT WIM IMAGE NAMES INSIDE YOUR WS 2025 ISO FIRST!
# (Note: Eval ISOs use 'Windows Server 2025 SERVERDATACENTERCORE' or similar—verify Index/Name!)
# =====================================================================
# Get-WindowsImage -ImagePath 'D:\sources\install.wim' | Select-Object ImageIndex, ImageName

$UnattendDir = 'C:\LeonidaLab\Unattend'
New-Item -Path $UnattendDir -ItemType Directory -Force | Out-Null

# =====================================================================
# 2. GENERATE ZERO-TOUCH UEFI/GPT autounattend.xml FOR WS 2025 CORE
# =====================================================================
@'
<?xml version="1.0" encoding="utf-8"?>
<unattend xmlns="urn:schemas-microsoft-com:unattend">
  <settings pass="windowsPE">
    <component name="Microsoft-Windows-International-Core-WinPE" processorArchitecture="amd64"
               publicKeyToken="31bf3856ad364e35" language="neutral" versionScope="nonSxS">
      <SetupUILanguage><UILanguage>en-US</UILanguage></SetupUILanguage>
      <InputLocale>en-US</InputLocale>
      <SystemLocale>en-US</SystemLocale>
      <UILanguage>en-US</UILanguage>
      <UserLocale>en-US</UserLocale>
    </component>
    <component name="Microsoft-Windows-Setup" processorArchitecture="amd64"
               publicKeyToken="31bf3856ad364e35" language="neutral" versionScope="nonSxS">
      <DiskConfiguration>
        <Disk wcm:action="add" xmlns:wcm="http://schemas.microsoft.com/WMIConfig/2002/State">
          <DiskID>0</DiskID>
          <WillWipeDisk>true</WillWipeDisk>
          <CreatePartitions>
            <CreatePartition wcm:action="add"><Order>1</Order><Type>EFI</Type><Size>260</Size></CreatePartition>
            <CreatePartition wcm:action="add"><Order>2</Order><Type>MSR</Type><Size>16</Size></CreatePartition>
            <CreatePartition wcm:action="add"><Order>3</Order><Type>Primary</Type><Extend>true</Extend></CreatePartition>
          </CreatePartitions>
          <ModifyPartitions>
            <ModifyPartition wcm:action="add"><Order>1</Order><PartitionID>1</PartitionID><Format>FAT32</Format><Label>System</Label></ModifyPartition>
            <ModifyPartition wcm:action="add"><Order>2</Order><PartitionID>2</PartitionID></ModifyPartition>
            <ModifyPartition wcm:action="add"><Order>3</Order><PartitionID>3</PartitionID><Format>NTFS</Format><Label>WS2025_OS</Label><Letter>C</Letter></ModifyPartition>
          </ModifyPartitions>
        </Disk>
      </DiskConfiguration>
      <ImageInstall>
        <OSImage>
          <InstallFrom>
            <MetaData wcm:action="add" xmlns:wcm="http://schemas.microsoft.com/WMIConfig/2002/State">
              <Key>/IMAGE/INDEX</Key>
              <Value>3</Value>
            </MetaData>
          </InstallFrom>
          <InstallTo><DiskID>0</DiskID><PartitionID>3</PartitionID></InstallTo>
        </OSImage>
      </ImageInstall>
      <UserData>
        <AcceptEula>true</AcceptEula>
        <FullName>Jason Duval</FullName>
        <Organization>Leonida Holdings</Organization>
      </UserData>
    </component>
  </settings>

  <settings pass="specialize">
    <component name="Microsoft-Windows-Shell-Setup" processorArchitecture="amd64"
               publicKeyToken="31bf3856ad364e35" language="neutral" versionScope="nonSxS">
      <ComputerName>VC-CORE-AUTO01</ComputerName>
      <TimeZone>Eastern Standard Time</TimeZone>
    </component>
  </settings>

  <settings pass="oobeSystem">
    <component name="Microsoft-Windows-Shell-Setup" processorArchitecture="amd64"
               publicKeyToken="31bf3856ad364e35" language="neutral" versionScope="nonSxS">
      <UserAccounts>
        <AdministratorPassword>
          <Value>Leonida!Core#2025</Value>
          <PlainText>true</PlainText>
        </AdministratorPassword>
      </UserAccounts>
      <FirstLogonCommands>
        <SynchronousCommand wcm:action="add" xmlns:wcm="http://schemas.microsoft.com/WMIConfig/2002/State">
          <Order>1</Order>
          <CommandLine>powershell.exe -Command "Start-Service sshd; Set-Service sshd -StartupType Automatic; Enable-PSRemoting -Force"</CommandLine>
        </SynchronousCommand>
      </FirstLogonCommands>
    </component>
  </settings>
</unattend>
'@ | Set-Content -Path "$UnattendDir\autounattend.xml" -Encoding UTF8 -Force

# Validate XML well-formedness immediately in PowerShell!
[void]([xml](Get-Content "$UnattendDir\autounattend.xml" -Raw))

# =====================================================================
# 3. CREATE A 64MB FAT32 ANSWER VHDX (ZERO EXTERNAL ADK TOOLS NEEDED!)
# =====================================================================
$AnswerVhdx = "$UnattendDir\Leonida-Unattend.vhdx"
$Disk = New-VHD -Path $AnswerVhdx -SizeBytes 64MB -Fixed | Mount-VHD -PassThru | Initialize-Disk -PartitionStyle GPT -PassThru
$Vol  = $Disk | New-Partition -UseMaximumSize -AssignDriveLetter | Format-Volume -FileSystem FAT32 -NewFileSystemLabel 'OEMDRV' -Confirm:$false
Copy-Item "$UnattendDir\autounattend.xml" -Destination "$($Vol.DriveLetter):\autounattend.xml" -Force
Dismount-VHD -Path $AnswerVhdx
Write-Host "[OK] Attach $AnswerVhdx as a secondary disk to any new Gen 2 VM alongside the WS 2025 ISO!" -ForegroundColor Cyan
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 DISPATCH ALERT: Setup Halts with `Windows could not parse or process the unattend answer file for pass [windowsPE]`**
> - **Symptom**: Two minutes into booting the Windows Server 2025 ISO, a modal error box pops up halting installation: **`Windows could not parse or process the unattend answer file for pass [windowsPE]`** or **`Windows cannot find the Microsoft Software License Terms`**.
> - **Root Cause**:
>   1. **Mismatched `/IMAGE/INDEX` or `/IMAGE/NAME`**: In Windows Server 2025 ISOs, Index `1` = Standard Core, Index `2` = Standard Desktop, Index `3` = Datacenter Core, Index `4` = Datacenter Desktop—*unless* a custom WIM only exported 1 index, or a retail ISO requires `<ProductKey>` inside `<UserData>` (Evaluation ISOs fail if you supply a retail KMS key, whereas Retail ISOs fail if `<ProductKey>` is omitted!).
>   2. **DiskID Collision**: If you attached `Leonida-Unattend.vhdx` to **SCSI Location 0** and the blank `40 GB` OS disk to **SCSI Location 1**, Disk `0` is your tiny `64 MB` answer VHDX and Setup fails trying to create a `260 MB` EFI partition on it! Always attach the target OS VHDX at **SCSI Controller 0, Location 0**!
> - **🖥️ Desktop GUI Fix**: At the frozen WinPE error screen, press **`Shift + F10`** to pop a live `cmd.exe` window! Run `notepad X:\Windows\Panther\setuperr.log` and `diskpart` (`list disk`) to see the exact failing XML node or disk number immediately.
> - **🌐 WAC v2 Web Fix**: Open **Virtual machines** → Select **`VC-CORE-AUTO01`** → **Settings** → **Storage** → Confirm the `40 GB` OS disk sits on **SCSI Location `0`** and `Leonida-Unattend.vhdx` sits on **Location `2`**.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Inspect the exact ImageIndex & ImageName values inside your mounted WS 2025 ISO:
>   Mount-DiskImage -ImagePath 'C:\ISOs\WS2025_Eval.iso' -PassThru | Get-Volume | ForEach-Object {
>       Get-WindowsImage -ImagePath "$($_.DriveLetter):\sources\install.wim" | Select-Object ImageIndex, ImageName
>   }
>   ```

---

## 10.2 PowerShell Desired State Configuration (DSC): Self-Healing Drift Remediation

Suppose an exhausted night-shift operator logs onto **`VC-WEB01`**, installs `Telnet-Client` to test a port, accidentally stops `W3SVC` (taking *Only Raw Records* offline), and modifies `C:\inetpub\onlyraw\index.html`. With **PowerShell Desired State Configuration (DSC)** running in **`ApplyAndAutoCorrect`** mode, the Local Configuration Manager (LCM) detects that configuration drift within 15 minutes, logs an audit event, uninstalls `Telnet-Client`, restores `index.html`, and restarts `W3SVC`—**with zero human intervention**!

### Hands-On Execution: Compiling `LeonidaWebBaseline.mof` & Testing Live Auto-Remediation

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Inspect the DSC Local Configuration Manager Scheduled Engine (`taskschd.msc` & `eventvwr.msc`)**:
   - After pushing the DSC baseline to **`VC-WEB01`** (compiled via PowerShell in Mode C), open **Event Viewer (`eventvwr.msc`)** on `VC-PAW01` → Right-click **Event Viewer (Local)** → **Connect to Another Computer...** → **`vc-web01.ad.leonida.vc`**.
   - Navigate to **Applications and Services Logs** → **Microsoft** → **Windows** → **DSC** → **Operational**:
     - Locate **Event ID `4102`** (*Configuration applied successfully*) and **Event ID `4257`** (*Consistency check completed*).
2. **Simulate Drift & Watch Event Log Self-Healing**:
   - Open **Services (`services.msc`)** connected to `VC-WEB01` → Right-click **World Wide Web Publishing Service (`W3SVC`)** → **Stop**.
   - Wait for the 15-minute LCM consistency timer (or trigger `Update-DscConfiguration` / `Start-DscConfiguration -UseExisting`), refresh `services.msc`, and watch **`W3SVC`** snap back to **`Running`** while `DSC/Operational` logs the exact drifted resource `[Service]IISService` that was auto-healed!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Connect to **`vc-web01.ad.leonida.vc`** in WAC (`https://vc-wac01.ad.leonida.vc`).
2. Open the **PowerShell** blade to apply the `LeonidaWebBaseline` DSC configuration (Mode C).
3. **Test Live Drift Detection in Browser**:
   - Navigate to the **Services** blade on `vc-web01.ad.leonida.vc` → Select **`W3SVC`** → Click **Stop**.
   - Switch to the **PowerShell** blade and run `Test-DscConfiguration -Detailed`: observe `InDesiredState : False` with `ResourcesNotInDesiredState : {[Service]EnsureW3SVCRunning}`.
   - Trigger `Start-DscConfiguration -UseExisting -Wait -Verbose`, return to the **Services** blade, and confirm **`W3SVC`** is **`Running`** again!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# NOTE: Run in Windows PowerShell 5.1 (powershell.exe) on VC-PAW01 / VC-WEB01
# to compile inbox PSDesiredStateConfiguration MOFs for the Windows LCM!
# =====================================================================
$DscScript = {
    # 1. Configure LCM to Check Every 15 Minutes & Auto-Heal Any Drift!
    [DscLocalConfigurationManager()]
    Configuration LeonidaLCMConfig {
        Node 'localhost' {
            Settings {
                ConfigurationMode              = 'ApplyAndAutoCorrect'
                ConfigurationModeFrequencyMins = 15
                RebootNodeIfNeeded             = $false
                ActionAfterReboot              = 'ContinueConfiguration'
            }
        }
    }

    # 2. Define Declarative Baseline for VC-WEB01 (Only Raw Records Portal)
    Configuration LeonidaWebBaseline {
        Import-DscResource -ModuleName 'PSDesiredStateConfiguration'

        Node 'localhost' {
            WindowsFeature IISWebServer {
                Name   = 'Web-Server'
                Ensure = 'Present'
            }
            WindowsFeature BanLegacySMBv1 {
                Name   = 'FS-SMB1'
                Ensure = 'Absent'
            }
            WindowsFeature BanTelnetClient {
                Name   = 'Telnet-Client'
                Ensure = 'Absent'
            }
            Service EnsureW3SVCRunning {
                Name        = 'W3SVC'
                StartupType = 'Automatic'
                State       = 'Running'
                DependsOn   = '[WindowsFeature]IISWebServer'
            }
            Service EnsureOpenSSHRunning {
                Name        = 'sshd'
                StartupType = 'Automatic'
                State       = 'Running'
            }
            File OnlyRawLandingPage {
                DestinationPath = 'C:\inetpub\onlyraw\index.html'
                Type            = 'File'
                Ensure          = 'Present'
                Contents        = '<html><body style="background:#0d0b1e;color:#00e5ff;font-family:sans-serif"><h1>ONLY RAW RECORDS — VICE CITY PORTAL (DSC PROTECTED)</h1></body></html>'
                DependsOn       = '[WindowsFeature]IISWebServer'
            }
        }
    }

    New-Item -Path 'C:\inetpub\onlyraw' -ItemType Directory -Force | Out-Null
    LeonidaLCMConfig -OutputPath 'C:\DSC\LCM' | Out-Null
    Set-DscLocalConfigurationManager -Path 'C:\DSC\LCM' -Verbose

    LeonidaWebBaseline -OutputPath 'C:\DSC\WebBaseline' | Out-Null
    Start-DscConfiguration -Path 'C:\DSC\WebBaseline' -Wait -Force -Verbose
}

Invoke-Command -ComputerName 'VC-WEB01.ad.leonida.vc' -ScriptBlock $DscScript

# =====================================================================
# 3. CHAOS DRIFT TEST: SABOTAGE VC-WEB01 & WATCH DSC AUTO-HEAL IT!
# =====================================================================
Invoke-Command -ComputerName 'VC-WEB01.ad.leonida.vc' -ScriptBlock {
    Stop-Service -Name W3SVC -Force
    Set-Content -Path 'C:\inetpub\onlyraw\index.html' -Value 'HACKED DRIFT!'

    Write-Host '--- BEFORE AUTO-HEAL (DRIFT DETECTED): ---' -ForegroundColor Yellow
    Test-DscConfiguration -Detailed | Select-Object InDesiredState, ResourcesNotInDesiredState

    # Trigger immediate consistency enforcement (same engine LCM runs every 15 mins)
    Start-DscConfiguration -UseExisting -Wait -Force

    Write-Host '--- AFTER DSC AUTO-HEAL: ---' -ForegroundColor Green
    Test-DscConfiguration -Detailed | Select-Object InDesiredState, ResourcesInDesiredState
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 DISPATCH ALERT: DSC Fails with `Cannot invoke Start-DscConfiguration — Pending Configuration Exists` (`Event ID 4103 / 4252`)**
> - **Symptom**: Pushing an updated `.mof` throws **`The SendConfigurationApply function did not succeed — LCM is busy or a pending configuration exists`**, logging **Event ID `4103` / `4252`** in `Microsoft-Windows-DSC/Operational`. Also, engineers attempting `Configuration LeonidaWebBaseline` directly inside **PowerShell 7 (`pwsh.exe`)** notice `PSDesiredStateConfiguration` v2/v3 disables legacy MOF compilation cmdlets by default!
> - **Root Cause**:
>   1. **PS 5.1 vs PS 7 MOF Compilation**: Windows Server's inbox WMI Local Configuration Manager (LCM) consumes MOF v1/v2 documents compiled via **Windows PowerShell 5.1 (`powershell.exe`)** (whereas PowerShell 7 + DSC v3 / Azure Arc Machine Configuration uses modern JSON/YAML resources).
>   2. **Stuck `Pending.mof`**: If a previous DSC run crashed or awaited a reboot (`LCMState = PendingReboot`), the LCM locks `C:\Windows\System32\Configuration\Pending.mof`.
> - **🖥️ Desktop GUI Fix**: Open **Event Viewer (`eventvwr.msc`)** connected to `VC-WEB01` → `Applications and Services Logs -> Microsoft -> Windows -> DSC -> Operational` to find the exact resource throwing **Event ID `4103`**.
> - **🌐 WAC v2 Web Fix**: Open **`vc-web01.ad.leonida.vc`** → **Files & file sharing** → `C:\Windows\System32\Configuration` to inspect `Current.mof` vs `Pending.mof`, or clear stuck documents in the **PowerShell** blade.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Clear stuck Pending DSC state on VC-WEB01 & inspect last LCM run status:
>   Invoke-Command -ComputerName 'VC-WEB01.ad.leonida.vc' -ScriptBlock {
>       powershell.exe -Command "
>           Remove-DscConfigurationDocument -Stage Pending -Force -ErrorAction SilentlyContinue
>           Get-DscLocalConfigurationManager | Select-Object LCMState, ConfigurationMode, RefreshMode
>           Get-DscConfigurationStatus
>       "
>   }
>   ```

---

## 10.3 Just Enough Administration (JEA): Constrained WinRM Without Local Admin

Dre'Quan Priest (`LEONIDA\d.priest`, member of `GG_OnlyRaw_Managers`) needs his label tech team to recycle `OnlyRawPool`, restart `W3SVC` if a web release hangs, and check recent Windows Error Events on **`VC-WEB01`**. Adding `GG_OnlyRaw_Managers` to local `Administrators` on `VC-WEB01` would violate Tier-1 least privilege—allowing them to dump LSASS memory, disable Defender, or pivot across Vice City!

**Just Enough Administration (JEA)** solves this natively inside WinRM:
1. **Role Capability File (`.psrc`)**: Defines *what* a role can run (`VisibleCmdlets`, parameter `ValidateSet` constraints, `VisibleFunctions`, `VisibleExternalCommands`).
2. **Session Configuration File (`.pssc`)**: Defines *who* maps to which role, forces **`RestrictedRemoteServer`** language mode (`NoLanguage` — blocking arbitrary `.NET` `[System.IO.File]` or script blocks!), activates an ephemeral **Virtual Admin Account (`RunAsVirtualAccount = $true`)**, and records full **Session Transcripts** for Cal Hampton's SOC!

### Hands-On Execution: Authoring `.psrc` & `.pssc`, Registering `LeonidaJuniorOps` & Testing Least Privilege

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI — WSIM Answer Validation, DSC Drift & JEA Script Block Auditing](../images/screenshots/ch10/desktop.svg)

1. **Enable PowerShell Script Block Logging via GPO (`gpmc.msc`) so Cal Hampton Sees Every JEA Action**:
   - Open **Group Policy Management (`gpmc.msc`)** on `VC-DC01` / `VC-PAW01` → Edit **`GPO-ViceCity-Lockdown`**.
   - Navigate to **Computer Configuration** → **Policies** → **Administrative Templates** → **Windows Components** → **Windows PowerShell**:
     - Enable **Turn on PowerShell Script Block Logging** *(generates **Event ID `4104`**)*.
     - Enable **Turn on Module Logging** (`Module Names: *`).
2. **Audit JEA Session Transcripts & Event ID `4104` in Event Viewer**:
   - After registering the `LeonidaJuniorOps` JEA endpoint on `VC-WEB01` and testing a connection as `LEONIDA\d.priest` (Mode C), open **Event Viewer (`eventvwr.msc`)** connected to **`VC-WEB01`**.
   - Navigate to **Applications and Services Logs** → **Microsoft** → **Windows** → **PowerShell** → **Operational**:
     - Inspect **Event ID `4104`** and **Event ID `4103`**: verify every command run by `LEONIDA\d.priest` inside the virtual admin token (`WinRM Virtual Users\WinRM VA_1_LEONIDA_d.priest`) is logged verbatim!
   - Browse `\\VC-WEB01\C$\ProgramData\JEAConfiguration\Transcripts` to open the tamper-evident `.txt` session transcript showing exact timestamps, caller identity, and command outputs.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web — Browser PowerShell JEA Console & Scheduled Maintenance Windows](../images/screenshots/ch10/wac.svg)

1. Connect to **`vc-web01.ad.leonida.vc`** in WAC (`https://vc-wac01.ad.leonida.vc`) as `LEONIDA\adm-lucia` and open the **PowerShell** blade to deploy the `LeonidaJEA` module and register `LeonidaJuniorOps` (Mode C).
2. **Verify Constrained Session Behavior**:
   - Inside WAC's **PowerShell** blade (or from `VC-PAW01`), test the effective capability footprint using:
     `Get-PSSessionCapability -ConfigurationName 'LeonidaJuniorOps' -Username 'LEONIDA\d.priest'`
   - Open **Files & file sharing** on `vc-web01.ad.leonida.vc` → Navigate to **`C:\ProgramData\JEAConfiguration\Transcripts`** to review recorded JEA operator sessions directly in your browser.
   - Open **Events** → `Microsoft-Windows-WinRM/Operational` and `Microsoft-Windows-PowerShell/Operational` to audit JEA connection events.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI — JEA Role Capability & Constrained Endpoint Registration](../images/screenshots/ch10/cli.svg)

```powershell
# =====================================================================
# 1. AUTHOR & REGISTER JEA CONSTRAINED ENDPOINT ON VC-WEB01
# =====================================================================
Invoke-Command -ComputerName 'VC-WEB01.ad.leonida.vc' -ScriptBlock {
    # JEA RoleCapabilities MUST live inside a valid $env:PSModulePath\<Module>\RoleCapabilities folder!
    $ModPath  = 'C:\Program Files\WindowsPowerShell\Modules\LeonidaJEA'
    $RolePath = Join-Path $ModPath 'RoleCapabilities'
    $TxPath   = 'C:\ProgramData\JEAConfiguration\Transcripts'
    New-Item -Path $RolePath, $TxPath -ItemType Directory -Force | Out-Null

    # Create valid module manifest so PowerShell discovers LeonidaJEA automatically
    New-ModuleManifest -Path "$ModPath\LeonidaJEA.psd1" -RootModule '' -Author 'Jason Duval' -Description 'Leonida Syndicate JEA Roles'

    # Create Role Capability (.psrc): allow Get-Service, constrained Restart-Service (ONLY W3SVC/WAS!), & Restart-WebAppPool
    New-PSRoleCapabilityFile -Path "$RolePath\LeonidaHelpdesk.psrc" `
        -ModulesToImport 'WebAdministration' `
        -VisibleCmdlets @(
            'Get-Service',
            @{
                Name       = 'Restart-Service'
                Parameters = @{ Name = 'Name'; ValidateSet = 'W3SVC', 'WAS' }, @{ Name = 'Force' }
            },
            @{
                Name       = 'Restart-WebAppPool'
                Parameters = @{ Name = 'Name'; ValidateSet = 'OnlyRawPool' }
            },
            'Get-WinEvent'
        ) `
        -VisibleExternalCommands 'C:\Windows\System32\ipconfig.exe'

    # Create Session Configuration (.pssc) mapping GG_OnlyRaw_Managers to ephemeral Virtual Admin Account!
    $PsscPath = 'C:\ProgramData\JEAConfiguration\LeonidaOps.pssc'
    New-PSSessionConfigurationFile -Path $PsscPath `
        -SessionType RestrictedRemoteServer `
        -RunAsVirtualAccount $true `
        -TranscriptDirectory $TxPath `
        -RoleDefinitions @{
            'LEONIDA\GG_OnlyRaw_Managers' = @{ RoleCapabilities = 'LeonidaHelpdesk' }
            'LEONIDA\GG_Tier0_Architects' = @{ RoleCapabilities = 'LeonidaHelpdesk' }
        }

    # Audit exact commands exposed to d.priest BEFORE registering
    Register-PSSessionConfiguration -Name 'LeonidaJuniorOps' -Path $PsscPath -Force | Out-Null
}

# Restart WinRM cleanly if needed and verify effective commands exposed to Dre'Quan Priest!
Invoke-Command -ComputerName 'VC-WEB01.ad.leonida.vc' -ScriptBlock {
    Get-PSSessionCapability -ConfigurationName 'LeonidaJuniorOps' -Username 'LEONIDA\d.priest' |
        Select-Object Name, CommandType
}

# =====================================================================
# 2. TEST THE CONSTRAINED ENDPOINT FROM VC-PAW01!
# =====================================================================
# Allowed action -> SUCCEEDS using temporary Virtual Admin token (even though d.priest is NOT a Local Admin!):
Invoke-Command -ComputerName 'VC-WEB01.ad.leonida.vc' -ConfigurationName 'LeonidaJuniorOps' -ScriptBlock {
    Restart-Service -Name 'W3SVC' -Force
    Get-Service -Name 'W3SVC'
}

# Forbidden action -> HARD BLOCKED by JEA Parameter ValidateSet & NoLanguage sandbox!
# Invoke-Command -ComputerName 'VC-WEB01.ad.leonida.vc' -ConfigurationName 'LeonidaJuniorOps' -ScriptBlock {
#     Restart-Service -Name 'WinDefend'   # THROWS: Cannot validate argument on parameter 'Name'!
# }
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> **🚨 DISPATCH ALERT: JEA Session Connects with Zero Commands (`Exit-PSSession` Only) or `Access is Denied`**
> - **Symptom**: Connecting with `Enter-PSSession -ComputerName VC-WEB01 -ConfigurationName LeonidaJuniorOps` either rejects `d.priest` with **`Access is denied` (`WinRM Event ID 193`)**, OR connects successfully but `Get-Command` lists **only** `Exit-PSSession`, `Get-Command`, `Get-FormatData`, `Get-Help`, `Measure-Object`, `Out-Default`, and `Select-Object`—missing `Restart-Service` and `Restart-WebAppPool`!
> - **Root Cause**:
>   1. **Wrong Folder Layout**: PowerShell **only** discovers `.psrc` files located inside `<ModuleFolder>\RoleCapabilities\<RoleName>.psrc` under a system-wide `$env:PSModulePath` (`C:\Program Files\WindowsPowerShell\Modules\<Module>\RoleCapabilities\`). Saving `LeonidaHelpdesk.psrc` in `C:\Scripts\` causes JEA to load an empty role silently!
>   2. **Missing `-ModulesToImport`**: Cmdlets from non-core modules (like `Restart-WebAppPool` in `WebAdministration` or `Clear-DnsServerCache` in `DnsServer`) remain invisible unless their module is explicitly declared in `ModulesToImport` inside the `.psrc` file!
>   3. **Domain Controller Virtual Account Caveat**: On Member Servers (`VC-WEB01`), `-RunAsVirtualAccount $true` creates a virtual `Administrators` token. On **Domain Controllers (`VC-DC01`)**, virtual accounts require `-RunAsVirtualAccountGroups 'Domain Admins'` (or a dedicated least-privilege group) because DCs have no local SAM database!
> - **🖥️ Desktop GUI Fix**: Check **Event Viewer** → `Microsoft-Windows-WinRM/Operational` and `Microsoft-Windows-PowerShell/Operational` on `VC-WEB01`, and verify folder hierarchy in File Explorer (`C:\Program Files\WindowsPowerShell\Modules\LeonidaJEA\RoleCapabilities\LeonidaHelpdesk.psrc`).
> - **🌐 WAC v2 Web Fix**: Open **`vc-web01.ad.leonida.vc`** → **Files & file sharing** to confirm the exact `RoleCapabilities` folder path, then test `Get-PSSessionCapability` in the **PowerShell** blade.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Always dry-run role resolution with Get-PSSessionCapability to diagnose missing cmdlets:
>   Invoke-Command -ComputerName 'VC-WEB01.ad.leonida.vc' -ScriptBlock {
>       Test-PSSessionConfigurationFile -Path 'C:\ProgramData\JEAConfiguration\LeonidaOps.pssc'
>       Get-PSSessionCapability -ConfigurationName 'LeonidaJuniorOps' -Username 'LEONIDA\d.priest'
>   }
>   ```

---

## 10.4 Fleet Maintenance Windows, Automated Patching & Servicing Health

Patching an Active Directory enterprise without staggered maintenance waves is Russian roulette: if `VC-DC01` and `VC-DC02-CORE` reboot at the exact same minute during Tuesday 03:00 AM auto-patching, Kerberos, DNS, and DHCP die across Leonida simultaneously!

### Syndicate Staggered Maintenance Architecture
- **Wave 1 (`Sundays 02:00 EST` — `OU=Tier0_Primary`)**: `VC-DC01` patches and reboots while `VC-DC02-CORE` serves 100% of AD, DNS, and HA DHCP requests.
- **Wave 2 (`Sundays 03:30 EST` — `OU=Tier0_Replica`)**: `VC-DC02-CORE` & `KEYS-RODC01` patch only after `VC-DC01` passes post-reboot `NTDS` & `DNS` health probes.
- **Wave 3 (`Sundays 04:30 EST` — `OU=Servers`)**: Workload fleet (`VC-FS01`, `VC-WEB01`, `VC-RDS01`, `VC-CA01`) patches *(Note: in [Mission 13](../13-hybrid-cloud-azure-arc-hotpatching/README.md), you will upgrade `VC-WEB01` to **Windows Server 2025 Zero-Reboot Hotpatching via Azure Arc**!)*.

### Hands-On Execution: GPO Maintenance Windows, `SConfig` & Automated Pre-Flight Patch Orchestration

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Configure Staggered Maintenance Window GPOs (`gpmc.msc`)**:
   - Open **Group Policy Management (`gpmc.msc`)** on `VC-DC01`.
   - Create **`GPO-PatchWave3-Sunday0430`** and link it to **`OU=Servers,OU=ViceCity,DC=ad,DC=leonida,DC=vc`**.
   - Right-click → **Edit** → **Computer Configuration** → **Policies** → **Administrative Templates** → **Windows Components** → **Windows Update** → **Manage end user experience**:
     - Double-click **Configure Automatic Updates**:
       - Select **Enabled**.
       - Option: **`4 - Auto download and schedule the install`**.
       - Scheduled install day: **`1 - Every Sunday`** | Scheduled install time: **`04:00`**.
       - Check **Every week** → Click **OK**.
     - Double-click **Always automatically restart at the scheduled time** → **Enabled** (`15` minute warning timer).

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Connect to **`vc-web01.ad.leonida.vc`** in WAC (`https://vc-wac01.ad.leonida.vc`).
2. Select **Updates** in the left navigation:
   - Review **Available updates** (Cumulative Security Updates, Defender Intelligence Updates, `.NET` Servicing).
   - Click **Schedule restart** (or **Install updates** with a scheduled maintenance timestamp of **`Sunday 04:30 AM`**) so Server Core nodes never reboot during studio recording hours!
   - Click the **Update history** tab to export installed KB numbers across your audit log.
3. Open **Scheduled tasks** to inspect or create automated Sunday pre-maintenance health-check scripts.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# 1. SERVER CORE SCONFIG & COM-BASED WINDOWS UPDATE SCAN (ZERO THIRD-PARTY MODULES!)
# =====================================================================
# On interactive Server Core console: type 'sconfig' -> Option 6 (Download and install updates)

# Programmatic Fleet-Wide Missing Security Update Audit & Installed KB Inventory:
$Fleet = 'VC-DC01.ad.leonida.vc','VC-DC02-CORE.ad.leonida.vc','VC-WEB01.ad.leonida.vc'

Invoke-Command -ComputerName $Fleet -ScriptBlock {
    $LatestKB = Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 1
    $RebootPending = Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending'

    [PSCustomObject]@{
        Server        = $env:COMPUTERNAME
        OSBuild       = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion').LCUVer
        LatestHotFix  = $LatestKB.HotFixID
        InstalledDate = $LatestKB.InstalledOn
        PendingReboot = $RebootPending
    }
} | Format-Table -AutoSize

# =====================================================================
# 2. SCHEDULED PRE-PATCH MAINTENANCE TASK ON VC-WEB01
# =====================================================================
Invoke-Command -ComputerName 'VC-WEB01.ad.leonida.vc' -ScriptBlock {
    $Action  = New-ScheduledTaskAction -Execute 'powershell.exe' `
        -Argument '-NoProfile -WindowStyle Hidden -Command "Start-DscConfiguration -UseExisting -Wait -Force"'
    $Trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At '05:15AM'
    $Principal = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest

    Register-ScheduledTask -TaskName 'Leonida-PostPatch-DSC-Verify' `
        -Action $Action -Trigger $Trigger -Principal $Principal -Force
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 DISPATCH ALERT: Cumulative Update Fails with `0x80073712` / `0x800f081f` (`WindowsUpdateClient Event ID 20`)**
> - **Symptom**: Monthly Windows Server 2025 Cumulative Update downloads to 100%, begins installing, rolls back at 94% on reboot, and logs **Event ID `20`** (*`Installation Failure: Windows failed to install the following update with error 0x80073712`*) in `System` (`Microsoft-Windows-WindowsUpdateClient`) and `CBS.log` errors in `C:\Windows\Logs\CBS\CBS.log`.
> - **Root Cause**: Component-Based Servicing (`WinSxS` component store) manifest corruption (`ERROR_SXS_COMPONENT_STORE_CORRUPT` — `0x80073712`), a stuck `pending.xml` transaction, or < 4 GB free disk space on `C:`.
> - **🖥️ Desktop GUI Fix**: Open **Event Viewer (`eventvwr.msc`)** → **Windows Logs** → **Setup** to locate the exact KB failure event; free disk space with Storage Sense / `cleanmgr`, then run elevated DISM servicing repair.
> - **🌐 WAC v2 Web Fix**: Connect to the failing node → **Events** → `Setup` / `System` (**Event ID `20`**) → Check `C:` free capacity in **Storage → Volumes**, then run DISM component store repair in the **PowerShell** blade.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Repair WinSxS Component Store, verify system files, & reset stuck Windows Update cache:
>   DISM.exe /Online /Cleanup-Image /CheckHealth
>   DISM.exe /Online /Cleanup-Image /RestoreHealth
>   sfc.exe /scannow
>
>   # Clean superseded WinSxS packages to reclaim GBs on Server Core VMs:
>   DISM.exe /Online /Cleanup-Image /StartComponentCleanup
>   ```

---

## ✅ Mission 10 Verification Checklist

Verify Jason Duval's automation pipeline before graduating to **Tier 3 — Kingpin of Leonida (Mission 11)**:

| # | Syndicate Objective | Verification Command / Check | Expected Result |
| :-: | :--- | :--- | :--- |
| **1** | **Zero-Touch `autounattend.xml`** | `Select-Xml -Path .\autounattend.xml -XPath '/unattend'` & WSIM | Valid XML; boots WS 2025 Core GPT hands-free with `sshd` running. |
| **2** | **DSC Drift Auto-Remediation** | `Test-DscConfiguration -ComputerName VC-WEB01` | Returns **`True`** (`ApplyAndAutoCorrect` active on `W3SVC` & IIS). |
| **3** | **JEA Constrained Endpoint** | `Get-PSSessionCapability -ConfigurationName LeonidaJuniorOps -Username LEONIDA\d.priest` | Exposes ONLY approved cmdlets via ephemeral Virtual Account! |
| **4** | **Staggered Patch Waves** | `Get-ScheduledTask 'Leonida-PostPatch-DSC-Verify'` & GPO Waves | DCs and Workload nodes staggered with post-patch verification. |

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../09-advanced-networking-vpn-ipam/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../11-failover-clustering-s2d-network-atc/README.md)
