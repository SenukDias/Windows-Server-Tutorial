---
title: "Mission 13: Hybrid Cloud, Azure Arc & Hotpatching"
nav_order: 15
---

![Mission 13 Banner](../images/chapters/ch13-banner.svg)

# ☁️ Mission 13: Hybrid Cloud — Azure Arc, Zero-Reboot Hotpatching, Entra ID & File Sync

> 🌴 **GTA VI Syndicate Briefing — Bridging Vice City to the Azure Cloud**
>
> *"Dre'Quan's streaming launch for Real Dimez goes worldwide on Friday, which means `VC-WEB01` cannot drop a single HTTPS connection for a Patch Tuesday reboot—and Bae-Luxe's 8K studio masters just ate the last terabyte on `VC-FS01`. We keep our Tier-0 keys on Vice City soil, but we project our workload servers into Azure Arc for zero-reboot Hotpatching, sync studio identities to Microsoft Entra ID, and tier cold masters seamlessly to Azure Files."*
> — **Lucia Caminos** (`adm-lucia`, Lead Hybrid Cloud Architect), coordinating with **Jason Duval** (`svc-ops-jason`), **Cal Hampton** (`c.hampton`), and **Raul Bautista** (`r.bautista`)
>
> * ⏱️ **Estimated Mission Time:** 90–120 Minutes
> * 🎯 **Target Lab Nodes:** `VC-WEB01` (`10.60.10.25`), `VC-FS01` (`10.60.10.20`), `VC-WAC01` (`10.60.10.15`), `VC-DC01` (`10.60.10.10`), `VC-PAW01` (`10.60.10.50`), & Azure Resource Group `rg-leonida-hybrid-prod` (`East US 2`)
> * 📘 **Official Microsoft Learn References:**
>   * [Hotpatch for Windows Server 2025 (Azure Arc)](https://learn.microsoft.com/en-us/windows-server/get-started/hotpatch)
>   * [What's New in Windows Server 2025 — Built-in Azure Arc Setup](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-in-windows-server-2025)
>   * [Azure Arc-Enabled Servers Architecture & Agent Overview](https://learn.microsoft.com/en-us/azure/azure-arc/servers/overview)
>   * [Azure Hybrid Services in Windows Admin Center](https://learn.microsoft.com/en-us/windows-server/manage/windows-admin-center/azure/)
>   * [What is Microsoft Entra Cloud Sync?](https://learn.microsoft.com/en-us/entra/identity/hybrid/cloud-sync/what-is-cloud-sync)
>   * [Planning for an Azure File Sync Deployment](https://learn.microsoft.com/en-us/azure/storage/file-sync/file-sync-planning)

---

## 🏗️ Leonida Hybrid Control Plane Architecture

Every hybrid connector in Windows Server 2025 operates exclusively over **outbound TLS 1.3 (`TCP/443`)**. You never open a single inbound firewall port from the public Internet into `10.60.10.0/24`!

```mermaid
flowchart LR
    subgraph ONPREM["🏙️ On-Premises: Site ViceCity-HQ (10.60.10.0/24)"]
        DC1["VC-DC01 (10.60.10.10)\nad.leonida.vc • Entra Cloud Sync Agent"]
        WAC["VC-WAC01 (10.60.10.15)\nWAC v2 • Azure Hybrid Center"]
        WEB["VC-WEB01 (10.60.10.25)\nServer Core • Arc + VBS Hotpatching"]
        FS1["VC-FS01 (10.60.10.20)\nOnly Raw File Server • 20% Local Hot Cache"]
    end

    subgraph AZURE["☁️ Microsoft Azure (rg-leonida-hybrid-prod • East US 2)"]
        ARC["Azure Arc Control Plane\nMicrosoft.HybridCompute/machines"]
        AUM["Azure Update Manager\nWS 2025 Zero-Reboot Hotpatching"]
        ENTRA["Microsoft Entra ID\nleonidasyndicate.onmicrosoft.com (PHS + SSO)"]
        AFS["Azure Files (Storage Sync)\nOnlyRaw-Archives (1.8 TB Cold Masters)"]
        MDFC["Azure Monitor Agent (AMA) &\nMicrosoft Defender for Cloud SIEM"]
    end

    WEB -->|"Outbound HTTPS :443\nazcmagent (himds)"| ARC
    ARC -->|"In-Memory OS Security KBs\n(0 Reboots • 8 Months/Yr)"| AUM
    DC1 -->|"Outbound HTTPS :443\nOU=ViceCity (Excludes Tier-0!)"| ENTRA
    FS1 <-->|"StorageSyncAgent\nCloud Tiering Reparse Stubs"| AFS
    WEB -->|"DCR Security Events"| MDFC
    FS1 -->|"DCR Security Events"| MDFC
    WAC -.->|"1-Click Onboarding"| ARC
```

> 💡 **Running Offline or Without an Azure Subscription?** You can still verify every local Windows Server 2025 hybrid component—including the built-in `AzureArcSetup` feature, `azcmagent` network preflight checks, AD UPN routable domain preparation, and `Invoke-StorageSyncCompatibilityCheck`—completely offline. If you connect a free Azure Trial or Pay-As-You-Go subscription, onboarding servers to **Azure Arc control plane inventory (`azcmagent connect`) is $0/month**!

---

## 13.1 Built-In Azure Arc Onboarding in Windows Server 2025

In Windows Server 2019/2022, onboarding an on-premises machine to **Azure Arc** meant manually downloading installer scripts onto every host. **New in Windows Server 2025**, the **`AzureArcSetup` Feature on Demand** ships pre-installed in the operating system—surfacing a live system-tray wizard on Desktop Experience (`VC-FS01`) and seamless 1-click onboarding in Windows Admin Center (`VC-WEB01`).

Once connected via the **Azure Connected Machine Agent (`himds` — Hybrid Instance Metadata Service)**, an on-premises Hyper-V VM or bare-metal blade gets a first-class **Azure Resource ID**, **System-Assigned Managed Identity**, **RBAC**, **Tags**, and **Azure Policy** governance!

> 🛡️ **Tier-0 Security Best Practice:** Onboard **Tier-1 workload servers** (`VC-WEB01`, `VC-FS01`, `VC-RDS01`, `PG-HV01/02`) to Azure Arc. Never grant cloud Subscription Contributors administrative VM-extension execution rights over Tier-0 Domain Controllers (`VC-DC01`, `VC-DC02-CORE`) unless governed by a dedicated Tier-0 Azure Subscription!

### 🔧 Hands-On Lab: Projecting `VC-FS01` & `VC-WEB01` into Azure Arc

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI](../images/screenshots/ch13/desktop.svg)

1. **Launch the Inbox Windows Server 2025 Azure Arc Setup Wizard (`VC-FS01`)**:
   * Sign into `VC-FS01` Desktop Experience and click the **Azure Arc icon** in the bottom-right Windows system tray *(or open **Server Manager → Local Server → Azure Arc Management → Configure** / launch `C:\Windows\System32\AzureArcSetup\AzureArcSetup.exe`)*.
2. **Download & Install the Latest Connected Machine Agent**:
   * Click **Next** on the welcome screen. The wizard automatically verifies outbound TLS 1.3 internet/proxy connectivity to `*.his.arc.azure.com` and `*.guestconfiguration.azure.com` and installs the latest `AzureConnectedMachineAgent.msi`.
3. **Authenticate & Bind to `rg-leonida-hybrid-prod`**:
   * Click **Configure** and sign in with your Azure Hybrid Administrator account.
   * Select your **Azure Details**:
     * **Subscription:** Your lab Azure Subscription
     * **Resource Group:** `rg-leonida-hybrid-prod`
     * **Region:** `East US 2`
     * **Network Proxy:** `Direct connection` *(or your outbound enterprise proxy)*
   * Click **Connect**. Within 45 seconds, the system-tray Azure Arc icon turns green (**Connected**) and displays a direct link to `VC-FS01` inside the Azure Portal!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web](../images/screenshots/ch13/wac.svg)

1. **Register Your WAC v2 Gateway with Azure (One-Time Setup)**:
   * Browse to `https://vc-wac01.ad.leonida.vc`, click the **Settings (⚙️)** gear in the top-right corner → **Azure → Register**, and complete the device-code flow against your Microsoft Entra tenant (`leonidasyndicate.onmicrosoft.com`).
2. **Onboard Headless Server Core (`VC-WEB01`) from Browser**:
   * Return to the WAC server list, click **`VC-WEB01.ad.leonida.vc`**, and select **Azure hybrid center** in the left **Tools** blade.
   * Under **Azure Arc-enabled server**, click **Set up**:
     * Select your **Subscription**, **Resource Group (`rg-leonida-hybrid-prod`)**, and **Region (`East US 2`)**.
     * Click **Connect Server**. WAC automatically pushes `azcmagent` over WinRM to headless `VC-WEB01` and enrolls its Managed Identity!
3. **Verify Agent Health**:
   * Refresh **Azure hybrid center** (or **Settings → Azure Arc**) on `VC-WEB01` to confirm **Status: `Connected`**, **Agent Version**, and active links to **Azure Policy** and **Microsoft Defender for Cloud**.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI](../images/screenshots/ch13/cli.svg)

```powershell
# 1. Verify the inbox Windows Server 2025 AzureArcSetup capability state on VC-WEB01
Invoke-Command -ComputerName 'VC-WEB01' -ScriptBlock {
    Get-WindowsCapability -Online -Name 'AzureArcSetup~~~~' | Select-Object Name, State
}

# 2. Fleet Onboarding Pattern: Connect VC-WEB01 using an Azure Arc Onboarding Service Principal
# (Replace placeholders with your Azure Tenant, Subscription & Arc Onboarding SPN credentials)
$TenantId       = '00000000-0000-0000-0000-000000000000'
$SubscriptionId = '11111111-1111-1111-1111-111111111111'
$ArcSpnAppId    = '22222222-2222-2222-2222-222222222222'
$ArcSpnSecret   = 'REPLACE_WITH_ONBOARDING_SPN_SECRET'

Invoke-Command -ComputerName 'VC-WEB01' -ScriptBlock {
    param($Tenant, $Sub, $AppId, $Secret)

    # Download/verify azcmagent if not yet initialized by AzureArcSetup
    if (-not (Test-Path "$env:ProgramW6432\AzureConnectedMachineAgent\azcmagent.exe")) {
        Invoke-WebRequest -Uri 'https://aka.ms/AzureConnectedMachineAgent' -OutFile "$env:TEMP\AzureConnectedMachineAgent.msi"
        Start-Process msiexec.exe -ArgumentList "/i `"$env:TEMP\AzureConnectedMachineAgent.msi`" /qn /norestart" -Wait
    }

    # Pre-flight validate outbound TLS 1.3 reachability to required Azure Arc endpoints!
    & "$env:ProgramW6432\AzureConnectedMachineAgent\azcmagent.exe" check --location 'eastus2'

    # Connect to Azure Arc with Leonida Syndicate governance tags
    & "$env:ProgramW6432\AzureConnectedMachineAgent\azcmagent.exe" connect `
        --service-principal-id $AppId `
        --service-principal-secret $Secret `
        --tenant-id $Tenant `
        --subscription-id $Sub `
        --resource-group 'rg-leonida-hybrid-prod' `
        --location 'eastus2' `
        --tags 'SyndicateSite=ViceCity-HQ,Role=OnlyRawWeb,Tier=Tier1'

    # Confirm Connected status & Managed Identity IMDS endpoint
    & "$env:ProgramW6432\AzureConnectedMachineAgent\azcmagent.exe" show
} -ArgumentList $TenantId, $SubscriptionId, $ArcSpnAppId, $ArcSpnSecret
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> 🚨 **Incident Report:** `VC-WEB01` and `VC-FS01` keep flipping one another offline in the Azure Portal (`Agent Status: Disconnected`), overwriting the same Arc resource—OR `azcmagent connect` exits with **`AZCM0042` / `AZCM0143` (Network / TLS Handshake Error)**!
>
> * **🔎 Event IDs & Logs to Hunt:**
>   * **`C:\ProgramData\AzureConnectedMachineAgent\Log\azcmagent.log` & `himds.log`**: Primary diagnostic logs for onboarding, token renewal, and heartbeat drops.
>   * **`Event ID 7031` / `7034`** (`System` Service Control Manager): `himds` (*Azure Hybrid Instance Metadata Service*) or `GCArcService` (*Extension Service*) crashed or was blocked.
>   * **Duplicate SMBIOS `vmId` Collision**: Happens if someone ran `azcmagent connect` on a Golden Parent VHDX *before* running `sysprep /generalize`! Never install/connect Azure Arc inside a golden template image before cloning!
> * **🖥️ Desktop GUI Fix:** Click the system-tray **Azure Arc** icon → **Launch Azure Arc Setup** (or open `services.msc` and confirm **Azure Hybrid Instance Metadata Service (`himds`)** is `Running` and `Automatic`). If unwanted on a standalone offline server, remove **Azure Arc Setup** cleanly via **Server Manager → Manage → Remove Roles and Features → Features → Azure Arc Setup** so the tray icon disappears cleanly.
> * **🌐 WAC Web Fix:** Open `VC-WEB01` → **Services**, verify `himds`, `GCArcService`, and `ExtensionService` are running, then check **Settings → Proxy** if outbound `TCP/443` traverses a corporate proxy.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # 1. Test exact Azure Arc URL & TLS 1.3 reachability for East US 2
>   & "$env:ProgramW6432\AzureConnectedMachineAgent\azcmagent.exe" check --location 'eastus2'
>
>   # 2. Fix a cloned VM identity collision: cleanly purge local Arc certificate/state & reconnect fresh
>   & "$env:ProgramW6432\AzureConnectedMachineAgent\azcmagent.exe" disconnect --force-local-only
>   ```

---

## 13.2 Windows Server 2025 Flagship: Zero-Reboot Hotpatching via Azure Arc

Before Windows Server 2025, **Hotpatching** was locked exclusively to *Windows Server Datacenter: Azure Edition* VMs running inside Azure or on Azure Local. **Windows Server 2025 shatters that boundary**: any on-premises or multi-cloud **Windows Server 2025 Standard or Datacenter** machine (Desktop Experience or Server Core!) onboarded to **Azure Arc** can subscribe to **Hotpatching** via **Azure Update Manager**!

### How Hotpatching Eliminates Monthly Patch Tuesday Reboots
* **Mandatory Hardware Security Anchor:** **Virtualization-Based Security (VBS)** must be running on a UEFI Generation 2 machine (configured in [Mission 12.1](../12-zero-trust-hardening-secured-core/README.md#121-secured-core-server-vbs-hvci--credential-guard)).
* **Annual 4+8 Update Cadence:**
  * **4 Planned Baseline Months** (*January, April, July, October*): Standard cumulative OS update requiring **1 scheduled reboot** to rebase kernel structures.
  * **8 Zero-Reboot Hotpatch Months** (*February, March, May, June, August, September, November, December*): Hotpatch packages rewrite vulnerable functions **directly in live RAM** across running processes—meaning `VC-WEB01`'s IIS `portal.onlyraw.vc` worker processes and `containerd` microservices get patched against critical CVEs **with 0 seconds of downtime and 0 reboots**!

### 🔧 Hands-On Lab: Enabling & Verifying Hotpatching on `VC-WEB01` & `VC-FS01`

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Enroll the Arc-Enabled Server in Hotpatching (Azure Portal on `VC-PAW01`)**:
   * Open Microsoft Edge on `VC-PAW01` → browse to the **Azure Portal (`https://portal.azure.com`) → Azure Arc → Servers** → select **`VC-FS01`** (and **`VC-WEB01`**).
   * In the left blade under **Operations**, click **Updates** (powered by **Azure Update Manager**).
   * Locate the **Hotpatch** banner/tile on the server's Updates overview → click **Configure / Enable hotpatch** → toggle **Hotpatch (`Enabled`)** → click **Confirm**.
2. **Verify Local Windows Update Hotpatch Status on Desktop Experience (`VC-FS01`)**:
   * On `VC-FS01`, open **Settings (`Win + I`) → Windows Update**.
   * Confirm the status banner displays: **"Great news! You're getting security updates without restarting."**
   * Click **Update history** after a monthly Hotpatch cycle: installed zero-reboot KBs display a green **`Hotpatch`** pill badge right next to the KB number!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. **Manage & Audit Hotpatching on Headless `VC-WEB01` via WAC**:
   * Browse to `https://vc-wac01.ad.leonida.vc` → select **`VC-WEB01.ad.leonida.vc`**.
   * Open **Azure hybrid center** (or **Updates**) in the left **Tools** blade.
   * Verify that **Azure Update Manager / Hotpatch** integration is active and check **Available updates**: during a Hotpatch month, security updates list **Restart required: `No (Hotpatch)`**.
2. **Prove Unbroken Uptime After Patching**:
   * Click **Overview** at the top of the WAC left menu on `VC-WEB01` and verify **Uptime** remains continuously unbroken across the patch deployment window while **Updates → Update history** records the newly applied KB!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Pre-flight check on VC-WEB01: Confirm WS 2025 Build (>= 26100), UEFI Secure Boot, VBS Running & Arc Connected!
Invoke-Command -ComputerName 'VC-WEB01' -ScriptBlock {
    $OS  = Get-CimInstance -ClassName Win32_OperatingSystem
    $DG  = Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root\Microsoft\Windows\DeviceGuard
    $Arc = & "$env:ProgramW6432\AzureConnectedMachineAgent\azcmagent.exe" show --json | ConvertFrom-Json

    [PSCustomObject]@{
        ComputerName   = $env:COMPUTERNAME
        OSBuild        = $OS.BuildNumber
        UptimeDays     = [math]::Round(((Get-Date) - $OS.LastBootUpTime).TotalDays, 2)
        VbsRunning     = ($DG.VirtualizationBasedSecurityStatus -eq 2)
        ArcStatus      = $Arc.status
        HotpatchReady  = ([int]$OS.BuildNumber -ge 26100) -and ($DG.VirtualizationBasedSecurityStatus -eq 2) -and ($Arc.status -eq 'Connected')
    }
}

# 2. Audit installed Security KBs vs LastBootUpTime to prove Zero-Reboot Hotpatching in action!
Invoke-Command -ComputerName 'VC-WEB01' -ScriptBlock {
    $BootTime = (Get-CimInstance Win32_OperatingSystem).LastBootUpTime
    Write-Host "Server Last Boot Time: $BootTime" -ForegroundColor Cyan

    Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 5 HotFixID, Description, InstalledOn,
        @{N='AppliedWithoutReboot'; E={ $_.InstalledOn -gt $BootTime.Date }}
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> 🚨 **Incident Report:** `VC-WEB01` has Hotpatching enabled in Azure Update Manager, yet during May's maintenance window it flags **`Reboot Required`** and restarts IIS anyway!
>
> * **🔎 Event IDs to Hunt (`Microsoft-Windows-WindowsUpdateClient/Operational`):**
>   * **`Event ID 19`** (*Installation Successful*) vs **`Event ID 21`** (*Installation Successful — Reboot Required*): Inspect the exact KB title inside Event `21`!
>   * **`Event ID 20` / `25`**: Hotpatch applicability fallback triggered.
> * **Top 3 Root Causes for Unexpected Reboots on a Hotpatch Server:**
>   1. **Bundled Non-OS Updates:** Hotpatching covers **Windows OS security updates**. If your Azure Update Manager maintenance configuration also selected **.NET Framework updates**, **Defender platform/driver updates**, or **SQL/third-party patches**, *those* non-OS KBs will demand a traditional reboot! Isolate `.NET`/driver updates to your quarterly baseline window (`Jan/Apr/Jul/Oct`).
>   2. **VBS Was Disabled:** Someone turned off Virtualization-Based Security (`VirtualizationBasedSecurityStatus != 2`), causing Windows Update to fall back automatically to standard cold-patch cumulative updates.
>   3. **Missed Quarterly Baseline:** If `VC-WEB01` was powered off during April's baseline cumulative update, it must install the April baseline + reboot once before May/June Hotpatches can chain onto memory!
> * **🖥️ Desktop GUI Fix:** Check **Settings → Windows Update → Update history** to see which specific non-OS KB requested the restart, and adjust your **Azure Update Manager → Maintenance Configuration** update classifications to `Security updates` only during Hotpatch months.
> * **🌐 WAC Web Fix:** Check `VC-WEB01` → **Security → Secured-core** to verify **VBS** is still `Running`, and review **Updates → Update history** to separate OS Hotpatches from driver/.NET updates.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # Check WindowsUpdateClient events for any KB that demanded a reboot (Event ID 21)
>   Get-WinEvent -ComputerName 'VC-WEB01' -FilterHashtable @{
>       LogName = 'Microsoft-Windows-WindowsUpdateClient/Operational'; Id = 19, 21
>   } -MaxEvents 10 | Select-Object TimeCreated, Id, Message
>   ```

---

## 13.3 Hybrid Identity: Syncing `ad.leonida.vc` to Microsoft Entra ID (`Entra Cloud Sync`)

Dre'Quan Priest (`d.priest`), Boobie Ike (`b.ike`), and Real Dimez (`baeluxe`, `roxy`) need single-credential access to cloud studio collaboration apps in **Microsoft Entra ID** (`leonidasyndicate.onmicrosoft.com` / custom domain `leonida.vc`).

Microsoft now recommends **Microsoft Entra Cloud Sync** over legacy monolithic Entra Connect for modern single- and multi-forest AD DS topologies:
* **Cloud-Native Orchestration:** Sync scheduling and attribute transformation rules live in Entra ID—no heavy local SQL Server Express database to patch or back up!
* **Active-Active High Availability:** Deploy 2+ lightweight outbound `AADConnectProvisioningAgent` agents across separate servers for instant failover.
* **Zero-Trust Scoping Rule:** Scope synchronization strictly to **`OU=ViceCity`** and **`OU=LeonidaKeys`**. **NEVER synchronize `OU=Tier0_Infrastructure` (`adm-lucia`, `adm-jason`) to Microsoft Entra ID**—on-premises Tier-0 Domain Admins and cloud Global Administrators must remain completely separate blast-radius identities!

### 🔧 Hands-On Lab: Deploying Entra Cloud Sync with PHS & Seamless SSO

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Register the Routable UPN Suffix (`domain.msc` & `dsa.msc`)**:
   * Open **Active Directory Domains and Trusts (`domain.msc`)**, right-click the root node **Active Directory Domains and Trusts → Properties**, add **`leonida.vc`** under **Alternative UPN suffixes**, and click **OK**.
   * In `dsa.msc`, verify standard users in `OU=ViceCity` use routable `@leonida.vc` (or `@ad.leonida.vc` if verified in Entra) UPNs rather than unroutable suffixes.
2. **Install the Lightweight Entra Cloud Sync Provisioning Agent**:
   * In the **Microsoft Entra admin center (`https://entra.microsoft.com`)**, navigate to **Identity → Hybrid management → Microsoft Entra Connect → Cloud sync → Agents → Download on-premises agent**.
   * Run `AADConnectProvisioningAgentSetup.msi` on your designated hybrid sync server (`VC-DC01` in a compact 3-VM lab, or a dedicated Tier-0 member server in production):
     * Select **HR-driven provisioning / Microsoft Entra Cloud Sync**.
     * Authenticate with your Entra **Hybrid Identity Administrator** account.
     * Select **Create gMSA** (automatically creates `LEONIDA\provAgentgMSA$` using the KDS Root Key!) and target domain **`ad.leonida.vc`** → click **Confirm**.
3. **Scope OUs & Enable Password Hash Sync in Entra Admin Center**:
   * Back in **Cloud sync → New configuration**:
     * Enable **Password Hash Sync (`On`)**.
     * Under **Scoping filters → Organizational units**, add **`OU=ViceCity,DC=ad,DC=leonida,DC=vc`** and **`OU=LeonidaKeys,DC=ad,DC=leonida,DC=vc`** *(deliberately excluding `OU=Tier0_Infrastructure`!)*.
     * Run **Provision on demand** with `CN=Boobie Ike,OU=Executive_Board,OU=ViceCity,DC=ad,DC=leonida,DC=vc` to validate instant cloud provisioning, then click **Review and enable**!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> ⚠️ **Honest WAC Engineering Note:** Entra Cloud Sync scoping rules are configured in `https://entra.microsoft.com`. Use WAC v2 to standardize on-premises AD UserPrincipalNames before sync and to monitor the `AADConnectProvisioningAgent` service and gMSA health.

1. **Audit UserPrincipalNames in WAC Active Directory**:
   * Open `https://vc-wac01.ad.leonida.vc` → **`VC-DC01.ad.leonida.vc`** → **Active Directory**.
   * Inspect user objects inside `OU=ViceCity` (`b.ike`, `d.priest`, `baeluxe`, `roxy`) to confirm clean UPNs and verify `adm-lucia` resides safely inside `OU=Tier0_Infrastructure` outside the Cloud Sync OU scope.
2. **Monitor the Provisioning Agent Service & Logs**:
   * Click **Services** on your sync host and verify **`AADConnectProvisioningAgent`** (*Microsoft Azure AD Connect Provisioning Agent*) is **Running** (`Automatic`) under `LEONIDA\provAgentgMSA$`.
   * Open **Events → Applications and Services Logs → Microsoft-AzureADConnect-ProvisioningAgent → Admin** to confirm clean outbound heartbeat connections to Entra ID.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Pre-Sync Hygiene Audit (IdFix-style check!): Find duplicate proxyAddresses, blank UPNs, or accidentally included Tier-0 Admins
Add-ADForest -Identity 'ad.leonida.vc' -UPNSuffixes @{Add='leonida.vc'} -ErrorAction SilentlyContinue
Set-ADForest -Identity 'ad.leonida.vc' -UPNSuffixes @{Add='leonida.vc'} -ErrorAction SilentlyContinue

$SyncOUs = 'OU=ViceCity,DC=ad,DC=leonida,DC=vc', 'OU=LeonidaKeys,DC=ad,DC=leonida,DC=vc'
$UsersToSync = foreach ($OU in $SyncOUs) {
    Get-ADUser -SearchBase $OU -Filter * -Properties UserPrincipalName, mail, proxyAddresses, adminCount
}

Write-Host "Auditing $($UsersToSync.Count) Leonida accounts scoped for Entra Cloud Sync..." -ForegroundColor Cyan

# Flag any privileged adminCount=1 account accidentally sitting inside a synced standard OU!
$PrivilegedInSyncScope = $UsersToSync | Where-Object { $_.adminCount -eq 1 }
if ($PrivilegedInSyncScope) {
    Write-Warning "ZERO-TRUST ALERT: Move these adminCount=1 accounts out of synced OUs!"
    $PrivilegedInSyncScope | Select-Object SamAccountName, DistinguishedName, UserPrincipalName
}

# Standardize UPN domain to @leonida.vc for clean Entra ID SSO matching
foreach ($U in $UsersToSync) {
    $ExpectedUpn = "$($U.SamAccountName)@leonida.vc"
    if ($U.UserPrincipalName -ne $ExpectedUpn) {
        Set-ADUser -Identity $U.DistinguishedName -UserPrincipalName $ExpectedUpn
    }
}

# 2. Verify Entra Cloud Sync Agent Service & gMSA Identity on the Sync Host
Get-Service -Name 'AADConnectProvisioningAgent' -ErrorAction SilentlyContinue |
    Select-Object Name, Status, StartType
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐⭐)

> 🚨 **Incident Report:** `AADConnectProvisioningAgent` fails to start during setup with **`Service failed to start — Logon failure`** for `provAgentgMSA$`—OR Bae-Luxe (`baeluxe`) enters **Quarantine (`AttributeValueMustBeUnique`)** in Entra Cloud Sync—OR Seamless SSO still prompts Vice City domain PCs for passwords!
>
> * **🔎 Event IDs to Hunt:**
>   * **`Event ID 7038` / `7000`** (`System` SCM): `provAgentgMSA$` failed to log on as a service—either no effective **KDS Root Key** existed (`Add-KdsRootKey -EffectiveTime ((Get-Date).AddHours(-10))`), or a GPO overwrote **Log on as a service (`SeServiceLogonRight`)** removing `NT SERVICE\ALL SERVICES` / `provAgentgMSA$`!
>   * **Entra Provisioning Quarantine `AttributeValueMustBeUnique` / `InvalidSoftMatch`**: Another cloud-only user in Entra already holds `baeluxe@leonida.vc` or the same `proxyAddresses` SMTP alias.
>   * **Seamless SSO Silent Prompt Failure**: Check `Get-ADComputer -Identity 'AZUREADSSOACC$'` in AD (its Kerberos decryption key should be rotated every 30 days!) and verify Group Policy pushes `https://autologon.microsoftazuread-sso.com` to **Site to Zone Assignment List = `1` (Intranet Zone)**!
> * **🖥️ Desktop GUI Fix:** Open `secpol.msc` (or `gpmc.msc` on the sync host OU) → **Local Policies → User Rights Assignment → Log on as a service** and ensure `LEONIDA\provAgentgMSA$` is explicitly included alongside existing service accounts. For Seamless SSO, add `https://autologon.microsoftazuread-sso.com` = `1` under **User/Computer Configuration → Administrative Templates → Windows Components → Internet Explorer → Internet Control Panel → Security Page → Site to Zone Assignment List**.
> * **🌐 WAC Web Fix:** Use WAC **Active Directory** (or **Local users & groups / Services**) to inspect duplicate `mail`/`UPN` values and restart `AADConnectProvisioningAgent` once `SeServiceLogonRight` is updated.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # Hunt duplicate UPN or SMTP proxyAddresses across the entire ad.leonida.vc forest
>   Get-ADUser -Filter * -Properties proxyAddresses, UserPrincipalName |
>       Group-Object -Property UserPrincipalName | Where-Object Count -gt 1
>
>   # Verify Seamless SSO computer object health & recent Kerberos key rotation date
>   Get-ADComputer -Identity 'AZUREADSSOACC$' -Properties PasswordLastSet |
>       Select-Object Name, Enabled, PasswordLastSet
>   ```

---

## 13.4 Azure File Sync Cloud Tiering (`VC-FS01`) + Azure Monitor & Defender for Cloud

To keep *Only Raw Records* studio sessions running at local NVMe LAN speed without running out of disk space on `VC-FS01`, we deploy **Azure File Sync** with **Cloud Tiering**:
* Hot project files accessed within the last **30 days** stay cached locally on `VC-FS01` (`D:\OnlyRawArchives`), keeping **20% volume free space** guaranteed at all times.
* Cold masters older than 30 days are tiered to **Azure Files (`OnlyRaw-Archives`)** and replaced locally by lightweight NTFS/ReFS **reparse points** (`0 KB` on disk!). When Dre'Quan double-clicks an archived track over SMB (or Brian Heder opens it over **SMB over QUIC**!), `VC-FS01` transparently streams the blocks back from Azure in milliseconds!
* Simultaneously, we push the **Azure Monitor Agent (AMA)** and **Microsoft Defender for Servers** via Azure Arc extensions so Cal Hampton captures unified XDR threat telemetry across Vice City.

### 🔧 Hands-On Lab: Cloud Tiering `D:\OnlyRawArchives` & Enabling AMA Telemetry

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Install & Register the Azure File Sync Agent (`VC-FS01`)**:
   * Download and run **`StorageSyncAgent_WS2025.msi`** on `VC-FS01` *(important: ensure IE Enhanced Security Configuration is disabled or use the WAC deployment workflow)*.
   * When the **Server Registration UI** opens, sign into Azure and select:
     * **Subscription:** Your lab Subscription
     * **Resource Group:** `rg-leonida-hybrid-prod`
     * **Storage Sync Service:** `sss-leonida-prod` → click **Register**.
2. **Create Sync Group `OnlyRaw-Archives` with Cloud Tiering (Azure Portal)**:
   * In **Azure Portal → Storage Sync Services → `sss-leonida-prod` → Sync groups → + Sync group**:
     * **Sync group name:** `OnlyRaw-Archives` (backed by Azure File Share `onlyraw-archives`).
   * Click **Add server endpoint**:
     * **Registered server:** `VC-FS01.ad.leonida.vc`
     * **Path:** `D:\OnlyRawArchives` *(note: Cloud Tiering works on data volumes like `D:\`, never on the `C:\` OS boot volume!)*
     * **Cloud Tiering:** **`Enabled`**
     * **Volume free space policy:** **`20 %`**
     * **Date policy:** Tier files not accessed in **`30` days**.
3. **Verify Reparse Stubs in File Explorer (`VC-FS01`)**:
   * Open `D:\OnlyRawArchives` in File Explorer, right-click the column header → **More... → check `Attributes` and `Availability status`**.
   * Tiered studio archives display the cloud icon (`Available when online`), attribute **`O` (`Offline` / `ReparsePoint`)**, `Size: 4.20 GB`, and **`Size on disk: 0 bytes`**!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. **Zero-Touch Azure File Sync Setup from WAC**:
   * Browse to `https://vc-wac01.ad.leonida.vc` → select **`VC-FS01.ad.leonida.vc`** → click **Azure File Sync** in the left **Tools** blade.
   * Click **Set up server**: WAC downloads `StorageSyncAgent`, installs it silently on `VC-FS01`, and registers `VC-FS01` with `sss-leonida-prod` without ever opening RDP!
   * Use the **Azure File Sync** dashboard in WAC to monitor **Volume Free Space**, **Tiered vs Cached Data Size**, and **Sync Health**.
2. **Enable Azure Monitor Agent (AMA) & Defender for Cloud**:
   * Switch to **Azure hybrid center** on `VC-FS01` (and `VC-WEB01`):
     * Click **Set up** on **Azure Monitor** to push the `AzureMonitorWindowsAgent` Arc extension and bind it to a Log Analytics Workspace + Data Collection Rule (DCR).
     * Click **Set up** on **Microsoft Defender for Cloud** to enroll `VC-FS01` and `VC-WEB01` in **Defender for Servers Plan 1/2** EDR threat protection!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Pre-Flight Compatibility Scan on VC-FS01 (checks OS version, path lengths, filename chars & filesystem!)
Invoke-Command -ComputerName 'VC-FS01' -ScriptBlock {
    New-Item -Path 'D:\OnlyRawArchives' -ItemType Directory -Force -ErrorAction SilentlyContinue | Out-Null

    # If StorageSync module is installed, run official compatibility check; otherwise verify volume readiness
    if (Get-Module -ListAvailable -Name 'StorageSync.Management.ServerCmdlets') {
        Invoke-StorageSyncCompatibilityCheck -Path 'D:\OnlyRawArchives'
    } else {
        Get-Volume -DriveLetter D -ErrorAction SilentlyContinue |
            Select-Object DriveLetter, FileSystemType, SizeRemaining, Size
    }
}

# 2. Trigger immediate Cloud Tiering evaluation & audit tiered Reparse-Point stubs on D:\OnlyRawArchives
Invoke-Command -ComputerName 'VC-FS01' -ScriptBlock {
    Import-Module "$env:ProgramFiles\Azure\StorageSyncAgent\StorageSync.Management.ServerCmdlets.dll" -ErrorAction SilentlyContinue
    if (Get-Command Invoke-StorageSyncCloudTiering -ErrorAction SilentlyContinue) {
        Invoke-StorageSyncCloudTiering -Path 'D:\OnlyRawArchives' -Verbose
    }

    # Count locally cached vs cloud-tiered files (ReparsePoint + Offline flags)
    Get-ChildItem -Path 'D:\OnlyRawArchives' -Recurse -File -ErrorAction SilentlyContinue |
        Select-Object Name, Length,
            @{N='IsCloudTiered'; E={ ($_.Attributes -band [IO.FileAttributes]::Offline) -ne 0 }}
}

# 3. Verify Azure Arc VM Extensions (AzureMonitorWindowsAgent & MDE.Windows) on VC-WEB01
Invoke-Command -ComputerName 'VC-WEB01' -ScriptBlock {
    & "$env:ProgramW6432\AzureConnectedMachineAgent\azcmagent.exe" extension list
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> 🚨 **Incident Report:** `D:\OnlyRawArchives` is at 95% disk capacity yet Azure File Sync refuses to tier thousands of `.txt` lyric files and `.mid` MIDI stems—OR an overnight legacy backup script scanned `D:\OnlyRawArchives`, triggering a massive **"Cloud Recall Storm"** that filled `D:\` to 100% and spiked Azure egress bandwidth!
>
> * **🔎 Event IDs to Hunt (`Microsoft-FileSync-Agent/Operational` & `Telemetry`):**
>   * **`Event ID 9102`**: *Cloud tiering volume level efficiency report* — tells you exact byte counts prevented from tiering and *why* (e.g., file `< 64 KiB`, volume is `C:\` system drive, or **Windows Data Deduplication** conflict on older OS builds!).
>   * **`Event ID 9004` / `9302`**: Rapid cloud recall spike or low-disk-space recall block (`ERROR_DISK_FULL` protection engaged!).
> * **Why Small Files Didn't Tier:** Azure File Sync only tiers files **`>= 64 KiB`** because storing an NTFS/ReFS reparse-point metadata header for tiny 4 KB files costs almost as much local metadata/IOPS overhead as keeping them cached! Also, you can **never** enable Cloud Tiering on the `C:\` OS boot partition.
> * **Stopping Recall Storms:** Ensure antivirus/EDR tools respect the **`FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS`** / `Offline` (`O`) flag (Microsoft Defender Antivirus is natively Cloud-Tiering aware!), and move cloud backups directly to **Azure Backup for Azure Files** instead of reading tiered stubs from `VC-FS01`!
> * **🖥️ Desktop GUI Fix:** Open `eventvwr.msc` → **Applications and Services Logs → Microsoft → FileSync → Agent → Operational** and open **Event ID `9102`** to see the exact non-tierable byte breakdown.
> * **🌐 WAC Web Fix:** Open `VC-FS01` → **Azure File Sync** to check recall latency and volume free space, and inspect **Events → Microsoft-FileSync-Agent/Operational**.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # Run the built-in StorageSync Cloud Tiering diagnostic advisor on VC-FS01
>   Import-Module "$env:ProgramFiles\Azure\StorageSyncAgent\StorageSync.Management.ServerCmdlets.dll"
>   Debug-StorageSyncServer -Diagnose
>
>   # Emergency Recall Storm Brake: Temporarily block background apps from recalling cold files for 6 hours!
>   Set-StorageSyncServer -RecallProtectionMode Enabled
>   ```

---

## ✅ Mission 13 Readiness Checklist

Before engineering Disaster Recovery, Storage Migration Service cutovers, and the 32 KB Active Directory upgrade in Mission 14, verify your Hybrid Cloud milestones:

- [x] **Azure Arc Onboarding**: `VC-FS01` and `VC-WEB01` connected to `rg-leonida-hybrid-prod` via the built-in WS 2025 `AzureArcSetup` wizard, WAC **Azure hybrid center**, and `azcmagent`.
- [x] **Zero-Reboot Hotpatching**: VBS verified (`VirtualizationBasedSecurityStatus = 2`) and **Hotpatch** enabled via Azure Update Manager so `VC-WEB01` patches monthly OS CVEs in-memory without rebooting.
- [x] **Microsoft Entra Cloud Sync**: `OU=ViceCity` & `OU=LeonidaKeys` synced with Password Hash Sync + Seamless SSO while `OU=Tier0_Infrastructure` remains strictly isolated on-premises.
- [x] **Azure File Sync & Cloud Telemetry**: `OnlyRaw-Archives` Cloud Tiering maintaining 20% free local disk space on `VC-FS01`, with `AzureMonitorWindowsAgent` & Defender for Cloud protecting the fleet.

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../12-zero-trust-hardening-secured-core/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../14-disaster-recovery-migration-upgrades/README.md)
