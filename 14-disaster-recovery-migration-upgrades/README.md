---
title: "Mission 14: Disaster Recovery, SMS Migration & 32KB AD"
nav_order: 16
---

![Mission 14 Banner](../images/chapters/ch14-banner.svg)

# 🔄 Mission 14: Disaster Recovery, Storage Migration Service & WS 2025 32 KB AD Pages

> 🌴 **GTA VI Syndicate Briefing — Hurricane Protocol & Legacy Cutover**
>
> *"Two problems on the board tonight. First, meteorological radar shows a Cat-5 storm tracking straight toward Ocean Beach—if Vice City HQ loses grid power, `VC-WEB01` and `VC-FS01` need tested, zero-drama failover replicas waiting at Port Gellhorn and Azure East US 2. Second, Boobie Ike's accounting crew still runs off a dying 2016 file server (`Legacy-FS2016`) that we're cutting over live to `VC-FS01` without breaking a single drive letter—right before we finalize the `ad.leonida.vc` upgrade to Windows Server 2025's 32 KB Active Directory database engine."*
> — **Lucia Caminos** (`adm-lucia`) & **Jason Duval** (`adm-jason`), Continuity Command, backed by **Raul Bautista** (`r.bautista`) & **Cal Hampton** (`c.hampton`)
>
> * ⏱️ **Estimated Mission Time:** 90–120 Minutes
> * 🎯 **Target Lab Nodes:** `VC-DC01` (`10.60.10.10`), `VC-DC02-CORE` (`10.60.10.11`), `VC-WAC01` (`10.60.10.15`), `VC-FS01` (`10.60.10.20`), `VC-WEB01` (`10.60.10.25`), `PG-HV01` (`10.60.30.11`), & `Legacy-FS2016` (`10.60.10.19`)
> * 📘 **Official Microsoft Learn References:**
>   * [Set up Hyper-V Replica in Windows Server](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/manage/set-up-hyper-v-replica)
>   * [Storage Migration Service (SMS) Overview](https://learn.microsoft.com/en-us/windows-server/storage/storage-migration-service/overview)
>   * [AD Forest Recovery — Performing an Authoritative Restore](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/ad-forest-recovery-perform-authoritative-restore)
>   * [What's New in Windows Server 2025 — Active Directory 32k Database Page Size](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-in-windows-server-2025#active-directory-domain-services)

---

## 🏗️ Leonida Continuity, Cutover & AD Modernization Pipeline

High Availability ([Mission 11](../11-failover-clustering-s2d-network-atc/README.md)) protects against single-node hardware failure inside one rack. **Disaster Recovery (DR)** and **Lifecycle Migration** protect against entire site blackouts, destructive directory deletions, and decade-old technical debt.

```mermaid
flowchart LR
    subgraph LEGACY["🏚️ Legacy Debt"]
        OLD["Legacy-FS2016 (10.60.10.19)\n14 Shares • 42,800 Deeds"]
    end

    subgraph VCHQ["🏙️ Primary Site: ViceCity-HQ (10.60.10.0/24)"]
        WAC["VC-WAC01 (10.60.10.15)\nSMS Orchestrator Engine"]
        FS1["VC-FS01 (10.60.10.20 + .19)\nAssumes Legacy Identity & IP!"]
        DC1["VC-DC01 & VC-DC02-CORE\nWS 2025 FFL • 32KB JET ntds.dit"]
        HV_VC["Vice City Hyper-V Host\nPrimary Workloads (VC-WEB01)"]
    end

    subgraph DR["🛟 DR Targets: Port Gellhorn & Azure"]
        PG1["PG-HV01 (10.60.30.11)\nHyper-V Replica (30s Async .hrl)"]
        ASR["Azure Site Recovery & Vault\nImmutable Cloud Failover (East US 2)"]
    end

    OLD -->|"1. Inventory & 2. SMB Transfer"| FS1
    WAC -.->|"3. Zero-Downtime Cutover"| FS1
    HV_VC -->|"Kerberos :80 / Mutual TLS :443\n30s Delta Log Shipping"| PG1
    HV_VC -->|"HTTPS :443 Mobility/ASR"| ASR
    DC1 <-->|"Recycle Bin + DSRM ntdsutil\n+ 32KB Multi-Value Scaling"| DC1
```

---

## 14.1 Hyper-V Replica & Azure Site Recovery (ASR): Zero-Data-Loss Failover Drills

When replicating virtualized workloads between **Vice City HQ (`10.60.10.0/24`)** and **Port Gellhorn (`10.60.30.0/24`)**—or directly into **Azure (`East US 2`)**—Windows Server 2025 gives you two storage-agnostic asynchronous replication engines:

1. **Inbox Hyper-V Replica** (*Host-to-Host DR, $0 extra licensing*): Tracks write I/Os inside hypervisor memory into `.hrl` (*Hyper-V Replica Log*) files and ships compressed deltas every **30 seconds**, **5 minutes**, or **15 minutes** over Kerberos (`TCP/80`) or mutual PKI TLS (`TCP/443` using certificates from `VC-CA01`).
2. **Azure Site Recovery (ASR)** (*Host-to-Azure DR*): Replicates on-premises Hyper-V VMs straight into Azure Managed Disks inside a **Recovery Services Vault**, orchestrating multi-tier recovery plans without paying for running Azure compute VMs until you click **Failover**!

| Hyper-V Replica Drill Mode | Production Impact | Data Loss (`RPO`) | When to Execute |
| :--- | :---: | :---: | :--- |
| **🧪 Test Failover** | **Zero** (clones `VM - Test` onto an isolated `Private` vSwitch) | `0` (non-destructive) | Monthly DR compliance fire drills |
| **🔄 Planned Failover** | Brief graceful shutdown + **Reverse Replication** | **`0 Bytes` (`RPO = 0`)** | Evacuating Vice City HQ *before* hurricane landfall |
| **🚨 Unplanned Failover** | Emergency boot at Port Gellhorn when HQ is dark | `<= 30 Seconds` | Sudden site flood, fire, or transformer explosion |

> ⚠️ **Active Directory Architect Warning:** Never run a blind Unplanned Hyper-V Replica failover of a writable Domain Controller (`VC-DC01`)! Active Directory handles site DR natively via multi-master AD DS replication (`VC-DC02-CORE` / Port Gellhorn DC). Use Hyper-V Replica for **member application, web, and file servers** (`VC-WEB01`, `VC-FS01`, `VC-RDS01`).

### 🔧 Hands-On Lab: Configuring 30-Second Hyper-V Replica & Running a Test Failover

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI](../images/screenshots/ch14/desktop.svg)

1. **Enable `PG-HV01` as a Hyper-V Replica Receiver (`virtmgmt.msc`)**:
   * From `VC-PAW01`, open **Hyper-V Manager (`virtmgmt.msc`)**, connect to **`PG-HV01.ad.leonida.vc`**, right-click the host → **Hyper-V Settings → Replication Configuration**:
     * Check **Enable this computer as a Replica server**.
     * **Authentication and ports:** Check **Use Kerberos (`HTTP`: `80`)** for internal Active Directory replication *(or check **Use certificate-based Authentication (`HTTPS`: `443`)** and select your `VC-CA01` machine TLS certificate for encrypted WAN/cross-forest links!)*.
     * **Authorization and storage:** Select **Allow replication from any authenticated server** and specify default VHDX target path `C:\ClusterStorage\Volume1\Replicas` (or `D:\HyperV-Replicas`) → click **OK**.
   * Ensure the built-in Windows Firewall rule **Hyper-V Replica HTTP Listener (`TCP-In` 80)** (or **HTTPS `443`**) is enabled on both hosts!
2. **Enable 30-Second Replication on `VC-WEB01`**:
   * In Hyper-V Manager on the Vice City primary Hyper-V host, right-click **`VC-WEB01` → Enable Replication...**:
     * **Replica Server:** `PG-HV01.ad.leonida.vc`
     * **Connection Parameters:** `Kerberos (80)` + **Compress data that is transmitted over the network**
     * **Replication Frequency:** **`30 seconds`**
     * **Additional Recovery Points:** Maintain **`12` hourly** recovery points + check **Volume Shadow Copy Service (VSS) snapshot frequency: every `4` hours** (guarantees application-consistent IIS/container checkpoints!).
     * **Initial Replication Method:** **Send initial copy over the network** → **Start replication immediately** → **Finish**.
3. **Run a Non-Disruptive Test Failover at Port Gellhorn**:
   * Once `VC-WEB01` reaches **Replication State: `Replication enabled (Normal)`**, connect to `PG-HV01` in Hyper-V Manager, right-click the replica **`VC-WEB01` → Replication → Test Failover...**.
   * Pick the latest VSS App-Consistent recovery point → click **Test Failover**.
   * Hyper-V spins up **`VC-WEB01 - Test`** disconnected from the production LAN so you can open its console and verify IIS responds cleanly! When finished, right-click **`VC-WEB01` → Replication → Stop Test Failover** to auto-clean the clone.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web](../images/screenshots/ch14/wac.svg)

1. **Manage Hyper-V Replicas & Cloud DR via WAC Virtual Machines + Azure Hybrid Center**:
   * Browse to `https://vc-wac01.ad.leonida.vc` and connect to **`PG-HV01.ad.leonida.vc`** (or your primary Hyper-V host).
   * Click **Virtual machines** in the left **Tools** blade:
     * Under **Inventory**, inspect VM replication health columns, trigger **Protect VM** to enroll critical workloads directly into **Azure Site Recovery (ASR)** (`Recovery Services Vault` in `East US 2`), and monitor initial sync percentages from your browser!
2. **Verify Immutable Cloud Backups**:
   * Open **Azure Backup** (under **Azure hybrid center**) on `VC-FS01` to verify immutable cloud recovery points inside your East US 2 Recovery Services Vault—ensuring ransomware cannot delete off-site backups even with compromised credentials!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI](../images/screenshots/ch14/cli.svg)

```powershell
# 1. Configure PG-HV01 as an authorized Hyper-V Replica Receiver & open the built-in Firewall Listener!
Invoke-Command -ComputerName 'PG-HV01' -ScriptBlock {
    New-Item -Path 'D:\HyperV-Replicas' -ItemType Directory -Force | Out-Null

    Set-VMReplicationServer -ReplicationEnabled $true `
        -AllowedAuthenticationType Kerberos `
        -KerberosAuthenticationPort 80 `
        -ReplicationAllowedFromAnyServer $true `
        -DefaultStorageLocation 'D:\HyperV-Replicas'

    Enable-NetFirewallRule -DisplayGroup 'Hyper-V Replica HTTP'
}

# 2. Enable 30-second compressed async replication of VC-WEB01 from primary Hyper-V host -> PG-HV01
Enable-NetFirewallRule -DisplayGroup 'Hyper-V Replica HTTP'

Enable-VMReplication -VMName 'VC-WEB01' `
    -ReplicaServerName 'PG-HV01.ad.leonida.vc' `
    -ReplicaServerPort 80 `
    -AuthenticationType Kerberos `
    -CompressionEnabled $true `
    -ReplicationFrequencySec 30 `
    -RecoveryHistory 12 `
    -VSSSnapshotFrequencyHour 4

Start-VMInitialReplication -VMName 'VC-WEB01'

# 3. Audit live replication health, RPO delta size & latency!
Measure-VMReplication -VMName 'VC-WEB01' |
    Select-Object VMName, State, Health, PrimaryServer, ReplicaServer, AvgReplicationSize, AvgReplicationLatency

# 4. Execute & tear down an isolated DR Test Failover on PG-HV01 via PowerShell!
Invoke-Command -ComputerName 'PG-HV01' -ScriptBlock {
    $TestVM = Start-VMFailover -VMName 'VC-WEB01' -AsTest -Confirm:$false -PassThru
    Start-VM -VM $TestVM
    Write-Host "[DR DRILL] Booted isolated clone: $($TestVM.Name) — State: $($TestVM.State)" -ForegroundColor Green

    Start-Sleep -Seconds 15
    # Cleanly destroy the -Test clone once verified (production replication never stopped!)
    Stop-VMFailover -VMName 'VC-WEB01'
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐⭐)

> 🚨 **Incident Report:** `Start-VMInitialReplication` immediately fails with **`Hyper-V failed to enable replication for virtual machine 'VC-WEB01': The operation timed out (0x00002EFE)`**—OR after a Port Gellhorn storage maintenance window, `Measure-VMReplication` shows **`Health: Critical (Resynchronization Required)`**!
>
> * **🔎 Event IDs to Hunt (`Microsoft-Windows-Hyper-V-VMMS-Admin`):**
>   * **`Event ID 32022` / `32000`**: Connection refused or timed out on `TCP/80` or `TCP/443`. Hyper-V does **not** automatically enable the inbound Windows Defender Firewall listener rule when you check *Enable this computer as a Replica server*!
>   * **`Event ID 32086`**: Kerberos mutual authentication SPN failure (`Hyper-V Replica Service` SPNs `Microsoft Virtual System Migration Service/PG-HV01.ad.leonida.vc` missing or time skew > 5 minutes).
>   * **`Event ID 32315` / `32054`**: `.hrl` log chain broken; replica requires block-level checksum resynchronization.
> * **🖥️ Desktop GUI Fix:** On `PG-HV01`, open **`wf.msc` → Inbound Rules** and explicitly enable **Hyper-V Replica HTTP Listener (`TCP-In`)** (and **HTTPS Listener** if using certificates). For `Critical` resync state, right-click `VC-WEB01` in `virtmgmt.msc` → **Replication → Resume Replication** (check **Resynchronize** if prompted).
> * **🌐 WAC Web Fix:** Connect to `PG-HV01` → **Firewall → Inbound rules**, search `Hyper-V Replica`, and click **Enable**; then check **Events → Microsoft-Windows-Hyper-V-VMMS-Admin**.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # Resume broken delta shipping or trigger online block-checksum Resynchronization during off-peak hours
>   Resume-VMReplication -VMName 'VC-WEB01' -Resynchronize
>   ```

---

## 14.2 Storage Migration Service (SMS) in Windows Admin Center: Seamless Cutover to `VC-FS01`

Migrating an aging Windows Server 2012 R2 / 2016 / 2019 file server (`Legacy-FS2016`, `10.60.10.19`) used to be a weekend nightmare of `robocopy /MIR /SEC /SECFIX` scripts, exported `LanmanServer\Shares` registry hives, broken local security groups, and angry Monday-morning helpdesk calls about broken `\\Legacy-FS2016\...` drive mappings.

**Storage Migration Service (SMS)**—managed visually inside **Windows Admin Center v2 (`VC-WAC01`)**—eliminates cutover downtime through a three-stage engine:
1. **Inventory:** Audits every SMB share, NTFS permission, local user/group SID, disk layout, and network adapter on `Legacy-FS2016`.
2. **Transfer:** Copies all files, streams, and ACLs directly from `Legacy-FS2016` to `VC-FS01` (`10.60.10.20`) at wire speed using the **`SMS-Proxy`** service installed on `VC-FS01` (supports unlimited online delta sync passes!).
3. **Identity & IP Cutover:** Assigns `Legacy-FS2016` a spare retirement IP (`10.60.10.219`) and renames it `LEG-FS16-RET`, while **`VC-FS01` absorbs `10.60.10.19`, registers `Legacy-FS2016`'s NetBIOS/DNS aliases, and takes over its Active Directory Computer Object & Kerberos `cifs/` SPNs**! Every client shortcut to `\\Legacy-FS2016\Deeds` keeps working without touching a single GPO or macro!

### 🔧 Hands-On Lab: Migrating & Cutting Over `Legacy-FS2016` to `VC-FS01`

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Install the SMS Proxy Role on Destination `VC-FS01` (Server Manager)**:
   * Open **Server Manager** on `VC-FS01` → **Manage → Add Roles and Features** → skip to **Features**.
   * Check **Storage Migration Service Proxy** (*automatically opens port `TCP/28940` and `SMB/445` so data flows directly `Legacy-FS2016 → VC-FS01` without bottlenecking `VC-WAC01`!*) → click **Install**.
2. **Prepare Firewall Rules on Source `Legacy-FS2016` (`wf.msc`)**:
   * On `Legacy-FS2016`, open **Windows Defender Firewall (`wf.msc`) → Inbound Rules** and ensure these three built-in rules are **Enabled**:
     * `File and Printer Sharing (SMB-In)` (`TCP/445`)
     * `Netlogon Service (NP-In)`
     * `Windows Management Instrumentation (DCOM-In)` & `(WMI-In)`
3. **Verify Post-Cutover Shares & SPNs in MMC (`fsmgmt.msc` & `dsa.msc`)**:
   * After triggering the cutover in Mode B (WAC) or Mode C (PowerShell), open **Shared Folders (`fsmgmt.msc`)** connected to `VC-FS01` to confirm all 14 legacy shares and NTFS ACLs are live, and verify `ipconfig /all` on `VC-FS01` lists both `10.60.10.20` and absorbed `10.60.10.19`!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. **Launch Storage Migration Service Orchestrator on `VC-WAC01`**:
   * Browse to `https://vc-wac01.ad.leonida.vc`, select **`VC-WAC01.ad.leonida.vc`**, and click **Storage Migration Service** in the left **Tools** blade.
   * Click **Install** if prompted (installs the `FS-SMS` orchestrator feature on `VC-WAC01`).
2. **Phase 1 — Create Job & Inventory `Legacy-FS2016`**:
   * Click **+ New job** → name it `Job-Boobie-LegacyFS2016` → select **Windows servers and clusters** → **OK**.
   * Enter source credentials (`LEONIDA\svc-ops-jason` or migration admin), click **Add a device** → enter `Legacy-FS2016.ad.leonida.vc` → click **Start scan**. Review the discovered shares, file count, and SMB settings once green.
3. **Phase 2 — Transfer Data to `VC-FS01`**:
   * Click **Next** to enter **Transfer data** → enter destination server **`VC-FS01.ad.leonida.vc`**.
   * Map source volumes/shares to `VC-FS01`'s ReFS/NTFS data volume (`D:\`), click **Validate** (confirming all green checkmarks including `SMS-Proxy` direct transfer!), and click **Start transfer**. *(Tip: Run a second delta transfer right before your maintenance window so final cutover takes seconds!)*
4. **Phase 3 — Zero-Downtime Identity & IP Cutover**:
   * Advance to **Cut over servers**:
     * Map `Legacy-FS2016`'s NIC (`10.60.10.19`) onto `VC-FS01`'s primary NIC.
     * Specify a spare static IP (`10.60.10.219/24`) or `DHCP` and new retirement hostname **`LEG-FS16-RET`** for the decommissioned box.
     * Provide an AD account authorized to modify Computer objects in `OU=Servers,OU=ViceCity` → click **Validate** → click **Start cutover**!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Install Storage Migration Service Orchestrator on VC-WAC01 & High-Speed SMS-Proxy on VC-FS01!
Invoke-Command -ComputerName 'VC-WAC01' -ScriptBlock {
    Install-WindowsFeature -Name 'FS-SMS', 'RSAT-SMS' -IncludeManagementTools
}
Invoke-Command -ComputerName 'VC-FS01' -ScriptBlock {
    Install-WindowsFeature -Name 'SMS-Proxy'
}

# 2. Automate or monitor SMS Migration Jobs from PowerShell on VC-WAC01
Invoke-Command -ComputerName 'VC-WAC01' -ScriptBlock {
    Import-Module StorageMigrationService -ErrorAction SilentlyContinue

    # List active SMS jobs, inventory totals & transfer throughput
    if (Get-Command Get-SmsJob -ErrorAction SilentlyContinue) {
        Get-SmsJob | Select-Object Name, CreationTime, State
    }
}

# 3. Post-Cutover Verification: Confirm VC-FS01 absorbed both 10.60.10.19 & Kerberos cifs/Legacy-FS2016 SPNs!
Resolve-DnsName -Name 'Legacy-FS2016.ad.leonida.vc' -Type A
setspn.exe -L VC-FS01
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> 🚨 **Incident Report:** SMS Data Transfer finished with `0` errors, yet **Cutover aborts at 65% (`Failed to swap Active Directory identity / Access Denied`)**—OR right after cutover, Boobie Ike's Windows 11 laptop fails to open `\\Legacy-FS2016\Deeds` for 15 minutes with **`The target account name is incorrect` (`KRB_AP_ERR_MODIFIED`)**!
>
> * **🔎 Event IDs to Hunt (`Microsoft-Windows-StorageMigrationService/Admin` & `Operational`):**
>   * **`Event ID 45062` / `2505`**: Cutover failed to rename `Legacy-FS2016` or reassign `servicePrincipalName` (`HOST/Legacy-FS2016`, `RestrictedKrbHost/Legacy-FS2016`). Ensure **`Prevent computer from accidental deletion`** is unchecked on `Legacy-FS2016`'s AD computer object before clicking Cutover, and never attempt SMS cutover on a Domain Controller or active PKI CA!
>   * **Cached Client Kerberos Service Ticket (`cifs/Legacy-FS2016`)**: Clients that accessed `\\Legacy-FS2016\Deeds` five minutes *before* cutover still hold a cached Kerberos service ticket encrypted with the old server's AES secret! Once purged (or after ticket expiry), they request a fresh ticket from `VC-DC01` pointing cleanly to `VC-FS01$`!
> * **🖥️ Desktop GUI Fix:** Open **`dsa.msc` → View → Advanced Features**, locate `Legacy-FS2016` under `OU=Servers`, open **Properties → Object**, and uncheck **Protect object from accidental deletion** prior to cutover; re-check it on `VC-FS01` afterward!
> * **🌐 WAC Web Fix:** Inside **Storage Migration Service → `Job-Boobie-LegacyFS2016`**, click **Download error log (`.csv`)** to view exact per-step validation/cutover telemetry, fix the AD object lock in WAC **Active Directory**, and click **Retry cutover**.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # 1. Unlock accidental deletion protection on Legacy-FS2016 prior to SMS identity cutover
>   Set-ADObject -Identity (Get-ADComputer 'Legacy-FS2016').DistinguishedName -ProtectedFromAccidentalDeletion $false
>
>   # 2. Flush stale pre-cutover Kerberos service tickets & DNS cache on client workstations
>   klist purge
>   Clear-DnsClientCache
>   ```

---

## 14.3 Active Directory Disaster Recovery: AD Recycle Bin vs. Authoritative `ntdsutil` Restore

At 02:10 AM, a rogue cleanup script accidentally nukes **`OU=OnlyRaw_Records,OU=ViceCity,DC=ad,DC=leonida,DC=vc`** along with Dre'Quan Priest (`d.priest`), `OU=Artists_Media`, `baeluxe`, and `roxy`! Every Senior Windows Server 2025 Architect must master **all three AD DS recovery mechanisms** and know exactly which weapon fits the crisis:

| Crisis Scenario | Correct Recovery Weapon | Downtime? | Why This Method Wins |
| :--- | :--- | :---: | :--- |
| **Accidental user, group, or entire OU deletion** (`< 180` days ago) | **1. Online AD Recycle Bin (`Restore-ADObject`)** | **Zero (`0s`)** | Preserves SIDs, passwords, ACLs, and forward/backlink group memberships (`memberOf`) live online! |
| **Single DC (`VC-DC01`) OS/disk corrupted, partner `VC-DC02-CORE` has good AD data** | **2. Non-Authoritative DSRM Restore** *(or fresh DC promotion)* | Local DC only | Restores `wbadmin` System State, then lets `VC-DC02-CORE` replicate healthy delta changes *inbound*. |
| **Mass attribute corruption across 5,000 live users OR objects purged past Recycle Bin** | **3. Authoritative DSRM Restore (`ntdsutil`)** | **1 DC enters DSRM** | Bumps restored object attribute **Version Numbers by `+100,000/day`** so `VC-DC01` forces good state *outbound* to all other DCs! |

### 🔧 Hands-On Lab: Hierarchical Recycle Bin Recovery & DSRM Authoritative Restore

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Online Recovery via ADAC Deleted Objects (`dsac.exe`)**:
   * Open **Active Directory Administrative Center (`dsac.exe`)** → select **`ad (local)`** → double-click **`Deleted Objects`**.
   * **Golden Rule of Subtree Restoration:** Always restore from the **top parent container downward** (`OU=OnlyRaw_Records` → `OU=Artists_Media` → child users `d.priest`, `baeluxe`, `roxy`)!
   * Right-click **`OnlyRaw_Records` → Restore**, then right-click **`Artists_Media` → Restore**, then multi-select **`d.priest`**, **`baeluxe`**, and **`roxy` → Restore**. Within seconds, Dre'Quan and Real Dimez are back online with all `GG_Media_Creators` memberships intact!
2. **Offline DSRM Boot & System State Preparation (`wbadmin.msc` & `msconfig.exe`)**:
   * Ensure a current System State backup exists via **Windows Server Backup (`wbadmin.msc`) → Backup Once → Custom → Add Items → System state**.
   * When an offline **Authoritative Restore** is required on `VC-DC01`:
     * Run `msconfig.exe` → **Boot** tab → check **Safe boot → Active Directory repair** → click **OK** and **Restart**.
     * Log into the local `VC-DC01` Hyper-V console as **`.\Administrator`** (forcing local SAM DSRM authentication, *not* `LEONIDA\Administrator`!) using your DSRM password, execute the `wbadmin` + `ntdsutil` restore from Mode C, then uncheck **Safe boot** in `msconfig.exe` and reboot normally!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> ⚠️ **Honest WAC Engineering Note:** While `VC-DC01` is booted into offline **Directory Services Restore Mode (DSRM)**, `NTDS` and domain Kerberos authentication are intentionally stopped, so `ntdsutil` must be executed from the Hyper-V local VM console (or local credentials). Use WAC v2 to verify online AD object recovery, trigger pre-maintenance System State backups, and audit **Event ID `1109`** post-recovery!

1. **Verify Restored Accounts & Group Memberships in WAC**:
   * Open `https://vc-wac01.ad.leonida.vc` → **`VC-DC01.ad.leonida.vc`** → **Active Directory**.
   * Search for **`d.priest`**, **`baeluxe`**, and **`roxy`** to confirm **Account status: `Enabled`** and intact `GG_Media_Creators` group links.
2. **Audit DSRM / Authoritative Restore Telemetry**:
   * Open **Events → Directory Service** on `VC-DC01` and filter for **`Event ID 1109`** (*Active Directory has been restored from backup media...*) and **`Event ID 1115`** (*Authoritative restore completed successfully*).

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# METHOD A: Zero-Downtime Hierarchical Subtree Restore via AD Recycle Bin
# =====================================================================
# Even if an entire nested OU tree was deleted, sort by DN hierarchy depth (LastKnownParent / canonical depth)
# so parent OUs are restored BEFORE child OUs and leaf user accounts!
$DeletedTree = Get-ADObject -Filter 'isDeleted -eq $true -and Name -notlike "*DEL:*0ACNF*"' `
    -IncludeDeletedObjects -Properties LastKnownParent, Deleted |
    Where-Object { $_.DistinguishedName -match 'OnlyRaw_Records|Artists_Media|d\.priest|baeluxe|roxy' }

# Restore OUs first (shortest original parent path first), then user/group leaf objects:
$DeletedTree | Sort-Object { ($_.LastKnownParent -split ',').Count } | ForEach-Object {
    Write-Host "Restoring: $($_.Name) -> $($_.LastKnownParent)" -ForegroundColor Cyan
    Restore-ADObject -Identity $_.ObjectGUID
}

# =====================================================================
# METHOD B: Taking an Online AD System State Backup + Offline DSRM Authoritative Restore
# =====================================================================
# 1. Capture a fresh AD System State backup onto dedicated volume E: (while AD is healthy)
wbadmin.exe start systemstatebackup -backupTarget:E: -quiet

# 2. Boot VC-DC01 into DSRM via BCD (run ONLY when practicing full DSRM recovery!)
# bcdedit.exe /set "{current}" safeboot dsrepair
# Restart-Computer -Force

# 3. Inside DSRM console (logged in as .\Administrator):
#    a) Find backup version identifier & run non-authoritative System State recovery first:
#       wbadmin get versions
#       wbadmin start systemstaterecovery -version:12/11/2026-02:00 -quiet
#    b) BEFORE rebooting into normal mode, mark the subtree Authoritative (+100,000 Version bump):
#       ntdsutil "activate instance ntds" "authoritative restore" "restore subtree ""OU=OnlyRaw_Records,OU=ViceCity,DC=ad,DC=leonida,DC=vc""" quit quit
#    c) Clear DSRM safeboot flag, reboot normally, then import any generated backlink .ldf file!
#       bcdedit.exe /deletevalue "{current}" safeboot
#       Restart-Computer -Force
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐⭐)

> 🚨 **Incident Report:** Jason booted `VC-DC01` into DSRM to perform an authoritative restore—only to discover nobody documented the **DSRM password** set six months ago during forest promotion! Or worse, a junior admin ran `wbadmin start systemstaterecovery` and rebooted immediately *without* running `ntdsutil authoritative restore`, and `VC-DC02-CORE` immediately wiped the restored OU again!
>
> * **🔎 Event IDs to Hunt (`Directory Service` Log):**
>   * **`Event ID 1109` vs `1115`**: If you see `1109` (System State restored) *without* `1115` (Objects marked authoritative), you performed a **Non-Authoritative Restore**, so `VC-DC02-CORE`'s higher USN tombstones legitimately overwrote `VC-DC01`! You must run `ntdsutil -> authoritative restore` *after* `wbadmin start systemstaterecovery` and *before* booting out of DSRM!
>   * **`Event ID 2095` / `2103`** (*USN Rollback Detected!*): Triggered if someone rolled a DC back using an old Hyper-V VHDX file copy instead of `wbadmin` or a VM-GenerationID-aware hypervisor checkpoint! Netlogon immediately quarantines the DC (`PAUSED`) to save the forest from corruption.
> * **Resetting a Forgotten DSRM Password:** You can **never** reset a DSRM password from *inside* DSRM if locked out, so proactively synchronize or reset it *while `VC-DC01` is online in normal mode* using `ntdsutil`!
> * **🖥️ Desktop GUI Fix:** While `VC-DC01` is running normally, open an elevated Command Prompt (`cmd.exe`) and reset the DSRM password (and store it inside your Tier-0 physical safe!). If a DC hit Event `2095` USN Rollback, forcibly demote it, run metadata cleanup in **AD Sites and Services / ADUC**, and promote it fresh!
> * **🌐 WAC Web Fix:** Check `VC-DC01` → **Events → Directory Service** for `1115` confirmation and run `repadmin /replsummary` in WAC **PowerShell** after exiting DSRM.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # Reset VC-DC01's local DSRM password ONLINE while AD DS is running normally ("null" = local server)
>   # Run interactively in an elevated console on VC-DC01:
>   # ntdsutil -> set dsrm password -> reset password on server null -> (enter new strong passphrase) -> q -> q
>
>   # Verify clean multi-DC replication convergence after exiting DSRM
>   repadmin.exe /syncall /AdeP
>   repadmin.exe /replsummary
>   ```

---

## 14.4 Upgrading the Forest to Windows Server 2025 & Enabling 32 KB Active Directory Database Pages

For **25 years** (Windows 2000 Server through Windows Server 2022), Active Directory's Extensible Storage Engine (`ESE` / `ntds.dit`) was constrained by an **8 KB database page size**. Because non-linked multi-valued attributes had to fit inside a single ESE record header, large enterprises constantly hit ugly `ERROR_DS_ADMIN_LIMIT_EXCEEDED` walls (~1,200–1,300 values max on attributes like `userCertificate`, `proxyAddresses`, or giant security descriptors).

**Windows Server 2025 delivers the biggest `ntds.dit` architectural leap since Windows 2000: the 32 KB Database Page Size!**
* Every **newly promoted** Windows Server 2025 Domain Controller formats its local `ntds.dit` with **32 KB pages (`cbPage: 32768`)** out of the box—running in **8 KB compatibility simulation mode** so it replicates seamlessly with older WS 2016/2019/2022 DCs during rolling migrations.
* Once **100% of Domain Controllers** across the forest (`VC-DC01`, `VC-DC02-CORE`, `KEYS-RODC01`) are running Windows Server 2025 with 32 KB local databases and you raise the **Domain & Forest Functional Levels to `Windows Server 2025`**, you flip the forest-wide optional switch: **`Database 32k pages feature`**—instantly expanding multi-valued record capacity to **3,200+ values**!

> ⚠️ **Irreversible One-Way Milestone:** Just like enabling the AD Recycle Bin, raising the Forest Functional Level to `Windows2025Forest` and enabling **`Database 32k pages feature`** is **permanent and irreversible** (and blocks promoting any down-level WS 2022 or older DC into `ad.leonida.vc` forever). Always capture a verified `wbadmin` System State backup first!

### 🔧 Hands-On Lab: Raising FFL to WS 2025 & Unlocking 32 KB AD Pages

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Confirm Every DC Runs Windows Server 2025 (`dsa.msc`)**:
   * Open **Active Directory Users and Computers (`dsa.msc`)** → click the **`Domain Controllers`** container and verify **`VC-DC01`**, **`VC-DC02-CORE`**, and **`KEYS-RODC01`** all display **Operating System: `Windows Server 2025`** (zero legacy 2016/2019/2022 DCs remaining!).
2. **Raise Domain & Forest Functional Levels to Windows Server 2025 (`dsac.exe`)**:
   * Open **Active Directory Administrative Center (`dsac.exe`)** as `LEONIDA\adm-lucia` (Enterprise Admin).
   * Right-click **`ad (local)`** → **Raise the domain functional level...** → select **`Windows Server 2025`** → click **OK**.
   * Right-click **`ad (local)`** again → **Raise the forest functional level...** → select **`Windows Server 2025`** → click **OK**.
3. **Verify 32 KB Optional Feature Activation in ADSI Edit (`adsiedit.msc`)**:
   * After enabling the 32k Optional Feature (via PowerShell/LDP), open **`adsiedit.msc` → Connect to: `Configuration`** → expand `CN=Configuration,DC=ad,DC=leonida,DC=vc → CN=Services → CN=Windows NT → CN=Directory Service → CN=Optional Features`.
   * Open **Properties** on **`CN=Database 32k pages feature`** and confirm **`msDS-EnabledFeatureBL`** lists your forest configuration & domain partition DNs!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> ⚠️ **Honest WAC Engineering Note:** Raising Forest Functional Levels and toggling forest-wide AD Optional Features (`Enable-ADOptionalFeature`) are not exposed as buttons in WAC's Active Directory UI extension. Use WAC's fleet **Overview** to confirm all DCs run Build `26100+` and WAC's **PowerShell** blade on `VC-DC01` to enable and verify 32 KB pages!

1. **Verify Fleet OS Build Parity in WAC**:
   * On `https://vc-wac01.ad.leonida.vc`, confirm **`VC-DC01`**, **`VC-DC02-CORE`**, and **`KEYS-RODC01`** report **Windows Server 2025 (Build 26100+)** and healthy uptime.
2. **Execute & Audit 32 KB Enablement from Browser**:
   * Open **`VC-DC01.ad.leonida.vc` → PowerShell** in WAC (signed in as `adm-lucia`) and run the Mode C commands below.
   * Switch to **`VC-DC01.ad.leonida.vc` → Events → Directory Service** to verify clean optional feature activation across all naming contexts!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Pre-Flight Audit: Confirm EVERY DC in ad.leonida.vc runs Windows Server 2025 (OS Version 10.0 (26100)+)
Get-ADDomainController -Filter * |
    Select-Object Name, Site, OperatingSystem, OperatingSystemVersion, IsReadOnly |
    Format-Table -AutoSize

# 2. Raise Domain Functional Level & Forest Functional Level to Windows Server 2025 (run as adm-lucia)
Set-ADDomainMode -Identity 'ad.leonida.vc' -DomainMode Windows2025Domain -Confirm:$false
Set-ADForestMode -Identity 'ad.leonida.vc' -ForestMode Windows2025Forest -Confirm:$false

# Force immediate convergence to VC-DC02-CORE & KEYS-RODC01 before unlocking 32k pages!
repadmin.exe /syncall /AdeP

# 3. Unlock the Windows Server 2025 32 KB Active Directory Database Page Size across the entire forest!
Enable-ADOptionalFeature -Identity 'Database 32k pages feature' `
    -Scope ForestOrConfigurationSet `
    -Target 'ad.leonida.vc' `
    -Confirm:$false

# 4. Verify EnabledScopes confirms both Configuration & Forest partitions are live on 32 KB pages!
Get-ADOptionalFeature -Filter 'Name -like "*32k*"' |
    Select-Object Name, FeatureGUID, RequiredForestMode, EnabledScopes |
    Format-List
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐⭐)

> 🚨 **Incident Report:** Every DC in `ad.leonida.vc` is running Windows Server 2025 and `ForestMode` is `Windows2025Forest`, yet `Enable-ADOptionalFeature 'Database 32k pages feature'` throws **`Enable-ADOptionalFeature : The server is unwilling to perform / A device attached to the system is not functioning`**!
>
> * **🔎 Root Cause & Event IDs to Hunt (`Directory Service` Log):**
>   * **`Event ID 2908` / `2909` / `1645`**: **In-Place OS Upgrade Trap!** When you promote a *brand-new* Windows Server 2025 DC, `dcpromo`/`Install-ADDSDomainController` creates a new `ntds.dit` with **32 KB pages (`32768` bytes)**. However, if you **in-place upgraded** an existing Windows Server 2022 DC (`setup.exe` upgrade) to Windows Server 2025, its existing `C:\Windows\NTDS\ntds.dit` file on disk **remains formatted with 8 KB pages (`8192` bytes)**!
>   * Active Directory **refuses** to enable `Database 32k pages feature` forest-wide if even *one* DC (including an RODC!) still hosts an 8 KB-formatted `ntds.dit`!
> * **🖥️ Desktop GUI Fix:** Open `ldp.exe` or `adsiedit.msc` (`CN=NTDS Settings` under each server in `CN=Sites,CN=Configuration`) to spot which DC still reports an 8 KB database format. To convert an 8 KB in-place upgraded DC cleanly with **zero forest downtime**: promote a fresh WS 2025 replica DC (which automatically gets a 32 KB `ntds.dit`), transfer any FSMO roles (`Move-ADDirectoryServerOperationMasterRole`), and demote (`Uninstall-ADDSDomainController`) the old 8 KB upgraded DC (or rebuild its DB offline from a 32 KB IFM media backup)!
> * **🌐 WAC Web Fix:** Check **Events → Directory Service** across all DCs in WAC to identify the specific DC blocking 32k enablement, and verify `repadmin /replsummary` shows `0` replication failures to `KEYS-RODC01`.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # Audit every DC's NTDS Settings object (or inspect offline ntds.dit header during DSRM/IFM maintenance)
>   Get-ADObject -SearchBase (Get-ADRootDSE).configurationNamingContext `
>       -LDAPFilter '(objectClass=nTDSSettings)' -Properties * |
>       Select-Object @{N='DC';E={($_.DistinguishedName -split ',')[1]}}, DistinguishedName
>
>   # Offline / IFM Header Verification command (only works on an unmounted / backup copy of ntds.dit!):
>   # esentutl.exe /mh "E:\WindowsImageBackup\ntds_copy.dit" | Select-String "Page Size|cbPage"
>   ```

---

## ✅ Mission 14 Readiness Checklist

You have fortified *The Leonida Syndicate*'s continuity and modernized its directory core. Before entering the final **Mission 15 Expert Diagnostics & Capstone Chaos Heist**, confirm:

- [x] **Site-to-Site & Cloud DR**: `VC-WEB01` replicating asynchronously every 30 seconds via **Hyper-V Replica** to `PG-HV01` (with isolated **Test Failover** verified) and cloud vaulting ready via **ASR / Azure Backup**.
- [x] **Zero-Downtime Legacy File Cutover**: **Storage Migration Service (SMS)** in WAC v2 inventoried, transferred, and seamlessly cut over legacy shares and identity onto `VC-FS01`.
- [x] **AD DS Multi-Tier Recovery**: Practiced both zero-downtime parent-first **AD Recycle Bin** subtree restoration and offline DSRM **`ntdsutil` Authoritative Restore** (`+100,000` version bump).
- [x] **WS 2025 32 KB AD Database**: Forest raised to `Windows2025Forest` and **`Database 32k pages feature`** active across `ad.leonida.vc`.

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../13-hybrid-cloud-azure-arc-hotpatching/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../15-capstone-heist-expert-troubleshooting/README.md)
