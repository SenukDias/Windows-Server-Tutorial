---
title: "Mission 03: Active Directory Creation & Syndicate Administration"
nav_order: 5
---

# 👑 Mission 03: Active Directory Creation & Syndicate Administration

![Mission 03 Banner](../images/chapters/ch03-banner.svg)

> **🎙️ Vice City Briefing — Syndicate Operations Floor (`ad.leonida.vc`)**
>
> *"This is the crown jewel of Tier 1. Today, loose workgroup boxes become the **Leonida Syndicate Enterprise (`ad.leonida.vc`)**. **Jason Duval** and I are promoting **`VC-DC01`** and our headless Server Core replica **`VC-DC02-CORE`** at the brand-new **Windows Server 2025 Forest Functional Level**. **Boobie Ike** wants hidden executive deed shares (`JackOfHearts$`) and published RemoteApps, **Dre'Quan Priest** needs delegated control over **Real Dimez** (**Bae-Luxe** and **Roxy**) inside `OU=OnlyRaw_Records` with Access-Based Enumeration studio shares, and **Raul Bautista** demands ironclad Group Policies, AD Recycle Bin protection, and clean reverse DNS.*
>
> *Across twelve hands-on sub-modules, you will build and verify the complete enterprise identity, directory, file sharing, Group Policy, DNS, DHCP, PowerShell automation, and Remote Desktop Services backbone across Desktop RSAT, Windows Admin Center v2, and PowerShell 7."*
> — **Lucia Caminos**, Lead Infrastructure Architect
>
> | Mission Metadata | Details |
> | :--- | :--- |
> | **Handlers** | Lucia Caminos, Jason Duval, Boobie Ike, Dre'Quan Priest, Real Dimez, Raul Bautista |
> | **Estimated Time** | `150–180 Minutes` *(12 Complete Enterprise Sub-Modules)* |
> | **Lab Targets** | `VC-DC01` (`.10`), `VC-DC02-CORE` (`.11`), `VC-WAC01` (`.15`), `VC-FS01` (`.20`), `VC-RDS01` (`.30`), `VC-PAW01` (`.50`) |
> | **Official Microsoft Learn** | [AD DS Overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview) • [DNS Server](https://learn.microsoft.com/en-us/windows-server/networking/dns/dns-top) • [DHCP Top](https://learn.microsoft.com/en-us/windows-server/networking/technologies/dhcp/dhcp-top) • [Group Policy Overview](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/hh831791(v=ws.11)) • [Remote Desktop Services](https://learn.microsoft.com/en-us/windows-server/remote/remote-desktop-services/welcome-to-rds) |
> | **Video Lab Briefing** | [Greene Tech WS 2025 Hands-On Playlist (Videos #03, #04, #05, #06, #07, #08, #09 & #15)](https://www.youtube.com/playlist?list=PLiJmqP3yqkxLvS5tlOtMQVQFbDQs7XlYT) |

---

## 🏛️ `ad.leonida.vc` Forest, Identity & Network Services Blueprint

Review the complete canonical OU, user, and AGDLP group directory anytime in **[Appendix: GTA VI Lore & Directory Map](../appendices/gtavi-lore-directory-map.md)**.

```mermaid
flowchart TB
    subgraph FOREST["👑 Forest Root: ad.leonida.vc (Win2025 Functional Level • NetBIOS: LEONIDA)"]
        DC1["🖥️ VC-DC01 (10.60.10.10)\nPrimary DC • All 5 FSMO Roles\nAD-Integrated DNS + Authorized DHCP"]
        DC2["⚡ VC-DC02-CORE (10.60.10.11)\nServer Core Replica DC\nSecondary DNS + ADWS"]
        DC1 <-->|"Intra-Site RPC + DFSR SYSVOL"| DC2
    end

    CHILD["🏝️ Optional Child Domain:\nkeys.ad.leonida.vc\n(Two-Way Transitive Kerberos Trust)"]
    FOREST <-->|"Parent-Child Trust"| CHILD

    subgraph OU_TREE["📂 Leonida Organizational Unit & GPO Hierarchy"]
        T0["OU=Tier0_Infrastructure\nadm-lucia • adm-jason • VC-CA01"]
        VC["OU=ViceCity (GPO-ViceCity-Baseline)\nb.ike • d.priest • baeluxe & roxy • c.hampton • r.bautista"]
        LK["OU=LeonidaKeys\nb.heder • KEYS-FS01"]
    end

    subgraph WORKLOADS["🏢 Domain-Joined Member Servers & Admin PAW (10.60.10.0/24)"]
        PAW["💻 VC-PAW01 (10.60.10.50 DHCP Res)\nWin 11 Ent + RSAT + WAC Browser"]
        WAC["🌐 VC-WAC01 (10.60.10.15)\nWAC v2 Gateway (RBKCD SSO)"]
        FS1["📁 VC-FS01 (10.60.10.20)\n\\StudioDrops (ABE) & \\JackOfHearts$"]
        RDS["🖥️ VC-RDS01 (10.60.10.30)\nRDSH + Broker + RD Web RemoteApps"]
    end

    FOREST --> OU_TREE
    FOREST --- PAW & WAC & FS1 & RDS
```

---

## 🌱 Sub-Module 03.1: Creating the `ad.leonida.vc` Active Directory Forest (WS 2025 Mode)

**Active Directory Domain Services (AD DS)** stores identity, policy, and topology across two physical artifacts on every writable Domain Controller:
- **`C:\Windows\NTDS\ntds.dit`**: The Extensible Storage Engine (ESE) database holding Domain, Configuration, Schema, and DNS directory partitions.
- **`C:\Windows\SYSVOL`**: The DFSR-replicated file tree delivering Group Policy templates (`Policies`) and logon scripts (`scripts`) to domain clients.

### Architectural Choices for `ad.leonida.vc`
1. **Why `ad.leonida.vc` instead of `leonida.local`?** Never use `.local` in modern Active Directory—`.local` collides with Apple Bonjour / mDNS (`RFC 6762`) and cannot obtain public TLS or Microsoft Entra ID verified UPN routing. Carving out a dedicated subdomain (`ad.leonida.vc`) under a company-owned domain (`leonida.vc`) keeps external public DNS cleanly decoupled from internal AD DNS!
2. **Why `Windows Server 2025` Functional Level (`Win2025`)?** Setting both Forest and Domain Functional Level to `Win2025` unlocks **Delegated Managed Service Accounts (dMSA)** (Mission 08), optional **32 KB database pages** (Mission 14), and hardened LDAP/Kerberos defaults.
3. **DSRM (Directory Services Restore Mode) Password**: A separate offline break-glass password used *only* when booting a DC into Safe Mode to perform an authoritative `NTDS.dit` restore (Mission 14).

You can promote **`VC-DC01`** (`10.60.10.10/24`) manually below or execute **[`Install-LeonidaForest.ps1`](../scripts/03-ad-syndicate/Install-LeonidaForest.ps1)**.

### Hands-On: Install AD DS & Promote `VC-DC01` to Forest Root `ad.leonida.vc`

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Log into **`VC-DC01`** (`10.60.10.10`, Preferred DNS `10.60.10.10`) and open **Server Manager**.
2. Click **Manage** → **Add Roles and Features** → **Role-based or feature-based installation** → select **`VC-DC01`**.
3. Check ✅ **Active Directory Domain Services** → click **Add Features** (installs ADUC, ADAC, ADSS, and `ActiveDirectory` PowerShell module) → **Next** → **Next** → **Next** → **Install**.
4. Once feature installation finishes, click the **Yellow Notification Flag (⚠️)** at the top of Server Manager → click **Promote this server to a domain controller**:
   - **Deployment Configuration**: Select **Add a new forest** → **Root domain name**: `ad.leonida.vc` → **Next**.
   - **Domain Controller Options**:
     - **Forest functional level**: `Windows Server 2025`
     - **Domain functional level**: `Windows Server 2025`
     - Verify ✅ **Domain Name System (DNS) server** is checked (Global Catalog is mandatory on the first DC).
     - Enter a strong **Directory Services Restore Mode (DSRM) password** twice → **Next**.
   - **DNS Options**: Ignore the benign yellow warning *"A delegation for this DNS server cannot be created"* → **Next**.
   - **Additional Options**: Confirm **NetBIOS domain name** auto-populates as **`LEONIDA`** → **Next**.
   - **Paths**: Keep default `C:\Windows\NTDS` and `C:\Windows\SYSVOL` *(in heavy production IOPS environments, DB and Logs sit on dedicated non-cached NVMe LUNs)* → **Next**.
   - **Review Options**: Click **View script** to inspect the exact `Install-ADDSForest` PowerShell code Server Manager generated! Click **Next**.
   - **Prerequisites Check**: Wait for green `"All prerequisite checks passed successfully"` → click **Install** (`VC-DC01` promotes and automatically reboots as `LEONIDA\Administrator`!).

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Connect to **`VC-DC01`** in Windows Admin Center → open **Roles & features**.
2. Check ✅ **Active Directory Domain Services** → click **Install** (with **Install management tools** enabled).
3. *(WAC Engineering Note)*: While the **Active Directory** WAC extension manages users, groups, and OUs post-promotion, Microsoft does not embed a graphical `dcpromo` forest-creation wizard inside WAC's web UI. Open WAC's **PowerShell** blade on `VC-DC01` and run `Install-LeonidaForest.ps1` (shown in Mode C) to complete promotion right from your browser!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# OPTION A — Run our turnkey repository promotion script on VC-DC01 (10.60.10.10):
$DsrmPwd = Read-Host -Prompt 'Enter DSRM SafeMode Password' -AsSecureString
.\scripts\03-ad-syndicate\Install-LeonidaForest.ps1 `
    -DomainName 'ad.leonida.vc' `
    -NetbiosName 'LEONIDA' `
    -SafeModeAdminPassword $DsrmPwd

# OPTION B — Direct manual ADDSDeployment commands:
<#
Install-WindowsFeature -Name AD-Domain-Services -IncludeManagementTools
Test-ADDSForestInstallation -DomainName 'ad.leonida.vc' -ForestMode 'Win2025' `
    -DomainMode 'Win2025' -InstallDns -SafeModeAdministratorPassword $DsrmPwd

Install-ADDSForest -DomainName 'ad.leonida.vc' -DomainNetbiosName 'LEONIDA' `
    -ForestMode 'Win2025' -DomainMode 'Win2025' -InstallDns:$true `
    -SafeModeAdministratorPassword $DsrmPwd -Force:$true
#>

# --- AFTER AUTOMATIC REBOOT, LOG IN AS LEONIDA\Administrator & VERIFY: ---
Get-ADForest | Select-Object Name, ForestMode, SchemaMaster, DomainNamingMaster
Get-ADDomain | Select-Object DNSRoot, NetBIOSName, DomainMode, PDCEmulator
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Dispatch Alert:** *"`Test-ADDSForestInstallation` fails prerequisite verification with `'Verification of prerequisites for Domain Controller promotion failed'`!"*
>
> - **Culprit & Event IDs**:
>   - **`Directory Service` Log Event ID `1168` / `ServerManager` Deployment Error**: Either (1) the local `Administrator` account has a blank or weak non-complex password, (2) `Ethernet0` is still using DHCP instead of static IPv4 `10.60.10.10/24`, or (3) `ForestMode 'Win2025'` was run on an older Windows Server 2022 build instead of Build `26100`.
> - **🖥️ Mode A (Desktop GUI Fix)**: Read the red `❌` line in the Server Manager *Prerequisites Check* pane; set static IP `10.60.10.10` in `ncpa.cpl` and ensure a strong local `Administrator` password via `Ctrl + Alt + End → Change a password`, then click **Rerun** in the wizard.
> - **🌐 Mode B (WAC Web Fix)**: Check **Networks** (`10.60.10.10/24`) and **Local users & groups** (`Administrator` password) in WAC before invoking `Install-ADDSForest`.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Run dry-run prerequisite check without changing server state and inspect exact Message:
>   Test-ADDSForestInstallation -DomainName 'ad.leonida.vc' `
>       -SafeModeAdministratorPassword (ConvertTo-SecureString 'P@ssw0rd!Leonida25' -AsPlainText -Force) |
>       Format-List Status, Message, Context
>   ```

---

## 🧰 Sub-Module 03.2: Touring the 4 AD Management Consoles & Enabling the AD Recycle Bin

Once `VC-DC01` reboots as `LEONIDA\Administrator`, Windows Server 2025 provides four native administrative consoles—each built for a distinct layer of Active Directory:

| Tool & Run Shortcut | Primary Purpose | Secret Superpower |
| :--- | :--- | :--- |
| **AD Users and Computers (ADUC)** (`dsa.msc`) | Day-to-day OUs, users, groups, computers, Delegation Wizard | Enable **View → Advanced Features** to unlock the **`Attribute Editor`**, **`Security`**, and **`Object`** tabs! |
| **AD Administrative Center (ADAC)** (`dsac.exe`) | Modern WPF UI for **AD Recycle Bin**, Fine-Grained Password Policies (PSOs), & Dynamic Access Control | Expand the bottom **Windows PowerShell History** drawer—every click reveals the exact `ActiveDirectory` PowerShell cmdlet! |
| **AD Sites and Services (ADSS)** (`dssite.msc`) | Physical WAN topology: Sites (`ViceCity-HQ`, `LeonidaKeys`), IP Subnets, Site Links, & KCC `NTDS Settings` | Right-click a DC connection → **Replicate Now** to force immediate inter-site sync (Mission 06). |
| **ADSI Edit** (`adsiedit.msc`) | Low-level raw LDAP editor for *Default Naming Context*, *Configuration*, and *Schema* partitions | Surgical editing of raw attributes (`ms-DS-MachineAccountQuota`, PKI `Public Key Services` containers). *Handle with extreme care!* |

> ♻️ **Why You MUST Enable the Active Directory Recycle Bin on Day 1**:
> Without the AD Recycle Bin, deleting **Boobie Ike's** user account immediately strips his `MemberOf` group links and turns the object into an empty *Tombstone*—requiring a disruptive offline DSRM reboot restore! With the **AD Recycle Bin** enabled (a one-way, irreversible forest upgrade), deleted accounts preserve **100% of their attributes, SIDs, passwords, and group memberships** for `180 days` and restore online in 2 seconds!

### Hands-On: Tour ADUC/ADAC/ADSI Edit & Enable the Active Directory Recycle Bin

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Unlock ADUC Advanced Features**:
   - In Server Manager → **Tools** → **Active Directory Users and Computers** (`dsa.msc`).
   - Click **View** on the top menu bar → check ✅ **Advanced Features**. Notice hidden system containers (`LostAndFound`, `NTDS Quotas`, `Program Data`, `System`, `TPM Devices`) now appear, and double-clicking any user reveals the **Attribute Editor** tab!
2. **Enable the Active Directory Recycle Bin in ADAC**:
   - In Server Manager → **Tools** → **Active Directory Administrative Center** (`dsac.exe`).
   - Click **`ad (local)`** in the left navigation tree.
   - In the right-hand **Tasks** pane, click **Enable Recycle Bin...** → read the irreversible confirmation prompt → click **OK** → **OK**.
   - Press **`F5` (Refresh)** in ADAC—a brand-new **`Deleted Objects`** container appears under `ad (local)`!
   - Expand the **`Windows PowerShell History`** bar at the very bottom of ADAC to inspect the exact `Enable-ADOptionalFeature` cmdlet ADAC just executed under the hood!
3. **Peek Inside ADSI Edit (Read-Only Tour)**:
   - Open **Tools** → **ADSI Edit** (`adsiedit.msc`) → right-click **ADSI Edit** → **Connect to...** → select *Default naming context* (`DC=ad,DC=leonida,DC=vc`) → **OK** to inspect raw `CN=` and `OU=` distinguished names.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Connect to **`VC-DC01`** in Windows Admin Center → select the **Active Directory** tool in the left sidebar:
   - Browse the **Browse** tab to navigate `DC=ad,DC=leonida,DC=vc` containers visually, or use **Global Search** to inspect user/group/computer properties.
2. *(⚠️ WAC Gap Note)*: The WAC Active Directory extension does not expose a toggle button for forest-wide Optional Features (`Recycle Bin Feature`) or raw `adsiedit.msc` Schema partitions. Open WAC's **PowerShell** tool on `VC-DC01` and run `Enable-ADOptionalFeature` (Mode C) to activate the Recycle Bin from your browser.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Enable the Active Directory Recycle Bin across the ad.leonida.vc forest:
Enable-ADOptionalFeature -Identity 'Recycle Bin Feature' `
                         -Scope ForestOrConfigurationSet `
                         -Target 'ad.leonida.vc' `
                         -Confirm:$false

# Verify 'EnabledScopes' is populated (must NOT be empty!):
Get-ADOptionalFeature -Filter 'Name -like "Recycle Bin*"' |
    Select-Object Name, FeatureScope, EnabledScopes

# 2. Live Fire Drill — Create a test user, delete them, and restore them in 1 second!
New-ADUser -Name 'Test Canary' -SamAccountName 't.canary' -Enabled $false
Remove-ADUser -Identity 't.canary' -Confirm:$false

Get-ADObject -Filter 'samAccountName -eq "t.canary"' -IncludeDeletedObjects |
    Restore-ADObject

Get-ADUser -Identity 't.canary' | Select-Object Name, SamAccountName, DistinguishedName
Remove-ADUser -Identity 't.canary' -Confirm:$false
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Dispatch Alert:** *"An admin tries deleting or moving an outdated test OU and gets `'You do not have sufficient privileges to delete OU=Temp, or this object is protected from accidental deletion'`!"*
>
> - **Culprit & Event IDs**:
>   - Every OU created via ADUC, ADAC, or `New-ADOrganizationalUnit` enables **`ProtectedFromAccidentalDeletion`** (an explicit `DENY Delete / DeleteTree` ACE for `Everyone` on the object's DACL) to prevent catastrophic whole-branch wipes!
>   - **`Security` Log Event ID `4726` / `5136`**: Audits user deletions and directory object modifications.
> - **🖥️ Mode A (Desktop GUI Fix)**: In `dsa.msc` (`ADUC`), ensure **View → Advanced Features** is checked! Right-click the OU → **Properties** → **Object** tab → uncheck **Protect object from accidental deletion** → **OK**, then delete or move it.
> - **🌐 Mode B (WAC Web Fix)**: Use WAC's **PowerShell** blade to toggle `-ProtectedFromAccidentalDeletion $false` before deleting an OU.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   Set-ADOrganizationalUnit -Identity 'OU=TempTest,DC=ad,DC=leonida,DC=vc' `
>                            -ProtectedFromAccidentalDeletion $false
>   Remove-ADOrganizationalUnit -Identity 'OU=TempTest,DC=ad,DC=leonida,DC=vc' -Confirm:$false
>   ```

---

## ⚡ Sub-Module 03.3: Promoting a 2nd DC on Server Core (`VC-DC02-CORE`) & Child Domains (`keys.ad.leonida.vc`)

Running a single Domain Controller is a single point of failure for the entire syndicate. Next, **Jason Duval** promotes headless **`VC-DC02-CORE`** (`10.60.10.11/24`) as a **Replica Domain Controller & Secondary AD-Integrated DNS Server** in `ad.leonida.vc`—and we cover how multi-domain enterprises attach a **Child Domain (`keys.ad.leonida.vc`)** with an automatic two-way transitive Kerberos trust.

> 🔄 **Cross-Pointing DNS Resolvers (Anti-Islanding Rule)**:
> Once **both** `VC-DC01` (`.10`) and `VC-DC02-CORE` (`.11`) host AD-Integrated DNS, always **cross-point** their NIC DNS settings so neither DC turns into an isolated replication "island" during reboot:
> - **`VC-DC01` (`.10`)**: Preferred DNS = `10.60.10.11` (`Partner`), Alternate DNS = `127.0.0.1` (`Self`)
> - **`VC-DC02-CORE` (`.11`)**: Preferred DNS = `10.60.10.10` (`Partner`), Alternate DNS = `127.0.0.1` (`Self`)

### Hands-On: Promote `VC-DC02-CORE` as Replica DC & Cross-Point DNS

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

Even though `VC-DC02-CORE` has **no local GUI**, you can promote it 100% graphically from **`VC-DC01`'s Server Manager**!
1. First, join `VC-DC02-CORE` to `ad.leonida.vc` (via `SConfig` Option **`1`** on `VC-DC02-CORE` using `LEONIDA\Administrator`) and reboot `VC-DC02-CORE`.
2. On **`VC-DC01`**, open **Server Manager** → **Manage** → **Add Servers** → search Active Directory for **`VC-DC02-CORE`** → add it to the server pool.
3. Click **Manage** → **Add Roles and Features** → select **`VC-DC02-CORE.ad.leonida.vc`** as the destination server → check ✅ **Active Directory Domain Services** *(uncheck Management Tools on Core to keep it lean!)* → **Install**.
4. Click the **Yellow Flag (⚠️)** in `VC-DC01`'s Server Manager → click **Promote this server to a domain controller** next to `VC-DC02-CORE`:
   - Select **Add a domain controller to an existing domain** → Domain: `ad.leonida.vc`.
   - Check ✅ **Domain Name System (DNS) server** and ✅ **Global Catalog (GC)**, set Site name to `Default-First-Site-Name` *(renamed to `ViceCity-HQ` in Mission 06)*, enter your DSRM password → **Next** through to **Install**!
5. *(Optional Child Domain Architecture)*: To create the Leonida Keys child domain **`keys.ad.leonida.vc`** on a dedicated Keys DC instead, select **Add a new domain to an existing forest** → Domain type: **`Child Domain`** → Parent domain: `ad.leonida.vc` → New domain name: `keys`.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Select **`VC-DC02-CORE`** in Windows Admin Center → **Overview** → **Edit computer ID** → select **Join a domain** (`ad.leonida.vc`), enter `LEONIDA\Administrator` credentials, check **Restart**, and click **Save**.
2. Reconnect to `VC-DC02-CORE.ad.leonida.vc` in WAC → open **Roles & features** → check ✅ **Active Directory Domain Services** → **Install**.
3. Open WAC's **PowerShell** blade on `VC-DC02-CORE` and execute `Install-ADDSDomainController` (Mode C), then open **Networks** on both `VC-DC01` and `VC-DC02-CORE` to set cross-pointed DNS servers (`.11, 127.0.0.1` on `VC-DC01` and `.10, 127.0.0.1` on `VC-DC02-CORE`).

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# --- RUN DIRECTLY ON VC-DC02-CORE (10.60.10.11 — Ensure Preferred DNS points to 10.60.10.10!) ---
Install-WindowsFeature -Name AD-Domain-Services   # Omit -IncludeManagementTools on Server Core!

$AdminCred = Get-Credential -UserName 'LEONIDA\Administrator' -Message 'Domain Admin Credential'
$DsrmPwd   = Read-Host -Prompt 'Enter DSRM SafeMode Password' -AsSecureString

# Promote VC-DC02-CORE directly into ad.leonida.vc (handles domain join + promotion in 1 step!):
Install-ADDSDomainController `
    -DomainName 'ad.leonida.vc' `
    -Credential $AdminCred `
    -InstallDns:$true `
    -NoGlobalCatalog:$false `
    -SiteName 'Default-First-Site-Name' `
    -SafeModeAdministratorPassword $DsrmPwd `
    -Force:$true

# --- AFTER VC-DC02-CORE REBOOTS, CROSS-POINT DNS & VERIFY REPLICATION: ---
# On VC-DC01 (.10):
Set-DnsClientServerAddress -InterfaceAlias 'Ethernet*' -ServerAddresses ('10.60.10.11','127.0.0.1')
# On VC-DC02-CORE (.11):
Set-DnsClientServerAddress -InterfaceAlias 'Ethernet*' -ServerAddresses ('10.60.10.10','127.0.0.1')

# Verify both DCs see each other and replicate cleanly with 0 errors:
Get-ADDomainController -Filter * | Select-Object Name, IPv4Address, IsGlobalCatalog, IsReadOnly
repadmin.exe /replsummary

# (Reference — Promoting an Optional Child Domain 'keys.ad.leonida.vc' on a separate Keys VM):
<#
Install-ADDSDomain -DomainType ChildDomain -ParentDomainName 'ad.leonida.vc' `
    -NewDomainName 'keys' -NewDomainNetbiosName 'KEYS' -DomainMode 'Win2025' `
    -InstallDns:$true -Credential $AdminCred -SafeModeAdministratorPassword $DsrmPwd -Force:$true
#>
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Dispatch Alert:** *"`VC-DC02-CORE` promoted, yet `net share` fails to list `SYSVOL` and `NETLOGON`, blocking client logins against the new DC!"*
>
> - **Culprit & Event IDs**:
>   - **`DFS Replication` Log Event ID `4612` / `4614`** *(Waiting for initial replication)* or **`NTDS KCC` Event ID `1311`**: A newly promoted replica DC will **not** advertise `SYSVOL` or `NETLOGON` SMB shares until initial DFSR sync from `VC-DC01` completes (`DFS Replication` Event ID **`4604`** = *Initialized*!). Usually caused by blocked RPC (`TCP/135` + `49152–65535`) or DNS pointing exclusively to `127.0.0.1` before copying the `ad.leonida.vc` zone!
> - **🖥️ Mode A (Desktop GUI Fix)**: Open `dssite.msc` (*AD Sites and Services*) → expand `Sites → Default-First-Site-Name → Servers → VC-DC02-CORE → NTDS Settings` → right-click the connection from `VC-DC01` → **Replicate Now**.
> - **🌐 Mode B (WAC Web Fix)**: Open WAC on `VC-DC02-CORE` → **Events** → `DFS Replication` → confirm Event ID `4604` appears, and check **Networks** to confirm `10.60.10.10` is listed first in DNS!
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Force immediate inbound AD sync on VC-DC02-CORE & verify SYSVOL/NETLOGON shares exist:
>   repadmin.exe /syncall /AdeP
>   Get-SmbShare -Name 'SYSVOL','NETLOGON'
>   ```

---

## 💻 Sub-Module 03.4: Joining Windows 11 (`VC-PAW01`), Installing RSAT & Activating WAC SSO

Enterprise Tier-0 admins **never** browse the web or run daily admin tasks directly from a Domain Controller's console. Instead, you operate from **`VC-PAW01`** (`10.60.10.50/24`), a domain-joined **Windows 11 Enterprise 24H2 Privileged Admin Workstation** equipped with:
1. **RSAT (Remote Server Administration Tools)** (`dsa.msc`, `dsac.exe`, `gpmc.msc`, `dnsmgmt.msc`, `dhcpmgmt.msc`) for **Mode A**.
2. Microsoft Edge connected to **`https://vc-wac01.ad.leonida.vc`** with **RBKCD Single Sign-On** for **Mode B**.
3. **PowerShell 7 + OpenSSH** for **Mode C**.

*(Join your member servers `VC-WAC01` `.15`, `VC-FS01` `.20`, and `VC-RDS01` `.30` to `ad.leonida.vc` using this exact same workflow!)*

### Hands-On: Join `VC-PAW01` to `ad.leonida.vc`, Install RSAT & Enable WAC RBKCD SSO

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Point `VC-PAW01` DNS to Your Domain Controllers**:
   - On `VC-PAW01` (Windows 11), open `ncpa.cpl` → `Ethernet0` → **IPv4 Properties**:
     - Set IP `10.60.10.50` / `255.255.255.0` / Gateway `10.60.10.1` *(or obtain via DHCP in Sub-Module 03.9!)*.
     - **Preferred DNS**: `10.60.10.10` | **Alternate DNS**: `10.60.10.11` → **OK**.
2. **Join the `ad.leonida.vc` Domain**:
   - Press `Win + R`, type `sysdm.cpl`, and press **Enter** → click **Change...**
   - Set **Computer name** to `VC-PAW01`, select **Domain**, type **`ad.leonida.vc`**, click **OK**, authenticate with `LEONIDA\Administrator`, and reboot!
3. **Install RSAT on Windows 11 24H2**:
   - Log into `VC-PAW01` as **`LEONIDA\Administrator`** (or `LEONIDA\adm-lucia` after Sub-Module 03.5).
   - Open **Settings (`Win + I`)** → **System** → **Optional features** → click **View features** next to *Add an optional feature*.
   - Search **`RSAT`** and check:
     - `RSAT: Active Directory Domain Services and Lightweight Directory Services Tools`
     - `RSAT: DNS Server Tools` • `RSAT: DHCP Server Tools` • `RSAT: Group Policy Management Tools` • `RSAT: BitLocker Drive Encryption Administration Utilities`
   - Click **Next** → **Add**. All server consoles now appear under **Start → All apps → Windows Tools**!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Join **`VC-WAC01`** (`10.60.10.15`) and **`VC-FS01`** (`10.60.10.20`) to `ad.leonida.vc`:
   - In WAC, select each server → **Overview** → **Edit computer ID** → select **Join a domain** → enter **`ad.leonida.vc`** and `LEONIDA\Administrator` → check **Restart** → **Save**.
2. Once `VC-WAC01` and your member servers are domain-joined, activate **Resource-Based Kerberos Constrained Delegation (RBKCD)** via WAC's **PowerShell** blade on `VC-DC01` (Mode C step 3) so your browser session on `VC-PAW01` passes Kerberos tickets seamlessly across every server in WAC!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# --- 1. RUN ON VC-PAW01 (WIN 11) TO POINT DNS & JOIN ad.leonida.vc: ---
$Nic = (Get-NetAdapter | Where-Object Status -eq 'Up' | Select-Object -First 1).Name
Set-DnsClientServerAddress -InterfaceAlias $Nic -ServerAddresses ('10.60.10.10','10.60.10.11')
Add-Computer -DomainName 'ad.leonida.vc' -NewName 'VC-PAW01' `
             -Credential (Get-Credential 'LEONIDA\Administrator') -Restart

# --- 2. AFTER REBOOT ON VC-PAW01, INSTALL ALL CORE RSAT TOOLS IN ONE PIPELINE: ---
# (Note: Windows Update internet access via Leonida-NAT 10.60.10.1 + DNS Forwarder must be reachable)
Get-WindowsCapability -Online -Name 'Rsat.ActiveDirectory*','Rsat.Dns*','Rsat.Dhcp*','Rsat.GroupPolicy*','Rsat.BitLocker*','Rsat.FileServices*' |
    Where-Object State -ne 'Installed' |
    Add-WindowsCapability -Online

# --- 3. RUN ON VC-DC01 TO ENABLE WAC v2 SINGLE SIGN-ON (RBKCD DOUBLE-HOP FIX): ---
if (Get-ADComputer -Filter "Name -eq 'VC-WAC01'" -ErrorAction SilentlyContinue) {
    $Gateway = Get-ADComputer -Identity 'VC-WAC01'
    Get-ADComputer -Filter * | Where-Object Name -ne 'VC-WAC01' | ForEach-Object {
        Set-ADComputer -Identity $_.Name -PrincipalsAllowedToDelegateToAccount $Gateway
    }
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Dispatch Alert:** *"Domain join fails immediately with `'An Active Directory Domain Controller for the domain ad.leonida.vc could not be contacted'`, OR a regular user gets `'Your computer could not be joined: You have exceeded the maximum number of computer accounts'`!"*
>
> - **Culprit & Event IDs**:
>   - **`C:\Windows\debug\NetSetup.LOG` / `NetJoin` Event ID `4097`**: 99% of domain join failures happen because the client's Preferred DNS is still pointing to a home router or `8.8.8.8` instead of `10.60.10.10` (`_ldap._tcp.dc._msdcs.ad.leonida.vc` returns `NXDOMAIN` on public DNS!).
>   - **`ms-DS-MachineAccountQuota = 10` Default Vulnerability**: By default in Active Directory, *any* standard authenticated user can join up to 10 rogue machines to the domain! Zero-Trust enterprises set `ms-DS-MachineAccountQuota` to **`0`** and delegate explicit `Create Computer Objects` rights on `OU=Workstations`.
> - **🖥️ Mode A (Desktop GUI Fix)**: Open `ncpa.cpl` on `VC-PAW01` and ensure *only* `10.60.10.10` and `10.60.10.11` are configured as DNS servers (never mix `8.8.8.8` as Alternate DNS on an AD client!).
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **Networks** on the member node → verify DNS servers are `10.60.10.10, 10.60.10.11`.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Verify AD SRV Locator discovery from VC-PAW01:
>   Resolve-DnsName -Name '_ldap._tcp.dc._msdcs.ad.leonida.vc' -Type SRV
>
>   # (Security Hardening on VC-DC01) Lock down ms-DS-MachineAccountQuota from 10 to 0:
>   Set-ADDomain -Identity 'ad.leonida.vc' -Replace @{'ms-DS-MachineAccountQuota' = 0}
>   ```

---

## 🌴 Sub-Module 03.5: GTA VI OU Hierarchy, Character Users & AGDLP Security Groups

Never dump users and servers into the default `CN=Users` and `CN=Computers` containers—those default `CN=` containers **cannot have Group Policy Objects (GPOs) linked to them**! Instead, design an **Organizational Unit (OU)** tree driven by two strict criteria: **1. GPO Policy Boundaries** and **2. Administrative Delegation** (such as delegating artist password resets on `OU=Artists_Media` to **Dre'Quan Priest** without giving him Domain Admin!).

### The `A → G → DL → P` Enterprise Group Nesting Standard
Never assign file share or delegation permissions directly to individual user accounts! Follow Microsoft's **AGDLP** pipeline:
1. **`A` (Accounts)**: User objects (`baeluxe`, `roxy`) go into...
2. **`G` (Global Groups — *Who They Are / Job Role*)**: `GG_Media_Creators` goes into...
3. **`DL` (Domain Local Groups — *What Resource Access They Get*)**: `DL_Share_StudioDrops_RW` receives...
4. **`P` (Permissions)**: NTFS `Modify` ACL on `E:\Shares\StudioDrops`!

Run our automation script **[`Import-LeonidaSyndicateAD.ps1`](../scripts/03-ad-syndicate/Import-LeonidaSyndicateAD.ps1)** backed by **[`leonida-users.csv`](../scripts/03-ad-syndicate/leonida-users.csv)** to populate the entire Leonida cast, or practice building and delegating OUs manually across all three modes!

### Hands-On: Provision the Leonida Syndicate OUs, Character Cast, AGDLP Groups & Delegation

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI](../images/screenshots/ch03/desktop.svg)

1. **Create OUs in ADUC (`dsa.msc`) or ADAC (`dsac.exe`) on `VC-PAW01`**:
   - Right-click **`ad.leonida.vc`** → **New** → **Organizational Unit** → type `ViceCity` (keep *Protect container from accidental deletion* checked!) → **OK**.
   - Right-click `ViceCity` → create child OUs: `Executive_Board`, `IT_Architecture`, `OnlyRaw_Records`, `SecOps_SOC`, `HighStakes_Vault`, `Servers`, and `Workstations`.
   - Right-click `OnlyRaw_Records` → create nested child OU: `Artists_Media`.
2. **Create Character Users & AGDLP Security Groups**:
   - Right-click `OnlyRaw_Records` → **New → User**: First name `DreQuan`, Last name `Priest`, User logon name **`d.priest`** (`@ad.leonida.vc`) → set strong password → **Finish**.
   - Inside `Artists_Media`, create **`baeluxe`** (*Bae-Luxe RealDimez*) and **`roxy`** (*Roxy RealDimez*).
   - Right-click `ViceCity` → **New → Group**:
     - Group name: **`GG_Media_Creators`** | Scope: **Global** | Type: **Security** → add `baeluxe` and `roxy`.
     - Group name: **`DL_Share_StudioDrops_RW`** | Scope: **Domain local** | Type: **Security** → add `GG_Media_Creators` as a member!
3. **Delegate Artist Password Reset Rights to Dre'Quan Priest**:
   - Right-click **`Artists_Media`** → **Delegate Control...** → **Next** → **Add...** → enter `GG_OnlyRaw_Managers` (containing `d.priest`) → **Next**.
   - Check ✅ **Reset user passwords and force password change at next logon** and ✅ **Read all user information** → **Next** → **Finish**!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web](../images/screenshots/ch03/wac.svg)

1. From `VC-PAW01`'s browser, open `https://vc-wac01.ad.leonida.vc` → select **`VC-DC01`** → open **Active Directory**.
2. Click **+ Create** on the top action bar:
   - Choose **Organizational Unit** to add `OU` branches under `DC=ad,DC=leonida,DC=vc`.
   - Choose **User** to provision accounts like `b.ike` (*Boobie Ike*) or `r.bautista` (*Raul Bautista*) directly into their target OU.
   - Choose **Group** to create `GG_` Global and `DL_` Domain Local security groups.
3. Search for **`baeluxe`** in the WAC AD search box → select her account → click **Properties / Group Membership** in the right drawer to verify `GG_Media_Creators` membership, or test 1-click **Reset Password** / **Disable Account** actions.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI](../images/screenshots/ch03/cli.svg)

```powershell
# 1. Execute our Turnkey Syndicate Provisioner to create all 15 OUs, Global Groups,
#    11 GTA VI Character Accounts (from leonida-users.csv), Raul's 20-char PSO, & Reverse DNS:
$SyndicatePwd = ConvertTo-SecureString 'Leonida!Syndicate2025#' -AsPlainText -Force
.\scripts\03-ad-syndicate\Import-LeonidaSyndicateAD.ps1 -DefaultUserPassword $SyndicatePwd

# 2. Create the Domain Local Resource Groups (ACL layer of A -> G -> DL -> P) & nest Global Groups:
$RootDN = (Get-ADDomain).DistinguishedName
$AgdlpMap = @{
    'DL_Share_JackOfHearts_Full' = 'GG_Executives'
    'DL_Share_OnlyRaw_Modify'    = 'GG_OnlyRaw_Managers'
    'DL_Share_StudioDrops_RW'    = 'GG_Media_Creators'
    'DL_Vault_Encrypted_RW'      = 'GG_Vault_Planners'
}

foreach ($DlName in $AgdlpMap.Keys) {
    if (-not (Get-ADGroup -Filter "Name -eq '$DlName'" -ErrorAction SilentlyContinue)) {
        New-ADGroup -Name $DlName -GroupScope DomainLocal -GroupCategory Security -Path "OU=ViceCity,$RootDN"
    }
    Add-ADGroupMember -Identity $DlName -Members $AgdlpMap[$DlName] -ErrorAction SilentlyContinue
}

# 3. Move domain-joined member servers & VC-PAW01 out of CN=Computers into governed OUs:
@('VC-WAC01','VC-FS01','VC-RDS01') | ForEach-Object {
    Get-ADComputer -Filter "Name -eq '$_'" |
        Move-ADObject -TargetPath "OU=Servers,OU=ViceCity,$RootDN" -ErrorAction SilentlyContinue
}
Get-ADComputer -Filter "Name -eq 'VC-PAW01'" |
    Move-ADObject -TargetPath "OU=Workstations,OU=ViceCity,$RootDN" -ErrorAction SilentlyContinue

# 4. Verify the provisioned GTA VI cast:
Get-ADUser -Filter * -SearchBase "OU=ViceCity,$RootDN" -Properties Title, Department |
    Select-Object SamAccountName, Name, Title, Department | Format-Table -AutoSize
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Dispatch Alert:** *"Raul Bautista (`r.bautista`) is locked out every 15 minutes (`PSO-Vault-20Char` 3-strike lockout!) and claims he isn't typing anything wrong!"*
>
> - **Culprit & Event IDs**:
>   - **`Security` Log Event ID `4740` (*A user account was locked out*)** logged on the **PDC Emulator (`VC-DC01`)**, paired with **`4625` (`SubStatus 0xC0000234`)**: A disconnected RDP session, mapped drive, or mobile phone holding Raul's *old* cached password keeps hammering Kerberos/NTLM in the background! Check the **`Caller Computer Name`** field inside Event `4740`!
> - **🖥️ Mode A (Desktop GUI Fix)**: Open `eventvwr.msc` on `VC-DC01` → **Windows Logs → Security** → **Filter Current Log** → Event ID **`4740`** → read *Caller Computer Name*; then open `dsa.msc` → right-click `r.bautista` → **Account** tab → check **Unlock account** → **OK**.
> - **🌐 Mode B (WAC Web Fix)**: Open WAC on `VC-DC01` → **Events → Security** → filter ID `4740`, then open **Active Directory** → search `r.bautista` → click **Unlock** / **Reset Password**.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Pinpoint the exact workstation locking out Raul Bautista & unlock his account instantly:
>   $Pdc = (Get-ADDomain).PDCEmulator
>   Get-WinEvent -ComputerName $Pdc -FilterHashtable @{LogName='Security'; Id=4740} -MaxEvents 5 |
>       Select-Object TimeCreated,
>           @{N='LockedUser';E={$_.Properties[0].Value}},
>           @{N='CulpritWorkstation';E={$_.Properties[1].Value}}
>
>   Unlock-ADAccount -Identity 'r.bautista'
>   ```

---

## 📁 Sub-Module 03.6: SMB File Sharing, Share vs. NTFS Permissions & Access-Based Enumeration (ABE)

On **`VC-FS01`** (`10.60.10.20`), we host two mission-critical SMB 3.1.1 shares:
1. **`\\VC-FS01\StudioDrops`** (`E:\Shares\StudioDrops`) — Shared dropzone for **Dre'Quan Priest** (`DL_Share_OnlyRaw_Modify`) and **Real Dimez** (`DL_Share_StudioDrops_RW`) with **Access-Based Enumeration (ABE)** enabled so users *only see folders they have NTFS Read permission to open*!
2. **`\\VC-FS01\JackOfHearts$`** (`E:\Shares\JackOfHearts`) — Appending **`$`** creates a **Hidden Administrative/Executive Share** invisible when browsing `\\VC-FS01`, accessible strictly to **Boobie Ike** (`DL_Share_JackOfHearts_Full`) and Tier-0 Admins!

### The Golden Rule: Share Permissions vs. NTFS Permissions
When a user accesses a folder over the network (`\\VC-FS01\StudioDrops`), Windows calculates permissions inside each layer (cumulative *Allow*, except explicit *Deny* overrides *Allow*), and then compares the **SMB Share Layer** against the **NTFS Disk Layer**: **THE MOST RESTRICTIVE LAYER WINS!**
- *Enterprise Standard*: Set **SMB Share Permissions** to **`Authenticated Users = Change`** (or `Full Control` for restricted admin shares, removing `Everyone`!), and enforce all fine-grained `AGDLP` rules at the **NTFS** layer—so permissions stay enforced both locally and over SMB!

### Hands-On: Deploy `StudioDrops` (with ABE) & Hidden `JackOfHearts$` on `VC-FS01`

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. On `VC-PAW01` (connected to `VC-FS01` in **Server Manager**), navigate to **File and Storage Services → Shares**.
2. Click **Tasks** → **New Share...** → select **SMB Share - Quick** → **Next**:
   - **Share Location**: Select `VC-FS01`, choose **Type a custom path**, and enter `E:\Shares\StudioDrops` → **Next**.
   - **Share Name**: `StudioDrops` → **Next**.
   - **Other Settings**: Check ✅ **Enable access-based enumeration** and ✅ **Encrypt data access** *(enforces SMB 3.1.1 AES-128-GCM wire encryption!)* → **Next**.
3. **Configure Share & NTFS Permissions (`AGDLP`)**:
   - Click **Customize permissions...**
   - Click the **Share** tab → remove `Everyone` → add **`Authenticated Users`** with **`Change`** and **`Domain Admins`** with **`Full Control`**.
   - Switch to the **Permissions (NTFS)** tab → click **Disable inheritance** → choose *Convert inherited permissions into explicit permissions on this object* → remove generic **`Users` (`VC-FS01\Users`)** entries!
   - Click **Add** → Principal **`DL_Share_StudioDrops_RW`** → check **`Modify`** (*Applies to: This folder, subfolders and files*).
   - Click **Add** → Principal **`DL_Share_OnlyRaw_Modify`** → check **`Modify`** → **OK** → **Next** → **Create**.
4. *(Verify Effective Access)*: Switch to the **Effective Access** tab in the folder's Advanced Security dialog → select User **`baeluxe`** → click **View effective access** (green checkmarks for *Modify*!) vs User **`b.heder`** (red `❌` denied!).

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Open **`VC-FS01`** in Windows Admin Center → select **Files & file sharing** in the left Tools menu.
2. Create folder `E:\Shares\JackOfHearts` in the **Files** tab, then switch to the **File shares** tab and click **+ New share**:
   - **Folder path**: `E:\Shares\JackOfHearts`
   - **Share name**: **`JackOfHearts$`** *(trailing `$` hides it from network browse lists!)*
   - Under **Share permissions**, remove `Everyone` and grant **`LEONIDA\DL_Share_JackOfHearts_Full`** + **`LEONIDA\Domain Admins`** Full Control → click **Save**.
3. For granular NTFS inheritance breaking and **Access-Based Enumeration (`AccessBased`)** flags, verify or run the `New-SmbShare` / `icacls` commands in WAC's **PowerShell** blade.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run on VC-FS01 (or via Invoke-Command -ComputerName VC-FS01 from VC-PAW01):
New-Item -ItemType Directory -Path 'E:\Shares\StudioDrops', 'E:\Shares\JackOfHearts' -Force | Out-Null

# 1. Strip inherited generic 'Users' NTFS rights & apply strict AGDLP Domain Local group ACLs:
icacls.exe 'E:\Shares\StudioDrops' /inheritance:r `
    /grant:r 'SYSTEM:(OI)(CI)F' `
    /grant:r 'BUILTIN\Administrators:(OI)(CI)F' `
    /grant:r 'LEONIDA\DL_Share_OnlyRaw_Modify:(OI)(CI)M' `
    /grant:r 'LEONIDA\DL_Share_StudioDrops_RW:(OI)(CI)M'

icacls.exe 'E:\Shares\JackOfHearts' /inheritance:r `
    /grant:r 'SYSTEM:(OI)(CI)F' `
    /grant:r 'BUILTIN\Administrators:(OI)(CI)F' `
    /grant:r 'LEONIDA\DL_Share_JackOfHearts_Full:(OI)(CI)F'

# 2. Publish SMB 3.1.1 Encrypted Shares with Access-Based Enumeration (ABE) enabled!
New-SmbShare -Name 'StudioDrops' -Path 'E:\Shares\StudioDrops' `
             -FolderEnumerationMode AccessBased -EncryptData $true `
             -ChangeAccess 'Authenticated Users' -FullAccess 'LEONIDA\Domain Admins'

New-SmbShare -Name 'JackOfHearts$' -Path 'E:\Shares\JackOfHearts' `
             -FolderEnumerationMode AccessBased -EncryptData $true `
             -FullAccess 'LEONIDA\DL_Share_JackOfHearts_Full','LEONIDA\Domain Admins'

# 3. Audit live SMB shares, ABE mode, and encryption enforcement:
Get-SmbShare -Special $false |
    Select-Object Name, Path, FolderEnumerationMode, EncryptData
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Dispatch Alert:** *"Bae-Luxe (`baeluxe`) can open `\\VC-FS01\StudioDrops` and read tracks, but gets `'Destination Folder Access Denied'` whenever she tries uploading a new master `.wav`—even though `DL_Share_StudioDrops_RW` has NTFS `Modify`!"*
>
> - **Culprit & Event IDs**:
>   - **The Classic `Everyone: Read` Share Trap!** When admins create a share via File Explorer *Properties → Sharing → Advanced Sharing*, Windows defaults the **SMB Share Permission** to `Everyone = Read`! Because *Most Restrictive Wins*, `Share (Read)` + `NTFS (Modify)` = **`Effective Read-Only`**, triggering **`Security` Log Event ID `5145`** (*A network share object was checked to see whether client can be granted desired access — Access Mask denied*) and **`SmbServer/Security` Event ID `551`**.
>   - *(Bonus Note)*: When you add a user to a new AD group (`GG_Media_Creators`), they **must log off and log back in** (or run `klist purge` for network shares) to refresh the Group SIDs inside their Kerberos access token!
> - **🖥️ Mode A (Desktop GUI Fix)**: Open **Server Manager → File and Storage Services → Shares** → right-click `StudioDrops` → **Properties → Permissions → Customize permissions → Share** tab → upgrade `Authenticated Users` from *Read* to **`Change`**!
> - **🌐 Mode B (WAC Web Fix)**: Open WAC on `VC-FS01` → **Files & file sharing → File shares** → select `StudioDrops` → **Edit** → change `Authenticated Users` share access to **Change**.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Compare Share vs. NTFS permissions side-by-side & fix Share permission in 1 second:
>   Get-SmbShareAccess -Name 'StudioDrops'
>   (Get-Acl -Path 'E:\Shares\StudioDrops').Access | Format-Table IdentityReference, FileSystemRights
>
>   Grant-SmbShareAccess -Name 'StudioDrops' -AccountName 'Authenticated Users' -AccessRight Change -Force
>   Revoke-SmbShareAccess -Name 'StudioDrops' -AccountName 'Everyone' -Force
>   ```

---

## 📜 Sub-Module 03.7: Group Policy Objects (GPOs) — `LSDOU`, Enforcement, Loopback & Drive Mapping

**Group Policy** centrally configures thousands of Windows servers and workstations without touching them individually. Master these four core rules:

1. **`L → S → D → OU` Precedence Order**: Windows applies policies in sequence: **1. Local** (`gpedit.msc`) → **2. Site** (`ViceCity-HQ`) → **3. Domain** (`ad.leonida.vc`) → **4. Parent OU** (`OU=ViceCity`) → **5. Child OU** (`OU=Artists_Media`). **The last policy applied (`Child OU`) wins conflicts!**
2. **Block Inheritance vs. Enforced (`No Override`)**: Blocking inheritance on `OU=Executive_Board` stops parent policies from trickling down—*unless* a Tier-0 GPO higher up is marked **Enforced**, which overrides Block Inheritance and always wins!
3. **Security Filtering Golden Trap (MS16-072)**: If you scope a GPO exclusively to `GG_Media_Creators` in *Security Filtering* by removing `Authenticated Users`, **the GPO will silently fail to apply** unless **`Domain Computers`** (or `Authenticated Users` on the *Delegation* tab with **`Read`**—not *Apply group policy*—permission) can read the GPO files from `SYSVOL`!
4. **Loopback Processing Mode (`Merge` vs. `Replace`)**: User policies normally follow the *User's* OU. On shared servers like **`VC-RDS01`** (`OU=Servers`), **User Group Policy Loopback Processing Mode** forces `VC-RDS01` to apply restricted kiosk *User* policies based on the **Computer's OU**—even when **Boobie Ike** logs into it!

### Hands-On: Build & Link `GPO-ViceCity-Baseline` (Drive Mapping + Screen Lock + Lockdown)

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. On **`VC-PAW01`**, open **Group Policy Management (`gpmc.msc`)** → expand `Forest: ad.leonida.vc → Domains → ad.leonida.vc`.
2. Right-click **`ViceCity`** OU → click **Create a GPO in this domain, and Link it here...** → name it **`GPO-ViceCity-Baseline`** → **OK**.
3. Right-click `GPO-ViceCity-Baseline` → **Edit...** (*Group Policy Management Editor*):
   - **10-Minute Inactivity Screen Lock (Computer Policy)**: Navigate to **Computer Configuration → Policies → Windows Settings → Security Settings → Local Policies → Security Options** → enable **`Interactive logon: Machine inactivity limit`** = **`600` seconds**.
   - **Legal Logon Banner**: In the same node, set **`Interactive logon: Message title for users attempting to log on`** = `LEONIDA HOLDINGS AUTHORIZED NETWORK` and **`Message text`** = `Monitored by Cal Hampton SOC. Unauthorized access triggers Wanted Level 5.`
   - **Map `S:` Drive Automatically for Artists (Group Policy Preferences)**: Navigate to **User Configuration → Preferences → Windows Settings → Drive Maps** → right-click → **New → Mapped Drive**:
     - **Action**: `Update` | **Location**: `\\VC-FS01\StudioDrops` | **Drive Letter**: `Use: S` | **Label as**: `OnlyRaw StudioDrops`.
     - Switch to the **Common** tab → check ✅ **Run in logged-on user's security context** and check ✅ **Item-level targeting** → click **Targeting...** → **New Item → Security Group** → select **`LEONIDA\GG_Media_Creators`** → **OK** → **OK**!
4. Close the Editor, right-click `ViceCity` in `gpmc.msc` → **Group Policy Update...** → **Yes** to push an immediate remote `gpupdate /force` across all machines in `OU=ViceCity`!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> ⚠️ **Honest WAC Engineering Gap**: Windows Admin Center v2 does **not** include a web-based Group Policy Management Console (`gpmc.msc`) ADMX tree editor. Always author complex ADMX and Group Policy Preferences settings via **`gpmc.msc` on `VC-PAW01` (Mode A)** or **`GroupPolicy` PowerShell cmdlets (Mode C)**.

To audit which GPOs actually applied to any headless Server Core or workstation node from WAC:
1. Select the target node (e.g., `VC-FS01`) in Windows Admin Center → open **PowerShell**.
2. Run `gpresult.exe /h C:\Windows\Temp\gpo-audit.html /f`, then open WAC's **Files** blade → navigate to `C:\Windows\Temp\gpo-audit.html` → click **Download** to view the interactive Resultant Set of Policy (RSoP) HTML report in Edge!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Create GPO-ViceCity-Baseline, configure registry-backed policies, and link to OU=ViceCity:
$RootDN = (Get-ADDomain).DistinguishedName
$GpoName = 'GPO-ViceCity-Baseline'

if (-not (Get-GPO -Name $GpoName -ErrorAction SilentlyContinue)) {
    New-GPO -Name $GpoName -Comment 'Leonida Vice City 10m Screen Lock & Logon Banner' |
        New-GPLink -Target "OU=ViceCity,$RootDN" -LinkEnabled Yes
}

# Configure 600-second (10-min) Machine Inactivity Screen Lock & Logon Banner via Registry Policy:
$SecRegKey = 'HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System'
Set-GPRegistryValue -Name $GpoName -Key $SecRegKey -ValueName 'InactivityTimeoutSecs' -Type DWord -Value 600
Set-GPRegistryValue -Name $GpoName -Key $SecRegKey -ValueName 'legalnoticecaption' -Type String `
    -Value 'LEONIDA HOLDINGS AUTHORIZED NETWORK'
Set-GPRegistryValue -Name $GpoName -Key $SecRegKey -ValueName 'legalnoticetext' -Type String `
    -Value 'All sessions audited by Cal Hampton SecOps SOC (ad.leonida.vc).'

# 2. (RDS Loopback Example) Enable Loopback Processing (Merge) on a dedicated RDS Server GPO:
<#
New-GPO -Name 'GPO-RDS-SessionLockdown' | New-GPLink -Target "OU=Servers,OU=ViceCity,$RootDN"
Set-GPRegistryValue -Name 'GPO-RDS-SessionLockdown' `
    -Key 'HKLM\Software\Policies\Microsoft\Windows\System' -ValueName 'UserPolicyMode' -Type DWord -Value 1
#>

# 3. Trigger immediate refresh on VC-PAW01 and generate an HTML Resultant Set of Policy report:
gpupdate.exe /force
Get-GPResultantSetOfPolicy -Computer 'VC-PAW01' -ReportType Html -Path 'C:\Windows\Temp\VC-PAW01-RSoP.html'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Dispatch Alert:** *"`gpupdate /force` throws `'The processing of Group Policy failed. Windows attempted to read the file \\ad.leonida.vc\SysVol\ad.leonida.vc\Policies\{GUID}\gpt.ini and was not successful'`—OR a security-filtered User GPO silently skips everyone!"*
>
> - **Culprit & Event IDs**:
>   - **`System` / `Microsoft-Windows-GroupPolicy/Operational` Event ID `1058` / `1030`**: Client cannot read `gpt.ini` over SMB (`TCP/445`) from `\\ad.leonida.vc\SYSVOL` due to DFSR SYSVOL desync, broken DNS, or hardened UNC path / SMB signing mismatch.
>   - **MS16-072 Security Filtering Trap (`GroupPolicy` Event ID `1085` / `Inaccessible`)**: Admin removed `Authenticated Users` from *Security Filtering* and added `GG_Media_Creators`, forgetting to grant **`Domain Computers`** (or `Authenticated Users`) **`Read`** rights on the GPO's **Delegation** tab!
> - **🖥️ Mode A (Desktop GUI Fix)**: Open `gpmc.msc` → select the broken GPO → click the **Delegation** tab → click **Add...** → enter **`Authenticated Users`** with permission **`Read`** *(NOT "Read (from Security Filtering)")* → **OK**! Run the **Group Policy Results** wizard at the bottom of `gpmc.msc` against `VC-PAW01` to inspect exact winning/denied policies.
> - **🌐 Mode B (WAC Web Fix)**: Open WAC on `VC-PAW01` → **Events** → `Microsoft-Windows-GroupPolicy/Operational` to pinpoint the exact failing GPO `{GUID}` and error code.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Safely restore 'Authenticated Users = GpoRead' on a custom Security-Filtered GPO:
>   Set-GPPermissions -Name 'GPO-ViceCity-Baseline' -TargetName 'Authenticated Users' `
>                     -TargetType Group -PermissionLevel GpoRead
>   gpresult.exe /r
>   ```

---

## 🌐 Sub-Module 03.8: Enterprise DNS Management — Zones, `A/PTR/CNAME/SRV`, Forwarders & Scavenging

Active Directory cannot function without **DNS**. When `VC-PAW01` boots, it queries `_kerberos._tcp.Default-First-Site-Name._sites.ad.leonida.vc` (`SRV` records) to find the closest Domain Controller! Review all record types in **[Appendix: Subnetting & DNS Matrix](../appendices/subnetting-ipv4-guide.md)**.

### Key DNS Engineering Tasks on `VC-DC01` & `VC-DC02-CORE`
1. **AD-Integrated Reverse Lookup Zone (`10.60.10.in-addr.arpa`)**: Translates IPs (`10.60.10.20`) back into FQDNs (`vc-fs01.ad.leonida.vc`) via **`PTR` records**—eliminating `nslookup` *"DNS request timed out / Unknown"* warnings and enriching SOC audit logs.
2. **Core Records**: **`A`** (`portal.ad.leonida.vc -> 10.60.10.25` with automatic `PTR`), **`CNAME` Aliases** (`wac.ad.leonida.vc -> vc-wac01.ad.leonida.vc` and `files.ad.leonida.vc -> vc-fs01.ad.leonida.vc`), and verifying **`SRV`** locator records under `_msdcs.ad.leonida.vc`.
3. **DNS Forwarders & Conditional Forwarders**: Forward external internet queries (`microsoft.com`) to fast upstream resolvers (`1.1.1.1`, `9.9.9.9`), and use **Conditional Forwarders** to route specific B2B partner namespaces (e.g., `libertycity.corp`) straight to a partner's internal DNS IP over VPN!
4. **Aging & Scavenging**: Automatically cleans up stale dynamic DNS records after DHCP leases expire (7-day No-Refresh + 7-day Refresh).

### Hands-On: Configure Reverse Zone, `A`/`PTR`/`CNAME` Records, Forwarders & Scavenging

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. On `VC-PAW01`, open **DNS Manager (`dnsmgmt.msc`)** and connect to **`VC-DC01.ad.leonida.vc`**.
2. **Verify AD `SRV` Records**: Expand `Forward Lookup Zones → ad.leonida.vc → _tcp` and verify `_kerberos` and `_ldap` `SRV` records exist for **both** `vc-dc01` and `vc-dc02-core`!
3. **Create Reverse Lookup Zone (`10.60.10.in-addr.arpa`)**:
   - Right-click **Reverse Lookup Zones** → **New Zone...** → **Primary zone** + check ✅ **Store the zone in Active Directory** → replicate to **All DNS servers running on domain controllers in this domain** → **IPv4 Reverse Lookup Zone** → Network ID: **`10.60.10`** → **Allow only secure dynamic updates (recommended for Active Directory)** → **Finish**.
4. **Create `A + PTR` & `CNAME` Alias Records**:
   - Right-click `ad.leonida.vc` → **New Host (A or AAAA)...** → Name: `portal`, IP address: `10.60.10.25`, check ✅ **Create associated pointer (PTR) record** → **Add Host**.
   - Right-click `ad.leonida.vc` → **New Alias (CNAME)...** → Alias name: `wac`, Target host FQDN: `vc-wac01.ad.leonida.vc` → **OK**.
5. **Configure Upstream Forwarders & Zone Scavenging**:
   - Right-click **`VC-DC01`** server node → **Properties** → **Forwarders** tab → **Edit...** → add `1.1.1.1` and `9.9.9.9` → **OK**.
   - On the **Advanced** tab of `VC-DC01` Properties, check ✅ **Enable automatic scavenging of stale records** (`7 days`) → **OK**; then right-click zone `ad.leonida.vc` → **Properties** → **Aging...** → check ✅ **Scavenge stale resource records** → **OK**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Open **`VC-DC01`** in Windows Admin Center → select the **DNS** tool in the left sidebar.
2. Click the **Forward lookup zones** tab → click **`ad.leonida.vc`**:
   - Click **+ Create DNS record** → Record type **`Host (A or AAAA)`** → Name `onlyraw-api`, IP `10.60.10.25`, check **Create associated pointer (PTR) record** → **Create**.
   - Click **+ Create DNS record** → Record type **`Alias (CNAME)`** → Alias name `files`, FQDN `vc-fs01.ad.leonida.vc` → **Create**.
3. Switch to the **Reverse lookup zones** tab in WAC **DNS** → click `10.60.10.in-addr.arpa` to verify automatic `PTR` pointers exist for `.10`, `.11`, `.15`, `.20`, and `.25`!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run on VC-DC01 (or remotely from VC-PAW01 with -ComputerName 'VC-DC01'):

# 1. Ensure AD-Integrated Reverse Lookup Zone exists for 10.60.10.0/24 (Secure Dynamic Updates only):
if (-not (Get-DnsServerZone -Name '10.60.10.in-addr.arpa' -ErrorAction SilentlyContinue)) {
    Add-DnsServerPrimaryZone -NetworkID '10.60.10.0/24' `
                             -ReplicationScope 'Domain' `
                             -DynamicUpdate 'Secure'
}

# 2. Force all joined servers to register their A + PTR records immediately, plus add static A & CNAMEs:
ipconfig.exe /registerdns
Add-DnsServerResourceRecordA -ZoneName 'ad.leonida.vc' -Name 'portal' `
    -IPv4Address '10.60.10.25' -CreatePtr -ErrorAction SilentlyContinue
Add-DnsServerResourceRecordCName -ZoneName 'ad.leonida.vc' -Name 'wac' `
    -HostNameAlias 'vc-wac01.ad.leonida.vc' -ErrorAction SilentlyContinue
Add-DnsServerResourceRecordCName -ZoneName 'ad.leonida.vc' -Name 'files' `
    -HostNameAlias 'vc-fs01.ad.leonida.vc' -ErrorAction SilentlyContinue

# 3. Configure Upstream Internet DNS Forwarders & Aging/Scavenging:
Set-DnsServerForwarder -IPAddress '1.1.1.1', '9.9.9.9' -UseRootHint $true
Set-DnsServerZoneAging -Name 'ad.leonida.vc' -Aging $true `
    -NoRefreshInterval '7.00:00:00' -RefreshInterval '7.00:00:00'
Set-DnsServerScavenging -ScavengingState $true -ScavengingInterval '7.00:00:00'

# 4. (Example) Add an AD-Integrated Conditional Forwarder for a B2B Maritime Partner domain:
# Add-DnsServerConditionalForwarderZone -Name 'maritime.viceport.vc' `
#     -MasterServers '10.99.10.10' -ReplicationScope 'Forest'

# 5. Verify Forward (A/CNAME), Reverse (PTR), and Kerberos SRV resolution:
Resolve-DnsName -Name 'wac.ad.leonida.vc'
Resolve-DnsName -Name '10.60.10.25' -Type PTR
Resolve-DnsName -Name '_kerberos._tcp.ad.leonida.vc' -Type SRV
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Dispatch Alert:** *"Internal names (`vc-fs01.ad.leonida.vc`) fail right after rebooting `VC-DC01`, OR `Resolve-DnsName` returns an old decommissioned IP address from three days ago!"*
>
> - **Culprit & Event IDs**:
>   - **`DNS Server` Log Event ID `4013`** (*The DNS server is waiting for Active Directory Domain Services to signal that the initial synchronization of the directory has been completed*) or **`4015`**: Normal for 30–60 seconds on single-DC cold boot—which is **why every client points Alternate DNS to `10.60.10.11` (`VC-DC02-CORE`)**!
>   - **`Dns-Client` System Event ID `1014`**: Upstream forwarder (`1.1.1.1`) unreachable because `Leonida-NAT` on the host stopped, OR client/server DNS cache holds a stale TTL record.
> - **🖥️ Mode A (Desktop GUI Fix)**: In `dnsmgmt.msc`, click **View → Advanced** (shows live cached TTL timers on records!), right-click **`VC-DC01` → Clear Cache**, and right-click **`VC-DC01` → Scavenge Stale Resource Records**.
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **DNS** → delete or edit the stale `A` record directly in `ad.leonida.vc`.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Flush server DNS cache, re-register DC locator SRV records, and flush client resolver cache:
>   Clear-DnsServerCache -ComputerName 'VC-DC01' -Force
>   nltest.exe /dsregdns
>   Clear-DnsClientCache
>   ```

---

## 📡 Sub-Module 03.9: DHCP Deployment — AD Authorization, Scope `10.60.10.100–200`, Reservations & Options

Workstations, phones, and studio laptops obtain IP leases dynamically through the 4-packet **DORA** exchange (**D**iscover → **O**ffer → **R**equest → **A**cknowledge over `UDP/67` & `UDP/68`). To stop rogue employees from plugging in unauthorized DHCP servers, Windows Server DHCP **refuses to start leasing IPs until an Enterprise Admin explicitly authorizes it in Active Directory (`Add-DhcpServerInDC`)**!

### Vice City HQ (`10.60.10.0/24`) DHCP Design
- **Scope Pool**: `10.60.10.100` – `10.60.10.200` (`255.255.255.0`, `8-day` wired lease)
- **Exclusion Range**: `10.60.10.190` – `10.60.10.200` *(held back for studio VoIP hardware)*
- **DHCP Reservation**: `10.60.10.50` pinned permanently to **`VC-PAW01`'s** MAC address!
- **Essential Scope Options**:
  - **`003` Router (Default Gateway)**: `10.60.10.1`
  - **`006` DNS Servers**: `10.60.10.10`, `10.60.10.11`
  - **`015` DNS Domain Name**: `ad.leonida.vc`

*(In **Mission 09**, we pair `VC-DC01` and `VC-DC02-CORE` into an active-active Load-Balanced DHCP Failover relationship!)*

### Hands-On: Install, Authorize & Configure DHCP on `VC-DC01`

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Install & Authorize DHCP**:
   - In **Server Manager** → **Add Roles and Features** → select **`VC-DC01`** → check ✅ **DHCP Server** → **Add Features** → **Install**.
   - Click the **Yellow Flag (⚠️)** → **Complete DHCP configuration** → **Next** → select **Use the following user's credentials** (`LEONIDA\Administrator`) to authorize `vc-dc01.ad.leonida.vc` in AD → **Commit** → **Close**.
2. **Create `ViceCity-HQ-LAN` Scope, Exclusion, Options & Reservation**:
   - On `VC-PAW01`, open **DHCP (`dhcpmgmt.msc`)** → expand `vc-dc01.ad.leonida.vc` → right-click **IPv4** → **New Scope...**:
     - **Name**: `ViceCity-HQ-LAN`
     - **IP Address Range**: Start `10.60.10.100`, End `10.60.10.200`, Length `24` (`255.255.255.0`).
     - **Add Exclusions**: Start `10.60.10.190`, End `10.60.10.200` → **Add** → **Next**.
     - **Lease Duration**: `8 Days` → **Configure DHCP options now**:
       - **Router (`003`)**: `10.60.10.1` → **Add**
       - **Domain Name (`015`)**: `ad.leonida.vc` | **DNS Servers (`006`)**: `10.60.10.10` and `10.60.10.11`
     - Select **Yes, I want to activate this scope now** → **Finish**.
   - Expand Scope `[10.60.10.0] ViceCity-HQ-LAN` → right-click **Reservations** → **New Reservation...** → Name `VC-PAW01`, IP `10.60.10.50`, enter `VC-PAW01`'s 12-hex MAC address (no colons, e.g., `00155D601050`) → **Add**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Install **DHCP Server** on `VC-DC01` via WAC → **Roles & features** (then authorize in AD via WAC **PowerShell**: `Add-DhcpServerInDC -DnsName 'vc-dc01.ad.leonida.vc' -IPAddress '10.60.10.10'`).
2. Open the **DHCP** tool in WAC's left sidebar on `VC-DC01`:
   - Click **+ New scope** → select **IPv4**:
     - Scope name: `ViceCity-HQ-LAN` | Start IP: `10.60.10.100` | End IP: `10.60.10.200` | Subnet mask: `255.255.255.0`.
     - Add exclusion `10.60.10.190` – `10.60.10.200`, Gateway `10.60.10.1`, DNS `10.60.10.10, 10.60.10.11` → **Create**.
   - Click into `ViceCity-HQ-LAN` → **Reservations** → **+ Add** to bind `10.60.10.50` to `VC-PAW01`'s MAC address!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Install DHCP Server role, create DHCP Security Groups, and Authorize in Active Directory:
Install-WindowsFeature -Name DHCP -IncludeManagementTools

Add-DhcpServerSecurityGroup -ComputerName 'vc-dc01.ad.leonida.vc'
Add-DhcpServerInDC -DnsName 'vc-dc01.ad.leonida.vc' -IPAddress '10.60.10.10'

# Suppress Server Manager post-install yellow flag notification cleanly:
Set-ItemProperty -Path 'HKLM:\SOFTWARE\Microsoft\ServerManager\Roles\12' `
                 -Name 'ConfigurationState' -Value 2

Restart-Service -Name DHCPServer

# 2. Provision Scope 10.60.10.100-200, Exclusion .190-.200, and Options 003 / 006 / 015:
Add-DhcpServerv4Scope -Name 'ViceCity-HQ-LAN' `
                      -StartRange '10.60.10.100' `
                      -EndRange '10.60.10.200' `
                      -SubnetMask '255.255.255.0' `
                      -LeaseDuration '8.00:00:00' `
                      -State Active

Add-DhcpServerv4ExclusionRange -ScopeId '10.60.10.0' `
                               -StartRange '10.60.10.190' -EndRange '10.60.10.200'

Set-DhcpServerv4OptionValue -ScopeId '10.60.10.0' `
                            -Router '10.60.10.1' `
                            -DnsServer '10.60.10.10', '10.60.10.11' `
                            -DnsDomain 'ad.leonida.vc'

# 3. Create MAC Reservation 10.60.10.50 for VC-PAW01 & Enable Dynamic DNS PTR Registration:
# (Replace ClientId with VC-PAW01's actual Get-NetAdapter MacAddress if testing DHCP on VC-PAW01!)
Add-DhcpServerv4Reservation -ScopeId '10.60.10.0' -IPAddress '10.60.10.50' `
    -ClientId '00-15-5D-60-10-50' -Name 'vc-paw01.ad.leonida.vc' -Description 'Lucia & Jason Admin PAW'

Set-DhcpServerv4DnsSetting -ComputerName 'vc-dc01.ad.leonida.vc' `
    -DynamicUpdates 'Always' -DeleteDnsRROnLeaseExpiry $true

# 4. Verify Authorized DHCP Servers & Scope Pool Utilization:
Get-DhcpServerInDC
Get-DhcpServerv4ScopeStatistics -ScopeId '10.60.10.0'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Dispatch Alert:** *"Scope `10.60.10.0` exists in `dhcpmgmt.msc`, yet workstations fall back to APIPA `169.254.x.x` and `IPv4` shows a red down arrow!"*
>
> - **Culprit & Event IDs**:
>   - **`System` / `Microsoft-Windows-DHCP-Server/Operational` Event ID `1046` / `1056`**: The DHCP Server service detected an Active Directory domain but **has not been authorized in AD** (`Add-DhcpServerInDC` was skipped or run by a non-Enterprise Admin), so it automatically shut down lease Servicing!
>   - **Event ID `1020` / `1063`**: Scope is > 80% exhausted (`1020`) or detected a rogue unauthorized DHCP server on the VLAN (`1063`).
> - **🖥️ Mode A (Desktop GUI Fix)**: Open `dhcpmgmt.msc` as `LEONIDA\Administrator` (*Enterprise Admin*) → right-click **`vc-dc01.ad.leonida.vc` → Authorize**, then right-click → **Refresh** until the icon turns green ✅!
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **Events** → `Microsoft-Windows-DHCP-Server/Operational` to check for Event `1056`, then run `Add-DhcpServerInDC` in WAC **PowerShell** and restart `DHCPServer`.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   Add-DhcpServerInDC -DnsName 'vc-dc01.ad.leonida.vc' -IPAddress '10.60.10.10'
>   Restart-Service -Name DHCPServer
>   Get-DhcpServerv4Lease -ScopeId '10.60.10.0'
>   ```

---

## ⚙️ Sub-Module 03.10: Bulk Active Directory Administration with PowerShell Cmdlets

When **Dre'Quan Priest** signs 200 session musicians or **Cal Hampton** demands a compliance CSV of every privileged user, clicking through GUI dialogs takes hours—while the **`ActiveDirectory` PowerShell module** executes in milliseconds over **ADWS (`TCP/9389`)**.

> ⚡ **Performance Golden Rule — Filter Left (`-Filter`), Format Right!**
> Never run `Get-ADUser -Filter * | Where-Object Department -eq 'Only Raw Records'` in a large forest—that pulls every single user across the wire first! Always push server-side filtering directly to the Domain Controller via **`-Filter "Department -eq 'Only Raw Records'"`** or **`-LDAPFilter`**.

### Hands-On: Master Bulk Queries, Manager Assignments, Stale Account Audits & CSV Reports

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

Did you know **Active Directory Administrative Center (`dsac.exe`)** is actually a graphical PowerShell code generator?
1. Open **`dsac.exe`** on `VC-PAW01` → click **Global Search** → click **Convert to LDAP** to build visual multi-criteria queries (e.g., *Users with enabled accounts whose password never expires*).
2. Click the **`Windows PowerShell History`** bar at the bottom of `dsac.exe`, check **Show All**, and copy-paste any cmdlet ADAC ran directly into your own `.ps1` automation scripts!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. In WAC → **`VC-DC01` → Active Directory**, use the search bar to filter across Users, Computers, and Groups simultaneously.
2. For bulk multi-object edits and compliance CSV exports, switch to WAC's **PowerShell** blade on `VC-DC01` to run the pipeline below and download `C:\Windows\Temp\Leonida-SOC-IdentityAudit.csv` via WAC's **Files** blade!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Bulk Update Attributes: Assign Dre'Quan Priest (d.priest) as Manager for everyone in Only Raw Records!
$DreQuanDN = (Get-ADUser -Identity 'd.priest').DistinguishedName
Get-ADUser -Filter "Department -eq 'Only Raw Records' -and SamAccountName -ne 'd.priest'" |
    Set-ADUser -Manager $DreQuanDN -Company 'Only Raw Records LLC' -City 'Vice City' -State 'Leonida'

# 2. Recursive Privileged Membership Audit (Expands nested groups inside Domain Admins & Tier-0!):
@('Domain Admins', 'Enterprise Admins', 'Protected Users', 'GG_Tier0_Architects') | ForEach-Object {
    $Grp = $_
    Get-ADGroupMember -Identity $Grp -Recursive -ErrorAction SilentlyContinue |
        Select-Object @{N='PrivilegedGroup';E={$Grp}}, Name, SamAccountName, ObjectClass
} | Format-Table -AutoSize

# 3. Hunt Locked-Out, Expired, or Stale (> 90 Days Inactive) Accounts in 1 Line:
Search-ADAccount -LockedOut | Select-Object Name, SamAccountName, LockedOut
Search-ADAccount -AccountInactive -UsersOnly -TimeSpan '90.00:00:00' |
    Select-Object Name, SamAccountName, LastLogonDate, Enabled

# 4. Export Cal Hampton's Master Identity Compliance Report to CSV:
Get-ADUser -Filter * -Properties Title, Department, Manager, PasswordLastSet, LastLogonDate, MemberOf |
    Select-Object SamAccountName, Name, Enabled, Title, Department,
        @{N='Manager';E={if($_.Manager){(Get-ADUser $_.Manager).SamAccountName}}},
        PasswordLastSet, LastLogonDate,
        @{N='GroupCount';E={$_.MemberOf.Count}} |
    Export-Csv -Path 'C:\Windows\Temp\Leonida-SOC-IdentityAudit.csv' -NoTypeInformation
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Dispatch Alert:** *"`Get-ADUser` fails with `'Unable to contact the server. This may be because this server does not exist, it is currently down, or it does not have the Active Directory Web Services running'`!"*
>
> - **Culprit & Event IDs**:
>   - **`ActiveDirectory Web Services` (`ADWS`) Event ID `1202` / `1400`**: Unlike old `dsquery.exe` (`TCP/389` LDAP), the PowerShell `ActiveDirectory` module communicates over **Active Directory Web Services (`ADWS`, `TCP/9389`)**! Either the `ADWS` service stopped on the target DC, or a firewall is blocking `TCP/9389` between `VC-PAW01` and `VC-DC01`.
> - **🖥️ Mode A (Desktop GUI Fix)**: Open `services.msc` on `VC-DC01` / `VC-DC02-CORE` → ensure **`Active Directory Web Services`** is **Running** (`Automatic`).
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **Services** on `VC-DC01` → start `adws` and verify `TCP/9389` inbound rule in **Firewall**.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   Test-NetConnection -ComputerName 'vc-dc01.ad.leonida.vc' -Port 9389
>   Invoke-Command -ComputerName 'VC-DC01' -ScriptBlock { Restart-Service -Name ADWS }
>   ```

---

## 🖥️ Sub-Module 03.11: Remote Desktop Services (RDS) — Session Host, Broker, Web Access & RemoteApps

Standard Windows Server Remote Desktop (*Remote Desktop for Administration*) allows strictly **2 concurrent administrative sessions** for server maintenance—never for end-user business apps! When **Boobie Ike** and his *Jack of Hearts* accountants need to run Windows line-of-business applications remotely from iPads or thin clients without installing software locally, we deploy **Remote Desktop Services (RDS)** on a dedicated member server **`VC-RDS01`** (`10.60.10.30/24`):

- **RD Connection Broker (RDCB)**: Tracks user sessions, reconnects disconnected users to their exact existing session, and load-balances across Session Hosts.
- **RD Session Host (RDSH)**: Executes multi-user desktops and **RemoteApps** (individual apps streamed seamlessly into the user's local taskbar!).
- **RD Web Access (RDWA)**: HTTPS portal (`https://vc-rds01.ad.leonida.vc/RDWeb`) where users launch RemoteApps via browser or modern Remote Desktop feed.
- **RD Licensing**: Manages RDS User/Device CALs *(ships with a built-in **120-day Grace Period** for lab evaluation!)*.

> ⚠️ **Architectural Rule**: Always deploy RDS onto a dedicated domain-joined **member server (`VC-RDS01`)**—never co-locate RD Session Host on a Domain Controller (`VC-DC01`)! *(On 16 GB Starter Labs, you can spin up `VC-RDS01` temporarily by shutting down `VC-FS01`, or test the command syntax cleanly with `-WhatIf`).*

### Hands-On: Deploy RDS Session Collection & Publish RemoteApps on `VC-RDS01` (`10.60.10.30`)

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Join **`VC-RDS01`** (`10.60.10.30/24`, Desktop Experience) to `ad.leonida.vc` and add `VC-RDS01.ad.leonida.vc` to **`VC-PAW01`'s Server Manager** pool.
2. In **Server Manager**, click **Manage** → **Add Roles and Features**:
   - On *Installation Type*, select **Remote Desktop Services installation** *(NOT Role-based!)* → **Next**.
   - Select **Standard deployment** *(or **Quick Start** for a 1-box lab)* → **Session-based desktop deployment** → **Next**.
   - Assign **`VC-RDS01.ad.leonida.vc`** as the **RD Connection Broker**, **RD Web Access**, and **RD Session Host** server → check ✅ **Restart the destination server automatically if required** → **Deploy**.
3. **Create a Session Collection & Publish a RemoteApp**:
   - In Server Manager's left navigation pane, click **Remote Desktop Services** → **Collections** → **Tasks** → **Create Session Collection...**:
     - Name: **`ViceCity-ExecApps`** → add `VC-RDS01.ad.leonida.vc` → User Groups: **`LEONIDA\GG_Executives`** and **`LEONIDA\GG_IT_Architects`** → uncheck User Profile Disks for initial test → **Create**.
   - Inside `ViceCity-ExecApps`, under **RemoteApp Programs**, click **Tasks → Publish RemoteApp Programs**:
     - Select **Calculator** (or **WordPad / PowerShell / Custom Finance App**) → **Next** → **Publish**!
4. From `VC-PAW01`, browse to **`https://vc-rds01.ad.leonida.vc/RDWeb`**, log in as **`LEONIDA\b.ike`** (*Boobie Ike*), and click the published **RemoteApp** icon!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> ⚠️ **Honest WAC Engineering Gap**: Windows Admin Center v2 manages standard administrative RDP settings (*Settings → Remote Desktop*) and live browser RDP sessions (*Remote Desktop* tool), and lets you inspect running `RDMS` / `TermService` processes—but multi-role **RDS Session Collection & RemoteApp orchestration** is NOT built into WAC's web UI.

1. Use WAC on **`VC-RDS01`** to verify static IP `10.60.10.30/24`, domain join to `ad.leonida.vc`, and TLS certificates under **Certificates**.
2. Open WAC's **PowerShell** blade (or connect from `VC-PAW01`) to deploy the full RDS farm and publish RemoteApps programmatically using the `RemoteDesktop` module in Mode C!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run from VC-PAW01 (Windows PowerShell 5.1 / Import-Module RemoteDesktop) as LEONIDA\Administrator
# targeting domain-joined Desktop Experience member server VC-RDS01.ad.leonida.vc:
Import-Module RemoteDesktop

# 1. Deploy RD Connection Broker, RD Web Access, and RD Session Host onto VC-RDS01:
New-RDSessionDeployment -ConnectionBroker 'vc-rds01.ad.leonida.vc' `
                        -WebAccessServer 'vc-rds01.ad.leonida.vc' `
                        -SessionHost 'vc-rds01.ad.leonida.vc'

# 2. Create the Executive Session Collection scoped to Boobie Ike's GG_Executives group:
New-RDSessionCollection -CollectionName 'ViceCity-ExecApps' `
                        -SessionHost 'vc-rds01.ad.leonida.vc' `
                        -ConnectionBroker 'vc-rds01.ad.leonida.vc' `
                        -CollectionDescription 'Jack of Hearts Executive RemoteApps'

Set-RDSessionCollectionConfiguration -CollectionName 'ViceCity-ExecApps' `
    -UserGroup 'LEONIDA\GG_Executives', 'LEONIDA\GG_IT_Architects' `
    -ConnectionBroker 'vc-rds01.ad.leonida.vc'

# 3. Publish Windows PowerShell 7 & Notepad Ledger as seamless RemoteApps:
New-RDRemoteApp -CollectionName 'ViceCity-ExecApps' `
                -DisplayName 'Jack of Hearts Quick Ledger' `
                -FilePath 'C:\Windows\System32\notepad.exe' `
                -ConnectionBroker 'vc-rds01.ad.leonida.vc'

Get-RDRemoteApp -CollectionName 'ViceCity-ExecApps' -ConnectionBroker 'vc-rds01.ad.leonida.vc'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Dispatch Alert:** *"`New-RDSessionDeployment` fails with `'Unable to install Role Services because the server is not joined to a domain / logged on as local user'`, OR after 120 days users get kicked out with `'No Remote Desktop License Servers available'`!"*
>
> - **Culprit & Event IDs**:
>   - `New-RDSessionDeployment` **must** run under a **Domain User with Admin rights** (`LEONIDA\Administrator` or `LEONIDA\adm-lucia`) against an **FQDN (`vc-rds01.ad.leonida.vc`)**—never a short hostname or local workgroup account!
>   - **`TerminalServices-RemoteConnectionManager` Event ID `1130`** + **`TerminalServices-Licensing` Event ID `4105` / `42`**: The 120-day RDS Grace Period expired without configuring an activated `RDS-Licensing` server and licensing mode (`PerUser` or `PerDevice`).
> - **🖥️ Mode A (Desktop GUI Fix)**: In **Server Manager → Remote Desktop Services → Overview → Deployment Overview → Tasks → Edit Deployment Properties → RD Licensing**, specify the license server FQDN and select **Per User** mode.
> - **🌐 Mode B (WAC Web Fix)**: Open WAC on `VC-RDS01` → **Events** → `Microsoft-Windows-TerminalServices-Licensing/Admin` to inspect CAL issuance warnings, or check **Certificates** if browsers distrust the default self-signed RDWeb SSL cert.
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Audit current RDS Deployment roles & Licensing mode configuration:
>   Get-RDServer -ConnectionBroker 'vc-rds01.ad.leonida.vc'
>   Get-RDLicenseConfiguration -ConnectionBroker 'vc-rds01.ad.leonida.vc'
>   ```

---

## 🧪 Sub-Module 03.12: Hands-On Mission 03 Comprehensive Verification Lab

Before graduating to **Mission 04 (Monitoring, Backup & Maintenance)**, execute **Lucia Caminos** and **Cal Hampton's** full Active Directory, Replication, DNS, DHCP, GPO, and SMB health sweep!

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

From **`VC-PAW01`** logged in as **`LEONIDA\adm-lucia`** (or `LEONIDA\Administrator`):
1. Open **`dsac.exe` (ADAC)** → confirm **`Deleted Objects`** container is visible under `ad (local)` and all 11 GTA VI character accounts exist under `ViceCity`, `Tier0_Infrastructure`, and `LeonidaKeys`.
2. Open **`dnsmgmt.msc`** → run `nslookup wac.ad.leonida.vc` and `nslookup 10.60.10.25` to verify clean Forward and Reverse `PTR` resolution without `"Server: UnKnown"` warnings!
3. Log into a client session as **`LEONIDA\baeluxe`** → confirm the **Leonida Legal Logon Banner** appears, drive **`S:` (`OnlyRaw StudioDrops`)** maps automatically via GPO, and `\\VC-FS01\JackOfHearts$` remains completely invisible and inaccessible to her!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. On `VC-PAW01`, open Edge to **`https://wac.ad.leonida.vc`** (testing your new DNS `CNAME`!).
2. Click seamlessly between **`VC-DC01`**, **`VC-DC02-CORE`**, and **`VC-FS01`** without a single credential prompt (proving **RBKCD Kerberos SSO** is active!).
3. Verify the **Active Directory**, **DNS**, **DHCP**, and **Files & file sharing** blades report healthy operational status across the syndicate.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run from VC-DC01 or VC-PAW01 to validate Forest Health, Replication, DNS, DHCP, GPO & SMB:
Write-Host '=== 1. DOMAIN CONTROLLERS & REPLICATION SUMMARY ===' -ForegroundColor Cyan
Get-ADDomainController -Filter * | Select-Object Name, IPv4Address, Site, OperationMasterRoles
repadmin.exe /replsummary

Write-Host '=== 2. DCDIAG CORE ADVERTISING & SYSVOL HEALTH ===' -ForegroundColor Cyan
dcdiag.exe /s:vc-dc01.ad.leonida.vc /test:Advertising /test:NetLogons /test:Services /q
dcdiag.exe /s:vc-dc02-core.ad.leonida.vc /test:Advertising /test:NetLogons /test:Services /q

Write-Host '=== 3. AD RECYCLE BIN, OU COUNT, USERS, DNS & DHCP ===' -ForegroundColor Cyan
[PSCustomObject]@{
    ForestMode       = (Get-ADForest).ForestMode
    RecycleBinActive = [bool](Get-ADOptionalFeature 'Recycle Bin Feature').EnabledScopes
    TotalOUs         = (Get-ADOrganizationalUnit -Filter *).Count
    TotalADUsers     = (Get-ADUser -Filter *).Count
    ReverseDnsZone   = [bool](Get-DnsServerZone -ComputerName 'VC-DC01' -Name '10.60.10.in-addr.arpa' -ErrorAction SilentlyContinue)
    AuthorizedDhcp   = (Get-DhcpServerInDC).DnsName -join ', '
    LinkedGPOs       = (Get-GPO -All).DisplayName -join ', '
} | Format-List
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Dispatch Alert:** *"`dcdiag.exe` prints a failure on `TestNCSecDesc` or `SystemLog`, OR Kerberos suddenly breaks across one server with `KRB_AP_ERR_SKEW`!"*
>
> - **Culprit & Event IDs**:
>   - **`Security` Log Event ID `4625` (`0xC0000133` — Time difference at DC)** & **`Microsoft-Windows-Time-Service` Event ID `36`**: Kerberos allows a maximum **5-minute clock drift** between Domain Controllers and clients! Hyper-V's `Time Synchronization` Integration Service on a DC can fight with Active Directory's `NT5DS` time hierarchy if the host PC slept/hibernated.
> - **🖥️ Mode A (Desktop GUI Fix)**: In **Hyper-V Manager** on your host → `VC-DC01` **Settings → Integration Services** → uncheck *Time Synchronization* if your host laptop sleeps frequently (or keep `w32tm /resync` synced after waking host!).
> - **🌐 Mode B (WAC Web Fix)**: Open WAC → **PowerShell** across nodes and run `w32tm /query /status` to verify every member server's NTP `Source` points to `VC-DC01.ad.leonida.vc`!
> - **⚡ Mode C (PowerShell / CLI Fix)**:
>   ```powershell
>   # Force immediate domain-wide Kerberos time resynchronization against the PDC Emulator:
>   w32tm.exe /resync /rediscover
>   w32tm.exe /query /status
>   ```

---

## ✅ Mission 03 Readiness Checklist

- [x] Promoted **`VC-DC01`** to **`ad.leonida.vc`** (`Win2025` Functional Level) and enabled the **Active Directory Recycle Bin**.
- [x] Promoted headless **`VC-DC02-CORE`** as a Server Core Replica DC with cross-pointed DNS (and mastered Child Domain `keys.ad.leonida.vc` trusts).
- [x] Joined **`VC-PAW01` (Windows 11)** to `ad.leonida.vc`, installed **RSAT**, and activated **WAC v2 RBKCD Single Sign-On**.
- [x] Provisioned the **GTA VI OU Hierarchy**, character accounts, **AGDLP** groups, and delegated `OU=Artists_Media` password resets to **Dre'Quan Priest**.
- [x] Deployed **ABE-protected `StudioDrops`** and hidden **`JackOfHearts$`** SMB 3.1.1 shares with clean Share + NTFS permissions.
- [x] Authored **`GPO-ViceCity-Baseline`**, AD-Integrated **Forward/Reverse DNS** + Forwarders/Scavenging, AD-Authorized **DHCP (`10.60.10.100–200`)**, bulk **AD PowerShell** audits, and **RDS RemoteApps**.

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../02-managing-server-2025/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../04-monitoring-and-maintenance/README.md)
