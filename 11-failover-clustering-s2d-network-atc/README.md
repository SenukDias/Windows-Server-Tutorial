---
title: "Mission 11: Failover Clustering, S2D, Network ATC & GPU-P"
nav_order: 13
---

![Mission 11 Banner](../images/chapters/ch11-banner.svg)

# ⚡ Mission 11: Failover Clustering, S2D, Network ATC & GPU-P

> **🌴 LEONIDA SYNDICATE BRIEFING — OPERATION TITAN HARBOR**
> - **Mission Handlers**: **Lucia Caminos** (*Lead Infrastructure Architect — Port Gellhorn Datacenter*), **Jason Duval** (*Grassrivers Off-Grid Edge Lead*), & **Raul Bautista** (*Workgroup Cluster PKI Advisor*)
> - **Difficulty Tier**: 🔴 **Tier 3 — Kingpin of Leonida (Expert)** | **Wanted Risk**: `★★★★☆`
> - **Estimated Time**: 120–150 Minutes
> - **Lab Targets**:
>   - `PG-HV01` (`10.60.30.11`) & `PG-HV02` (`10.60.30.12`) → **`PG-CLUST01.ad.leonida.vc`** (`10.60.30.50` VIP — Hyperconverged S2D + Network ATC + GPU-P Cluster in `PortGellhorn`)
>   - `GR-EDGE01` (`10.60.40.11`) & `GR-EDGE02` (`10.60.40.12`) → **`GR-EDGE-CLUST`** (Off-Grid **WS 2025 AD-Less Hyper-V Workgroup Cluster** in `Grassrivers-Edge` using PKI Certificates!)
>   - `VC-FS01` (`10.60.10.20`) — Quorum File Share Witness (`\\VC-FS01.ad.leonida.vc\PGQuorumWitness$`) *or* Azure Storage Cloud Witness
> - **Official Microsoft Learn Authorities**:
>   - 📘 [Failover Clustering in Windows Server](https://learn.microsoft.com/en-us/windows-server/failover-clustering/failover-clustering-overview)
>   - 📘 [Workgroup Clusters & Certificate-Based Live Migration in Windows Server 2025](https://learn.microsoft.com/en-us/windows-server/failover-clustering/deploy-workgroup-cluster)
>   - 📘 [Storage Spaces Direct (S2D) Overview](https://learn.microsoft.com/en-us/windows-server/storage/storage-spaces/storage-spaces-direct-overview)
>   - 📘 [Deploy Host Networking with Network ATC](https://learn.microsoft.com/en-us/windows-server/networking/network-atc/network-atc)
>   - 📘 [What's New in Windows Server 2025 — Hyper-V GPU-P & Dynamic Processor Compatibility](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-in-windows-server-2025)

> *"Welcome to the Kingpin tier. At our Port Gellhorn shipping terminal, a single dead hypervisor cannot drop container tracking or studio rendering for even ten seconds—and out in the Grassrivers swamps, our edge servers don't even have a Domain Controller to lean on. Build `PG-CLUST01` with hyperconverged Storage Spaces Direct, automate its fabric with Network ATC, partition GPUs with Live Migration, and stand up a certificate-authenticated AD-less Hyper-V cluster in the swamps."*
> — **Lucia Caminos**, *Port Gellhorn Datacenter Architecture Briefing*

---

## 🏗️ Architectural Blueprint: Hyperconverged Core & Off-Grid Workgroup Clusters

In **Mission 11**, you deploy **two distinct Windows Server 2025 high-availability cluster architectures**:
1. **`PG-CLUST01` (`PortGellhorn` — `10.60.30.0/24`)**: A domain-joined, 2-node Hyperconverged Infrastructure (HCI) cluster combining **Network ATC** declarative fabrics, **Storage Spaces Direct (S2D)** ReFS Cluster Shared Volumes, **Dynamic Processor Compatibility**, and **GPU Partitioning (GPU-P)** with zero-downtime Live Migration.
2. **`GR-EDGE-CLUST` (`Grassrivers-Edge` — `10.60.40.0/24`)**: A **Windows Server 2025 AD-Less Workgroup Hyper-V Cluster** authenticated entirely via X.509 PKI certificates—eliminating Active Directory dependency at hostile remote edge sites!

```mermaid
flowchart TB
    subgraph PG["🏗️ Site: PortGellhorn HCI Datacenter (PG-CLUST01 • VIP 10.60.30.50)"]
        direction LR
        HV1["PG-HV01 (10.60.30.11)\nWS 2025 Datacenter Core\n4x NVMe/SSD + Partitionable GPU"]
        HV2["PG-HV02 (10.60.30.12)\nWS 2025 Datacenter Core\n4x NVMe/SSD + Partitionable GPU"]
        ATC["Network ATC Intents\nCompute_Mgmt (SET) + Storage_SMB (RDMA)"]
        CSV["S2D Cluster Shared Volume\nC:\\ClusterStorage\\CSV-Workloads01\nReFS Mirror + Storage QoS"]
        HV1 <==>|"Live Migration + GPU-P\n& Dynamic CPU Compat"| HV2
        HV1 --- ATC
        HV2 --- ATC
        HV1 === CSV
        HV2 === CSV
    end

    subgraph WITNESS["⚖️ Split-Brain Quorum Tie-Breaker"]
        QUORUM["Cloud Witness (Azure Blob HTTPS)\nor File Share (\\\\VC-FS01\\PGQuorumWitness$)\nDynamic Quorum + Dynamic Witness"]
    end

    subgraph GR["🐊 Site: Grassrivers-Edge Off-Grid (10.60.40.0/24 — Zero AD!)"]
        EDGE1["GR-EDGE01 (10.60.40.11)\nPKI Cert: gr-edge01.edge.leonida.vc"]
        EDGE2["GR-EDGE02 (10.60.40.12)\nPKI Cert: gr-edge02.edge.leonida.vc"]
        EDGE1 <==>|"WS 2025 Certificate-Backed\nAD-Less Hyper-V Live Migration"| EDGE2
    end

    PG -.->|"Tie-Breaker Vote"| WITNESS
```

> 💡 **Running Nested Hyper-V on a Single Lab PC?**
> You can test `PG-CLUST01` and S2D inside two 4 GB RAM Nested VMs (`PG-HV01` and `PG-HV02`)! On your physical host, enable nested virtualization (`Set-VMProcessor -VMName 'PG-HV01','PG-HV02' -ExposeVirtualizationExtensions $true`), enable MAC Address Spoofing (`Set-VMNetworkAdapter -VMName 'PG-HV01','PG-HV02' -MacAddressSpoofing On`), and attach **four blank `20 GB` dynamic VHDXs** to each VM's SCSI controller (`New-VHD` + `Add-VMHardDiskDrive`) to serve as your raw S2D NVMe/SSD drives!

---

## 11.1 Windows Server Failover Clustering (`PG-CLUST01`), Quorum & Live Migration

A 2-node cluster faces a classic distributed-systems math problem: if `PG-HV01` loses network link to `PG-HV02`, each surviving node holds `1 / 2` votes (50%—not a majority!). Without a tie-breaking **Quorum Witness**, both nodes could fence themselves offline—or worse, suffer **Split-Brain** corruption.

Windows Server 2025 combines **Dynamic Quorum** (automatically recalculating required votes as nodes leave gracefully) with **Dynamic Witness** (toggling the Witness vote `1` or `0` dynamically so the total active votes is *always an odd number*!):

| Witness Type | Architecture | Best Used When... |
| :--- | :--- | :--- |
| **☁️ Cloud Witness** | Stores a tiny ~1 KB arbitration blob in an Azure Storage Account over `HTTPS (443)` | **Multi-site or 2-node clusters** with internet access—zero extra Windows Server VM license or patching needed! |
| **📁 File Share Witness** | SMB share on an independent 3rd server (`\\VC-FS01.ad.leonida.vc\PGQuorumWitness$`) | **Air-gapped on-premises labs** where `VC-FS01` already runs in another fault domain (`ViceCity-HQ`). |
| **💾 Disk / USB Witness** | Dedicated tiny (< 1 GB) shared SAN LUN (not supported on S2D!) or router USB share | Traditional Fibre Channel / iSCSI SAN clusters (`GR-EDGE` local SMB USB). |

### Hands-On Execution: Validating `PG-HV01`/`PG-HV02`, Building `PG-CLUST01`, Quorum & Live Migration

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI — Failover Cluster Manager Validation, S2D & Live Migration](../images/screenshots/ch11/desktop.svg)

1. **Run the Official Cluster Validation Wizard (`cluadmin.msc`)**:
   - After installing the **Failover Clustering** and **Hyper-V** roles on `PG-HV01` and `PG-HV02` (Mode C or Server Manager), open **Failover Cluster Manager (`cluadmin.msc`)** on `VC-PAW01` (RSAT) as `LEONIDA\adm-lucia`.
   - Click **Validate Configuration...** → Add **`pg-hv01.ad.leonida.vc`** and **`pg-hv02.ad.leonida.vc`** → **Next**.
   - Select **Run all tests (recommended)** → **Next** → **Next**.
   - Review the HTML **Failover Cluster Validation Report** (`C:\Windows\Cluster\Reports\...htm`)—in real Microsoft Premier Support engagements, a passing validation report is mandatory for production SLA support!
2. **Create `PG-CLUST01` & Configure Quorum Witness**:
   - Check **Create the cluster now using the validated nodes...** → **Finish**:
     - **Cluster Name**: **`PG-CLUST01`** | **Address**: **`10.60.30.50`**.
     - **Uncheck** *Add all eligible storage to the cluster* (so we can initialize Storage Spaces Direct cleanly in Sub-Module 11.3!) → **Next** → **Finish**.
   - Right-click **`PG-CLUST01.ad.leonida.vc`** → **More Actions** → **Configure Cluster Quorum Settings...**:
     - Select **Select the quorum witness** → Choose **Configure a file share witness** (`\\VC-FS01.ad.leonida.vc\PGQuorumWitness$`) *or* **Configure a cloud witness** (Azure Storage Account Name + Key) → **Finish**.
3. **Configure Kerberos Live Migration & Test Zero-Downtime Move**:
   - On `VC-DC01`, open **`dsa.msc`** → Locate **`PG-HV01`** and **`PG-HV02`** → **Properties** → **Delegation** tab → Select **Trust this computer for delegation to specified services only** → **Use Kerberos only** → Add **`cifs`** and **`Microsoft Virtual System Migration Service`** targeting the partner node!
   - In **`cluadmin.msc`** → **`PG-CLUST01`** → **Roles** → Right-click a clustered VM → **Move** → **Live Migration** → **Select Node** (`PG-HV02`) → Watch continuous `ping -t` to the guest VM drop **0 packets** as memory pages stream across the wire!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web — Cluster Manager S2D Drives, Volumes, Network ATC & IOPS](../images/screenshots/ch11/wac.svg)

1. Browse to **`https://vc-wac01.ad.leonida.vc`** → Click **+ Add** on the All Connections home screen → Select **Windows Server Cluster** → **Create new**:
   - **Cluster type**: **All servers are in one site** → Select **Hyper-V VMs and Storage (Converged / Hyperconverged)**.
   - Follow WAC's guided **Cluster Creation Wizard**: enter `pg-hv01.ad.leonida.vc` and `pg-hv02.ad.leonida.vc`, let WAC automatically install missing roles (`Hyper-V`, `Failover-Clustering`, `Data-Center-Bridging`), run `Test-Cluster` in-browser, and create **`PG-CLUST01`** (`10.60.30.50`)!
2. Connect to **`pg-clust01.ad.leonida.vc`** in WAC **Cluster Manager**:
   - Click **Settings** (bottom left) → **Witness** → Select **File share witness** (`\\VC-FS01.ad.leonida.vc\PGQuorumWitness$`) or **Cloud witness** → **Save**.
   - Click **Virtual machines** → Select any clustered VM → **Manage** → **Move** → Select destination node `PG-HV02` to execute a browser-driven Live Migration!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI — WS 2025 Network ATC, S2D & Certificate Workgroup Cluster](../images/screenshots/ch11/cli.svg)

```powershell
# =====================================================================
# 1. INSTALL ROLES ON PG-HV01 & PG-HV02 (SERVER CORE NODES)
# =====================================================================
$PgNodes = 'PG-HV01.ad.leonida.vc','PG-HV02.ad.leonida.vc'
Invoke-Command -ComputerName $PgNodes -ScriptBlock {
    Install-WindowsFeature -Name Hyper-V, Failover-Clustering, Data-Center-Bridging, FS-FileServer `
        -IncludeAllSubFeature -IncludeManagementTools
}
Restart-Computer -ComputerName $PgNodes -Wait -For PowerShell -Force

# =====================================================================
# 2. PREPARE QUORUM WITNESS SHARE ON VC-FS01 & VALIDATE CLUSTER
# =====================================================================
Invoke-Command -ComputerName 'VC-FS01.ad.leonida.vc' -ScriptBlock {
    New-Item -Path 'C:\PGQuorumWitness' -ItemType Directory -Force | Out-Null
    New-SmbShare -Name 'PGQuorumWitness$' -Path 'C:\PGQuorumWitness' `
        -FullAccess 'LEONIDA\Domain Admins','LEONIDA\PG-HV01$','LEONIDA\PG-HV02$' -ErrorAction SilentlyContinue
}

Test-Cluster -Node $PgNodes -ReportName 'C:\Temp\PG-CLUST01-Validation'

# Create Cluster WITH -NoStorage so S2D can claim raw disks in Sub-Module 11.3!
New-Cluster -Name 'PG-CLUST01' -Node $PgNodes -StaticAddress '10.60.30.50' -NoStorage

# Grant PG-CLUST01$ CNO permission to the File Share Witness & bind Quorum
Invoke-Command -ComputerName 'VC-FS01.ad.leonida.vc' -ScriptBlock {
    Grant-SmbShareAccess -Name 'PGQuorumWitness$' -AccountName 'LEONIDA\PG-CLUST01$' -AccessRight Full -Force
    icacls 'C:\PGQuorumWitness' /grant 'LEONIDA\PG-CLUST01$:(OI)(CI)F'
}
Set-ClusterQuorum -Cluster 'PG-CLUST01' -FileShareWitness '\\vc-fs01.ad.leonida.vc\PGQuorumWitness$'
# (Alternative Azure Cloud Witness: Set-ClusterQuorum -CloudWitness -AccountName 'stleonidaquorum' -AccessKey $AzKey)

# =====================================================================
# 3. ENABLE KERBEROS CONSTRAINED DELEGATION FOR LIVE MIGRATION
# =====================================================================
Invoke-Command -ComputerName 'VC-DC01.ad.leonida.vc' -ScriptBlock {
    foreach ($Pair in @(@('PG-HV01','PG-HV02'), @('PG-HV02','PG-HV01'))) {
        $Src = $Pair[0]; $Dst = $Pair[1]
        Set-ADComputer -Identity $Src -Add @{
            'msDS-AllowedToDelegateTo' = @(
                "Microsoft Virtual System Migration Service/$Dst",
                "Microsoft Virtual System Migration Service/$Dst.ad.leonida.vc",
                "cifs/$Dst", "cifs/$Dst.ad.leonida.vc"
            )
        }
    }
}
Invoke-Command -ComputerName $PgNodes -ScriptBlock {
    Set-VMHost -VirtualMachineMigrationAuthenticationType Kerberos -VirtualMachineMigrationPerformanceOption Compression
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> **🚨 DISPATCH ALERT: `New-Cluster` Fails CNO Creation (`Event ID 1194`) or Total Quorum Loss (`Event ID 1135` / `1177`)**
> - **Symptom**:
>   1. `New-Cluster` aborts mid-creation with **`An error occurred while creating the cluster and the nodes will be cleaned up`** — logging **FailoverClustering Event ID `1193` / `1194`** (*`Failed to create Computer Name Object PG-CLUST01 in OU`* — `0x80070005 Access Denied`).
>   2. During a site power outage where both `PG-HV02` and the `VC-FS01` Witness are unreachable simultaneously, `PG-HV01`'s `ClusSvc` shuts down with **Event ID `1135`** (*Node removed from active membership*) and **Event ID `1177`** (*The Cluster service is shutting down because quorum was lost*).
> - **Root Cause**:
>   1. If `PG-HV01$` and `PG-HV02$` sit in a custom hardened OU (`OU=Servers`) where the deploying user lacks `Create Computer objects` permissions—or if `PG-CLUST01` was pre-staged in AD without granting the cluster admin / nodes `Full Control` over the disabled CNO—AD blocks CNO creation!
>   2. Event `1177` is **protective fencing** against split-brain when votes drop below 50%. To bring the sole surviving node up in a disaster, you must force-start `ClusSvc` without quorum!
> - **🖥️ Desktop GUI Fix**: For Event `1194`, pre-stage a **disabled** Computer object `PG-CLUST01` in **`dsa.msc`** (*View → Advanced Features*), open **Security**, and grant the deploying admin **`Full Control`**. For Event `1177`, open **`cluadmin.msc`** → Right-click the offline cluster → **Force Cluster Start**.
> - **🌐 WAC v2 Web Fix**: Connect directly to surviving node **`pg-hv01.ad.leonida.vc`** → **Events** → `System` / `Microsoft-Windows-FailoverClustering/Operational` (**Event IDs `1135`, `1177`**), then run emergency quorum recovery in the **PowerShell** blade.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Emergency Disaster Recovery: Force-start surviving node PG-HV01 when Quorum Witness + Partner are dead!
>   Invoke-Command -ComputerName 'PG-HV01.ad.leonida.vc' -ScriptBlock {
>       Stop-Service -Name ClusSvc -Force -ErrorAction SilentlyContinue
>       Start-ClusterNode -Name 'PG-HV01' -FixQuorum
>       (Get-ClusterNode -Name 'PG-HV01').NodeWeight = 1
>   }
>   ```

---

## 11.2 WS 2025 Flagship: AD-Less Hyper-V Workgroup Clusters (`GR-EDGE01/02`) with PKI Certificates

Deep in the **Grassrivers (`10.60.40.0/24`)**, Jason Duval maintains two ruggedized off-grid servers (`GR-EDGE01` at `10.60.40.11` and `GR-EDGE02` at `10.60.40.12`). There is **no Domain Controller** on site and no permanent VPN back to Vice City.

In previous Windows Server releases, AD-less workgroup clusters could **not** perform Hyper-V VM Live Migration because Live Migration depended strictly on Active Directory Kerberos tickets. **Windows Server 2025 eliminates this barrier** by introducing **PKI Certificate-Authenticated Workgroup Failover Clusters with Full Hyper-V Live Migration**!

### Mandatory Certificate & DNS Requirements for WS 2025 Workgroup Clusters
1. **Shared Primary DNS Suffix**: Both non-domain nodes must share an identical Primary DNS Suffix (`edge.leonida.vc`) and resolve each other's FQDNs (`gr-edge01.edge.leonida.vc`, `gr-edge02.edge.leonida.vc`) via DNS or `C:\Windows\System32\drivers\etc\hosts`.
2. **PKI Certificate Specs**: Each node requires a certificate in `Cert:\LocalMachine\My` chained to a mutually trusted Root CA in `Cert:\LocalMachine\Root` (e.g., `Leonida Syndicate Root CA` from Mission 08!) with:
   - **Subject / DNS SAN** matching the node's exact FQDN (`CN=gr-edge01.edge.leonida.vc`).
   - **RSA 2048-bit+** exportable/KSP private key.
   - **Both EKUs**: **Server Authentication (`1.3.6.1.5.5.7.3.1`)** AND **Client Authentication (`1.3.6.1.5.5.7.3.2`)**!
3. **Matching Local Admin**: An identical local Administrator username & password on both nodes with `LocalAccountTokenFilterPolicy = 1` for initial cluster bootstrap.

### Hands-On Execution: Building the Grassrivers AD-Less Certificate Cluster (`GR-EDGE-CLUST`)

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Configure Primary DNS Suffix & Certificates on `GR-EDGE01` & `GR-EDGE02`**:
   - Run **`sysdm.cpl`** → **Change...** → **More...** → Set **Primary DNS suffix of this computer** to **`edge.leonida.vc`** (reboot when prompted).
   - Open **`certlm.msc`** on both nodes:
     - Import **`Leonida Syndicate Root CA.crt`** into **Trusted Root Certification Authorities** (and `VC-CA01` Issuing CA cert into **Intermediate Certification Authorities**).
     - Import each node's `.pfx` certificate (`gr-edge01.edge.leonida.vc.pfx` / `gr-edge02.edge.leonida.vc.pfx`) containing both **Server Auth + Client Auth** EKUs into **Personal → Certificates**.
2. **Manage the Workgroup Cluster Remotely**:
   - Note that the legacy `cluadmin.msc` wizard expects AD computer browsing during creation, so you trigger `New-Cluster -AdministrativeAccessPoint Dns` via PowerShell (Mode C), and then manage **`GR-EDGE-CLUST.edge.leonida.vc`** seamlessly via **Windows Admin Center v2** or `cluadmin.msc` (after adding `GR-EDGE01`/`02` to `TrustedHosts`)!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Once `GR-EDGE-CLUST` is created via Mode C, open **`https://vc-wac01.ad.leonida.vc`**.
2. Click **+ Add** → **Windows Server Cluster** → **Add** → Enter **`gr-edge01.edge.leonida.vc`** (or `GR-EDGE-CLUST.edge.leonida.vc`):
   - Choose **Use another account for this connection** → Supply the matching local Grassrivers administrator account (`.\LeonidaEdgeAdmin` + password).
3. WAC **Cluster Manager** discovers both `GR-EDGE01` and `GR-EDGE02`! Open **Virtual machines** inside `GR-EDGE-CLUST` to Live Migrate edge VMs across two non-domain-joined workgroup servers right from your browser!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# 1. RUN ON BOTH OFF-GRID WORKGROUP NODES (GR-EDGE01 & GR-EDGE02)
# =====================================================================
# Set Primary DNS Suffix & Hosts entries (zero AD / external DNS required!)
Set-DnsClientGlobalSetting -SuffixSearchList @('edge.leonida.vc')
Set-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Services\Tcpip\Parameters' -Name 'NV Domain' -Value 'edge.leonida.vc'

Add-Content -Path 'C:\Windows\System32\drivers\etc\hosts' -Value @"
10.60.40.11 gr-edge01.edge.leonida.vc gr-edge01
10.60.40.12 gr-edge02.edge.leonida.vc gr-edge02
10.60.40.50 gr-edge-clust.edge.leonida.vc gr-edge-clust
"@

# Enable UAC Remote Token Filtering for Workgroup Admin WinRM Bootstrap & TrustedHosts
New-ItemProperty -Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System' `
    -Name 'LocalAccountTokenFilterPolicy' -PropertyType DWord -Value 1 -Force | Out-Null
Set-Item WSMan:\localhost\Client\TrustedHosts -Value 'gr-edge01.edge.leonida.vc,gr-edge02.edge.leonida.vc,10.60.40.*' -Force

Install-WindowsFeature -Name Hyper-V, Failover-Clustering -IncludeManagementTools
# Reboot both nodes, then ensure each node has its PKI cert (Client+Server Auth EKU) in Cert:\LocalMachine\My!

# =====================================================================
# 2. CREATE WS 2025 CERTIFICATE-AUTHENTICATED AD-LESS HYPER-V CLUSTER!
# (Run from GR-EDGE01 after importing trusted Root CA + Node Certs on both hosts)
# =====================================================================
$EdgeNodes = 'gr-edge01.edge.leonida.vc','gr-edge02.edge.leonida.vc'
Test-Cluster -Node $EdgeNodes

New-Cluster -Name 'GR-EDGE-CLUST' `
    -Node $EdgeNodes `
    -StaticAddress '10.60.40.50' `
    -AdministrativeAccessPoint Dns

# Configure Certificate-Backed Live Migration on Both AD-Less Workgroup Nodes!
Set-VMHost -ComputerName $EdgeNodes -VirtualMachineMigrationAuthenticationType CredSSP
# (Note: WS 2025 Failover Clustering authenticates cluster intra-node transport & CSV/Live Migration over mutually trusted X.509 certificates!)

Get-Cluster -Name 'GR-EDGE-CLUST.edge.leonida.vc' | Get-ClusterNode | Select-Object Name, State
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> **🚨 DISPATCH ALERT: Workgroup `New-Cluster` Fails with `0x80070005` or Certificate Rejection (`Event ID 1570` / `1280`)**
> - **Symptom**: Running `New-Cluster -AdministrativeAccessPoint Dns` on `GR-EDGE01` fails with **`Access is denied`** or **`No valid cluster authentication certificate was found on node gr-edge02.edge.leonida.vc`** (**FailoverClustering Event ID `1570` / `1280`**).
> - **Root Cause**:
>   1. One node is using the built-in RID-500 `Administrator` while the other uses a custom local admin *without* `LocalAccountTokenFilterPolicy = 1` (UAC strips administrative SIDs on remote network logons for non-domain local accounts!).
>   2. The certificate in `Cert:\LocalMachine\My` was issued from a *Web Server* template that includes `Server Authentication` (`1.3.6.1.5.5.7.3.1`) **but omits `Client Authentication` (`1.3.6.1.5.5.7.3.2`)**, or its `NotAfter` validity doesn't match mutual trust chain requirements!
> - **🖥️ Desktop GUI Fix**: Open **`certlm.msc`** → **Personal → Certificates** → Double-click the node cert → **Details** tab → **Enhanced Key Usage**: verify **both** *Server Authentication* and *Client Authentication* are listed, and **Trusted Root Certification Authorities** holds the issuing Root CA on *both* nodes.
> - **🌐 WAC v2 Web Fix**: Connect individually to `10.60.40.11` and `10.60.40.12` in WAC → **Certificates** blade → Compare thumbprints, EKUs, and Trusted Root CA presence across both hosts.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Audit EKU OIDs (must show BOTH 1.3.6.1.5.5.7.3.1 and 1.3.6.1.5.5.7.3.2) & Primary DNS Suffix:
>   Get-ChildItem Cert:\LocalMachine\My | Select-Object Subject, NotAfter,
>       @{N='EKUs';E={($_.EnhancedKeyUsageList.ObjectId) -join ', '}}
>   [System.Net.Dns]::GetHostEntry('localhost').HostName
>   ```

---

## 11.3 Storage Spaces Direct (S2D): Hyperconverged NVMe Pools, CSVs & Storage QoS

Back at Port Gellhorn (`PG-CLUST01`), instead of purchasing a \$100,000 external Fibre Channel SAN, Lucia pools the local unformatted NVMe and SSD drives inside `PG-HV01` and `PG-HV02` over the **Software Storage Bus** using **Storage Spaces Direct (S2D)**.

Once enabled, you carve out a **ReFS Cluster Shared Volume (`CSVFS_ReFS`)** mounted simultaneously at **`C:\ClusterStorage\CSV-Workloads01`** on every node—giving all VMs simultaneous active-active direct I/O plus **Storage Quality of Service (Storage QoS)** policies that throttle noisy neighbors!

### Hands-On Execution: Enabling S2D, Provisioning ReFS CSVs & Enforcing Storage QoS

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Inspect S2D Pool & Cluster Shared Volumes in Failover Cluster Manager (`cluadmin.msc`)**:
   - After enabling S2D via PowerShell or WAC (the two supported S2D provisioning engines), open **`cluadmin.msc`** → Expand **`PG-CLUST01.ad.leonida.vc`** → **Storage**:
     - Click **Pools**: Verify **`S2D on PG-CLUST01`** (`S2D-PortGellhorn-Pool`) is **Online** and **Healthy**.
     - Click **Disks** → Select **`Cluster Virtual Disk (CSV-Workloads01)`**: verify **Assigned To** reads **`Cluster Shared Volume`** and its mount path in the bottom summary pane is **`C:\ClusterStorage\CSV-Workloads01`** (`Online` — Direct I/O, *not* Redirected Access!).
2. **Apply a Storage QoS Policy to a Virtual Hard Disk (`virtmgmt.msc` / `cluadmin.msc`)**:
   - Right-click your clustered guest VM → **Settings...** → Expand **Hard Drive (`*.vhdx`)** → Click **Quality of Service**:
     - Check **Enable Quality of Service management** → Enter your centralized Storage QoS **Policy ID** (or set Minimum `500` / Maximum `5000` normalized 8 KB IOPS) → Click **Apply**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> ⭐ **WAC 10/10 Highlight**: Windows Admin Center v2 **Cluster Manager** is Microsoft's premier graphical dashboard for hyperconverged Storage Spaces Direct!

1. Open **`pg-clust01.ad.leonida.vc`** in WAC **Cluster Manager** (`https://vc-wac01.ad.leonida.vc`):
   - **Dashboard**: View real-time **Cluster IOPS**, **Latency (ms)**, **Throughput (MB/s)**, and **Storage Capacity** gauges across all nodes.
   - **Drives**: Inspect every NVMe and SSD across `PG-HV01` and `PG-HV02`—including serial numbers, firmware, wear level, and cache-to-capacity bindings.
   - **Volumes** → Click **+ Create**:
     - **Name**: **`CSV-Workloads01`**
     - **Resiliency**: **Two-way mirror** (2-node fault tolerance)
     - **Size**: **`50 GB`** (Thin or Fixed ReFS) → Click **Create**!
   - WAC automatically formats the virtual disk with **`CSVFS_ReFS`**, mounts it at `C:\ClusterStorage\CSV-Workloads01`, and offers a 1-click **Deduplication & compression** toggle right on the volume blade!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# 1. CLEAN RAW DATA DISKS & VALIDATE STORAGE SPACES DIRECT ON PG-CLUST01
# (Note: For Nested Hyper-V VHDXs reporting 'Unspecified' MediaType, tag them SSD first!)
# =====================================================================
$PgNodes = 'PG-HV01.ad.leonida.vc','PG-HV02.ad.leonida.vc'

Test-Cluster -Node $PgNodes -Include 'Storage Spaces Direct','Inventory','Network','System Configuration'

# Enable Storage Spaces Direct across PG-CLUST01!
Enable-ClusterStorageSpacesDirect -CimSession 'PG-CLUST01.ad.leonida.vc' `
    -PoolFriendlyName 'S2D-PortGellhorn-Pool' `
    -AutoConfig:$true -SkipEligibilityChecks:$false -Confirm:$false

# Fix MediaType if testing on Nested Hyper-V virtual disks reporting 'Unspecified':
Invoke-Command -ComputerName 'PG-HV01.ad.leonida.vc' -ScriptBlock {
    Get-PhysicalDisk | Where-Object { $_.MediaType -eq 'Unspecified' -and $_.CanPool -eq $false } |
        Set-PhysicalDisk -MediaType SSD -ErrorAction SilentlyContinue
}

# =====================================================================
# 2. CREATE A 2-WAY MIRROR ReFS CLUSTER SHARED VOLUME (CSV)
# =====================================================================
New-Volume -CimSession 'PG-CLUST01.ad.leonida.vc' `
    -StoragePoolFriendlyName 'S2D-PortGellhorn-Pool' `
    -FriendlyName 'CSV-Workloads01' `
    -FileSystem CSVFS_ReFS `
    -ResiliencySettingName Mirror `
    -Size 50GB

Get-ClusterSharedVolume -Cluster 'PG-CLUST01' |
    Select-Object Name, State, OwnerNode, @{N='Path';E={$_.SharedVolumeInfo.FriendlyVolumeName}}

# =====================================================================
# 3. CREATE CENTRALIZED STORAGE QoS POLICY (PREVENT NOISY NEIGHBORS!)
# =====================================================================
Invoke-Command -ComputerName 'PG-HV01.ad.leonida.vc' -ScriptBlock {
    New-StorageQosPolicy -Name 'Cap-StudioBatchRender' `
        -PolicyType Dedicated `
        -MinimumIops 500 `
        -MaximumIops 5000 `
        -MaximumIOBandwidth 250MB
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> **🚨 DISPATCH ALERT: `Enable-ClusterStorageSpacesDirect` Finds 0 Eligible Disks (`CanPool = False`) or CSV Enters `Redirected Access` (`Event ID 5120 / 5142`)**
> - **Symptom**:
>   1. `Enable-ClusterStorageSpacesDirect` fails stating **`No disks with supported bus types were found`** or `Get-PhysicalDisk` shows `CanPool : False` with `CannotPoolReason : Insufficient Capacity / In a Pool`.
>   2. During heavy VM writes, performance tanks and `System` logs **FailoverClustering Event ID `5120`** / **`5142`** (*`Cluster Shared Volume 'CSV-Workloads01' has entered a paused / redirected state because of STATUS_CONNECTION_DISCONNECTED`*).
> - **Root Cause**:
>   1. Raw disks attached to cluster nodes previously held leftover GPT partition tables or stale primordial Storage Pool metadata, OR Nested Hyper-V disks were attached via legacy IDE instead of **SCSI**!
>   2. **Event ID `5120` (`Redirected Access`)** means the local node lost direct block-level storage bus access (or an incompatible backup filter driver attached to the volume) and is funneling all disk I/O sideways over TCP/SMB through the CSV Coordinator node!
> - **🖥️ Desktop GUI Fix**: In **`cluadmin.msc`** → **Storage → Disks**, select the CSV and look at the bottom details tab to read **`Redirected Access Reason`** (e.g., *Incompatible file system filter* or *Storage connectivity lost*).
> - **🌐 WAC v2 Web Fix**: Open **`pg-clust01.ad.leonida.vc`** → **Volumes** & **Drives** → Check **Health Status** alerts (`Get-StorageHealthAction`) and verify zero retired or split disks.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Audit exact CannotPoolReason on every non-OS disk across both nodes:
>   Invoke-Command -ComputerName 'PG-HV01','PG-HV02' -ScriptBlock {
>       Get-PhysicalDisk | Select-Object PSComputerName, FriendlyName, BusType, MediaType, CanPool, CannotPoolReason
>   }
>
>   # Inspect live S2D Subsystem Health Faults & CSV Direct-vs-Redirected state:
>   Invoke-Command -ComputerName 'PG-HV01' -ScriptBlock {
>       Get-StorageSubSystem -FriendlyName 'Cluster*' | Debug-StorageSubSystem
>       Get-ClusterSharedVolumeState -Name 'Cluster Virtual Disk (CSV-Workloads01)'
>   }
>   ```

---

## 11.4 Windows Server 2025 Network ATC: Intent-Based Cluster Networking (`Add-NetIntent`)

Historically, deploying converged S2D + Hyper-V networking meant manually scripting Switch Embedded Teams, creating virtual storage NICs (`smb01`, `smb02`), tagging VLANs `711`/`712`, tuning `9014`-byte Jumbo Frames, and configuring Data Center Bridging (DCB) Priority Flow Control (PFC) across every switch port and host—where a single typo on one node caused mysterious RDMA packet drops at 2 AM.

**Windows Server 2025 Network ATC** turns cluster networking into **single-line declarative intents (`Add-NetIntent`)**:
- You tell Network ATC *what* physical NICs exist and *which traffic intents* (`-Management`, `-Compute`, `-Storage`, `-Stretch`) they carry.
- Network ATC **automatically** builds the SET switch, creates symmetrical storage `vNIC`s, assigns non-routable storage VLANs (`711`, `712`) and automatic link-local/subnet storage IPs, configures **SMB Direct RDMA**, throttles **Live Migration bandwidth**, and **continuously self-heals configuration drift** across every node in `PG-CLUST01`!

### Hands-On Execution: Deploying `Compute_Mgmt` & `Storage_SMB` Intents via Network ATC

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Audit Network ATC Provisioned Fabrics in Failover Cluster Manager & Event Viewer**:
   - Network ATC intents are authored via PowerShell (`Add-NetIntent`) or **Windows Admin Center v2**. Once applied (Mode B / Mode C), open **`cluadmin.msc`** → **`PG-CLUST01.ad.leonida.vc`** → **Networks**:
     - Verify Network ATC automatically created and classified your cluster networks (`Cluster Network 1` = *Cluster and Client*, `Storage_SMB_1` / `Storage_SMB_2` = *Cluster / S2D East-West Storage*).
   - Open **Event Viewer (`eventvwr.msc`)** connected to `PG-HV01` → **Applications and Services Logs** → **Microsoft** → **Windows** → **Networking-NetworkATC** → **Admin**:
     - Confirm **Event ID `100` / `201`** (*Intent successfully provisioned across node*) with zero drift warnings!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. During the **WAC Cluster Creation Wizard** (or inside **`pg-clust01.ad.leonida.vc`** → **Settings** → **Networking / Network ATC**), Windows Admin Center v2 integrates directly with **Network ATC**:
   - Select your symmetric dual-port management/VM adapters (`NIC01`, `NIC02`) for the **`Management + Compute`** intent.
   - Select your high-speed 25/100GbE RDMA adapters (`RDMA01`, `RDMA02`) for the **`Storage`** intent (or select a single converged `Management + Compute + Storage` intent on 2-NIC compact edge nodes!).
2. Navigate to **Virtual switches** and **Networks** inside WAC Cluster Manager to confirm `vSwitch(Compute_Mgmt)` and the storage `vNIC`s are **Provisioned** and **Healthy** across both `PG-HV01` and `PG-HV02`.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# 1. INSTALL NETWORK ATC FEATURE ON ALL CLUSTER NODES
# =====================================================================
$PgNodes = 'PG-HV01.ad.leonida.vc','PG-HV02.ad.leonida.vc'
Invoke-Command -ComputerName $PgNodes -ScriptBlock {
    Install-WindowsFeature -Name NetworkATC -IncludeManagementTools
}

# =====================================================================
# 2. DECLARE NETWORK ATC INTENTS ON PG-CLUST01
# (Note: In Nested Hyper-V labs without physical RoCEv2/iWARP RDMA hardware,
#  pass an AdapterPropertyOverride disabling hardware RDMA/DCB checks!)
# =====================================================================
Invoke-Command -ComputerName 'PG-HV01.ad.leonida.vc' -ScriptBlock {
    $LabOverride = New-NetIntentAdapterPropertyOverrides
    $LabOverride.NetworkDirect = $false   # Set $true on physical RoCEv2/iWARP NICs!

    # Intent A: Converged Management + Hyper-V Guest Compute SET Switch
    Add-NetIntent -ClusterName 'PG-CLUST01' `
        -Name 'Compute_Mgmt' `
        -Management -Compute `
        -AdapterName 'NIC01','NIC02' `
        -AdapterPropertyOverrides $LabOverride

    # Intent B: Dedicated East-West S2D Storage Fabric (Auto-VLANs 711 & 712 + Jumbo MTU)
    Add-NetIntent -ClusterName 'PG-CLUST01' `
        -Name 'Storage_SMB' `
        -Storage `
        -AdapterName 'RDMA01','RDMA02' `
        -StorageVlans 711, 712 `
        -AdapterPropertyOverrides $LabOverride
}

# =====================================================================
# 3. MONITOR CONVERGENCE ACROSS ALL NODES UNTIL Status == 'Completed'
# =====================================================================
Get-NetIntentStatus -ClusterName 'PG-CLUST01' |
    Select-Object IntentName, Host, ConfigurationStatus, ProvisioningStatus, LastUpdated
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> **🚨 DISPATCH ALERT: `Get-NetIntentStatus` Reports `Failed` (`NetworkATC Event ID 105 / 124`)**
> - **Symptom**: `Get-NetIntentStatus -ClusterName PG-CLUST01` shows `ConfigurationStatus : Failed` (or `Validating` indefinitely) on `PG-HV02`, logging **Event ID `105` / `124`** in `Microsoft-Windows-Networking-NetworkATC/Admin`.
> - **Root Cause**:
>   1. **Adapter Name Asymmetry**: Network ATC matches physical adapters by exact **`InterfaceAlias` (`Name`)** across every node! If `PG-HV01` names its second port `NIC02` while `PG-HV02` names it `Ethernet 2`, validation halts immediately!
>   2. **Pre-Existing Manual vSwitch**: An admin manually created a Hyper-V vSwitch on `NIC01` before running `Add-NetIntent` (Network ATC requires clean un-switched physical adapters).
>   3. **Nested Virtual NIC Hardware Check**: Physical DCB/NetworkDirect RDMA validation fails on synthetic Hyper-V `VmNetAdapter` NICs unless `$Override.NetworkDirect = $false` (and `QosPolicy` override if needed) is supplied!
> - **🖥️ Desktop GUI Fix**: Open **`ncpa.cpl`** (or Event Viewer → `Microsoft-Windows-Networking-NetworkATC/Admin`) on both nodes to ensure adapter names (`NIC01`, `NIC02`, `RDMA01`, `RDMA02`) match character-for-character and remove any manual vSwitches in **`virtmgmt.msc`**.
> - **🌐 WAC v2 Web Fix**: Connect to `pg-hv02.ad.leonida.vc` → **Networks** → Rename mismatched NIC aliases so they match `pg-hv01`, then trigger retry via PowerShell.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Inspect exact failure message & force Network ATC to re-converge after fixing adapter names:
>   Get-NetIntentStatus -ClusterName 'PG-CLUST01' | Format-List IntentName, Host, ConfigurationStatus, Error
>   Set-NetIntentRetryState -ClusterName 'PG-CLUST01' -Name 'Compute_Mgmt' -NodeName 'PG-HV02'
>   ```

---

## 11.5 WS 2025 Flagship: Hyper-V GPU Partitioning (GPU-P) with Live Migration & Dynamic CPU Compatibility

*Only Raw Records* runs AI stem-separation and 4K Unreal Engine music-video render farms on `PG-CLUST01`. Dedicating an entire \$15,000 NVIDIA L40S/A100 GPU to a single VM via Discrete Device Assignment (DDA) wastes 80% of the card—and worse, DDA VMs **cannot Live Migrate** without tearing down the PCIe device!

**Windows Server 2025 introduces two game-changing virtualization capabilities**:
1. **Clustered Hyper-V GPU Partitioning (`GPU-P`) with Live Migration**: Splits a physical SR-IOV-capable WDDM GPU into secure fractional virtual partitions (`Add-VMGpuPartitionAdapter`) across multiple VMs—and in **Windows Server 2025**, GPU-P VMs support **Failover Clustering high availability and Live Migration** across hosts equipped with matching GPUs and drivers!
2. **Dynamic Processor Compatibility**: Legacy Hyper-V *Processor Compatibility Mode* masked modern CPU instructions down to an ancient 2010 baseline (crippling `AVX2`, `AVX-512`, and `VNNI` AI math by up to 40%!). **Windows Server 2025 Dynamic Processor Compatibility** queries every node in `PG-CLUST01` and exposes the **maximum common modern instruction set supported across all cluster hosts**—giving you both **Live Migration across mixed CPU steppings AND native SIMD/AI vector acceleration**!

### Hands-On Execution: Enabling Dynamic Processor Compatibility & Provisioning a Clustered GPU-P VM

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Enable WS 2025 Processor Compatibility & Static Memory Prerequisites (`cluadmin.msc` / `virtmgmt.msc`)**:
   - In **Failover Cluster Manager (`cluadmin.msc`)** → **`PG-CLUST01`** → **Roles**, power off your target studio render VM **`Studio-Render01`** → Right-click → **Settings...**:
     - **Memory**: Select **RAM (Static)** (uncheck *Enable Dynamic Memory* — **GPU-P strictly requires Static Memory** and 64-bit MMIO aperture space!).
     - **Processor** → Expand **Processor** → **Compatibility**: Check **Migrate to a physical computer with a different processor version** (in Windows Server 2025 cluster Version `12.0`, Hyper-V automatically engages **Dynamic Processor Compatibility** across the cluster's common CPU feature ceiling!).
2. **Manage GPU Partitioning & Live Migration**:
   - Attach the fractional GPU partition via PowerShell (`Add-VMGpuPartitionAdapter` in Mode C), start **`Studio-Render01`**, open **Device Manager (`devmgmt.msc`)** inside the guest VM to verify the virtualized **Display Adapter** renders hardware DX12/CUDA/DirectML workloads, and click **Move → Live Migration → Best Possible Node** in `cluadmin.msc`!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Open **`pg-clust01.ad.leonida.vc`** in WAC **Cluster Manager** (`https://vc-wac01.ad.leonida.vc`) → **Virtual machines** → Select **`Studio-Render01`** → **Settings**:
   - Under **Memory**, disable **Dynamic Memory** and allocate static RAM (e.g., `8192 MB`).
   - Under **Processors**, enable **Processor compatibility for Live Migration** → Click **Save**.
2. Open the **PowerShell** blade on `pg-hv01.ad.leonida.vc` to inspect `Get-VMHostPartitionableGpu` and assign fractional VRAM/Compute partitions (`Add-VMGpuPartitionAdapter`).
3. Return to **Virtual machines** → **`Studio-Render01`** → **Manage → Move** to seamlessly Live Migrate the GPU-accelerated VM between `PG-HV01` and `PG-HV02`!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# 1. VERIFY WS 2025 CLUSTER FUNCTIONAL LEVEL (12) & DYNAMIC CPU COMPATIBILITY
# =====================================================================
Invoke-Command -ComputerName 'PG-HV01.ad.leonida.vc' -ScriptBlock {
    # Ensure Cluster Functional Level is WS 2025 (ClusterVersion 12)
    Update-ClusterFunctionalLevel -Force -Confirm:$false

    $VmName = 'Studio-Render01'
    Stop-VM -Name $VmName -Force -ErrorAction SilentlyContinue

    # WS 2025 Dynamic Processor Compatibility: unlocks AVX2/AI instructions shared by cluster nodes!
    Set-VMProcessor -VMName $VmName -CompatibilityForMigrationEnabled $true

    # GPU-P Prerequisite: Disable Dynamic Memory, Configure MMIO Space & GuestControlledCacheTypes
    Set-VMMemory -VMName $VmName -DynamicMemoryEnabled $false
    Set-VM -Name $VmName `
        -GuestControlledCacheTypes $true `
        -LowMemoryMappedIoSpace 1GB `
        -HighMemoryMappedIoSpace 32GB `
        -AutomaticStopAction TurnOff
}

# =====================================================================
# 2. DISCOVER HOST PARTITIONABLE GPUs & ATTACH FRACTIONAL GPU-P SLICE
# (Requires physical SR-IOV / WDDM 2.5+ Partitionable GPU on PG-HV01 & PG-HV02)
# =====================================================================
Invoke-Command -ComputerName 'PG-HV01.ad.leonida.vc' -ScriptBlock {
    $HostGpus = Get-VMHostPartitionableGpu
    if ($HostGpus) {
        $HostGpus | Select-Object Name, TotalVRAM, AvailableVRAM, MinPartitionVRAM, OptimalPartitionVRAM

        Add-VMGpuPartitionAdapter -VMName 'Studio-Render01'
        Set-VMGpuPartitionAdapter -VMName 'Studio-Render01' `
            -MinPartitionVRAM 1000000000 -MaxPartitionVRAM 4000000000 -OptimalPartitionVRAM 2000000000
    } else {
        Write-Warning 'Running inside a Nested VM without physical SR-IOV GPU hardware—Dynamic CPU & MMIO settings verified!'
    }

    Start-VM -Name 'Studio-Render01'
}

# Live Migrate the VM seamlessly across PG-CLUST01!
Move-ClusterVirtualMachineRole -Cluster 'PG-CLUST01' -Name 'Studio-Render01' -Node 'PG-HV02'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> **🚨 DISPATCH ALERT: GPU-P VM Refuses to Power On (`MMIO Error`) or Live Migration Aborts (`VMMS Event ID 21026`)**
> - **Symptom**:
>   1. Starting `Studio-Render01` after `Add-VMGpuPartitionAdapter` fails with **`Not enough memory resources / MMIO space is insufficient`** or **`Checkpoint operation is not supported with GPU Partitioning`**.
>   2. Attempting `Move-ClusterVirtualMachineRole` aborts at 12% with **Hyper-V-VMMS Event ID `21026` / `21024`** (*`Virtual machine migration failed because the destination host does not have a compatible partitionable GPU or driver version`*).
> - **Root Cause**:
>   1. **Dynamic Memory or Tiny Default MMIO**: By default, Generation 2 VMs allocate only `512 MB` of `HighMemoryMappedIoSpace`—far too small for modern multi-gigabyte GPU BAR apertures (`32GB` required!)—and GPU-P is incompatible with Hyper-V Dynamic Memory and standard memory checkpoints!
>   2. **GPU Driver Drift**: Live Migrating a GPU-P VM requires **identical GPU hardware models AND identical WDDM host driver versions** across `PG-HV01` and `PG-HV02`!
> - **🖥️ Desktop GUI Fix**: In **`cluadmin.msc`** → VM **Settings**, disable **Dynamic Memory**, disable **Automatic Checkpoints**, and check **Event Viewer** → `Applications and Services Logs -> Microsoft -> Windows -> Hyper-V-VMMS -> Admin` (**Event ID `21026`**) to compare GPU PnP device strings and driver versions.
> - **🌐 WAC v2 Web Fix**: Compare installed GPU display driver versions across `pg-hv01` and `pg-hv02` using WAC **Devices** (Device Manager blade) → **Display adapters**.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Audit GPU hardware IDs, driver versions, & available partition counts across both cluster hosts:
>   Invoke-Command -ComputerName 'PG-HV01','PG-HV02' -ScriptBlock {
>       Get-CimInstance Win32_VideoController | Select-Object PSComputerName, Name, DriverVersion
>       Get-VMHostPartitionableGpu | Select-Object Name, ValidPartitionCounts, CurrentPartitionCount
>   }
>   ```

---

## ✅ Mission 11 Verification Checklist

Verify Lucia's Port Gellhorn HCI cluster and Jason's Grassrivers edge cluster before entering **Mission 12 (Zero-Trust Hardening)**:

| # | Syndicate Objective | Verification Command / Check | Expected Result |
| :-: | :--- | :--- | :--- |
| **1** | **`PG-CLUST01` & Quorum** | `Get-Cluster 'PG-CLUST01' \| Get-ClusterQuorum` | 2/2 Nodes **`Up`**; Witness **`Online`** (Dynamic Quorum active). |
| **2** | **AD-Less Workgroup Cluster** | `Get-Cluster 'GR-EDGE-CLUST.edge.leonida.vc'` | Certificate-backed cluster online with **zero AD dependency**! |
| **3** | **S2D ReFS CSV & QoS** | `Get-ClusterSharedVolume -Cluster PG-CLUST01` | `C:\ClusterStorage\CSV-Workloads01` **`Online`** (Direct I/O). |
| **4** | **WS 2025 Network ATC** | `Get-NetIntentStatus -ClusterName PG-CLUST01` | `Compute_Mgmt` & `Storage_SMB` **`Completed`** across all nodes. |
| **5** | **Dynamic CPU & GPU-P** | `Get-VMProcessor 'Studio-Render01'` & Live Migration | `CompatibilityForMigrationEnabled = True`; Live Migration succeeds! |

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../10-deployment-automation-dsc/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../12-zero-trust-hardening-secured-core/README.md)
