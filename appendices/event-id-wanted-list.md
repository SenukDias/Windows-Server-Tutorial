---
title: "🚓 Appendix: Event ID Wanted List"
nav_order: 85
---

# 🚓 Leonida PD Dispatch: Critical Windows Server Event ID Wanted List

Expanded from Packt's *Common Windows Server Event Logs (`S08`)*—Cal Hampton's SOC wall chart for hunting outages, breaches, and misconfigurations across Windows Server 2025.

---

## 1. Security & Active Directory Authentication (`Security` Log)

| Event ID | Wanted Level | Meaning | Key Fields to Inspect (`Get-WinEvent` / WAC Events) |
| :---: | :---: | :--- | :--- |
| **`4624`** | ⭐ | Successful Account Logon | Check **Logon Type**: `2` (Interactive), `3` (Network/SMB), `10` (RDP). |
| **`4625`** | ⭐⭐⭐ | **Failed Account Logon** | Check `SubStatus`: `0xC000006A` (bad password), `0xC0000234` (locked out), `0xC0000133` (time skew!). |
| **`4740`** | ⭐⭐⭐⭐ | **User Account Locked Out** *(on PDC Emulator)* | Look at **`Caller Computer Name`** to find the exact device holding stale cached credentials! |
| **`4720` / `4726`** | ⭐⭐ | User Account Created / Deleted | Who created or purged an account in `OU=ViceCity`? |
| **`4728` / `4732`** | ⭐⭐⭐⭐ | Member Added to Global / Local Security Group | Watch `Domain Admins`, `Enterprise Admins`, and `Tier0` groups like a hawk! |
| **`4662`** | ⭐⭐⭐ | Operation Performed on an AD Object | Audits **who read a decrypted Windows LAPS password** (`msLAPS-EncryptedPassword`)! |
| **`4688` / `4104`** | ⭐⭐⭐ | Process Creation / PowerShell Script Block | Captures full de-obfuscated PowerShell commands run on any server. |

---

## 2. Active Directory Replication, Group Policy & Time (`Directory Service` & `System` Logs)

| Event ID | Log Source | Meaning & Rapid Fix |
| :---: | :--- | :--- |
| **`1058` / `1030`** | `GroupPolicy` (`System`) | Client failed to read `gpt.ini` from `\\ad.leonida.vc\SYSVOL`. Check DNS, DFSR SYSVOL health, and SMB signing! |
| **`2042`** | `NTDS Replication` | **Tombstone Lifetime Exceeded!** DC hasn't replicated for > 180 days; quarantine lingering objects (`repadmin /removelingeringobjects`). |
| **`1311`** | `NTDS KCC` | KCC cannot build a replication spanning tree across AD Sites (`ViceCity-HQ` ↔ `LeonidaKeys`). Verify Site Links & firewall ports! |
| **`36` / `129`** | `Microsoft-Windows-Time-Service` | Time unsynchronized or NTP peer unreachable (`UDP/123`). Fix PDC Emulator `w32tm` before Kerberos breaks! |
| **`1056` / `1063`** | `DHCP-Server` | DHCP Server ** lacks AD Authorization** or detected a rogue DHCP server on the LAN (`Add-DhcpServerInDC`). |

---

## 3. Storage, SMB, PKI, Clustering & WDAC (`Applications and Services Logs`)

| Event ID | Log Channel | Meaning & Rapid Fix |
| :---: | :--- | :--- |
| **`30809` / `30815`** | `SmbServer/Connectivity` | **SMB over QUIC** TLS 1.3 handshake or certificate mapping failure (verify SAN matches FQDN & `UDP/443` open). |
| **`2213`** | `DFS Replication` | **DFSR Dirty Shutdown!** Volume lost power; run the exact `wmic` / `Invoke-CimMethod ResumeReplication` command printed inside Event 2213! |
| **`100` / `44`** | `CertificationAuthority` | AD CS failed to issue certificate or publish CRL. Verify CDP HTTP path & template `Enroll` permissions. |
| **`1135` / `1177`** | `FailoverClustering` | **Cluster Node Removed / Quorum Lost!** Heartbeat network severed or witness unreachable (`Start-ClusterNode -FixQuorum` in DR). |
| **`3076` / `3077`** | `CodeIntegrity/Operational` | **WDAC (App Control)** Audit-block (`3076`) vs Enforced-block (`3077`) of an untrusted binary. |
| **`10010` / `10018`** | `Microsoft-Windows-LAPS/Operational` | Windows LAPS successfully rotated and encrypted password to AD (`10018`) or hit AD write permission error (`10010` → run `Set-LapsADComputerSelfPermission`). |

---

[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)
