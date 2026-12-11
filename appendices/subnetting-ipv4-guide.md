---
title: "🔢 Appendix: Subnetting & Port Matrix"
nav_order: 84
---

# 🔢 IPv4 Subnetting, DNS Records & Enterprise Port Matrix

Expanded from Packt's *IPv4 Addressing & Subnetting Guides (`S03`–`S04`)* and applied directly to the **State of Leonida (`10.60.0.0/16`)** WAN.

---

## 1. Rapid CIDR Subnetting Cheat Table

| CIDR | Subnet Mask | Total IPs | Usable Hosts | Typical Leonida Syndicate Use Case |
| :---: | :--- | :---: | :---: | :--- |
| **`/30`** | `255.255.255.252` | 4 | **2** | Point-to-point WAN router links (Vice City ↔ Leonida Keys) |
| **`/28`** | `255.255.255.240` | 16 | **14** | Isolated Tier-0 PKI / PAW management enclave |
| **`/27`** | `255.255.255.224` | 32 | **30** | Dedicated Storage / RDMA S2D Cluster heartbeat VLAN |
| **`/26`** | `255.255.255.192` | 64 | **62** | Small branch office (Grassrivers Swamp Safehouse) |
| **`/25`** | `255.255.255.128` | 128 | **126** | Medium branch office (Leonida Keys Boatyard) |
| **`/24`** | `255.255.255.0` | 256 | **254** | Standard Leonida AD Site LAN (`10.60.10.0/24`, `10.60.20.0/24`, `10.60.30.0/24`) |
| **`/16`** | `255.255.0.0` | 65,536 | **65,534** | Master Leonida Enterprise Supernet (`10.60.0.0/16`) |

### Vice City HQ (`10.60.10.0/24`) IP Allocation Discipline
* **`10.60.10.1`** — Default Gateway / Firewall Router
* **`10.60.10.2` – `10.60.10.49`** — Static Infrastructure Servers (`VC-DC01=.10`, `VC-DC02-CORE=.11`, `VC-WAC01=.15`, `VC-CA01=.18`, `VC-FS01=.20`, `VC-WEB01=.25`, `VC-RDS01=.30`)
* **`10.60.10.50` – `10.60.10.99`** — DHCP Reservations (Admin PAWs `VC-PAW01=.50`, Network Printers)
* **`10.60.10.100` – `10.60.10.200`** — Dynamic DHCP Client Pool (`8-day` wired lease)

---

## 2. Essential Active Directory & Enterprise DNS Record Types

| Record | Full Name | Example in `ad.leonida.vc` | Why It Matters |
| :---: | :--- | :--- | :--- |
| **`A` / `AAAA`** | Host Address (IPv4 / IPv6) | `vc-fs01.ad.leonida.vc -> 10.60.10.20` | Maps hostname to IP address. |
| **`PTR`** | Pointer (Reverse Lookup) | `20.10.60.10.in-addr.arpa -> vc-fs01.ad.leonida.vc` | Maps IP back to FQDN (crucial for Kerberos audit clarity & anti-spoofing). |
| **`SRV`** | Service Locator | `_kerberos._tcp.ViceCity-HQ._sites.ad.leonida.vc` | **Lifeblood of AD!** Clients query SRV records to locate the nearest site DC! |
| **`CNAME`** | Canonical Name (Alias) | `wac.ad.leonida.vc -> vc-wac01.ad.leonida.vc` | Friendly alias surviving backend VM replacements. |
| **`SOA` & `NS`** | Start of Authority / Name Server | `vc-dc01.ad.leonida.vc`, `vc-dc02-core.ad.leonida.vc` | Declares authoritative DNS servers and zone serial numbers. |
| **`RRSIG` / `DNSKEY`** | DNSSEC Cryptographic Signature | Signed zone records on `ad.leonida.vc` | Prevents DNS cache poisoning / spoofing (Mission 09). |

---

## 3. Must-Know Windows Server 2025 Firewall Port Matrix

| Protocol / Workload | Transport & Port(s) | Troubleshooting Clue When Blocked |
| :--- | :--- | :--- |
| **DNS** | `UDP/53` (Queries) & `TCP/53` (Zone Transfers / DNSSEC) | Domain join fails immediately: *"An Active Directory Domain Controller could not be contacted."* |
| **DHCP** | `UDP/67` (Server) & `UDP/68` (Client) | Client falls back to APIPA `169.254.x.x` address. |
| **Kerberos Auth & Password Change** | `TCP & UDP / 88`, `TCP & UDP / 464` | Logons drop back to NTLM (or fail completely for *Protected Users*!). |
| **NTP (Windows Time)** | `UDP/123` | Clocks drift > 5 minutes → `KRB_AP_ERR_SKEW` blocks all Kerberos tickets! |
| **RPC Endpoint Mapper & Dynamic Ports** | `TCP/135` + `TCP/49152–65535` | *"The RPC server is unavailable"* during AD replication, MMC, or PKI enrollment. |
| **LDAP & LDAPS (Global Catalog)** | `TCP/389` (`3268` GC) & **`TCP/636` (`3269` LDAPS)** | ADUC, GPO bind, or Entra Cloud Sync connection timeouts. |
| **SMB Traditional vs. SMB over QUIC** | `TCP/445` (Traditional) vs. **`UDP/443` (SMB over QUIC!)** | Traditional `TCP/445` is blocked by every ISP; **SMB over QUIC (`UDP/443`)** traverses firewalls cleanly via TLS 1.3! |
| **WinRM & OpenSSH** | `TCP/5985` (HTTP), `TCP/5986` (HTTPS), **`TCP/22` (SSH)** | WAC, Server Manager, `Enter-PSSession`, or `ssh` fails to connect. |

---

[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)
