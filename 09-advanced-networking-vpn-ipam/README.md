---
title: "Mission 09: Advanced Networking — HA DHCP, DNSSEC, VPN & NPS"
nav_order: 11
---

![Mission 09 Banner](../images/chapters/ch09-banner.svg)

# 🌐 Mission 09: Advanced Networking — HA DHCP, DNSSEC, VPN & NPS

> **🌴 LEONIDA SYNDICATE BRIEFING — OPERATION NEON BACKBONE**
> - **Mission Handlers**: **Jason Duval** (*Field Comms & Network Operations Lead*), **Lucia Caminos** (*Lead Infrastructure Architect*), & **Raul Bautista** (*Cryptographic Tunnel Advisor*)
> - **Difficulty Tier**: 🟡 **Tier 2 — Syndicate Boss (Intermediate)** | **Wanted Risk**: `★★★☆☆`
> - **Estimated Time**: 90–120 Minutes
> - **Lab Targets**:
>   - `VC-DC01` (`10.60.10.10`) ↔ `VC-DC02-CORE` (`10.60.10.11`) — DHCP Failover Partners (50/50 Load Balance) & Authoritative DNSSEC Signers
>   - `VC-RDS01` (`10.60.10.30`) — RRAS IKEv2 Always-On VPN Concentrator, Network Policy Server (NPS RADIUS), & IPAM Server
>   - `VC-PAW01` (`10.60.10.50`) & `PG-HV01` (`10.60.30.11`) — Always-On VPN Client & Switch Embedded Teaming (SET) Host
> - **Official Microsoft Learn Authorities**:
>   - 📘 [DHCP Failover Architecture & Step-by-Step Guide](https://learn.microsoft.com/en-us/windows-server/networking/technologies/dhcp/dhcp-failover-overview)
>   - 📘 [DNS Policies Overview (Split-Brain & Geo-Location)](https://learn.microsoft.com/en-us/windows-server/networking/dns/deploy/dns-policies-overview)
>   - 📘 [DNSSEC Overview in Windows Server](https://learn.microsoft.com/en-us/windows-server/networking/dns/deploy/dnssec-overview)
>   - 📘 [Always On VPN (RRAS IKEv2 & NPS RADIUS) Deployment Guide](https://learn.microsoft.com/en-us/windows-server/remote/remote-access/how-to-aovpn-ras-configure)
>   - 📘 [Remote Direct Memory Access (RDMA) and Switch Embedded Teaming (SET)](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v-virtual-switch/rdma-and-switch-embedded-teaming)

> *"When Brian Heder's runners are docking in the Keys at 3 AM or our field crew is tapping into Vice City HQ from a burner hotspot, a dropped DHCP server, a poisoned DNS cache, or an unauthenticated VPN tunnel gets people pinched. Make DHCP invincible across `VC-DC01` and `VC-DC02-CORE`, sign our zones with DNSSEC, stand up certificate-backed IKEv2 VPN gated by NPS RADIUS, and ditch legacy NIC teaming for Switch Embedded Teaming."*
> — **Jason Duval**, *Syndicate Field Comms Briefing*

---

## 🏗️ Architectural Blueprint: Resilient Core & Zero-Trust Perimeter Networking

In Mission 03, you stood up single-node DNS and DHCP so Vice City HQ could walk. Now, in **Mission 09**, you harden the entire network control plane so it survives node outages, DNS spoofing, DDoS amplification, and hostile public Wi-Fi:

```mermaid
flowchart LR
    subgraph EXT["🌴 Untrusted Leonida Field Network"]
        FIELD["Field Laptop (VC-PAW01)\nIKEv2 Always-On VPN Client\nEAP-TLS Machine + User Cert"]
        EXTUSER["External Fan / Branch Query\nportal.onlyraw.vc -> 198.51.100.25"]
    end

    subgraph EDGE["🛡️ Perimeter Gateway (VC-RDS01 • 10.60.10.30)"]
        RRAS["RRAS IKEv2 Concentrator\nUDP 500 / 4500 • AES-GCM-256\nVPN Pool: 10.60.99.10-100"]
        NPS["NPS RADIUS Policy Engine\nUDP 1812/1813 • EAP-TLS Only\nGroup: GG_Tier0_Architects & GG_Keys_Logistics"]
        IPAM["IPAM Governance Console\nAudits 10.60.10.0/24 - 10.60.40.0/24"]
    end

    subgraph CORE["🏙️ Core Network Control Plane (ViceCity-HQ)"]
        DC1["VC-DC01 (10.60.10.10)\nDHCP Partner A (50% Load)\nDNSSEC KSK/ZSK Primary + Split-Brain Policy"]
        DC2["VC-DC02-CORE (10.60.10.11)\nDHCP Partner B (50% Load)\nDNSSEC Replica + RRL Shield"]
        SET["Switch Embedded Team (Leonida-Uplink-SET)\n2x 10GbE Active-Active Uplinks • RDMA Ready"]
    end

    FIELD ==>|"1. IKEv2 TLS Cert Tunnel"| RRAS
    RRAS <-->|"2. RADIUS Auth Check"| NPS
    EXTUSER -.->|"DNS Split-Brain Policy"| DC1
    DC1 <==>|"3. TCP/647 DHCP Failover\nMCLT 1h + HMAC Secret"| DC2
    IPAM -->|"4. GPO Audit & Utilization"| DC1
    IPAM -->|"4. GPO Audit & Utilization"| DC2
    CORE --- SET
```

---

## 09.1 DHCP High Availability (`VC-DC01` ↔ `VC-DC02-CORE`) & Policy-Based Assignment

A single offline DHCP server doesn't kill the network immediately—it kills it quietly over 4 to 8 days as active `DORA` lease renewals (`T1` at 50%, `T2` at 87.5%) expire and workstations collapse onto `169.254.x.x` APIPA addresses.

Windows Server 2025 supports two native **DHCPv4 Failover** modes over **`TCP/647`** (note: DHCPv6 relies on Stateless SLAAC or split-prefix `80/20`, whereas DHCPv4 uses stateful lease replication):

| Parameter | **Load Balance Mode (Active-Active)** | **Hot Standby Mode (Active-Passive)** |
| :--- | :--- | :--- |
| **Traffic Split** | Default **50% / 50%** (RFC 3074 client MAC hash) | Active server holds **95%**; Standby holds **5%** transient pool |
| **Best Topology** | **Same LAN / Datacenter** (`VC-DC01` ↔ `VC-DC02-CORE` in `ViceCity-HQ`) | **Hub-and-Spoke WAN** (Branch server local, HQ server backup) |
| **MCLT (`01:00:00`)** | *Maximum Client Lead Time*: temporary lease window granted if peer communication drops before extending full 8-day lease | Grants standby server a 1-hour safety lease window during primary outage before assuming full pool control |

Alongside failover, you will configure **DHCP Policy-Based Assignment** so Hyper-V virtual studio appliances matching MAC prefix `00-15-5D-*` automatically land in a segregated sub-range (`10.60.10.180–10.60.10.199`) with custom lease durations—without maintaining tedious per-host reservations!

### Hands-On Execution: 50/50 Load-Balanced DHCP Failover & MAC Vendor Policies

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI — DHCP Failover Wizard, DNSSEC Signing & NPS Policies](../images/screenshots/ch09/desktop.svg)

1. **Install & Authorize DHCP Role on `VC-DC02-CORE`**:
   - From **Server Manager** on `VC-DC01`, click **Manage** → **Add Roles and Features** → Target **`VC-DC02-CORE.ad.leonida.vc`** → Check **DHCP Server** → **Install**.
   - Click the yellow Server Manager flag → **Complete DHCP configuration** on `VC-DC02-CORE` → Authorize using `LEONIDA\adm-lucia`.
2. **Launch the DHCP Configure Failover Wizard (`dhcpmgmt.msc`)**:
   - Open **DHCP (`dhcpmgmt.msc`)** on `VC-DC01` → Expand **`vc-dc01.ad.leonida.vc`** → **IPv4**.
   - Right-click **Scope `[10.60.10.0] ViceCity-LAN`** → **Configure Failover...** → Click **Next**:
     - **Partner Server**: `vc-dc02-core.ad.leonida.vc` → Click **Next**.
     - **Relationship Name**: **`VC-HA-DHCP`**
     - **Maximum Client Lead Time (MCLT)**: **`1` Hours `0` Minutes**
     - **Mode**: **Load Balance** (`50%` Local / `50%` Partner)
     - **State Switchover Interval**: Check box and set **`60` Minutes**
     - **Enable Message Authentication**: Check box → Shared Secret: *(enter your strong lab passphrase, e.g., `Leonida!DhcpHA#2025`)* → Click **Next** → **Finish**.
   - Verify the summary dialog shows **Successful** for every step. Add `vc-dc02-core.ad.leonida.vc` to the `dhcpmgmt.msc` tree and verify Scope `10.60.10.0` replicated automatically!
3. **Create a DHCP Policy for Hyper-V / Studio Virtual Appliances**:
   - Under `vc-dc01.ad.leonida.vc` → **IPv4** → Expand **Scope `[10.60.10.0]`** → Right-click **Policies** → **New Policy...**:
     - **Policy Name**: `HyperV-Studio-Appliances` → **Next**.
     - **Conditions** → Click **Add**: Criteria = **MAC Address**, Operator = **Equals**, Value = **`00155D*`** (check **Append wildcard(\*)**) → **Add** → **OK** → **Next**.
     - **IP Address Range**: Start IP `10.60.10.180` — End IP `10.60.10.199` → **Next** → Configure `8`-hour lease duration on Options → **Finish**.
   - **Crucial Step**: DHCP Failover replicates *leases* automatically, NOT *scope option/policy edits*! Right-click **Scope `[10.60.10.0]`** → **Replicate Scope** to push the new policy to `VC-DC02-CORE`!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web — DHCP Scopes, DNS Zones & Virtual Switch SET Teaming](../images/screenshots/ch09/wac.svg)

> ⚠️ **WAC Engineering Note**: The WAC **DHCP** extension displays live scope utilization, leases, reservations, and options across both `VC-DC01` and `VC-DC02-CORE`, while initial Failover Relationship creation (`Add-DhcpServerv4Failover`) and Policy-Based Assignment (`Add-DhcpServerv4Policy`) run via WAC's integrated **PowerShell** blade or `dhcpmgmt.msc`.

1. Connect to **`vc-dc02-core.ad.leonida.vc`** in WAC (`https://vc-wac01.ad.leonida.vc`):
   - Open **Roles & features** → Select **DHCP Server** → Click **Install**.
   - Open **Firewall** → **Incoming Rules** → Verify **`DHCP Server (Failover-TCP-In)`** (`TCP/647`) and **`DHCP Server (UDP-In)`** (`UDP/67`) are **Enabled**.
2. Switch to **`vc-dc01.ad.leonida.vc`**:
   - Run the Mode C PowerShell failover command in the **PowerShell** blade, then click the **DHCP** extension in the left menu.
   - Select **Scope `10.60.10.0` (`ViceCity-LAN`)**: verify active lease synchronization across both `VC-DC01` and `VC-DC02-CORE` with healthy address pool metrics.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI — DHCP Failover, DNSSEC Signing & Switch Embedded Teaming](../images/screenshots/ch09/cli.svg)

```powershell
# =====================================================================
# 1. INSTALL & AUTHORIZE DHCP ON SERVER CORE PARTNER (VC-DC02-CORE)
# =====================================================================
Invoke-Command -ComputerName 'VC-DC02-CORE.ad.leonida.vc' -ScriptBlock {
    Install-WindowsFeature -Name DHCP -IncludeManagementTools
    # Suppress Server Manager post-install warning flag cleanly
    Set-ItemProperty -Path 'HKLM:\SOFTWARE\Microsoft\ServerManager\Roles\12' -Name 'ConfigurationState' -Value 2
}

Add-DhcpServerInDC -DnsName 'vc-dc02-core.ad.leonida.vc' -IPAddress 10.60.10.11

# =====================================================================
# 2. CREATE 50/50 LOAD-BALANCED FAILOVER RELATIONSHIP (VC-DC01 <-> VC-DC02-CORE)
# =====================================================================
$DhcpSecret = Read-Host -Prompt 'Enter DHCP Failover HMAC Shared Secret'
Add-DhcpServerv4Failover `
    -ComputerName 'vc-dc01.ad.leonida.vc' `
    -Name 'VC-HA-DHCP' `
    -PartnerServer 'vc-dc02-core.ad.leonida.vc' `
    -ScopeId 10.60.10.0 `
    -LoadBalancePercent 50 `
    -MaxClientLeadTime 01:00:00 `
    -AutoStateTransition $true `
    -StateSwitchInterval 01:00:00 `
    -SharedSecret $DhcpSecret `
    -Force

# =====================================================================
# 3. ADD POLICY-BASED ASSIGNMENT & REPLICATE CONFIG TO PARTNER
# =====================================================================
Add-DhcpServerv4Policy `
    -ComputerName 'vc-dc01.ad.leonida.vc' `
    -Name 'HyperV-Studio-Appliances' `
    -ScopeId 10.60.10.0 `
    -Condition OR `
    -MacAddress 'EQ','00-15-5D-*' `
    -LeaseDuration 08:00:00

Add-DhcpServerv4PolicyIPRange `
    -ComputerName 'vc-dc01.ad.leonida.vc' `
    -Name 'HyperV-Studio-Appliances' `
    -ScopeId 10.60.10.0 `
    -StartRange 10.60.10.180 `
    -EndRange 10.60.10.199

# Push manual scope/policy modifications across the failover relationship!
Invoke-DhcpServerv4FailoverReplication -ComputerName 'vc-dc01.ad.leonida.vc' -Name 'VC-HA-DHCP' -Force

# Verify Both Partners Report State == 'Normal'
Get-DhcpServerv4Failover -ComputerName 'vc-dc01.ad.leonida.vc' |
    Select-Object Name, PartnerServer, Mode, LoadBalancePercent, ServerType, State
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 DISPATCH ALERT: DHCP Failover Stuck in `CommunicationInterrupted` (`Event ID 20252`) or Drift After Reservation Edits**
> - **Symptom**: `Get-DhcpServerv4Failover` reports `State : CommunicationInterrupted` (or `PartnerDown`), logging **Event ID `20252`** / **`20250`** in `Applications and Services Logs -> Microsoft -> Windows -> DHCP-Server -> Microsoft-Windows-DHCP Server Events/Operational`. Alternatively, a reservation added on `VC-DC01` fails when `VC-DC02-CORE` answers the client's `DHCPDISCOVER`!
> - **Root Cause**:
>   1. **Clock Skew > 60 Seconds**: The DHCP Failover protocol (`TCP/647`) strictly validates UTC timestamps inside HMAC-authenticated packets; > 1 minute of clock drift drops the peering session immediately!
>   2. **Firewall or Unreplicated Scope Config**: Either `TCP/647` is blocked on `VC-DC02-CORE`, or an admin forgot that **reservations, policies, and scope options do NOT auto-replicate**—only active IP leases auto-replicate!
> - **🖥️ Desktop GUI Fix**: In **`dhcpmgmt.msc`**, right-click **IPv4** → **Properties** → **Failover** tab → **Edit** to inspect connection state. After adding any reservation or policy, always right-click **Scope** → **Replicate Scope** (or right-click **IPv4** → **Replicate Failover Scopes**).
> - **🌐 WAC v2 Web Fix**: Open **`vc-dc02-core.ad.leonida.vc`** → **Events** → `Microsoft-Windows-DHCP Server Events/Operational` → Filter **Event ID `20252`**. Check **Firewall** → Incoming rule `DHCP Server (Failover-TCP-In)` on port `647`.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # 1. Resync NTP clocks & test TCP/647 reachability between partners:
>   Invoke-Command -ComputerName 'VC-DC01','VC-DC02-CORE' -ScriptBlock { w32tm /resync /force }
>   Test-NetConnection -ComputerName 'vc-dc02-core.ad.leonida.vc' -Port 647
>
>   # 2. Force scope option/reservation replication & verify state returns to Normal:
>   Invoke-DhcpServerv4FailoverReplication -ComputerName 'vc-dc01.ad.leonida.vc' -Name 'VC-HA-DHCP' -Force
>   Get-DhcpServerv4Failover -ComputerName 'vc-dc01.ad.leonida.vc' | Select-Object Name, State
>   ```

---

## 09.2 Advanced DNS: Split-Brain Policies (`portal.onlyraw.vc`), DNSSEC Signing & RRL

Dre'Quan Priest's *Only Raw Records* portal (`portal.onlyraw.vc`) must resolve to internal IP **`10.60.10.25`** when queried from inside `ViceCity-HQ` (`10.60.10.0/24`), while external/DMZ queries resolve to public edge reverse-proxy VIP **`198.51.100.25`**. Furthermore, Cal Hampton demands cryptographic **DNSSEC** signing on `ad.leonida.vc` so spoofed DNS replies are rejected by every domain workstation, plus **Response Rate Limiting (RRL)** to prevent our DNS servers from being abused in UDP amplification attacks.

### Hands-On Execution: Split-Brain DNS Query Policies, DNSSEC Signing & NRPT GPO

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

> 💡 **GUI Note**: DNS Query Resolution Policies (`ZoneScopes` & `ClientSubnets`) and Response Rate Limiting are 100% PowerShell-native features without legacy MMC dialogs in `dnsmgmt.msc`. **DNSSEC Zone Signing** and **NRPT GPO Enforcement**, however, have full GUI wizards!

1. **Create the `onlyraw.vc` Zone & Sign `ad.leonida.vc` with DNSSEC (`dnsmgmt.msc`)**:
   - Open **DNS Manager (`dnsmgmt.msc`)** on `VC-DC01` → Expand **Forward Lookup Zones**.
   - Create an AD-Integrated Primary Zone named **`onlyraw.vc`** (if not created in Mission 05), then run the Split-Brain Policy commands from Mode C.
   - Right-click **`ad.leonida.vc`** → **DNSSEC** → **Sign the Zone...** → Click **Next**:
     - Select **Use default settings to sign the zone** (or *Customize zone signing parameters* to inspect the **2048-bit RSA SHA-256 KSK**, **1024/2048-bit ZSK**, **NSEC3** denial-of-existence opt-out, and **Active Directory Trust Anchor distribution**) → Click **Next** → **Next** → **Finish**.
   - Refresh `ad.leonida.vc` in `dnsmgmt.msc`: notice every `A`, `CNAME`, and `SRV` record now carries cryptographic **`RRSIG`**, **`DNSKEY`**, and **`NSEC3PARAM`** records, and **`Trust Points`** displays an **Active** `ad.leonida.vc` anchor!
2. **Enforce Client DNSSEC Validation via GPO Name Resolution Policy Table (`gpmc.msc`)**:
   - Open **`gpmc.msc`** → Edit **`GPO-ViceCity-Lockdown`** (or create **`GPO-Syndicate-DNSSEC-NRPT`** linked to `DC=ad,DC=leonida,DC=vc`).
   - Navigate to **Computer Configuration** → **Policies** → **Windows Settings** → **Name Resolution Policy**:
     - Under *Create Rules*, select **Suffix** → Type **`ad.leonida.vc`**.
     - Check **Enable DNSSEC in this rule** → Check **Require DNS clients to check that name and address data has been validated by the DNS server**.
     - Click **Create**, then scroll down and click **Apply**!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Connect to **`vc-dc01.ad.leonida.vc`** in WAC (`https://vc-wac01.ad.leonida.vc`) → Click the **DNS** extension:
   - Verify forward lookup zones **`ad.leonida.vc`** and **`onlyraw.vc`** report **Healthy / Running**.
   - Open **`ad.leonida.vc`** to inspect the newly generated DNSSEC cryptographic resource records alongside your standard `A` and `CNAME` records.
2. Open the **PowerShell** blade on `vc-dc01.ad.leonida.vc` to configure the Split-Brain Query Resolution Policy and RRL rate limiter (Mode C), then connect to **`vc-paw01.ad.leonida.vc`**'s **PowerShell** blade and run `Resolve-DnsName vc-dc01.ad.leonida.vc -DnssecOk` to verify end-to-end `RRSIG` validation!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# 1. SPLIT-BRAIN DNS QUERY RESOLUTION POLICY FOR portal.onlyraw.vc
# =====================================================================
if (-not (Get-DnsServerZone -Name 'onlyraw.vc' -ErrorAction SilentlyContinue)) {
    Add-DnsServerPrimaryZone -Name 'onlyraw.vc' -ReplicationScope Domain
}

# Default (External/Edge) record in the default zone scope -> 198.51.100.25
Add-DnsServerResourceRecordA -Name 'portal' -ZoneName 'onlyraw.vc' -IPv4Address '198.51.100.25'

# Define Internal ViceCity-HQ Subnet & Internal Zone Scope -> 10.60.10.25
Add-DnsServerClientSubnet -Name 'ViceCityHQSubnet' -IPv4Subnet '10.60.10.0/24'
Add-DnsServerZoneScope -ZoneName 'onlyraw.vc' -Name 'InternalHQScope'
Add-DnsServerResourceRecord -ZoneName 'onlyraw.vc' -ZoneScope 'InternalHQScope' -A -Name 'portal' -IPv4Address '10.60.10.25'

# Route queries originating from 10.60.10.0/24 to InternalHQScope!
Add-DnsServerQueryResolutionPolicy `
    -Name 'SplitBrain-ViceCityHQ' `
    -Action ALLOW `
    -ClientSubnet 'eq,ViceCityHQSubnet' `
    -ZoneScope 'InternalHQScope,1' `
    -ZoneName 'onlyraw.vc'

# =====================================================================
# 2. SIGN ad.leonida.vc WITH DNSSEC & DISTRIBUTE TRUST ANCHOR IN AD
# =====================================================================
Invoke-DnsServerZoneSign -ZoneName 'ad.leonida.vc' -SignWithDefault -Force
Set-DnsServerDnsSecZoneSetting -ZoneName 'ad.leonida.vc' -DistributeTrustAnchor DnsKey

# Deploy NRPT DNSSEC enforcement rule via Group Policy
$DnsGpo = 'GPO-Syndicate-DNSSEC-NRPT'
if (-not (Get-GPO -Name $DnsGpo -ErrorAction SilentlyContinue)) {
    New-GPO -Name $DnsGpo | New-GPLink -Target 'DC=ad,DC=leonida,DC=vc' | Out-Null
}
Add-DnsClientNrptRule -GpoName $DnsGpo -Server 'vc-dc01.ad.leonida.vc' `
    -Namespace '.ad.leonida.vc' -DnsSecEnable $true -DnsSecValidationRequired $true

# =====================================================================
# 3. ENABLE RESPONSE RATE LIMITING (RRL) AGAINST DNS AMPLIFICATION
# =====================================================================
Set-DnsServerResponseRateLimiting -ResponsesPerSec 8 -ErrorsPerSec 5 -WindowInSec 5 -Mode Enable -Force

# Verification: Confirm Split-Brain answer (10.60.10.25) & DNSSEC RRSIG signature!
Resolve-DnsName -Name 'portal.onlyraw.vc' -Server 10.60.10.10
Resolve-DnsName -Name 'vc-dc01.ad.leonida.vc' -Type A -DnssecOk -Server 10.60.10.10
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 DISPATCH ALERT: Clients Fail All Lookups for `ad.leonida.vc` After NRPT GPO (`Event ID 1014` / `DNS Server 7653`)**
> - **Symptom**: Immediately after `gpupdate /force`, `VC-PAW01` fails to resolve `vc-fs01.ad.leonida.vc` with **`Name resolution for the name failed` (`DNS Client Event ID 1014`)** or **`The signature failed to verify`**, while `DNS Server` logs **Event ID `7600` / `7653`** on `VC-DC02-CORE`.
> - **Root Cause**:
>   1. The workstation's secondary DNS resolver (`VC-DC02-CORE`) has not yet completed AD replication of the signed zone and `TrustAnchors` partition, or `EnableDnsSec` validation isn't refreshing its Trust Point!
>   2. If a zone was unsafely unsigned (`Invoke-DnsServerZoneUnsign`) *without* removing or disabling the NRPT GPO rule first, Windows DNS Client hard-drops unsigned answers because NRPT mandates an Authenticated Data (`AD`) flag!
> - **🖥️ Desktop GUI Fix**: Always remove/disable the **NRPT DNSSEC rule** in **`gpmc.msc`** and run `gpupdate /force` *before* unsigning a zone. In **`dnsmgmt.msc`** on `VC-DC02-CORE`, expand **Trust Points** → `ad.leonida.vc` and verify the `DNSKEY` state is **Active (Valid)**.
> - **🌐 WAC v2 Web Fix**: Connect to `vc-dc02-core.ad.leonida.vc` → **Events** → `DNS Server` → inspect **Event ID `7653`**; trigger AD replication via the **PowerShell** blade (`repadmin /syncall /AdeP`).
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Audit active NRPT policy on client & verify DNSSEC Authenticated Data (AD) bit from both DCs:
>   Get-DnsClientNrptPolicy
>   Update-DnsServerTrustPoint -ComputerName 'vc-dc02-core.ad.leonida.vc' -Force
>   Resolve-DnsName 'vc-dc01.ad.leonida.vc' -DnssecOk -Server 10.60.10.11
>   ```

---

## 09.3 Routing & Remote Access (RRAS): IKEv2 Always-On VPN

Legacy VPN protocols (`PPTP` and `L2TP/IPsec` with shared static PSKs) have no place in a Windows Server 2025 enterprise. You will configure **`VC-RDS01`** (`10.60.10.30`) as an **IKEv2 Always-On VPN Concentrator** (`UDP/500` IKE + `UDP/4500` IPsec NAT-Traversal) backed by your `Leonida Syndicate Issuing CA` certificates from [Mission 08](../08-pki-certificates-identity/README.md) and hardened to modern **CNSA / Suite-B cipher suites (`AES-GCM-256`, `SHA-384`, `DH Group 14 / ECP384`)**.

### Hands-On Execution: Deploying RRAS IKEv2 Tunnel & Hardened Cipher Suites

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Enroll VPN Server Certificate & Add DNS Alias**:
   - On `VC-DC01` (`dnsmgmt.msc`), add `A` or `CNAME` record **`vpn.ad.leonida.vc`** → `10.60.10.30` (`VC-RDS01`).
   - On **`VC-RDS01`**, open **`certlm.msc`** → **Personal** → **Request New Certificate** → Enroll **`Leonida-Web-TLS`** (or *RAS and IAS Server* template) with Common Name `vpn.ad.leonida.vc` and DNS SANs `vpn.ad.leonida.vc`, `vc-rds01.ad.leonida.vc`.
2. **Install & Configure RRAS (`rrasmgmt.msc`)**:
   - In **Server Manager** on `VC-RDS01`, add role **Remote Access** → Role service **DirectAccess and VPN (RAS)** + **Routing**.
   - Open **Routing and Remote Access (`rrasmgmt.msc`)** → Right-click **`VC-RDS01 (local)`** → **Configure and Enable Routing and Remote Access** → Select **Custom configuration** → Check **VPN access** (and **LAN routing** if multi-NIC) → **Finish** → **Start service**.
3. **Bind IKEv2 Certificate & Static Client Pool**:
   - Right-click **`VC-RDS01 (local)`** → **Properties**:
     - **Security** tab: Authentication provider = **Windows Authentication** *(switched to **RADIUS Authentication** in Sub-Module 09.4!)*. Under **SSL Certificate Binding** / **IKEv2 Certificate**, select **`vpn.ad.leonida.vc`**.
     - **IPv4** tab: Select **Static address pool** → Click **Add** → Start IP **`10.60.99.10`**, End IP **`10.60.99.100`** (`91` addresses) → **OK**.
   - Right-click **Ports** → **Properties**: Disable legacy **WAN Miniport (PPTP)** and **L2TP** ports; set **WAN Miniport (IKEv2)** Maximum ports to **`128`** → **OK** → Restart RRAS.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> ⚠️ **WAC Gap Note**: WAC v2 does not contain a dedicated `rrasmgmt.msc` tunnel GUI extension, so you manage RRAS installation via **Roles & features**, inspect the `vpn.ad.leonida.vc` certificate in **Certificates**, lock down **`UDP/500`** and **`UDP/4500`** in **Firewall**, and execute `Install-RemoteAccess` / `Set-VpnServerConfiguration` in the **PowerShell** blade!

1. Connect to **`vc-rds01.ad.leonida.vc`** in WAC (`https://vc-wac01.ad.leonida.vc`):
   - **Roles & features** → Install **Remote Access** (*DirectAccess and VPN (RAS)*).
   - **Certificates** → **Local Machine → Personal** → Verify `vpn.ad.leonida.vc` is valid and carries **Server Authentication** EKU.
   - **Firewall** → **Incoming Rules** → Confirm **`Routing and Remote Access (IKEv2-In)`** (`UDP 500`, `UDP 4500`) is **Enabled**.
   - **Services** → Verify **`RemoteAccess` (Routing and Remote Access)** is **Running**.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# 1. REGISTER DNS ALIAS & DEPLOY HARDENED IKEv2 RRAS ON VC-RDS01
# =====================================================================
Invoke-Command -ComputerName 'VC-DC01.ad.leonida.vc' -ScriptBlock {
    if (-not (Get-DnsServerResourceRecord -ZoneName 'ad.leonida.vc' -Name 'vpn' -ErrorAction SilentlyContinue)) {
        Add-DnsServerResourceRecordA -ZoneName 'ad.leonida.vc' -Name 'vpn' -IPv4Address '10.60.10.30'
    }
}

Invoke-Command -ComputerName 'VC-RDS01.ad.leonida.vc' -ScriptBlock {
    Install-WindowsFeature -Name RemoteAccess -IncludeManagementTools
    Install-WindowsFeature -Name DirectAccess-VPN, Routing -IncludeManagementTools

    $VpnCert = (Get-Certificate -Template 'Leonida-Web-TLS' `
        -SubjectName 'CN=vpn.ad.leonida.vc' `
        -DnsName 'vpn.ad.leonida.vc','vc-rds01.ad.leonida.vc' `
        -CertStoreLocation 'Cert:\LocalMachine\My').Certificate

    Install-RemoteAccess -VpnType Vpn -Legacy:$false
    Set-VpnAuthProtocol -UserAuthProtocolAccepted Certificate, EAP -RootCertificateNameToAccept (
        Get-ChildItem Cert:\LocalMachine\Root | Where-Object Subject -like '*Leonida Syndicate Root CA*' | Select-Object -First 1
    )

    # Assign Static VPN Client Pool (10.60.99.10 - 10.60.99.100) & Bind Cert
    Add-VpnIPAddressRange -StartIPAddress '10.60.99.10' -EndIPAddress '10.60.99.100'

    # Harden IKEv2 Cryptography to Modern AES-GCM-256 & SHA-384 (Eliminates 3DES/SHA1!)
    Set-VpnServerConfiguration `
        -TunnelType Ikev2 `
        -CustomPolicy `
        -AuthenticationTransformConstants GCMAES256 `
        -CipherTransformConstants GCMAES256 `
        -EncryptionMethod AES256 `
        -IntegrityCheckMethod SHA384 `
        -PfsGroup PFS2048 `
        -DHGroup Group14 `
        -PassThru

    Restart-Service -Name RemoteAccess -Force
}

# =====================================================================
# 2. PROVISION MATCHING IKEv2 VPN PROFILE ON WORKSTATION (VC-PAW01)
# =====================================================================
Add-VpnConnection -Name 'Leonida-Syndicate-IKEv2' `
    -ServerAddress 'vpn.ad.leonida.vc' `
    -TunnelType Ikev2 `
    -AuthenticationMethod Eap `
    -EncryptionLevel Maximum `
    -SplitTunneling `
    -PassThru

Set-VpnConnectionIPsecConfiguration -ConnectionName 'Leonida-Syndicate-IKEv2' `
    -AuthenticationTransformConstants GCMAES256 `
    -CipherTransformConstants GCMAES256 `
    -EncryptionMethod AES256 `
    -IntegrityCheckMethod SHA384 `
    -PfsGroup PFS2048 `
    -DHGroup Group14 `
    -Force

Add-VpnConnectionRoute -ConnectionName 'Leonida-Syndicate-IKEv2' -DestinationPrefix '10.60.0.0/16'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> **🚨 DISPATCH ALERT: IKEv2 Tunnel Fails with Error `13801`, Error `13868`, or Error `809` (`RasClient Event ID 20227`)**
> - **Symptom**: Connecting `Leonida-Syndicate-IKEv2` on `VC-PAW01` aborts immediately, logging **`RasClient` Event ID `20227`** in `Application` with error code **`809`**, **`13801` (`ERROR_IKE_AUTH_FAIL`)**, or **`13868` (`Policy match error`)**.
> - **Root Cause**:
>   - **Error `809`**: `UDP/500` or `UDP/4500` packets were dropped between client and `VC-RDS01` (firewall or NAT).
>   - **Error `13801`**: Certificate validation failed—either `vpn.ad.leonida.vc` is missing from the server certificate's SAN, `Leonida Syndicate Root CA` is missing from the client's `LocalMachine\Root`, or the client cannot reach `http://pki.ad.leonida.vc/pki/*.crl` over HTTP!
>   - **Error `13868`**: Cipher mismatch! When you harden `Set-VpnServerConfiguration` to `GCMAES256` / `Group14` on `VC-RDS01`, Windows 11's default legacy IKEv2 proposal (`3DES` / `DH Group 2` — **1024-bit Diffie-Hellman!**) gets rejected until `Set-VpnConnectionIPsecConfiguration` matches it!
> - **🖥️ Desktop GUI Fix**: Open **Event Viewer (`eventvwr.msc`)** on client → `Application` → **`RasClient` (`20227`)**; on `VC-RDS01`, inspect `Security` → **Event ID `4653`** (*`An IPsec quick/main mode negotiation failed`*) to see the exact mismatched cipher or untrusted cert thumbprint.
> - **🌐 WAC v2 Web Fix**: Connect to `vc-rds01.ad.leonida.vc` → **Firewall** → Verify `UDP 500` & `UDP 4500` are open; open **Certificates** to verify the `vpn.ad.leonida.vc` SAN and CRL validity.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Compare server vs client IPsec transform proposals side-by-side:
>   Invoke-Command -ComputerName 'VC-RDS01' -ScriptBlock { Get-VpnServerConfiguration }
>   (Get-VpnConnection -Name 'Leonida-Syndicate-IKEv2').IPsecCustomPolicy
>   ```

---

## 09.4 Network Policy Server (NPS): RADIUS Authentication & Group Conditional Access

Right now, RRAS relies on local Windows authentication. To enforce centralized Syndicate access control—allowing **only** members of **`GG_Tier0_Architects`** (`adm-lucia`, `adm-jason`) and **`GG_Keys_Logistics`** (`b.heder`) to establish a VPN tunnel using certificate-backed **EAP-TLS / PEAP**, while rejecting any compromised standard artist password (`baeluxe` / `roxy`)—you will deploy **Network Policy Server (NPS)** on `VC-RDS01` over **`UDP/1812` (Auth)** and **`UDP/1813` (Accounting)**.

### Hands-On Execution: Registering NPS in AD, RADIUS Client Pairing & Conditional VPN Policy

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Install NPS & Register in Active Directory**:
   - On **`VC-RDS01`**, open **Server Manager** → **Add Roles and Features** → Select **Network Policy and Access Services** → **Install**.
   - Open **Network Policy Server (`nps.msc`)** → Right-click **`NPS (Local)`** → Click **Register server in Active Directory** → **OK** (places `VC-RDS01$` inside `CN=RAS and IAS Servers` so it can read AD user dial-in properties!).
2. **Pair RRAS with NPS via RADIUS (`127.0.0.1` / `10.60.10.30`)**:
   - In `nps.msc`, expand **RADIUS Clients and Servers** → Right-click **RADIUS Clients** → **New**:
     - **Friendly name**: `VC-RDS01-RRAS` | **Address**: `10.60.10.30` | **Shared secret**: *(strong secret, e.g., `Leonida!Radius#2025`)* → **OK**.
   - In **`rrasmgmt.msc`**, right-click **`VC-RDS01`** → **Properties** → **Security** tab:
     - Switch **Authentication provider** to **RADIUS Authentication** → Click **Configure...** → **Add** → Server name: `10.60.10.30`, Shared secret: *(matching secret)* → **OK**. Repeat for **Accounting provider** (`RADIUS Accounting`) and restart RRAS.
3. **Create the Conditional VPN Network Policy (`nps.msc`)**:
   - Expand **Policies** → Right-click **Network Policies** → **New**:
     - **Policy name**: **`Leonida-VPN-Authorized-Operatives`** | Type of network access server: **Remote Access Server (VPN-Dial up)** → **Next**.
     - **Conditions** → Click **Add**:
       1. **Windows Groups** → Add **`LEONIDA\GG_Tier0_Architects`** and **`LEONIDA\GG_Keys_Logistics`**.
       2. **NAS Port Type** → Check **Virtual (VPN)** → **Next**.
     - **Access Permission**: Select **Access granted** → **Next**.
     - **Authentication Methods**:
       - Click **Add** → Add **`Microsoft: Smart Card or other certificate (EAP-TLS)`** and **`Microsoft: Protected EAP (PEAP)`**.
       - **Uncheck all legacy Less Secure Authentication Methods** (`MS-CHAP-v2`, `MS-CHAP`, `CHAP`, `PAP`)! → **Next**.
     - **Constraints**: Idle Timeout = **`30` minutes** → **Next** → **Settings** → **Finish**.
   - Move **`Leonida-VPN-Authorized-Operatives`** to **Processing Order `1`** (above the default *Deny* policies!).

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> ⚠️ **WAC Gap Note**: NPS RADIUS policy authoring uses **`nps.msc`** or `New-NpsRadiusClient` / `netsh nps` XML export/import. Use WAC v2 to deploy the **NPAS** role, manage AD group membership (`GG_Keys_Logistics`), and hunt live **`Event ID 6272` (Access-Accept)** vs. **`Event ID 6273` (Access-Reject)** RADIUS audits!

1. Connect to **`vc-rds01.ad.leonida.vc`** in WAC (`https://vc-wac01.ad.leonida.vc`):
   - **Roles & features** → Check **Network Policy and Access Services** → Click **Install**.
   - **Services** → Confirm **`IAS` (Network Policy Server)** is **Running** (`Automatic`).
   - **Events** → **Security** log → Filter for Event IDs **`6272`** (*Network Policy Server granted access to a user*) and **`6273`** (*Network Policy Server denied access to a user*) to monitor real-time VPN RADIUS decisions!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# 1. INSTALL NPS, REGISTER IN AD, & PAIR RADIUS CLIENT ON VC-RDS01
# =====================================================================
Invoke-Command -ComputerName 'VC-RDS01.ad.leonida.vc' -ScriptBlock {
    Install-WindowsFeature -Name NPAS -IncludeManagementTools

    # Register VC-RDS01 in AD 'RAS and IAS Servers' group
    netsh nps add registeredserver domain=ad.leonida.vc server=VC-RDS01

    # Enable Audit Subcategory for Network Policy Server (Event IDs 6272 / 6273 / 6274)
    auditpol /set /subcategory:"Network Policy Server" /success:enable /failure:enable
}

$RadiusSecret = Read-Host -Prompt 'Enter RADIUS Shared Secret (RRAS <-> NPS)'
Invoke-Command -ComputerName 'VC-RDS01.ad.leonida.vc' -ArgumentList $RadiusSecret -ScriptBlock {
    param($Secret)
    New-NpsRadiusClient -Name 'VC-RDS01-RRAS' -Address '10.60.10.30' -SharedSecret $Secret -Enabled $true

    # Point local RRAS Concentrator at NPS RADIUS on UDP 1812 / 1813
    Set-RemoteAccessRadius -ServerName '10.60.10.30' -SharedSecret $Secret -Purpose Authentication -PassThru
    Add-RemoteAccessRadius -ServerName '10.60.10.30' -SharedSecret $Secret -Purpose Accounting
    Restart-Service -Name RemoteAccess, IAS -Force
}

# Audit latest NPS RADIUS Access-Accept (6272) & Access-Reject (6273) Decisions
Invoke-Command -ComputerName 'VC-RDS01.ad.leonida.vc' -ScriptBlock {
    Get-WinEvent -FilterHashtable @{LogName='Security'; Id=6272,6273} -MaxEvents 5 -ErrorAction SilentlyContinue |
        Select-Object TimeCreated, Id, @{N='Decision';E={if($_.Id -eq 6272){'GRANTED'}else{'DENIED'}}}, Message
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 DISPATCH ALERT: Authorized User Denied VPN with NPS Event ID `6273` (`Reason Code 16`, `22`, or `65`)**
> - **Symptom**: Brian Heder (`b.heder`, member of `GG_Keys_Logistics`) tries connecting over VPN and gets **`Access Denied`**. `VC-RDS01`'s `Security` log records **Event ID `6273`** (*Network Policy Server denied access to a user*).
> - **Root Cause** *(Decode the exact **`Reason Code`** inside Event ID `6273`!)*:
>   - **Reason Code `16`**: NPS lacks permission to read `b.heder`'s AD user object because **NPS was never registered in Active Directory** (`RAS and IAS Servers` group), OR the RADIUS shared secret between RRAS and NPS has a typo!
>   - **Reason Code `22` / `66`**: Client attempted `MS-CHAPv2` password auth while the NPS policy strictly mandates `EAP-TLS` certificate auth.
>   - **Reason Code `65`**: Someone explicitly toggled **`Deny access`** on the **Dial-in** tab of `b.heder`'s user object in `dsa.msc` (instead of leaving it on **`Control access through NPS Network Policy`**).
> - **🖥️ Desktop GUI Fix**: In **`dsa.msc`**, open `b.heder` → **Dial-in** tab → ensure **Control access through NPS Network Policy** is selected. In **`nps.msc`**, right-click **`NPS (Local)`** → **Register server in Active Directory**.
> - **🌐 WAC v2 Web Fix**: Open **`vc-rds01.ad.leonida.vc`** → **Events** → `Security` → Click **Event ID `6273`** and scroll down in the event pane to read **`Reason Code`** and **`Policy Name`**.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Verify VC-RDS01$ is in 'RAS and IAS Servers' & reset user msNPAllowDialin to NPS Policy Control ($null):
>   Get-ADGroupMember -Identity 'RAS and IAS Servers'
>   Set-ADUser -Identity 'b.heder' -Clear msNPAllowDialin
>   ```

---

## 09.5 IP Address Management (IPAM) & Switch Embedded Teaming (SET)

As the Leonida Syndicate scales across four sites (`10.60.10.0/24` through `10.60.40.0/24`), tracking subnets in spreadsheets invites IP collisions. Meanwhile, on our physical/Hyper-V hosts (`PG-HV01`), we need dual-NIC hardware redundancy.

> ⚠️ **CRITICAL WINDOWS SERVER 2025 ARCHITECTURAL RULE — LBFO IS DEPRECATED FOR HYPER-V!**
> Legacy **Load Balancing and Failover (`New-NetLbfoTeam` / Server Manager NIC Teaming GUI)** is **deprecated and blocked** from binding to Hyper-V Virtual Switches in Windows Server 2022 and **Windows Server 2025**! Always deploy **Switch Embedded Teaming (SET)** (`New-VMSwitch -EnableEmbeddedTeaming $true`), which embeds active-active NIC teaming directly inside the Hyper-V extensible switch while unlocking **SMB Direct RDMA** and **Network ATC** ([Mission 11](../11-failover-clustering-s2d-network-atc/README.md))!

### Hands-On Execution: Provisioning IPAM & Deploying a Switch Embedded Team (SET)

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Install & Provision IPAM in Server Manager (`VC-RDS01` or Dedicated Mgmt Node)**:
   - Open **Server Manager** → **Add Roles and Features** → **Features** → Check **IP Address Management (IPAM) Server** *(Note: never install IPAM directly on an Active Directory Domain Controller!)* → **Install**.
   - In Server Manager's left navigation, click **IPAM**:
     - **Step 2 — Provision the IPAM server**: Choose **Group Policy Based** provisioning → GPO prefix: **`LEONIDA-IPAM`** → **Apply**.
     - **Step 3 — Configure server discovery**: Click **Add** → Select `ad.leonida.vc` (`Domain Controller`, `DNS Server`, `DHCP Server`) → **OK**.
     - **Step 4 — Start server discovery** → Wait for completion → **Step 5 — Select or add servers to manage and verify IPAM access**: Right-click `VC-DC01` and `VC-DC02-CORE` → **Edit Server** → Set Manageability status to **Managed** (after running `Invoke-IpamGpoProvisioning` and `gpupdate /force` on DCs!).
   - Click **IP Address Space** → **IP Address Blocks** to monitor real-time utilization percentages across `10.60.10.0/24` – `10.60.40.0/24`!
2. **Inspect Switch Embedded Teaming (SET)**:
   - SET is purposefully managed via **Windows Admin Center v2** or **PowerShell** (do **not** use the legacy Server Manager `lbfoadmin.exe` NIC Teaming tile!). Once created, open **Hyper-V Manager (`virtmgmt.msc`)** → **Virtual Switch Manager** to inspect **`Leonida-Uplink-SET`** bound cleanly to your host uplinks.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. **Create a Switch Embedded Team (SET) Visually in WAC v2**:
   - Connect to **`pg-hv01.ad.leonida.vc`** (or any host with 2+ symmetric network adapters, e.g., `NIC1` and `NIC2`) in WAC (`https://vc-wac01.ad.leonida.vc`).
   - Select **Virtual switches** in the left menu → Click **+ New**:
     - **Name**: **`Leonida-Uplink-SET`**
     - **Switch Type**: **External**
     - Check **Enable teaming (Switch Embedded Teaming)**!
     - Check both physical network adapters (**`NIC1`** and **`NIC2`**) → Check **Allow management operating system to share this network adapter** → Click **Save**.
2. Open the **Networks** blade to confirm the converged virtual host adapter (`vEthernet (Leonida-Uplink-SET)`) is online with aggregated throughput and automatic link-failure resilience!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# 1. DEPLOY IPAM ON VC-RDS01 & PROVISION ACCESS GPOs IN ad.leonida.vc
# =====================================================================
Invoke-Command -ComputerName 'VC-RDS01.ad.leonida.vc' -ScriptBlock {
    Install-WindowsFeature -Name IPAM -IncludeManagementTools
    Invoke-IpamServerProvisioning -WidSchemaPath 'C:\Windows\System32\IPAM\Database' -ProvisioningMethod Automatic -GpoPrefix 'LEONIDA-IPAM' -Force
}

# Create the 3 required IPAM GPOs (_DHCP, _DNS, _DC_NPS) in ad.leonida.vc & refresh DCs
Invoke-IpamGpoProvisioning -Domain 'ad.leonida.vc' -GpoPrefixName 'LEONIDA-IPAM' `
    -IpamServerFqdn 'vc-rds01.ad.leonida.vc' -Force

Invoke-Command -ComputerName 'VC-DC01','VC-DC02-CORE' -ScriptBlock { gpupdate /force | Out-Null }

# =====================================================================
# 2. CREATE SWITCH EMBEDDED TEAM (SET) ON HYPER-V / WORKLOAD HOST
# (Run on PG-HV01 or a Lab VM provisioned with 2 symmetric NICs: NIC1, NIC2)
# =====================================================================
New-VMSwitch -Name 'Leonida-Uplink-SET' `
    -NetAdapterName 'NIC1','NIC2' `
    -EnableEmbeddedTeaming $true `
    -AllowManagementOS $true

# Configure Dynamic Load Balancing (Hyper-V Port or Dynamic) & Verify Team Members
Set-VMSwitchTeam -Name 'Leonida-Uplink-SET' -LoadBalancingAlgorithm Dynamic
Get-VMSwitchTeam -Name 'Leonida-Uplink-SET' |
    Select-Object Name, NetAdapterInterfaceDescription, TeamingMode, LoadBalancingAlgorithm
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 DISPATCH ALERT: `New-VMSwitch` Rejects Legacy LBFO Team or IPAM Shows `Access Blocked` (`Event ID 10424`)**
> - **Symptom**:
>   1. Running `New-VMSwitch` against an old Server Manager NIC Team throws **`LBFO teaming is deprecated and no longer supported with Hyper-V virtual switches`**.
>   2. In Server Manager → **IPAM**, `VC-DC01` and `VC-DC02-CORE` stay stuck on **`IPAM Access Status: Unblock / Access Blocked`**, logging **Event ID `10424` / `10504`** in `Microsoft-Windows-IPAM/Operational`.
> - **Root Cause**:
>   1. Microsoft deprecated binding Hyper-V vSwitches to `NetLbfoTeam` adapters; you must dissolve the LBFO team and pass raw physical symmetric NICs directly to `New-VMSwitch -EnableEmbeddedTeaming $true`. *(Never try to bypass this in production with `-AllowNetLbfoTeams`—Migrate to SET!)*
>   2. IPAM uses security-filtered GPOs (`LEONIDA-IPAM_DC_NPS`, `LEONIDA-IPAM_DNS`, `LEONIDA-IPAM_DHCP`). Until `VC-DC01` and `VC-DC02-CORE` are marked **Managed** in IPAM *and* refresh their computer Kerberos TGT + Group Policy, firewall/Event Log ACLs remain closed.
> - **🖥️ Desktop GUI Fix**: For LBFO, open **Server Manager** → **Local Server** → **NIC Teaming** → Right-click the legacy team → **Delete**. For IPAM, mark servers **Managed** in **Server Manager → IPAM → Server Inventory**, wait for GPO security filtering to add `VC-DC01$`, then run `gpupdate /force` on `VC-DC01`.
> - **🌐 WAC v2 Web Fix**: Use WAC **Virtual switches** → **+ New** → **Enable teaming (SET)** directly on physical NICs; check **Events** → `Microsoft-Windows-IPAM/Operational` on `vc-rds01.ad.leonida.vc`.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # 1. Cleanly replace a legacy LBFO team with a modern WS 2025 SET switch:
>   Get-NetLbfoTeam | Remove-NetLbfoTeam -Confirm:$false
>   New-VMSwitch -Name 'Leonida-Uplink-SET' -NetAdapterName 'NIC1','NIC2' -EnableEmbeddedTeaming $true
>
>   # 2. Unblock IPAM GPO Security Filtering & Refresh DC Machine Tickets:
>   Invoke-IpamGpoProvisioning -Domain 'ad.leonida.vc' -GpoPrefixName 'LEONIDA-IPAM' -IpamServerFqdn 'vc-rds01.ad.leonida.vc' -Force
>   Invoke-Command -ComputerName 'VC-DC01','VC-DC02-CORE' -ScriptBlock { klist -li 0x3e7 purge; gpupdate /force }
>   ```

---

## ✅ Mission 09 Verification Checklist

Confirm Jason Duval's Vice City field communications grid is rock-solid before advancing to **Mission 10**:

| # | Syndicate Objective | Verification Command / Check | Expected Result |
| :-: | :--- | :--- | :--- |
| **1** | **HA DHCP 50/50 Failover** | `Get-DhcpServerv4Failover -ComputerName VC-DC01` | Mode: `LoadBalance` (`50%`), State: **`Normal`**. |
| **2** | **Split-Brain & DNSSEC** | `Resolve-DnsName portal.onlyraw.vc` & `-DnssecOk` on `ad.leonida.vc` | Internal clients get `10.60.10.25`; `RRSIG` records validated! |
| **3** | **IKEv2 Always-On VPN** | `Get-VpnServerConfiguration` on `VC-RDS01` | `GCMAES256` + `SHA384` + `Group14` bound to PKI cert. |
| **4** | **NPS RADIUS Enforcement** | `Security` Log **Event ID `6272` / `6273`** on `VC-RDS01` | `GG_Tier0_Architects` & `GG_Keys_Logistics` granted; others denied. |
| **5** | **IPAM & SET Uplinks** | `Get-VMSwitchTeam 'Leonida-Uplink-SET'` | `SwitchIndependent` + `Dynamic` SET active across dual NICs. |

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../08-pki-certificates-identity/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../10-deployment-automation-dsc/README.md)
