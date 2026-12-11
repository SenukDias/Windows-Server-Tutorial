---
title: "Mission 06: Multi-Site AD, FSMO Mastery, NTP & RODCs"
nav_order: 8
---

![Mission 06 Banner](../images/chapters/ch06-banner.svg)

# 🏝️ Mission 06: Multi-Site AD, FSMO Mastery, NTP Time & RODCs

> 🌴 **GTA VI Mission Briefing — Expanding `ad.leonida.vc` Down to the Leonida Keys**
> * **Handlers:** **Brian Heder** (`b.heder` — Leonida Keys Boatyard Smuggler & Maritime Logistics), **Raul Bautista** (`r.bautista` — High-Stakes Vault Tactician), **Cal Hampton** (`c.hampton` — SOC & Kerberos Time Analyst), & **Lucia Caminos** (`adm-lucia` — Lead Infrastructure Architect)
> * **Tier & Estimated Time:** 🟡 **Tier 2 — Syndicate Boss (Intermediate — Multi-Site Identity)** • `90–105 Minutes`
> * **Target Lab Nodes:** `VC-DC01` (`10.60.10.10` — `ViceCity-HQ`, All 5 FSMO Roles & Authoritative PDC NTP), `VC-DC02-CORE` (`10.60.10.11` — `ViceCity-HQ` Server Core Replica DC), `KEYS-RODC01` (`10.60.20.10` — `LeonidaKeys` Boatyard Read-Only DC), `VC-WAC01` (`10.60.10.15`), & `VC-PAW01` (`10.60.10.50`)
> * **Mission Objective:** Welcome to **Tier 2**. The syndicate is no longer confined to a single Vice City LAN. **Brian Heder's** boatyard down in the **Leonida Keys (`10.60.20.0/24`)** sits across a storm-battered WAN link and has zero physical security—if rival crews break the rusty dock padlock and steal a writable Domain Controller, they steal every password hash in `ad.leonida.vc`! You will architect **Multi-Site AD Sites & Services**, master transferring and emergency-seizing all **5 FSMO Roles**, lock down **Authoritative PDC NTP Time Sync** to prevent 5-minute Kerberos clock-skew outages, deploy **Read-Only Domain Controller `KEYS-RODC01`** with a surgical **Password Replication Policy (PRP)**, and enforce a 20-character **Fine-Grained Password Policy (`PSO-Vault-20Char`)** for **Raul Bautista's** vault crew.
> * **Official Authorities & Video Briefings:**
>   * 📘 [Microsoft Learn — Designing the Active Directory Site Topology](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/designing-the-site-topology)
>   * 📘 [Microsoft Learn — Transfer or Seize Operation Master (FSMO) Roles](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/transfer-or-seize-fsmo-roles-in-ad-ds)
>   * 📘 [Microsoft Learn — Windows Time Service (`W32Time`) Tools & Reference](https://learn.microsoft.com/en-us/windows-server/networking/windows-time-service/windows-time-service-tools-and-settings)
>   * 📘 [Microsoft Learn — Read-Only Domain Controllers (RODC) Step-by-Step Guide](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/rodc/read-only-domain-controllers-step-by-step-guide)
>   * 🎬 [Greene Tech WS 2025 Hands-On Training Playlist (Videos #10 AD Sites, #11 FSMO Roles & #12 AD NTP Time Sync)](https://www.youtube.com/playlist?list=PLiJmqP3yqkxLvS5tlOtMQVQFbDQs7XlYT)
>   * 📋 Cross-References: [Event ID Wanted List](../appendices/event-id-wanted-list.md) • [IPv4 Subnetting Plan](../appendices/subnetting-ipv4-guide.md) • [GTA VI Lore & Directory Map](../appendices/gtavi-lore-directory-map.md)

---

## 🗺️ Mission Architecture: Multi-Site Replication, FSMO, NTP Stratum & Boatyard RODC

```mermaid
flowchart TB
    NTP["⏱️ External Stratum-1/2 NTP\ntime.windows.com,0x8 (UDP/123)"]

    subgraph VC["🏙️ Site: ViceCity-HQ (10.60.10.0/24)"]
        DC1["👑 VC-DC01 (10.60.10.10)\nAll 5 FSMO Roles + Authoritative PDC NTP\nPSO-Vault-20Char -> GG_Vault_Planners"]
        DC2["⚡ VC-DC02-CORE (10.60.10.11)\nServer Core Writable Replica DC\n15s Uncompressed Intra-Site Sync"]
    end

    subgraph KEYS["🏝️ Site: LeonidaKeys (10.60.20.0/24)"]
        RODC["🔒 KEYS-RODC01 (10.60.20.10)\nBoatyard Server Core Read-Only DC\nPRP Allow: DL_RODC_Allowed_Cache (b.heder)\nPRP Deny: Tier-0 & Domain Admins"]
    end

    subgraph PG["🏗️ Site: PortGellhorn (10.60.30.0/24)"]
        PGNET["Cluster Nodes PG-HV01 & PG-HV02\nRouted to Closest Bridgehead DC"]
    end

    NTP -->|"Manual Peer List"| DC1
    DC1 <-->|"Intra-Site RPC (15s)"| DC2
    DC1 -->|"LINK-VC-TO-KEYS (15m • One-Way Push)"| RODC
    DC1 <-->|"LINK-VC-TO-PG (15m • Cost 50)"| PGNET
```

---

## 6.1 Multi-Site Active Directory Sites & Services (`dssite.msc`)

In Active Directory, **Domains and OUs** reflect your *logical* administrative hierarchy, whereas **Sites and Subnets** reflect your *physical* IP network and WAN link speeds:

* **Intra-Site Replication (`ViceCity-HQ` LAN):** Uncompressed RPC traffic triggered by **Change Notification** within **15 seconds** of an edit (`VC-DC01` ↔ `VC-DC02-CORE`).
* **Inter-Site Replication (`ViceCity-HQ` ↔ `LeonidaKeys` WAN):** Compressed above `50 KB` to conserve WAN bandwidth and scheduled across **IP Site Links** (minimum `15`-minute polling interval, or instant if optional Site Link Change Notification bit `1` is enabled!).
* **KCC, ISTG & Client DC Locator:** The **Knowledge Consistency Checker (`KCC`)** and **Inter-Site Topology Generator (`ISTG`)** automatically calculate loop-free **Bridgehead DC** connection objects every 15 minutes, while IP Subnet mappings ensure Brian Heder's PCs in `10.60.20.0/24` authenticate locally against `KEYS-RODC01` instead of crossing the causeway to Vice City!

### Hands-On: Build `ViceCity-HQ`, `LeonidaKeys` & `PortGellhorn` Sites, Subnets & Site Links

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI](../images/screenshots/ch06/desktop.svg)

1. On **`VC-DC01`** (or **`VC-PAW01`** via RSAT), press `Win + R` → type `dssite.msc` → press **Enter** to launch **Active Directory Sites and Services**.
2. **Rename Default Site & Create Branch Sites:**
   * Expand **Sites**, right-click **`Default-First-Site-Name` → Rename**, and set it to **`ViceCity-HQ`**.
   * Right-click **Sites → New Site...**:
     * Name: **`LeonidaKeys`** → select `DEFAULTIPSITELINK` → **OK**.
     * Repeat to create **`PortGellhorn`** (and optionally **`Grassrivers-Edge`**).
3. **Bind IPv4 CIDR Subnets to Sites:**
   * Right-click **Subnets → New Subnet...**:
     * Prefix **`10.60.10.0/24`** → Site **`ViceCity-HQ`** → **OK**.
     * Prefix **`10.60.20.0/24`** → Site **`LeonidaKeys`** → **OK**.
     * Prefix **`10.60.30.0/24`** → Site **`PortGellhorn`** → **OK**.
4. **Engineer Dedicated IP Site Links (`15`-Minute Convergence):**
   * Expand **Sites → Inter-Site Transports → IP**.
   * Right-click **IP → New Site Link...**:
     * Name: **`LINK-VC-TO-KEYS`** • Sites in this site link: **`ViceCity-HQ`** and **`LeonidaKeys`** → **OK**.
     * Double-click **`LINK-VC-TO-KEYS`**: set **Cost** to **`100`** and **Replicate every** to **`15` minutes** → **OK**.
   * Create a second site link **`LINK-VC-TO-PG`** connecting **`ViceCity-HQ`** and **`PortGellhorn`** with **Cost `50`** and **Replicate every `15` minutes** (then remove `LeonidaKeys` and `PortGellhorn` from `DEFAULTIPSITELINK` so WAN routing strictly obeys your custom links!).
5. Right-click **`VC-DC01 → NTDS Settings → All Tasks → Check Replication Topology`** to trigger an immediate KCC recalculation.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web](../images/screenshots/ch06/wac.svg)

1. ⚠️ **WAC Gap Callout:** Windows Admin Center v2's **Active Directory** extension handles day-to-day User, Group, Computer, and OU management, but **does not render an AD Sites, Subnets, or Site Link topology canvas**.
2. **Operate Multi-Site Servers Cleanly in WAC:**
   * Open **`https://vc-wac01.ad.leonida.vc`**, select **`vc-dc01.ad.leonida.vc → PowerShell`**, and run the `New-ADReplicationSite` / `New-ADReplicationSubnet` script from Mode C right inside your browser.
   * Switch to **`vc-dc02-core.ad.leonida.vc`** (or **`keys-rodc01.ad.leonida.vc`** once deployed in 6.4) in WAC → inspect **Events → Directory Service** for clean KCC replication health and verify **DNS** SRV records under `_msdcs.ad.leonida.vc → dc → _sites → LeonidaKeys`!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI](../images/screenshots/ch06/cli.svg)

```powershell
# Run as Tier-0 Admin (adm-lucia) on VC-DC01 or VC-PAW01
Import-Module ActiveDirectory

# 1. Rename Default-First-Site-Name to ViceCity-HQ (idempotent check)
$DefaultSite = Get-ADReplicationSite -Filter "Name -eq 'Default-First-Site-Name'" -ErrorAction SilentlyContinue
if ($DefaultSite) {
    Rename-ADObject -Identity $DefaultSite.DistinguishedName -NewName 'ViceCity-HQ'
}

# 2. Create LeonidaKeys & PortGellhorn Sites
foreach ($SiteName in 'LeonidaKeys','PortGellhorn') {
    if (-not (Get-ADReplicationSite -Filter "Name -eq '$SiteName'" -ErrorAction SilentlyContinue)) {
        New-ADReplicationSite -Name $SiteName -Description "Leonida Syndicate Regional Site: $SiteName"
    }
}

# 3. Map Canonical IPv4 CIDR Subnets to Physical Sites
New-ADReplicationSubnet -Name '10.60.10.0/24' -Site 'ViceCity-HQ'  -Location 'Vice City Downtown HQ'
New-ADReplicationSubnet -Name '10.60.20.0/24' -Site 'LeonidaKeys'  -Location 'Brian Heder Keys Boatyard'
New-ADReplicationSubnet -Name '10.60.30.0/24' -Site 'PortGellhorn' -Location 'Port Gellhorn Cluster Datacenter'

# 4. Create Dedicated IP Site Links (15-min interval; Pro Tip: Options=1 enables instant inter-site Change Notification!)
New-ADReplicationSiteLink -Name 'LINK-VC-TO-KEYS' `
    -SitesIncluded 'ViceCity-HQ','LeonidaKeys' `
    -Cost 100 -ReplicationFrequencyInMinutes 15 -InterSiteTransportProtocol IP

New-ADReplicationSiteLink -Name 'LINK-VC-TO-PG' `
    -SitesIncluded 'ViceCity-HQ','PortGellhorn' `
    -Cost 50 -ReplicationFrequencyInMinutes 15 -InterSiteTransportProtocol IP `
    -OtherAttributes @{'options' = 1}

# 5. Trigger KCC Topology Generation & Audit Forest-Wide Replication Health
repadmin.exe /kcc *
repadmin.exe /replsummary
Get-ADReplicationSubnet -Filter * | Select-Object Name, Site, Location | Format-Table -AutoSize
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 6.1 Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Incident Report:** Brian Heder complains logons at the boatyard (`10.60.20.55`) take 45 seconds over the microwave WAN even after a local DC is deployed, OR replication stalls across sites! Cal Hampton inspects `C:\Windows\debug\netlogon.log` on `VC-DC01` and sees **`NO_CLIENT_SITE: BRIAN-PC 10.60.20.55`** (`NETLOGON` **Event ID `5807`**) or **`NTDS KCC` Event ID `1311`** (`The Knowledge Consistency Checker topology generator was unable to build a spanning tree`).
>
> * **🖥️ Desktop GUI Fix:**
>   1. **For `NO_CLIENT_SITE` (`Event 5807`):** The subnet `10.60.20.0/24` was either misspelled or omitted in `dssite.msc → Subnets`. Add the missing CIDR prefix and map it to `LeonidaKeys`.
>   2. **For `KCC Event 1311`:** Ensure `LINK-VC-TO-KEYS` includes **both** `ViceCity-HQ` and `LeonidaKeys`, and confirm firewall ports **`TCP/135` (RPC Endpoint Mapper)**, **`TCP/49152–65535` (Dynamic RPC)**, **`TCP/UDP 389` (LDAP)**, **`TCP/UDP 88` (Kerberos)**, and **`TCP/445` (SMB/DFSR)** are open between bridgehead DCs!
> * **🌐 WAC Web Fix:** In WAC on `vc-dc01.ad.leonida.vc`, check **Events → System** (`NETLOGON 5807`) and **Directory Service** (`1311`, `2042`), and verify inbound AD replication rules under **Firewall**.
> * **⚡ PowerShell Fix:** Test which site a workstation resolves to and verify inbound replication failures across every DC:
>   ```powershell
>   nltest.exe /dsgetsite
>   Get-ADReplicationFailure -Target 'ad.leonida.vc' -Scope Domain
>   ```

---

## 6.2 Mastering the 5 FSMO Roles — Graceful Transfer vs. Emergency Seizure

Active Directory is multi-master for everyday user/group edits, **except** for five sensitive operations where conflicting simultaneous writes on two DCs would corrupt the forest. Those operations are governed by the **5 Flexible Single Master Operations (FSMO) Roles**:

| Enum # | FSMO Role Name | Scope | What Breaks If This Role Holder Goes Offline? |
| :---: | :--- | :---: | :--- |
| **`0`** | **PDC Emulator** | Domain (1 per domain) | **Immediate pain!** Urgent password changes, `4740` account lockouts, default GPO `gpmc.msc` edits, & **domain NTP time sync** fail! |
| **`1`** | **RID Master** | Domain (1 per domain) | DCs can create ~500 objects until their local RID pool runs dry—then **no new users, groups, or computers can be created**! |
| **`2`** | **Infrastructure Master** | Domain (1 per domain) | Cross-domain group membership renames fail to update *(note: moot in single-domain forests where every DC is a Global Catalog)*. |
| **`3`** | **Schema Master** | Forest (1 per forest) | Cannot extend the AD Schema (e.g., installing Exchange, LAPS legacy, or SCCM schema updates). Everyday logons unaffected. |
| **`4`** | **Domain Naming Master** | Forest (1 per forest) | Cannot promote a brand-new child/tree domain (e.g., `keys.ad.leonida.vc`) or remove an old domain from the forest. |

> ⚠️ **THE GOLDEN RULE OF FSMO TRANSFER vs. SEIZURE:**
> * **Graceful Transfer** (planned maintenance when **both** `VC-DC01` and `VC-DC02-CORE` are online): Synchronizes final changes cleanly before handing over the token. Completely safe and reversible anytime!
> * **Emergency Seizure** (`Move-ADDirectoryServerOperationMasterRole -Force` or `ntdsutil seize` when `VC-DC01`'s storage burned down permanently): Forcibly steals the role without syncing! **A DC whose roles were seized (especially RID, Schema, or Domain Naming) MUST NEVER touch the network again**—immediately purge its corpse via **AD Metadata Cleanup** and rebuild fresh!

### Hands-On: Audit, Gracefully Transfer & Return FSMO Roles (`VC-DC01` ↔ `VC-DC02-CORE`)

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

In classic Desktop MMC, the 5 FSMO roles live across **three separate snap-ins**:
1. **The 3 Domain-Wide Roles (`dsa.msc`):**
   * Open **Active Directory Users and Computers** (`dsa.msc`).
   * Right-click **`ad.leonida.vc` → Change Domain Controller...** → select target holder **`VC-DC02-CORE.ad.leonida.vc`** → **OK**.
   * Right-click **`ad.leonida.vc` → Operations Masters...** → inspect the **RID**, **PDC**, and **Infrastructure** tabs → click **Change** to gracefully transfer any role to `VC-DC02-CORE` (then repeat targeting `VC-DC01` to move it back!).
2. **Domain Naming Master (`domain.msc`):**
   * Open **Active Directory Domains and Trusts** (`domain.msc`), right-click the root node → **Change Active Directory Domain Controller** → select target DC → right-click **`Active Directory Domains and Trusts` → Operations Master...** → **Change**.
3. **Schema Master (`schmmgmt.msc`):**
   * Register the DLL once from an elevated prompt: `regsvr32.exe schmmgmt.dll` → click **OK**.
   * Run `mmc.exe` → **File → Add/Remove Snap-in → Active Directory Schema → Add → OK**.
   * Right-click **Active Directory Schema → Change Active Directory Domain Controller...** → select target DC → right-click **Active Directory Schema → Operations Master...** → **Change**.
4. **Dead DC Metadata Cleanup in WS 2025 GUI (Post-Seizure):** Simply open `dsa.msc` → **`OU=Domain Controllers`**, right-click the permanently destroyed DC → **Delete** → check ***"This Domain Controller is permanently offline and can no longer be demoted..."*** (AD automatically cleans NTDS & FRS/DFSR metadata!), then delete its empty server container in `dssite.msc`!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. ⚠️ **WAC Gap Callout:** Windows Admin Center's graphical **Active Directory** extension does not expose an Operations Master transfer/seizure dialog—and trying to juggle three separate MMC snap-ins (`dsa.msc`, `domain.msc`, `schmmgmt.msc`) during an outage is slow and error-prone.
2. **The Modern Syndicate Workflow:** Connect to **`vc-dc02-core.ad.leonida.vc`** in WAC (`https://vc-wac01.ad.leonida.vc`), open the browser **PowerShell** tool, and transfer all 5 roles in **one single PowerShell command** (Mode C) in under 2 seconds!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run as Enterprise Admin & Schema Admin (adm-lucia)
# 1. Instant Audit of All 5 FSMO Role Holders
netdom.exe query fsmo
Get-ADForest | Select-Object SchemaMaster, DomainNamingMaster
Get-ADDomain | Select-Object PDCEmulator, RIDMaster, InfrastructureMaster

# 2. Graceful Maintenance Transfer: Move the 3 Domain FSMO Roles to Server Core VC-DC02-CORE
# (Enum integers: 0=PDCEmulator, 1=RIDMaster, 2=InfrastructureMaster, 3=SchemaMaster, 4=DomainNamingMaster)
Move-ADDirectoryServerOperationMasterRole -Identity 'VC-DC02-CORE' `
    -OperationMasterRole PDCEmulator, RIDMaster, InfrastructureMaster -Confirm:$false

netdom.exe query fsmo

# 3. Return All 5 FSMO Roles Cleanly to Primary Anchor VC-DC01 using 0,1,2,3,4 shorthand!
Move-ADDirectoryServerOperationMasterRole -Identity 'VC-DC01' `
    -OperationMasterRole 0,1,2,3,4 -Confirm:$false

netdom.exe query fsmo

# =====================================================================
# 🚨 REFERENCE ONLY — DO NOT RUN UNLESS VC-DC01 IS PERMANENTLY DEAD!
# Emergency Seizure (-Force) + Metadata Cleanup in Disaster Recovery:
# =====================================================================
# Move-ADDirectoryServerOperationMasterRole -Identity 'VC-DC02-CORE' -OperationMasterRole 0,1,2,3,4 -Force
# Remove-ADDomainController -Identity 'CN=VC-DC01,OU=Domain Controllers,DC=ad,DC=leonida,DC=vc' -ForceDeletion -Force
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 6.2 Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> **🚨 Incident Report:** During a bulk onboarding script on `VC-DC02-CORE`, `New-ADUser` suddenly fails with **`Windows cannot create the object because the Directory Service was unable to allocate a relative identifier`**, and `System` logs **`Microsoft-Windows-Directory-Services-SAM` Event ID `16650` / `16645`**!
>
> * **🖥️ Desktop GUI Fix:** `VC-DC02-CORE` exhausted its local 500-SID allocation block while the **RID Master (`VC-DC01`)** was powered off or unreachable! Either boot `VC-DC01` back online and verify replication in `dssite.msc`, or (if `VC-DC01` is dead) seize the RID Master onto `VC-DC02-CORE` and purge `VC-DC01`'s AD metadata in `dsa.msc`.
> * **🌐 WAC Web Fix:** In WAC, check **`vc-dc01.ad.leonida.vc` → Overview** to verify if the RID Master VM is stopped or paused, and inspect **`vc-dc02-core.ad.leonida.vc` → Events → System** for Event `16650`.
> * **⚡ PowerShell Fix:** Run the official RID Manager diagnostic test to inspect remaining RID pool range (`rIDAllocationPool`) and verify RID Master reachability:
>   ```powershell
>   dcdiag.exe /test:RidManager /v
>   dcdiag.exe /test:KnowsOfRoleHolders /v
>   ```

---

## 6.3 Active Directory Time Synchronization (`w32tm`) — Defeating Kerberos Skew

**Cal Hampton** treats `UDP/123` (Network Time Protocol) as Tier-0 security infrastructure. Why? Because **Kerberos v5 rejects authentication tickets whenever two machines' clocks drift apart by more than 5 minutes** (`SubStatus: 0xC0000133`). If your clocks drift by 6 minutes, **AD replication stops, SMB shares fail, RDP breaks, and nobody can log in**!

### The Canonical Active Directory `NT5DS` Time Stratum Hierarchy
1. **Forest Root PDC Emulator (`VC-DC01`):** The **ONLY** machine in the entire forest configured as `NTP` (`manualpeerlist`) pointing outbound to trusted Stratum-1/2 atomic sources (`time.windows.com,0x8 time.cloudflare.com,0x8`) with `/reliable:yes`.
   * ⚠️ **Critical Hyper-V Trap:** By default, Hyper-V guests enable the **`VM IC Time Synchronization Provider` (`vmictimesync`)**, which forcibly syncs the guest DC's clock to your physical laptop/host motherboard! If your host sleeps or drifts, it drags the entire AD forest off-time. **Always disable Hyper-V Time Sync on your PDC Emulator (`VC-DC01`)!**
2. **All Other DCs (`VC-DC02-CORE`, `KEYS-RODC01`):** Configured as `NT5DS` (`domhier`)—they sync strictly from the PDC Emulator `VC-DC01`.
3. **All Member Servers & Clients (`VC-FS01`, `VC-WEB01`, `VC-PAW01`):** Configured as `NT5DS`—they sync automatically from their authenticating in-site Domain Controller.

### Hands-On: Configure Authoritative NTP on PDC Emulator `VC-DC01`

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Disable Hyper-V Host Clock Hijacking on `VC-DC01`:**
   * In **Hyper-V Manager (`virtmgmt.msc`)** on your physical host, right-click **`VC-DC01` → Settings → Management → Integration Services**, **uncheck `Time synchronization`**, and click **OK**.
2. **Deploy a Dynamic PDC-Only NTP Group Policy (Survives Future FSMO Moves!):**
   * Open **Group Policy Management (`gpmc.msc`)** on `VC-DC01` or `VC-PAW01`.
   * Right-click **WMI Filters → New...**:
     * Name: **`WMI-PDC-Emulator-Only`**
     * Click **Add** → Namespace `root\CIMv2` → Query:
       `Select * from Win32_ComputerSystem where DomainRole = 5` → **OK → Save**.
   * Right-click **`OU=Domain Controllers` → Create a GPO in this domain, and Link it here...** → Name: **`GPO-AD-PDC-Authoritative-NTP`**.
   * Select `GPO-AD-PDC-Authoritative-NTP` and at the bottom under **WMI Filtering**, select **`WMI-PDC-Emulator-Only`** → **Yes**!
   * Right-click `GPO-AD-PDC-Authoritative-NTP` → **Edit** → navigate to `Computer Configuration → Policies → Administrative Templates → System → Windows Time Service → Time Providers`:
     * **Enable Windows NTP Client:** `Enabled`
     * **Configure Windows NTP Client:** `Enabled` → **NtpServer:** `time.windows.com,0x8 time.nist.gov,0x8` • **Type:** `NTP` → **OK**.
     * **Enable Windows NTP Server:** `Enabled` → **OK**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Connect to **`vc-dc01.ad.leonida.vc`** in Windows Admin Center (`https://vc-wac01.ad.leonida.vc`).
2. Open **Services** in the left menu:
   * Locate **`Hyper-V Time Synchronization Service` (`vmictimesync`)** → click **Stop**, then **Settings → Startup mode: Disabled → Save** (blocks Hyper-V host clock overrides inside the guest!).
   * Locate **`Windows Time` (`W32Time`)** → confirm Status is **Running** and Startup mode is **Automatic**.
3. Open **Firewall → Outgoing rules & Incoming rules** to verify **`Windows Time (UDP-In / UDP-Out 123)`** is allowed, then verify live stratum offset (`< 0.050s`) across `VC-DC01`, `VC-DC02-CORE`, and `KEYS-RODC01` in WAC's **PowerShell** blade!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Step 1 (Run on PDC Emulator VC-DC01): Disable Hyper-V Host Time Override & Configure Authoritative NTP
Stop-Service -Name 'vmictimesync' -Force -ErrorAction SilentlyContinue
Set-Service -Name 'vmictimesync' -StartupType Disabled -ErrorAction SilentlyContinue

w32tm.exe /config /manualpeerlist:"time.windows.com,0x8 time.cloudflare.com,0x8" `
    /syncfromflags:manual /reliable:yes /update

Restart-Service -Name w32time
w32tm.exe /resync /rediscover

# Verify Source is 'time.windows.com,0x8' (NEVER 'Local CMOS Clock' or 'VM IC Time Synchronization Provider'!)
w32tm.exe /query /status
w32tm.exe /query /source

# Step 2 (Run on Replica DC VC-DC02-CORE & Member Servers): Enforce NT5DS Domain Hierarchy Sync
Invoke-Command -ComputerName 'VC-DC02-CORE' -ScriptBlock {
    w32tm.exe /config /syncfromflags:domhier /reliable:no /update
    Restart-Service -Name w32time
    w32tm.exe /resync /rediscover
    w32tm.exe /query /source
}

# Step 3: Sweep Forest-Wide Clock Skew Across All DCs (Target offset: < 0.05s; Kerberos limit: 300s)
w32tm.exe /monitor
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 6.3 Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Incident Report:** After resuming lab VMs from Hibernate, `VC-FS01` and `VC-PAW01` refuse domain logons with *"The time difference between the client and server is too great"* (`Security` **Event ID `4625` `SubStatus 0xC0000133`** & `System` **`Kerberos-Key-Distribution-Center` Event ID `4`**), while `VC-DC01` logs **`Microsoft-Windows-Time-Service` Event ID `129` / `36`** and `w32tm /query /source` prints **`Local CMOS Clock`** or **`VM IC Time Synchronization Provider`**!
>
> * **🖥️ Desktop GUI Fix:** Verify `UDP/123` outbound is not blocked by your NAT router/firewall; if running in an **completely offline air-gapped lab** with no Internet access, `Local CMOS Clock` with `/reliable:yes` on `VC-DC01` is acceptable *only* so long as `vmictimesync` is disabled on replica/member VMs so every node follows `VC-DC01`'s single clock!
> * **🌐 WAC Web Fix:** Connect to the drifted server via local administrator account (`.\Administrator`) in WAC (since Kerberos is broken by skew!), open **Events → System** (`Time-Service`), and force a time resync via WAC **PowerShell**.
> * **⚡ PowerShell Fix:** Test live UDP/123 reachability to your NTP peer with `/stripchart` and force an immediate clock jump if drift exceeds 5 minutes:
>   ```powershell
>   w32tm.exe /stripchart /computer:time.windows.com /samples:3 /dataonly
>   net.exe stop w32time
>   w32tm.exe /unregister; w32tm.exe /register
>   net.exe start w32time
>   w32tm.exe /resync /force
>   ```

---

## 6.4 Deploying Boatyard Read-Only Domain Controller (`KEYS-RODC01`) & PRP

Down on `10.60.20.0/24` (`LeonidaKeys`), **Brian Heder's** dock crew (`GG_Keys_Logistics`) needs fast local logons and DNS even when hurricanes sever the fiber link back to Vice City. Yet putting a writable DC inside a wooden boatyard shed is suicidal security.

A **Read-Only Domain Controller (`KEYS-RODC01` — `10.60.20.10`, Server Core)** solves the branch-office dilemma through four architectural shields:
1. **Read-Only `NTDS.dit`, Read-Only DNS & Read-Only `SYSVOL`:** Rejects all local directory writes and accepts **unidirectional** replication strictly *from* `VC-DC01`.
2. **Isolated `krbtgt_XXXXX` Key:** Every RODC gets its own unique Kerberos ticket-granting key—compromising `KEYS-RODC01` cannot forge Golden Tickets for `ViceCity-HQ`!
3. **Surgical Password Replication Policy (PRP):** By default, an RODC caches **zero** user passwords. We configure PRP to **Allow ONLY `DL_RODC_Allowed_Cache`** (containing `GG_Keys_Logistics` / `b.heder`) while **explicitly Denying `Domain Admins`, `Enterprise Admins`, and `GG_Tier0_Architects`**!
4. **Administrator Role Separation:** Delegates local OS reboot/patching rights on `KEYS-RODC01` to Brian (`b.heder`) without granting him any Domain Admin privileges in `ad.leonida.vc`!

### Hands-On: Pre-Stage & Promote `KEYS-RODC01` with Boatyard Password Replication Policy

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Stage the RODC Account & PRP on `VC-DC01` (`dsa.msc`):**
   * Open **Active Directory Users and Computers** (`dsa.msc`), right-click **`OU=Domain Controllers` → Pre-create Read-only Domain Controller account...** → **Next**.
   * Use current Tier-0 credentials → **Computer name:** **`KEYS-RODC01`** → **Next**.
   * Select site: **`LeonidaKeys`** → **Next** → keep **Domain Services, DNS Server, Global Catalog** checked → **Next**.
   * **Delegated administrator account:** Enter `LEONIDA\GG_Keys_Logistics` (allows local server maintenance without AD privilege escalation) → **Next**.
   * **Password Replication Policy:**
     * Confirm **`Denied RODC Password Replication Group`** (which includes Domain Admins, Enterprise Admins, Schema Admins) is set to **Deny**, and click **Add → Deny** to also block **`GG_Tier0_Architects`** and **`GG_Vault_Planners`**!
     * Click **Add → Allow the passwords for the account to replicate to this RODC** → add **`DL_RODC_Allowed_Cache`** (containing `GG_Keys_Logistics` / `b.heder`) → **Next → Finish**.
2. **Promote `KEYS-RODC01` & Pre-Populate Brian's Password Cache:**
   * Promote the `10.60.20.10` VM (via Server Manager *Promote this server to a domain controller → Read-only domain controller (RODC)*, or remotely via PowerShell on Server Core).
   * Once online, in `dsa.msc` → `OU=Domain Controllers` → double-click **`KEYS-RODC01` → Password Replication Policy** tab → click **Advanced... → Prepopulate Passwords...** → add **`b.heder`** so his hash is cached *before* the next tropical storm cuts the WAN!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. In Windows Admin Center (`https://vc-wac01.ad.leonida.vc`), click **+ Add → Servers** and add **`keys-rodc01.ad.leonida.vc`** (`10.60.20.10`).
2. Because `KEYS-RODC01` runs headless **Server Core** (minimizing local console attack surface at the boatyard!), WAC is your primary visual cockpit:
   * **Overview & Updates:** Patch and reboot `KEYS-RODC01` remotely over `TCP/5985` WinRM.
   * **DNS:** Inspect Read-Only Primary zones (`ad.leonida.vc`) replicated from `VC-DC01`.
   * **Services & Events:** Confirm `Active Directory Domain Services (NTDS)`, `DNS Server`, and `Kerberos Key Distribution Center (Kdc)` are Running, and audit **Directory Service** logs.
   * *(Don't forget RBKCD SSO from the WAC Appendix: run `Set-ADComputer -Identity 'KEYS-RODC01' -PrincipalsAllowedToDelegateToAccount (Get-ADComputer 'VC-WAC01')` on `VC-DC01`!)*

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Step 1 (Run on VC-DC01): Pre-Stage KEYS-RODC01 in Site 'LeonidaKeys' & Lock Down PRP!
Add-ADDSReadOnlyDomainControllerAccount `
    -DomainControllerAccountName 'KEYS-RODC01' `
    -DomainName 'ad.leonida.vc' `
    -SiteName 'LeonidaKeys' `
    -DelegatedAdministratorAccountName 'LEONIDA\GG_Keys_Logistics' `
    -AllowPasswordReplicationAccountName @('LEONIDA\DL_RODC_Allowed_Cache') `
    -DenyPasswordReplicationAccountName @('LEONIDA\Denied RODC Password Replication Group','LEONIDA\GG_Tier0_Architects','LEONIDA\GG_Vault_Planners')

# Step 2 (Run on Server Core VM KEYS-RODC01 at 10.60.20.10 with DNS pointing to 10.60.10.10):
Install-WindowsFeature -Name AD-Domain-Services -IncludeManagementTools
Install-ADDSDomainController `
    -DomainName 'ad.leonida.vc' `
    -SiteName 'LeonidaKeys' `
    -UseExistingAccount:$true `
    -InstallDns:$true `
    -SafeModeAdministratorPassword (ConvertTo-SecureString 'Leonida$DSRM#2025!' -AsPlainText -Force) `
    -Credential (Get-Credential 'LEONIDA\b.heder') `
    -Force

# Step 3 (Run on VC-DC01 after KEYS-RODC01 reboots): Pre-Populate b.heder's Credential & Audit Cache!
Sync-ADObject -Object (Get-ADUser 'b.heder').DistinguishedName `
    -Source 'VC-DC01' -Destination 'KEYS-RODC01' -PasswordOnly

# Verify ONLY approved boatyard accounts are cached on KEYS-RODC01 (Tier-0 Admins MUST NOT appear!)
Get-ADDomainControllerPasswordReplicationPolicyUsage -Identity 'KEYS-RODC01' -RevealedAccounts |
    Select-Object Name, SamAccountName, ObjectClass
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 6.4 Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 Incident Report — TWO SCENARIOS:**
> 1. **Hurricane WAN Cut:** The WAN link between `LeonidaKeys` and `ViceCity-HQ` drops. Brian Heder (`b.heder`) tries to log into a dock PC and gets *"There are currently no logon servers available to service the logon request"* (`NETLOGON` **Event ID `5719`** / `Kerberos` **Event ID `7`**)—even though `KEYS-RODC01` is online and `DL_RODC_Allowed_Cache` is in the PRP!
> 2. **Physical Boatyard Theft:** At 3:30 AM, armed raiders smash into Pier 4 and steal the physical `KEYS-RODC01` mini-server!
>
> * **🖥️ Desktop GUI Fix:**
>   1. **Why Offline Logon Failed:** Adding a group to PRP *allows* caching, **but doesn't push the hash until the user logs on once while the WAN is up—or an admin clicks `Prepopulate Passwords`**! While the WAN is up, open `dsa.msc → OU=Domain Controllers → KEYS-RODC01 → Password Replication Policy → Advanced → Prepopulate Passwords`.
>   2. **Stolen RODC Emergency Response (`dsa.msc`):** Right-click **`KEYS-RODC01` → Delete** → check ***"Delete this Domain Controller anyway. It is permanently offline..."*** → check ***"Reset all passwords for user accounts that were cached on this Read-Only Domain Controller"*** and ***"Export the list..."***! Windows automatically rotates **only** the revealed dock crew passwords (`b.heder`) and destroys `krbtgt_XXXXX`—while `adm-lucia`, `b.ike`, and `r.bautista` stay 100% safe!
> * **🌐 WAC Web Fix:** Before WAN storms hit, verify `KEYS-RODC01` NTDS & DNS health in WAC **Overview** and **Events → Directory Service**.
> * **⚡ PowerShell Fix:** Audit every account whose password was ever revealed to `KEYS-RODC01` so you have an instant blast-radius manifest:
>   ```powershell
>   Get-ADDomainControllerPasswordReplicationPolicyUsage -Identity 'KEYS-RODC01' -RevealedAccounts
>   Get-ADDomainControllerPasswordReplicationPolicy -Identity 'KEYS-RODC01' -Allowed
>   Get-ADDomainControllerPasswordReplicationPolicy -Identity 'KEYS-RODC01' -Denied
>   ```

---

## 6.5 Fine-Grained Password Policies (`PSO-Vault-20Char` for Raul Bautista)

By design, an Active Directory domain supports only **one** password and account-lockout policy via Group Policy (*Default Domain Policy*—e.g., `14` characters for regular studio artists like *Real Dimez*). Linking a second password GPO to `OU=HighStakes_Vault` **is silently ignored by Active Directory** for domain user accounts!

To enforce stricter rules on **Raul Bautista's** vault planners (`GG_Vault_Planners`) and Tier-0 architects (`GG_Tier0_Architects`) inside the *same* `ad.leonida.vc` domain, Windows Server 2025 uses **Fine-Grained Password Policies (Password Settings Objects — PSOs)**:
* Stored inside `CN=Password Settings Container,CN=System,DC=ad,DC=leonida,DC=vc`.
* **Applied to Users or Global Security Groups** (never directly to OUs—use a shadow group!).
* Governed by integer **Precedence** (`1` beats `10`; `10` beats `50`—**lowest number wins**!).

### Hands-On: Deploy `PSO-Vault-20Char` (`20`-Char Passphrase + `3`-Strike Lockout)

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. Launch **Active Directory Administrative Center (`dsac.exe`)** on `VC-DC01` or `VC-PAW01`.
2. In the left navigation tree, select **`ad (local)` → `System` → `Password Settings Container`**.
3. In the right **Tasks** pane, click **New → Password Settings**:
   * **Name:** **`PSO-Vault-20Char`** • **Precedence:** **`10`**
   * **Minimum password length (characters):** **`20`**
   * Check **Passwords must meet complexity requirements** (ensure *Store password using reversible encryption* is **unchecked**!).
   * **Enforce password history:** `24` • **Minimum password age:** `1` day • **Maximum password age:** `60` days.
   * Check **Enforce account lockout policy**:
     * **Number of failed logon attempts allowed:** **`3`**
     * **Reset failed logon attempts count after (mins):** **`60`**
     * **Account will be locked out for (mins):** **`60`**
   * Under **Directly Applies To**, click **Add...** → enter **`GG_Vault_Planners`** and **`GG_Tier0_Architects`** → **OK → OK**.
4. **Verify Effective Policy on Raul Bautista:** In ADAC, browse to `OU=ViceCity → OU=HighStakes_Vault`, right-click **`Raul Bautista` (`r.bautista`)**, and click **View Resultant Password Settings...**—ADAC pops right open to `PSO-Vault-20Char`!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. ⚠️ **WAC Gap Callout:** Windows Admin Center's **Active Directory** extension does not render the `Password Settings Container` editor.
2. **Day-to-Day PSO Membership in WAC:**
   * Create `PSO-Vault-20Char` once via WAC's **PowerShell** blade on `vc-dc01.ad.leonida.vc` (Mode C).
   * Thereafter, adding any new vault operator into **`GG_Vault_Planners`** inside WAC (**Active Directory → Browse / Search `GG_Vault_Planners` → Members → + Add**) immediately subjects that user to the 20-character vault policy without ever reopening `dsac.exe`!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# Run as Domain Admin (adm-lucia) on VC-DC01 or VC-PAW01
# 1. Create the 20-character Fine-Grained Password Settings Object (Precedence 10)
New-ADFineGrainedPasswordPolicy -Name 'PSO-Vault-20Char' `
    -Precedence 10 `
    -MinPasswordLength 20 `
    -ComplexityEnabled $true `
    -ReversibleEncryptionEnabled $false `
    -PasswordHistoryCount 24 `
    -MinPasswordAge '1.00:00:00' `
    -MaxPasswordAge '60.00:00:00' `
    -LockoutThreshold 3 `
    -LockoutObservationWindow '00:60:00' `
    -LockoutDuration '00:60:00' `
    -Description '20-Char High-Stakes Passphrase Policy for Raul Bautista Vault Crew & Tier-0 Architects'

# 2. Bind PSO-Vault-20Char to Global Security Groups (confirm r.bautista is in GG_Vault_Planners)
Add-ADFineGrainedPasswordPolicySubject -Identity 'PSO-Vault-20Char' `
    -Subjects 'GG_Vault_Planners','GG_Tier0_Architects'

# 3. Verify Resultant Password Policy for Raul Bautista vs. Artist Roxy (Default Domain Policy = null PSO)
Get-ADUserResultantPasswordPolicy -Identity 'r.bautista' |
    Select-Object Name, Precedence, MinPasswordLength, LockoutThreshold, LockoutDuration
Get-ADUserResultantPasswordPolicy -Identity 'roxy'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module 6.5 Troubleshooting (Wanted Level ⭐⭐)

> **🚨 Incident Report:** Raul Bautista (`r.bautista`) changes his password to a 14-character string and AD accepts it—even though `PSO-Vault-20Char` is active! Cal Hampton checks `r.bautista` and discovers two classic PSO traps: either someone linked a GPO to `OU=HighStakes_Vault` thinking GPOs support per-OU domain passwords, **OR** `r.bautista` was also a member of `GG_Legacy_Contractors` bound to `PSO-Contractor-14Char` with **Precedence `5`** (`5 < 10`, overriding `PSO-Vault-20Char`!).
>
> * **🖥️ Desktop GUI Fix:** Open `dsac.exe` → locate `r.bautista` → right-click → **View Resultant Password Settings...** to see *which* exact PSO won precedence. Then navigate to `System → Password Settings Container → PSO-Vault-20Char` and lower its **Precedence** from `10` to **`1`** (or **`2`**, reserving `1` for `PSO-Tier0-Admins`)!
> * **🌐 WAC Web Fix:** In WAC **Active Directory**, inspect `r.bautista` → **Member Of** to spot unintended secondary group memberships, or run `Get-ADUserResultantPasswordPolicy` in WAC **PowerShell**.
> * **⚡ PowerShell Fix:** List all PSOs sorted by winning Precedence and set `PSO-Vault-20Char` to top priority:
>   ```powershell
>   Get-ADFineGrainedPasswordPolicy -Filter * | Sort-Object Precedence |
>       Format-Table Name, Precedence, MinPasswordLength, LockoutThreshold, AppliesTo
>   Set-ADFineGrainedPasswordPolicy -Identity 'PSO-Vault-20Char' -Precedence 2
>   ```

---

## 6.6 Hands-On Mission Verification Checklist

Run this comprehensive multi-site AD health audit from **`VC-DC01`** or **`VC-PAW01`** before deploying ReFS deduplication, DFS, and **SMB over QUIC** in Mission 07:

```powershell
# Mission 06 Multi-Site AD, FSMO, NTP, RODC & PSO Verification Scorecard
$FSMO = Get-ADDomain
$ForestFSMO = Get-ADForest
$Sites = (Get-ADReplicationSite -Filter *).Name

[PSCustomObject]@{
    SitesConfigured     = ($Sites -contains 'ViceCity-HQ') -and ($Sites -contains 'LeonidaKeys') -and ($Sites -contains 'PortGellhorn')
    All5FSMO_On_DC01    = ($FSMO.PDCEmulator -like 'VC-DC01*') -and ($ForestFSMO.SchemaMaster -like 'VC-DC01*')
    PDC_W32Time_Source  = (w32tm.exe /query /source /computer:VC-DC01).Trim()
    PSO_Vault20_Active  = ((Get-ADUserResultantPasswordPolicy -Identity 'r.bautista' -ErrorAction SilentlyContinue).MinPasswordLength -eq 20)
} | Format-List

dcdiag.exe /q
repadmin.exe /replsummary
```

| # | Syndicate Operational Verification Gate | Target Node | Status |
| :---: | :--- | :---: | :---: |
| **1** | AD Sites (`ViceCity-HQ`, `LeonidaKeys`, `PortGellhorn`), `/24` CIDR Subnets, & `15m` IP Site Links replicating with `0` errors | `VC-DC01` / `VC-DC02-CORE` | ⬜ |
| **2** | All 5 FSMO Roles (`Schema`, `Domain Naming`, `PDC`, `RID`, `Infra`) gracefully transferred & returned cleanly to `VC-DC01` | `VC-DC01` ↔ `VC-DC02-CORE` | ⬜ |
| **3** | Hyper-V `vmictimesync` disabled on `VC-DC01` & authoritative `w32tm` external NTP keeping forest skew `< 0.05s` | `VC-DC01` | ⬜ |
| **4** | Boatyard `KEYS-RODC01` promoted in `LeonidaKeys` with PRP allowing `DL_RODC_Allowed_Cache` (`b.heder`) & denying Tier-0 Admins | `KEYS-RODC01` | ⬜ |
| **5** | `PSO-Vault-20Char` (`20` chars, `3`-attempt lockout) enforced on `GG_Vault_Planners` (`r.bautista`) & verified via Resultant Policy | `VC-DC01` | ⬜ |

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../05-workloads-web-hyperv-containers/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../07-modern-storage-dfs-smb-quic/README.md)
