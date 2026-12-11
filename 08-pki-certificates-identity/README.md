---
title: "Mission 08: Enterprise PKI (AD CS) & Delegated MSA (dMSA)"
nav_order: 10
---

![Mission 08 Banner](../images/chapters/ch08-banner.svg)

# 🔐 Mission 08: Enterprise PKI (AD CS) & Delegated MSA (dMSA)

> **🌴 LEONIDA SYNDICATE BRIEFING — OPERATION IRON SIGNET**
> - **Mission Handlers**: **Raul Bautista** (*Vault Cryptography Tactician*), **Lucia Caminos** (*Lead Infrastructure Architect*), & **Jason Duval** (*Server Core & Automation Lead*)
> - **Difficulty Tier**: 🟡 **Tier 2 — Syndicate Boss (Intermediate)** | **Wanted Risk**: `★★★★☆`
> - **Estimated Time**: 90–120 Minutes
> - **Lab Targets**:
>   - `LEONIDA-ROOT-CA` *(Air-Gapped Workgroup VM — Offline Standalone Root CA)*
>   - `VC-CA01` (`10.60.10.18` — *Leonida Syndicate Issuing CA* & HTTP CRL/AIA Responder)
>   - `VC-DC01` (`10.60.10.10`) & `VC-DC02-CORE` (`10.60.10.11`) — LDAPS (`TCP/636`) & KDS Root Key
>   - `VC-WAC01` (`10.60.10.15`), `VC-FS01` (`10.60.10.20`), `VC-WEB01` (`10.60.10.25`), & `VC-RDS01` (`10.60.10.30`)
> - **Official Microsoft Learn Authorities**:
>   - 📘 [Active Directory Certificate Services (AD CS) Overview](https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/active-directory-certificate-services-overview)
>   - 📘 [Delegated Managed Service Accounts (dMSA) Overview in Windows Server 2025](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-overview)
>   - 📘 [Configure Server Certificate Auto-Enrollment](https://learn.microsoft.com/en-us/windows-server/networking/core-network-guide/cncg/server-certs/configure-server-certificate-auto-enrollment)
>   - 📘 [What's New in Windows Server 2025 — Identity & Security](https://learn.microsoft.com/en-us/windows-server/get-started/whats-new-in-windows-server-2025)

> *"Self-signed certificates and static service passwords in plain sight? Might as well hand the Feds the vault combination on a cocktail napkin. Build me an air-gapped Root of Trust, put an Enterprise Issuing CA on `VC-CA01`, lock down every TLS socket in Vice City, and replace Dre'Quan's legacy web service passwords with Windows Server 2025 Delegated MSAs."*
> — **Raul Bautista**, *High-Stakes Vault Cryptography Briefing*

---

## 🏗️ Architectural Blueprint: Two-Tier PKI & WS 2025 dMSA Identity

In amateur labs, admins slap an Enterprise Root CA directly onto a Domain Controller. In production—and inside the Leonida Syndicate—that is a fatal architectural flaw: if an online Root CA is ever breached, or if you must demote that Domain Controller, your entire cryptographic chain of trust collapses.

In **Mission 08**, you engineer a true **Two-Tier Enterprise Public Key Infrastructure (PKI)** paired with **Windows Server 2025 Delegated Managed Service Accounts (dMSA)**:

```mermaid
flowchart TB
    subgraph AIRGAP["🔒 Air-Gapped Vault (Powered Off After Ceremony)"]
        ROOT["LEONIDA-ROOT-CA\nOffline Standalone Root CA\n4096-bit RSA • SHA-256 • 20-Year Validity"]
    end

    subgraph TIER0["🏙️ ViceCity-HQ Tier-0 PKI & Identity (10.60.10.0/24)"]
        ISS["VC-CA01 (10.60.10.18)\nLeonida Syndicate Issuing CA\nEnterprise Subordinate CA • 10-Year Validity"]
        CDP["IIS HTTP Responder (pki.ad.leonida.vc/pki)\nBase & Delta CRL (CDP) + Issuing Certs (AIA)"]
        DC["VC-DC01 & VC-DC02-CORE\nLDAPS (TCP/636) • KDS Root Key • WS 2025 KDC"]
    end

    subgraph FLEET["⚡ Auto-Enrolled Workloads & WS 2025 dMSA Consumers"]
        WAC["VC-WAC01 (10.60.10.15)\nWAC v2 HTTPS Gateway (:443)"]
        FS["VC-FS01 (10.60.10.20)\nLeonida-SMB-QUIC TLS 1.3 (UDP/443)"]
        WEB["VC-WEB01 (10.60.10.25)\nIIS portal.onlyraw.vc + dmsa-onlyrawweb$"]
        RDS["VC-RDS01 (10.60.10.30)\nRDS Broker/Web/Host + IKEv2 VPN Certs"]
    end

    ROOT ==>|"1. Signs Sub-CA Request (.req -> .crt)\n& Publishes Root CRL"| ISS
    ISS -->|"2. Publishes CRLs & AIA"| CDP
    ISS -->|"3. GPO Auto-Enrollment"| DC
    ISS -->|"3. GPO Auto-Enrollment & Custom Templates"| WAC
    ISS -->|"3. Leonida-SMB-QUIC Template"| FS
    ISS -->|"3. Leonida-Web-TLS Template"| WEB
    ISS -->|"3. RDS & VPN Templates"| RDS
    DC ==>|"4. KDS 240-Byte Key + PAC SID Superseding\n(Replaces svc_legacy_web)"| WEB
```

### Why This Architecture Matters in Windows Server 2025
1. **Air-Gapped Root Protection**: `LEONIDA-ROOT-CA` never joins Active Directory and has no virtual NIC attached during normal operations. Its private key sits powered off and encrypted.
2. **HTTP-First CRL & AIA Design**: Modern workloads like **SMB over QUIC** ([Mission 07](../07-modern-storage-dfs-smb-quic/README.md)), **IKEv2 VPN** ([Mission 09](../09-advanced-networking-vpn-ipam/README.md)), and **Grassrivers AD-Less Workgroup Clusters** ([Mission 11](../11-failover-clustering-s2d-network-atc/README.md)) validate certificates *before* or *without* an Active Directory LDAP session. Publishing CRL Distribution Points (CDP) and Authority Information Access (AIA) over plain **HTTP (`TCP/80`)** on `http://pki.ad.leonida.vc/pki` ensures instant revocation checks from anywhere.
3. **WS 2025 Delegated Managed Service Accounts (`dMSA`)**: Traditional static-password service accounts (`svc_legacy_web`) are the #1 target for **Kerberoasting** attacks. Windows Server 2025 introduces **dMSAs**, which bind cryptographically to authorized machine identities, rotate keys automatically via the KDC, and—unlike older gMSAs—can **seamlessly supersede and absorb the permissions of existing legacy service accounts** via `Start-ADServiceAccountMigration` without breaking legacy ACLs!

---

## 08.1 Deploying a Two-Tier AD CS Enterprise PKI (`LEONIDA-ROOT-CA` + `VC-CA01`)

Before installing the Root CA role on `LEONIDA-ROOT-CA`, you **must** place `C:\Windows\CAPolicy.inf` on disk. AD CS reads `CAPolicy.inf` *only* during initial CA key generation and renewal. Setting `LoadDefaultTemplates=0` prevents a Standalone CA from cluttering itself, and configuring `RenewalKeyLength=4096` enforces high-assurance Vault cryptography.

> 💡 **16 GB RAM Starter Lab Tip**: Spin up `LEONIDA-ROOT-CA` as a temporary 1 GB RAM Server Core VM with **no virtual switch connected** (transferring `.req` / `.crt` / `.crl` files via Hyper-V `Copy-VMFile` or a temporary virtual ISO/VHDX). Once `VC-CA01` is operational, shut down `LEONIDA-ROOT-CA` so it consumes **0 MB of RAM**!

### Hands-On Execution: Root CA Ceremony & Enterprise Issuing CA Promotion

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

#### Phase 1 — Offline Standalone Root CA (`LEONIDA-ROOT-CA`)
1. Log into the non-domain-joined **`LEONIDA-ROOT-CA`** console as local `Administrator`.
2. Open **Notepad** as Administrator and save **`C:\Windows\CAPolicy.inf`** with:
   ```ini
   [Version]
   Signature="$Windows NT$"

   [Certsrv_Server]
   RenewalKeyLength=4096
   RenewalValidityPeriod=Years
   RenewalValidityPeriodUnits=20
   CRLPeriod=Months
   CRLPeriodUnits=6
   CRLDeltaPeriod=Days
   CRLDeltaPeriodUnits=0
   LoadDefaultTemplates=0
   AlternateSignatureAlgorithm=0
   ```
3. Launch **Server Manager** → **Manage** → **Add Roles and Features** → Select **Active Directory Certificate Services** → Check **Certification Authority** only → Click **Install**.
4. Click the yellow notification flag → **Configure Active Directory Certificate Services on the destination server**:
   - **Setup Type**: **Standalone CA** (grayed-out Enterprise option confirms clean workgroup isolation!).
   - **CA Type**: **Root CA** → **Create a new private key**.
   - **Cryptography**: `RSA#Microsoft Software Key Storage Provider`, Key length **`4096`**, Hash algorithm **`SHA256`**.
   - **CA Name**: Common name **`Leonida Syndicate Root CA`** → Validity **`20 Years`** → Complete wizard.
5. Open **Certification Authority (`certsrv.msc`)** → Right-click **`Leonida Syndicate Root CA`** → **Properties** → **Extensions** tab:
   - Under **CRL Distribution Point (CDP)**, remove external `ldap:///` and `file://` entries (keep the local `C:\Windows\system32\CertSrv\CertEnroll\...` entry!). Click **Add** → enter `http://pki.ad.leonida.vc/pki/<CaName><CRLNameSuffix>.crl` → Check **Include in CRLs** and **Include in the CDP extension of issued certificates**.
   - Switch the dropdown to **Authority Information Access (AIA)** → Click **Add** → enter `http://pki.ad.leonida.vc/pki/<ServerDNSName>_<CaName><CertificateName>.crt` → Check **Include in the AIA extension of issued certificates**.
   - Click **Apply** and restart AD CS when prompted. Right-click **Revoked Certificates** → **All Tasks** → **Publish** → **New CRL**.
6. Copy the generated `.crt` and `.crl` files from `C:\Windows\System32\CertSrv\CertEnroll\` to `VC-CA01` (`C:\PKI\`).

#### Phase 2 — Domain-Joined Enterprise Issuing CA (`VC-CA01` — `10.60.10.18`)
1. On **`VC-DC01`**, open **DNS Manager (`dnsmgmt.msc`)** → Expand `ad.leonida.vc` → Right-click → **New Alias (CNAME)**: Alias `pki` pointing to `vc-ca01.ad.leonida.vc`.
2. Log into **`VC-CA01`** (`OU=PKI_And_Vault_Servers,OU=Tier0_Infrastructure,DC=ad,DC=leonida,DC=vc`) as **`LEONIDA\adm-lucia`** (Enterprise Admin is required solely for AD CS Forest Configuration container publication).
3. Place the Root `.crt` and `.crl` in `C:\PKI\` and publish them to Active Directory via an elevated prompt (`certutil -dspublish -f C:\PKI\LEONIDA-ROOT-CA_Leonida*Root*CA.crt RootCA` and `certutil -dspublish -f C:\PKI\Leonida*Root*CA.crl`), then run `gpupdate /force`.
4. Create `C:\Windows\CAPolicy.inf` on `VC-CA01` (`RenewalKeyLength=4096`, `RenewalValidityPeriod=Years`, `RenewalValidityPeriodUnits=10`).
5. In **Server Manager** → **Add Roles and Features**, install **Active Directory Certificate Services** (**Certification Authority** + **Certification Authority Web Enrollment**) and **Web Server (IIS)**.
6. Run the **AD CS Configuration Wizard** on `VC-CA01`:
   - **Setup Type**: **Enterprise CA** → **CA Type**: **Subordinate CA**.
   - **Private Key**: Create new `4096`-bit RSA SHA-256 key → Common Name: **`Leonida Syndicate Issuing CA`**.
   - **Certificate Request**: Save request file to `C:\PKI\vc-ca01-subca.req`.
7. Transfer `vc-ca01-subca.req` to **`LEONIDA-ROOT-CA`**:
   - In `certsrv.msc` on `LEONIDA-ROOT-CA`, right-click the CA → **All Tasks** → **Submit new request** → select `vc-ca01-subca.req`.
   - Click **Pending Requests** → Right-click the request → **All Tasks** → **Issue**.
   - Click **Issued Certificates** → Double-click the issued cert → **Details** tab → **Copy to File** → Base-64 encoded X.509 (`vc-ca01-issued.crt`).
8. Copy `vc-ca01-issued.crt` back to `C:\PKI\` on **`VC-CA01`**. In `certsrv.msc` on `VC-CA01`, right-click **`Leonida Syndicate Issuing CA`** → **All Tasks** → **Install CA Certificate** → select `vc-ca01-issued.crt` → **Start Service** (green checkmark appears!).
9. **Shut down `LEONIDA-ROOT-CA`** and export a BitLocker-encrypted backup of its VM / private key to Raul Bautista's offline vault.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> ⚠️ **WAC Engineering Boundary**: Windows Admin Center v2 does **not** include a graphical Certification Authority installation or `certsrv.msc` hierarchy management extension. However, you can deploy the prerequisite Windows roles, create the DNS `pki.ad.leonida.vc` CNAME, transfer `.req`/`.crt`/`.crl` files, and verify Root CA store propagation directly from your browser on `VC-PAW01`!

1. Browse to **`https://vc-wac01.ad.leonida.vc`** from `VC-PAW01` as `LEONIDA\adm-lucia`.
2. **Create PKI DNS Alias**:
   - Open **`vc-dc01.ad.leonida.vc`** → **DNS** tool → Select forward lookup zone **`ad.leonida.vc`**.
   - Click **+ Add** → Record type: **CNAME** → Alias name: `pki` → FQDN target: `vc-ca01.ad.leonida.vc` → **Create**.
3. **Install AD CS & IIS Roles on `VC-CA01`**:
   - Connect to **`vc-ca01.ad.leonida.vc`** → Select **Roles & features** in the left navigation.
   - Check **Active Directory Certificate Services** (*Certification Authority*) and **Web Server (IIS)** → Click **Install** (confirm management tools installation).
4. **Stage & Transfer Ceremony Artifacts via WAC Files Blade**:
   - Open **Files & file sharing** on **`vc-ca01.ad.leonida.vc`** → Navigate to `C:\` → Click **+ New folder** → Name it **`PKI`**.
   - Use **Upload** / **Download** in the **Files** blade to shuttle `vc-ca01-subca.req`, `vc-ca01-issued.crt`, and the Root `.crl` without opening RDP file shares!
5. **Execute Promotion & Verify Trust Store**:
   - Open the **PowerShell** blade on `vc-ca01.ad.leonida.vc` to run `Install-AdcsCertificationAuthority` and `certutil -installcert` (shown in Mode C).
   - Once complete, open the **Certificates** blade on **`vc-ca01.ad.leonida.vc`** → Expand **Local Machine** → **Trusted Root Certification Authorities** and confirm **`Leonida Syndicate Root CA`** appears with Status **`Valid`**.
   - Open the **Services** blade → Verify **`CertSvc` (Active Directory Certificate Services)** is **Running** (`Automatic`).

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# STEP 1: RUN ON OFFLINE STANDALONE ROOT CA (LEONIDA-ROOT-CA)
# =====================================================================
@'
[Version]
Signature="$Windows NT$"

[Certsrv_Server]
RenewalKeyLength=4096
RenewalValidityPeriod=Years
RenewalValidityPeriodUnits=20
CRLPeriod=Months
CRLPeriodUnits=6
CRLDeltaPeriod=Days
CRLDeltaPeriodUnits=0
LoadDefaultTemplates=0
AlternateSignatureAlgorithm=0
'@ | Set-Content -Path 'C:\Windows\CAPolicy.inf' -Encoding ASCII -Force

Install-WindowsFeature -Name ADCS-Cert-Authority -IncludeManagementTools

Install-AdcsCertificationAuthority `
    -CAType StandaloneRootCA `
    -CACommonName 'Leonida Syndicate Root CA' `
    -KeyLength 4096 `
    -HashAlgorithmName SHA256 `
    -CryptoProviderName 'RSA#Microsoft Software Key Storage Provider' `
    -ValidityPeriod Years `
    -ValidityPeriodUnits 20 `
    -Force

# Configure HTTP CDP and AIA URLs on the Offline Root CA
Get-CACrlDistributionPoint | Where-Object { $_.Uri -match '^ldap:|^http:|^file:' } | Remove-CACrlDistributionPoint -Force
Add-CACrlDistributionPoint `
    -Uri 'http://pki.ad.leonida.vc/pki/<CaName><CRLNameSuffix>.crl' `
    -AddToCertificateCdp -AddToFreshestCrl -PublishToServer:$false -Force

Get-CAAuthorityInformationAccess | Where-Object { $_.Uri -match '^ldap:|^http:|^file:' } | Remove-CAAuthorityInformationAccess -Force
Add-CAAuthorityInformationAccess `
    -Uri 'http://pki.ad.leonida.vc/pki/<ServerDNSName>_<CaName><CertificateName>.crt' `
    -AddToCertificateAia -Force

Restart-Service -Name CertSvc
certutil -CRL

# =====================================================================
# STEP 2: RUN ON VC-CA01 (10.60.10.18) AS LEONIDA\adm-lucia
# (After copying Root .crt and .crl from C:\Windows\System32\CertSrv\CertEnroll to VC-CA01 C:\PKI)
# =====================================================================
Invoke-Command -ComputerName 'VC-DC01.ad.leonida.vc' -ScriptBlock {
    Add-DnsServerResourceRecordCName -ZoneName 'ad.leonida.vc' -Name 'pki' -HostNameAlias 'vc-ca01.ad.leonida.vc'
}

New-Item -Path 'C:\PKI' -ItemType Directory -Force | Out-Null
$RootCert = (Get-ChildItem 'C:\PKI\*Leonida Syndicate Root CA*.crt' | Select-Object -First 1).FullName
$RootCrl  = (Get-ChildItem 'C:\PKI\*Leonida Syndicate Root CA*.crl' | Select-Object -First 1).FullName

# Publish Offline Root CA Trust & CRL into Active Directory Forest Configuration
certutil -dspublish -f $RootCert RootCA
certutil -dspublish -f $RootCrl
certutil -addstore -f Root $RootCert
certutil -addstore -f Root $RootCrl

@'
[Version]
Signature="$Windows NT$"

[Certsrv_Server]
RenewalKeyLength=4096
RenewalValidityPeriod=Years
RenewalValidityPeriodUnits=10
CRLPeriod=Weeks
CRLPeriodUnits=1
CRLDeltaPeriod=Days
CRLDeltaPeriodUnits=1
AlternateSignatureAlgorithm=0
'@ | Set-Content -Path 'C:\Windows\CAPolicy.inf' -Encoding ASCII -Force

Install-WindowsFeature -Name ADCS-Cert-Authority, Web-Server -IncludeManagementTools

Install-AdcsCertificationAuthority `
    -CAType EnterpriseSubordinateCA `
    -CACommonName 'Leonida Syndicate Issuing CA' `
    -KeyLength 4096 `
    -HashAlgorithmName SHA256 `
    -CryptoProviderName 'RSA#Microsoft Software Key Storage Provider' `
    -OutputCertRequestFile 'C:\PKI\vc-ca01-subca.req' `
    -Force

# =====================================================================
# STEP 3: ISSUE SUB-CA CERT ON LEONIDA-ROOT-CA, THEN INSTALL ON VC-CA01
# =====================================================================
# On LEONIDA-ROOT-CA:
#   certreq -submit C:\Temp\vc-ca01-subca.req
#   certutil -resubmit <RequestId>
#   certreq -retrieve <RequestId> C:\Temp\vc-ca01-issued.crt
#   Stop-Computer -Force   # Air-gap & vault the Root CA!

# Back on VC-CA01 after copying vc-ca01-issued.crt to C:\PKI\:
certutil -installcert 'C:\PKI\vc-ca01-issued.crt'
Start-Service -Name CertSvc

# Verify Enterprise Issuing CA Operational State
Get-Service -Name CertSvc
certutil -ping 'VC-CA01.ad.leonida.vc\Leonida Syndicate Issuing CA'
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 DISPATCH ALERT: `CertSvc` Fails to Start on `VC-CA01` (`CRYPT_E_REVOCATION_OFFLINE — 0x80092013`)**
> - **Symptom**: Right after installing `vc-ca01-issued.crt`, the **Active Directory Certificate Services (`CertSvc`)** service on `VC-CA01` terminates immediately. Opening `Application` logs reveals **Event ID `100`** and **Event ID `48`** (*`The revocation function was unable to check revocation because the revocation server was offline. 0x80092013`* from `Microsoft-Windows-CertificationAuthority`).
> - **Root Cause**: Before starting, a Subordinate CA validates its own certificate against the Root CA's CRL Distribution Point (`http://pki.ad.leonida.vc/pki/Leonida Syndicate Root CA.crl`). Because `VC-CA01`'s IIS `/pki` virtual directory isn't hosting the Root `.crl` yet (chicken-and-egg bootstrap!), revocation checking fails closed.
> - **🖥️ Desktop GUI Fix**: Copy `Leonida Syndicate Root CA.crl` into `C:\PKI`, configure the `/pki` IIS virtual directory first (Sub-Module 08.2), or open **Command Prompt (Admin)** to import the CRL directly into the local machine store via **Certificates MMC (`certlm.msc`)** → **Trusted Root Certification Authorities** → **Certificate Revocation List** → Right-click → **All Tasks** → **Import**.
> - **🌐 WAC v2 Web Fix**: Connect to `vc-ca01.ad.leonida.vc` → **Events** → Filter `Application` for **Event ID `100`**. Upload the Root `.crl` via **Files & file sharing** (`C:\PKI`), then use **Services** → **`CertSvc`** → **Start**.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Import the Root CRL locally & into AD, then verify chain revocation before starting CertSvc:
>   certutil -addstore -f Root 'C:\PKI\Leonida Syndicate Root CA.crl'
>   certutil -dspublish -f 'C:\PKI\Leonida Syndicate Root CA.crl'
>   Start-Service -Name CertSvc
>   certutil -verify 'C:\PKI\vc-ca01-issued.crt'
>   ```

---

## 08.2 HTTP CRL/AIA Responders, Custom Templates (`Leonida-Web-TLS`, `Leonida-SMB-QUIC`) & GPO Auto-Enrollment

An Enterprise Issuing CA is only as reliable as its **Revocation Infrastructure** and **Template Governance**:
- **IIS Double-Escaping Requirement**: Windows Delta CRLs append a literal plus sign (`+`) to the filename (e.g., `Leonida Syndicate Issuing CA+.crl`). By default, IIS Request Filtering blocks `+` characters in URLs with `HTTP 404.11` unless **`allowDoubleEscaping="true"`** is explicitly enabled!
- **Custom Templates**: You never edit Microsoft's built-in v1 templates directly. Instead, duplicate modern v3/v4 templates to create **`Workstation-AutoEnroll`** (zero-touch machine identity), **`Leonida-Web-TLS`** (for IIS, WAC, and LDAPS), and **`Leonida-SMB-QUIC`** (meeting Windows Server 2025's TLS 1.3 QUIC digital signature + Server Auth EKU requirements for `VC-FS01`).

### Hands-On Execution: Publishing `/pki`, Duplicating Templates & Linking Auto-Enrollment GPO

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI — AD CS Certification Authority & Certificate Templates](../images/screenshots/ch08/desktop.svg)

#### Step 1 — Publish the IIS `/pki` Virtual Directory & Enable Double Escaping (`VC-CA01`)
1. On **`VC-CA01`**, ensure `C:\PKI` grants **`NTFS Share & Security`** permissions: `SYSTEM` (*Full Control*), `Cert Publishers` (*Modify*), and `IIS_IUSRS` (*Read*). Copy the Offline Root `.crt` and `.crl` into `C:\PKI`.
2. Open **IIS Manager (`inetmgr`)** → Expand **`VC-CA01`** → **Sites** → Right-click **Default Web Site** → **Add Virtual Directory**:
   - **Alias**: `pki` | **Physical path**: `C:\PKI` → Click **OK**.
3. Select the **`pki`** virtual directory → Double-click **Directory Browsing** → Click **Enable** in the right Actions pane.
4. Select **`pki`** → Double-click **Request Filtering** → Click **Edit Feature Settings** → Check **Allow double escaping** → Click **OK**.
5. Open **`certsrv.msc`** → Right-click **`Leonida Syndicate Issuing CA`** → **Properties** → **Extensions** tab:
   - **CDP**: Add `C:\PKI\<CaName><CRLNameSuffix><DeltaCRLAllowed>.crl` (check **Publish CRLs to this location** and **Publish Delta CRLs to this location**). Add `http://pki.ad.leonida.vc/pki/<CaName><CRLNameSuffix><DeltaCRLAllowed>.crl` (check **Include in CRLs** and **Include in the CDP extension of issued certificates**).
   - **AIA**: Add `http://pki.ad.leonida.vc/pki/<ServerDNSName>_<CaName><CertificateName>.crt` (check **Include in the AIA extension of issued certificates**). Copy `VC-CA01`'s `.crt` from `CertEnroll` into `C:\PKI`, restart `CertSvc`, and publish a new CRL.
6. Launch **Enterprise PKI (`pkiview.msc`)** and verify every single AIA and CDP location reports **`OK`**!

#### Step 2 — Duplicate Custom Certificate Templates (`certtmpl.msc`)
1. In `certsrv.msc` on `VC-CA01`, right-click **Certificate Templates** → **Manage** (opens `certtmpl.msc`).
2. **Template A — `Workstation-AutoEnroll`**:
   - Right-click **Workstation Authentication** → **Duplicate Template**.
   - **General** tab: Template display name: **`Leonida Workstation AutoEnroll`** (`Validity`: 2 years).
   - **Security** tab: Select **`Domain Computers`** → Check **`Read`**, **`Enroll`**, and **`Autoenroll`** → Click **OK**.
3. **Template B — `Leonida-Web-TLS`**:
   - Right-click **Web Server** → **Duplicate Template**.
   - **Compatibility** tab: Certification Authority = **Windows Server 2016** (or highest available v4 schema), Recipient = **Windows 10 / Windows Server 2016**.
   - **General** tab: Display name: **`Leonida-Web-TLS`** (Template name: `Leonida-Web-TLS`).
   - **Cryptography** tab: Provider Category = **Key Storage Provider**, Algorithm = **RSA**, Minimum key size = **`2048`** (or `4096`), Request hash = **`SHA256`**.
   - **Subject Name** tab: Keep **Supply in the request** (restrict permissions strictly to trusted server admins/computers!).
   - **Security** tab: Grant **`GG_Tier0_Architects`** and a new group **`DL_PKI_WebServers`** (`VC-WAC01$`, `VC-WEB01$`, `VC-RDS01$`) **`Read`** and **`Enroll`** → Click **OK**.
4. **Template C — `Leonida-SMB-QUIC`** *(WS 2025 TLS 1.3 QUIC Ready)*:
   - Right-click **Web Server** → **Duplicate Template** → Display name: **`Leonida-SMB-QUIC`**.
   - **Cryptography** tab: **Key Storage Provider**, Algorithm **`RSA`** (2048+ bits) or **`ECDSA_P256`**, Hash **`SHA256`**.
   - **Extensions** tab → **Application Policies**: Confirm **`Server Authentication (1.3.6.1.5.5.7.3.1)`**. Edit **Key Usage**: Ensure **Digital signature** is enabled (mandatory for TLS 1.3!).
   - **Security** tab: Add **`VC-FS01$`** and **`KEYS-FS01$`** with **`Read`** and **`Enroll`** → Click **OK**.
5. Return to `certsrv.msc` → Right-click **Certificate Templates** → **New** → **Certificate Template to Issue** → Select **`Leonida Workstation AutoEnroll`**, **`Leonida-Web-TLS`**, **`Leonida-SMB-QUIC`**, and **`Kerberos Authentication`** → Click **OK**.

#### Step 3 — Link Fleet-Wide Auto-Enrollment GPO (`gpmc.msc`)
1. On **`VC-DC01`** (or `VC-PAW01` RSAT), open **Group Policy Management (`gpmc.msc`)**.
2. Right-click **`ad.leonida.vc`** → **Create a GPO in this domain, and Link it here...** → Name: **`GPO-Syndicate-PKI-AutoEnroll`**.
3. Right-click **`GPO-Syndicate-PKI-AutoEnroll`** → **Edit**:
   - Navigate to **Computer Configuration** → **Policies** → **Windows Settings** → **Security Settings** → **Public Key Policies**.
   - Double-click **Certificate Services Client - Auto-Enrollment**:
     - Configuration Model: **Enabled**.
     - Check **Renew expired certificates, update pending certificates, and remove revoked certificates**.
     - Check **Update certificates that use certificate templates** → Click **OK**.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web — Certificates Management Blade on VC-WEB01](../images/screenshots/ch08/wac.svg)

> ⚠️ **WAC Gap Note**: Duplicating AD CS Certificate Templates (`certtmpl.msc`) and authoring Group Policy ADMX settings (`gpmc.msc`) require RSAT MMC consoles or PowerShell. Once published, **Windows Admin Center v2 excels at inspecting auto-enrolled certificates, monitoring expiration windows, and verifying IIS `/pki` bindings across Server Core nodes!**

1. Connect to **`vc-ca01.ad.leonida.vc`** in WAC (`https://vc-wac01.ad.leonida.vc`).
2. **Verify IIS `/pki` Responder**:
   - Open the **IIS / Web Server** (or **Files & file sharing**) blade on `vc-ca01.ad.leonida.vc` and confirm `C:\PKI` contains:
     - `Leonida Syndicate Root CA.crt` and `Leonida Syndicate Root CA.crl`
     - `vc-ca01.ad.leonida.vc_Leonida Syndicate Issuing CA.crt`
     - `Leonida Syndicate Issuing CA.crl` and `Leonida Syndicate Issuing CA+.crl` (Delta CRL)
3. **Audit Fleet Auto-Enrollment on Server Core (`VC-WEB01` & `VC-DC02-CORE`)**:
   - Switch WAC to **`vc-web01.ad.leonida.vc`** → Open the **PowerShell** blade and trigger `gpupdate /force`.
   - Click the **Certificates** blade in the left menu:
     - Review the summary tiles at the top: **All**, **Expired (`0`)**, **Nearly Expired (`0`)**.
     - Expand **Local Machine** → **Personal** → Click the newly auto-enrolled **`vc-web01.ad.leonida.vc`** certificate.
     - Inspect the right-hand details pane: confirm **Issued By** = `Leonida Syndicate Issuing CA`, **Status** = `Valid`, and **Thumbprint** is populated.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI — WS 2025 Enterprise PKI & dMSA Provisioning](../images/screenshots/ch08/cli.svg)

```powershell
# =====================================================================
# 1. CONFIGURE IIS /PKI VIRTUAL DIRECTORY & DOUBLE-ESCAPING ON VC-CA01
# =====================================================================
Import-Module WebAdministration

# Grant Cert Publishers & SYSTEM NTFS Modify on C:\PKI
icacls 'C:\PKI' /grant 'SYSTEM:(OI)(CI)F' 'LEONIDA\Cert Publishers:(OI)(CI)M' 'IIS_IUSRS:(OI)(CI)RX'

# Create /pki virtual directory, enable Directory Browsing & Double Escaping for Delta '+' CRLs
New-WebVirtualDirectory -Site 'Default Web Site' -Name 'pki' -PhysicalPath 'C:\PKI' -Force
Set-WebConfigurationProperty -PSPath 'IIS:\Sites\Default Web Site\pki' `
    -Filter 'system.webServer/directoryBrowse' -Name 'enabled' -Value $true
Set-WebConfigurationProperty -PSPath 'IIS:\Sites\Default Web Site' `
    -Filter 'system.webServer/security/requestFiltering' -Name 'allowDoubleEscaping' -Value $true

# Configure HTTP-first CDP & Local File Publishing on VC-CA01
Get-CACrlDistributionPoint | Where-Object { $_.Uri -match '^http:|^file:' } | Remove-CACrlDistributionPoint -Force
Add-CACrlDistributionPoint `
    -Uri 'C:\PKI\<CaName><CRLNameSuffix><DeltaCRLAllowed>.crl' `
    -PublishToServer -PublishDeltaToServer -Force
Add-CACrlDistributionPoint `
    -Uri 'http://pki.ad.leonida.vc/pki/<CaName><CRLNameSuffix><DeltaCRLAllowed>.crl' `
    -AddToCertificateCdp -AddToFreshestCrl -Force

Get-CAAuthorityInformationAccess | Where-Object { $_.Uri -match '^http:|^file:' } | Remove-CAAuthorityInformationAccess -Force
Add-CAAuthorityInformationAccess `
    -Uri 'http://pki.ad.leonida.vc/pki/<ServerDNSName>_<CaName><CertificateName>.crt' `
    -AddToCertificateAia -Force

Copy-Item 'C:\Windows\System32\CertSrv\CertEnroll\*.crt' -Destination 'C:\PKI\' -Force
Restart-Service -Name CertSvc
certutil -CRL

# Test live HTTP Base & Delta CRL reachability!
Invoke-WebRequest -Uri 'http://pki.ad.leonida.vc/pki/Leonida%20Syndicate%20Issuing%20CA+.crl' -UseBasicParsing |
    Select-Object StatusCode, @{N='Bytes';E={$_.RawContentLength}}

# =====================================================================
# 2. CONFIGURE AUTO-ENROLLMENT GPO VIA REGISTRY POLICY ON VC-DC01
# =====================================================================
Invoke-Command -ComputerName 'VC-DC01.ad.leonida.vc' -ScriptBlock {
    $GpoName = 'GPO-Syndicate-PKI-AutoEnroll'
    if (-not (Get-GPO -Name $GpoName -ErrorAction SilentlyContinue)) {
        New-GPO -Name $GpoName | New-GPLink -Target 'DC=ad,DC=leonida,DC=vc' -LinkEnabled Yes | Out-Null
    }
    # AEPolicy = 7 (Enable + Renew/Update expired + Update templates)
    Set-GPRegistryValue -Name $GpoName `
        -Key 'HKLM\SOFTWARE\Policies\Microsoft\Cryptography\AutoEnrollment' `
        -ValueName 'AEPolicy' -Type DWord -Value 7 | Out-Null
}

# Trigger Auto-Enrollment pulse across the Vice City Server Fleet
$Servers = 'VC-DC01','VC-DC02-CORE','VC-WAC01','VC-FS01','VC-WEB01','VC-RDS01'
Invoke-Command -ComputerName $Servers -ScriptBlock {
    gpupdate /force | Out-Null
    certutil -pulse | Out-Null
    Get-ChildItem Cert:\LocalMachine\My |
        Where-Object { $_.Issuer -like '*Leonida Syndicate Issuing CA*' } |
        Select-Object PSComputerName, Subject, NotAfter, Thumbprint
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐)

> **🚨 DISPATCH ALERT: Delta CRL Fails with `HTTP 404.11` & Clients Log Auto-Enrollment Event ID `13` / `64`**
> - **Symptom**: Servers fail to enroll or validate certificates. On `VC-CA01`, `pkiview.msc` flags **`DeltaCRL Location #1 — Unable to Download`**, while IIS logs show `404 11` on `Leonida+Syndicate+Issuing+CA+.crl`. Alternatively, target servers log **Event ID `13`** or **`64`** in `Application` (`Microsoft-Windows-CertificateServicesClient-AutoEnrollment`) and `VC-CA01` logs **Event ID `44`** (*`Certificate enrollment denied by policy`*).
> - **Root Cause**:
>   1. IIS Request Filtering blocks the `+` character in Delta CRL URLs unless `allowDoubleEscaping` is `true`.
>   2. Event ID `44` / `13` occurs when `Domain Computers` (or the target machine's security group) was granted `Read` + `Enroll` on the template, **but `Autoenroll` was left unchecked**, or the computer has not refreshed its Kerberos TGT (`klist purge -li 0x3e7`) after being added to `DL_PKI_WebServers`!
> - **🖥️ Desktop GUI Fix**: Open **`pkiview.msc`** to pinpoint red `X` URLs → In **`inetmgr`**, enable **Allow double escaping** under **Request Filtering**. For Event ID `44`, open **`certtmpl.msc`** → Right-click the template → **Properties** → **Security** → Ensure **Read**, **Enroll**, and **Autoenroll** are all checked.
> - **🌐 WAC v2 Web Fix**: Open **`vc-web01.ad.leonida.vc`** → **Events** → `Application` → inspect **Event ID `13`/`64`** details to identify the exact failing template name, then use the **PowerShell** blade to purge SYSTEM Kerberos tickets and pulse auto-enrollment.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # 1. Fix IIS 404.11 Double-Escaping on VC-CA01:
>   Set-WebConfigurationProperty -PSPath 'IIS:\Sites\Default Web Site' `
>       -Filter 'system.webServer/security/requestFiltering' -Name 'allowDoubleEscaping' -Value $true
>
>   # 2. Refresh Computer SYSTEM Kerberos Group Membership & Re-Pulse Auto-Enrollment on Target:
>   klist -li 0x3e7 purge
>   gpupdate /force
>   certutil -pulse
>   ```

---

## 08.3 Securing LDAPS (`TCP/636`), WAC Gateway (`VC-WAC01`), IIS (`VC-WEB01`), and RDS (`VC-RDS01`)

With `VC-CA01` operational, Raul Bautista orders a complete purge of untrusted self-signed TLS certificates across Vice City HQ:

| Service & Host | Port / Protocol | Required Certificate SANs (`DNS=`) | Certificate Template |
| :--- | :--- | :--- | :--- |
| **LDAPS Domain Controllers** (`VC-DC01`, `VC-DC02-CORE`) | `TCP/636` & `TCP/3269` (GC) | `vc-dc01.ad.leonida.vc`, `ad.leonida.vc`, `LEONIDA` | `Kerberos Authentication` *(Auto-Enrolled)* |
| **Windows Admin Center v2** (`VC-WAC01`) | `TCP/443` (HTTPS) | `vc-wac01.ad.leonida.vc`, `vc-wac01` | `Leonida-Web-TLS` |
| **Only Raw Records Web Portal** (`VC-WEB01`) | `TCP/443` (HTTPS + SNI) | `portal.onlyraw.vc`, `vc-web01.ad.leonida.vc` | `Leonida-Web-TLS` |
| **SMB over QUIC File Server** (`VC-FS01`) | `UDP/443` (QUIC TLS 1.3) | `vc-fs01.ad.leonida.vc`, `syndicate.ad.leonida.vc` | `Leonida-SMB-QUIC` |
| **Remote Desktop Services** (`VC-RDS01`) | `TCP/443` & `TCP/3389` | `vc-rds01.ad.leonida.vc`, `rds.ad.leonida.vc` | `Leonida-Web-TLS` |

### Hands-On Execution: Enrolling SAN Certificates & Binding Production Services

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Verify LDAPS (`TCP/636`) on `VC-DC01`**:
   - Press `Win + R` → Run **`ldp.exe`** → Click **Connection** → **Connect**:
     - **Server**: `vc-dc01.ad.leonida.vc` | **Port**: **`636`** | Check **SSL** → Click **OK**.
   - Verify the output pane reads: `Established connection to vc-dc01.ad.leonida.vc` using TLS 1.2/1.3 without certificate errors!
2. **Enroll & Bind IIS HTTPS on `VC-WEB01` (via Remote IIS Manager or `certlm.msc`)**:
   - Open **`certlm.msc`** connected to `VC-WEB01` (or locally on `VC-RDS01` / `VC-WAC01`):
     - Right-click **Personal** → **Certificates** → **All Tasks** → **Request New Certificate...** → Select **Active Directory Enrollment Policy**.
     - Check **`Leonida-Web-TLS`** → Click the yellow warning link **More information is required to enroll for this certificate**:
       - **Subject Name** → Type: *Common name* = `portal.onlyraw.vc`.
       - **Alternative Name** → Type: *DNS* → Add **`portal.onlyraw.vc`** and **`vc-web01.ad.leonida.vc`** → **OK** → **Enroll**.
   - Open **IIS Manager (`inetmgr`)** → Connect to **`VC-WEB01`** → Select **`OnlyRawPortal`** → Click **Bindings...** → **Add**:
     - **Type**: `https` | **Port**: `443` | **Host name**: `portal.onlyraw.vc` (check **Require Server Name Indication**) | **SSL certificate**: Select `portal.onlyraw.vc` → **OK**.
3. **Bind Enterprise Certificate to Remote Desktop Services (`VC-RDS01`)**:
   - Enroll `vc-rds01.ad.leonida.vc` using `Leonida-Web-TLS` (marking the private key **Exportable** on the *Private Key* → *Key options* tab so RDS Deployment Properties can distribute a `.pfx` across RDS roles).
   - Open **Server Manager** → **Remote Desktop Services** → **Overview** → Click **Tasks** under *Deployment Overview* → **Edit Deployment Properties** → **Certificates**:
     - Select **RD Connection Broker (Enable SSO)**, **RD Connection Broker (Publishing)**, and **RD Web Access** → Click **Select existing certificate...** → Apply the `vc-rds01.ad.leonida.vc` certificate.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. **Upgrade WAC v2 Gateway (`VC-WAC01`) to Your Trusted PKI Certificate**:
   - Connect to **`vc-wac01.ad.leonida.vc`** → Open **Certificates** → **Local Machine** → **Personal** → Confirm the `vc-wac01.ad.leonida.vc` certificate issued by `Leonida Syndicate Issuing CA` is present and copy its **Thumbprint**.
   - Click the **Settings (⚙️)** gear icon in the top-right corner of WAC → **Gateway** → **HTTPS / Certificate** (or re-run `Register-WACService` / `Set-WACCertificate` via PowerShell) and bind the new thumbprint. Refresh Edge on `VC-PAW01`: the browser padlock for `https://vc-wac01.ad.leonida.vc` is now **100% trusted with zero warnings**!
2. **Verify `VC-WEB01` & `VC-FS01` Bindings in Browser**:
   - Connect to **`vc-web01.ad.leonida.vc`** → **Certificates** → Confirm `portal.onlyraw.vc` is valid and non-expired.
   - Connect to **`vc-fs01.ad.leonida.vc`** → **Files & file sharing** → **Configure SMB over QUIC** → Select the **`vc-fs01.ad.leonida.vc`** certificate issued from **`Leonida-SMB-QUIC`** and click **Enable / Update**.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# 1. VERIFY LDAPS (TCP/636) TLS HANDSHAKE ON BOTH DOMAIN CONTROLLERS
# =====================================================================
foreach ($DC in 'vc-dc01.ad.leonida.vc','vc-dc02-core.ad.leonida.vc') {
    $Tcp = [System.Net.Sockets.TcpClient]::new($DC, 636)
    $Ssl = [System.Net.Security.SslStream]::new($Tcp.GetStream(), $false)
    $Ssl.AuthenticateAsClient($DC)
    [PSCustomObject]@{
        DomainController = $DC
        Protocol         = $Ssl.SslProtocol
        CipherSuite      = $Ssl.NegotiatedCipherSuite
        CertIssuer       = $Ssl.RemoteCertificate.Issuer
    }
    $Ssl.Dispose(); $Tcp.Dispose()
}

# =====================================================================
# 2. ENROLL & BIND HTTPS ON VC-WEB01 (SERVER CORE)
# =====================================================================
Invoke-Command -ComputerName 'VC-WEB01.ad.leonida.vc' -ScriptBlock {
    $Req = Get-Certificate -Template 'Leonida-Web-TLS' `
        -SubjectName 'CN=portal.onlyraw.vc' `
        -DnsName 'portal.onlyraw.vc','vc-web01.ad.leonida.vc' `
        -CertStoreLocation 'Cert:\LocalMachine\My'

    Import-Module WebAdministration
    if (-not (Get-WebBinding -Name 'OnlyRawPortal' -Protocol 'https' -ErrorAction SilentlyContinue)) {
        New-WebBinding -Name 'OnlyRawPortal' -Protocol 'https' -Port 443 -HostHeader 'portal.onlyraw.vc' -SslFlags 1
    }
    $Binding = Get-WebBinding -Name 'OnlyRawPortal' -Protocol 'https' -Port 443
    $Binding.AddSslCertificate($Req.Certificate.Thumbprint, 'My')
}

# =====================================================================
# 3. BIND ENTERPRISE PKI CERT TO WAC GATEWAY (VC-WAC01) & RDS (VC-RDS01)
# =====================================================================
Invoke-Command -ComputerName 'VC-WAC01.ad.leonida.vc' -ScriptBlock {
    $WacCert = Get-Certificate -Template 'Leonida-Web-TLS' `
        -SubjectName 'CN=vc-wac01.ad.leonida.vc' `
        -DnsName 'vc-wac01.ad.leonida.vc','vc-wac01' `
        -CertStoreLocation 'Cert:\LocalMachine\My'
    # Bind new PKI thumbprint to Windows Admin Center v2 HTTPS Listener on TCP/443
    $AppId = '{6ba17838-21a8-4f86-a186-937f57f14b3c}'
    netsh http delete sslcert ipport=0.0.0.0:443 | Out-Null
    netsh http add sslcert ipport=0.0.0.0:443 certhash=$($WacCert.Certificate.Thumbprint) appid=$AppId certstorename=MY
    Restart-Service -Name WindowsAdminCenter -ErrorAction SilentlyContinue
}

Invoke-Command -ComputerName 'VC-RDS01.ad.leonida.vc' -ScriptBlock {
    $RdsCert = Get-Certificate -Template 'Leonida-Web-TLS' `
        -SubjectName 'CN=vc-rds01.ad.leonida.vc' `
        -DnsName 'vc-rds01.ad.leonida.vc','rds.ad.leonida.vc' `
        -CertStoreLocation 'Cert:\LocalMachine\My'

    # Bind TLS certificate to RDP Listener (Win32_TSGeneralSetting)
    $WmiPath = (Get-CimInstance -Namespace 'root/cimv2/TerminalServices' -ClassName Win32_TSGeneralSetting -Filter "TerminalName='RDP-tcp'")
    Set-CimInstance -InputObject $WmiPath -Property @{ SSLCertificateSHA1Hash = $RdsCert.Certificate.Thumbprint }
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> **🚨 DISPATCH ALERT: LDAPS `TCP/636` Drops Handshake (`Schannel Event ID 36870 / 36888`) or Wrong Certificate Selected**
> - **Symptom**: `ldp.exe` on port `636` fails with `Cannot open connection`, or clients connecting to `ldaps://ad.leonida.vc:636` fail hostname verification. `VC-DC01`'s `System` log records **Schannel Event ID `36870`** (*`A fatal error occurred when attempting to access the TLS server credential private key`*) or **Directory Service Event ID `1220`** never fires.
> - **Root Cause**:
>   1. When **multiple** Server Authentication certificates exist in `Cert:\LocalMachine\My` on a Domain Controller, `NTDS` automatically picks the one with the furthest expiration date—which may lack the `ad.leonida.vc` domain DNS SAN!
>   2. Schannel Event `36870` indicates `SYSTEM` / `NETWORK SERVICE` lacks `Read` ACLs on the CNG private key in `C:\ProgramData\Microsoft\Crypto\Keys`, or an unsupported HSM/KSP flag was chosen.
> - **🖥️ Desktop GUI Fix**: To force Active Directory to use ONE specific LDAPS certificate regardless of other certs in `LocalMachine\My`, open **`mmc.exe`** → **File** → **Add/Remove Snap-in** → **Certificates** → **Service account** → Local computer → Select **`Active Directory Domain Services` (`NTDS\Personal`)** and import/copy *only* the valid LDAPS certificate into `NTDS\Personal`! Also right-click the cert in `certlm.msc` → **All Tasks** → **Manage Private Keys** and confirm `SYSTEM` and `NETWORK SERVICE` have `Read` access.
> - **🌐 WAC v2 Web Fix**: Connect to `vc-dc01.ad.leonida.vc` → **Certificates** → **Local Machine → Personal** → Delete stale/duplicate self-signed certs so only the valid `Kerberos Authentication` cert remains, then check **Events** → `Directory Service` for **Event ID `1220`** (*`LDAP over SSL is now available`*).
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # Audit all Server Auth certs on VC-DC01 and verify NTDS Event ID 1220:
>   Get-ChildItem Cert:\LocalMachine\My |
>       Select-Object Thumbprint, Subject, @{N='SAN';E={$_.DnsNameList.Unicode -join ','}}, NotAfter, HasPrivateKey
>
>   Get-WinEvent -FilterHashtable @{LogName='Directory Service'; Id=1220} -MaxEvents 1 | Format-List TimeCreated, Message
>   ```

---

## 08.4 WS 2025 Flagship: Delegated Managed Service Accounts (dMSA) & Legacy Account Migration

Dre'Quan Priest's legacy web engineering contractor created **`LEONIDA\svc_legacy_web`** with a static 12-character password embedded in IIS application pools, scheduled tasks, and file-share ACLs on `VC-FS01`. Before Windows Server 2025, migrating `svc_legacy_web` to a Group Managed Service Account (`gMSA`) was painful: every single NTFS ACL, SQL login, SPN, and group membership referencing the old SID had to be manually discovered and re-ACL'd during a maintenance outage.

**Windows Server 2025 Delegated Managed Service Accounts (`dMSA`)** change identity security forever:

| Capability | Legacy User (`svc_legacy_web`) | WS 2012+ `gMSA` | **🆕 WS 2025 `dMSA`** |
| :--- | :---: | :---: | :---: |
| **Password Management** | Manual / Static (Kerberoastable!) | Automatic 30-day KDS rotation | **Automatic KDS machine-bound keys** |
| **Interactive Human Logon** | Possible unless blocked via GPO | Impossible | **Impossible (Cryptographically hardware/machine bound)** |
| **In-Place Legacy Migration** | N/A | ❌ Manual re-ACL & SPN cutover | ✅ **`Start-ADServiceAccountMigration` inherits old SIDs & SPNs automatically!** |
| **KDC Auditing & Rollback** | Weak | Standard | ✅ **Dedicated 3-phase migration state machine (`Undo` / `Complete`)** |

> 🔑 **Prerequisite Check**: dMSA requires at least one **Windows Server 2025 Domain Controller** (`VC-DC01` / `VC-DC02-CORE`) and a **Key Distribution Service (KDS) Root Key** in the forest. In multi-DC production, `Add-KdsRootKey -EffectiveImmediately` waits 10 hours so every DC replicates the key before issuing passwords; in our lab, `-EffectiveTime ((Get-Date).AddHours(-10))` activates it immediately.

### Hands-On Execution: KDS Root Key, Provisioning `dmsa-onlyrawweb$` & Superseding `svc_legacy_web`

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

> 💡 **GUI + PowerShell Hybrid Workflow**: Provisioning the KDS Root Key and triggering `Start-ADServiceAccountMigration` are performed via the `ActiveDirectory` PowerShell module, while **Active Directory Administrative Center (`dsac.exe`)** and **IIS Manager (`inetmgr`)** provide visual inspection of the dMSA's `msDS-DelegatedMSAState` lifecycle and AppPool binding!

1. After creating `dmsa-onlyrawweb` (see Mode C commands or run them in an elevated prompt on `VC-DC01`), open **Active Directory Administrative Center (`dsac.exe`)** on `VC-DC01` or `VC-PAW01`.
2. Navigate to **`ad (local)`** → **`Managed Service Accounts`** container:
   - Confirm **`dmsa-onlyrawweb`** appears with Object Class **`msDS-DelegatedManagedServiceAccount`**.
   - Double-click **`dmsa-onlyrawweb`** → Click **Extensions** → **Attribute Editor**:
     - **`msDS-DelegatedMSAState`**: `1` (*Migration In Progress*) → transitions to `2` (*Migration Completed*) after cutover!
     - **`msDS-ManagedAccountPrecededByLink`**: Points to `CN=svc_legacy_web,OU=OnlyRaw_Records,OU=ViceCity,DC=ad,DC=leonida,DC=vc`.
3. Inspect the superseded legacy user **`svc_legacy_web`** in `OU=OnlyRaw_Records`:
   - In **Attribute Editor**, verify **`msDS-SupersededServiceAccountState`** = `1` (or `2` once finalized, at which point `VC-DC01` permanently blocks direct password authentication as `svc_legacy_web`!).
4. Open **IIS Manager (`inetmgr`)** → Connect to **`VC-WEB01`** → Click **Application Pools**:
   - Right-click **`OnlyRawPool`** → **Advanced Settings...** → **Process Model** → **Identity** → Click **`...`**:
   - Select **Custom account** → **Set...** → Account: **`LEONIDA\dmsa-onlyrawweb$`** (note the trailing `$`!) → Leave **Password** and **Confirm password** **completely blank** → Click **OK**.
   - Recycle **`OnlyRawPool`** and browse to `https://portal.onlyraw.vc` to confirm seamless operation with inherited permissions!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

1. Connect to **`vc-dc01.ad.leonida.vc`** in WAC (`https://vc-wac01.ad.leonida.vc`) → Open the **PowerShell** blade to create the KDS Root Key and `dmsa-onlyrawweb$` (using the commands in Mode C).
2. Switch WAC to **`vc-web01.ad.leonida.vc`**:
   - Open the **PowerShell** blade and run `Install-ADServiceAccount -Identity 'dmsa-onlyrawweb'` and `Test-ADServiceAccount -Identity 'dmsa-onlyrawweb'` (confirm it returns **`True`**).
   - Open the **IIS / Web Server** blade (or **Services** / **Scheduled Tasks** if migrating background jobs) and update the `OnlyRawPool` Application Pool identity to **`LEONIDA\dmsa-onlyrawweb$`** with an empty password field.
3. Open **Events** on **`vc-dc01.ad.leonida.vc`** → **Security** log → Verify Kerberos TGT/TGS requests (`Event ID 4768` / `4769`) now originate from **`dmsa-onlyrawweb$`** while zero new logons appear for `svc_legacy_web`, proving it is safe to run `Complete-ADServiceAccountMigration`!

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# =====================================================================
# 1. CREATE KDS ROOT KEY & SIMULATED LEGACY ACCOUNT ON VC-DC01
# =====================================================================
Invoke-Command -ComputerName 'VC-DC01.ad.leonida.vc' -ScriptBlock {
    # Create KDS Root Key (backdated 10h ONLY for lab immediate activation!)
    if (-not (Get-KdsRootKey)) {
        Add-KdsRootKey -EffectiveTime ((Get-Date).AddHours(-10)) | Out-Null
    }

    # Ensure simulated legacy static-password service account exists for migration demo
    $LegacyOU = 'OU=OnlyRaw_Records,OU=ViceCity,DC=ad,DC=leonida,DC=vc'
    if (-not (Get-ADUser -Filter "SamAccountName -eq 'svc_legacy_web'" -ErrorAction SilentlyContinue)) {
        $LegacyPwd = ConvertTo-SecureString 'OnlyRaw!Legacy2024' -AsPlainText -Force
        New-ADUser -Name 'svc_legacy_web' -SamAccountName 'svc_legacy_web' `
            -UserPrincipalName 'svc_legacy_web@ad.leonida.vc' -Path $LegacyOU `
            -AccountPassword $LegacyPwd -Enabled $true -PasswordNeverExpires $true
        Set-ADUser -Identity 'svc_legacy_web' -ServicePrincipalNames @{Add='HTTP/portal.onlyraw.vc'}
        Add-ADGroupMember -Identity 'GG_OnlyRaw_Managers' -Members 'svc_legacy_web'
    }

    # Provision the Windows Server 2025 Delegated Managed Service Account (dMSA)!
    $WebHost = Get-ADComputer -Identity 'VC-WEB01'
    New-ADServiceAccount -Name 'dmsa-onlyrawweb' `
        -DNSHostName 'vc-web01.ad.leonida.vc' `
        -CreateDelegatedServiceAccount `
        -KerberosEncryptionType AES256 `
        -PrincipalsAllowedToRetrieveManagedPassword $WebHost

    # Phase 1 Migration: Link dmsa-onlyrawweb$ to supersede svc_legacy_web
    $LegacyDN = (Get-ADUser -Identity 'svc_legacy_web').DistinguishedName
    Start-ADServiceAccountMigration -Identity 'dmsa-onlyrawweb' -SupersededAccount $LegacyDN
}

# =====================================================================
# 2. INSTALL dMSA ON VC-WEB01 & REBIND IIS APPLICATION POOL
# =====================================================================
Invoke-Command -ComputerName 'VC-WEB01.ad.leonida.vc' -ScriptBlock {
    Install-WindowsFeature -Name RSAT-AD-PowerShell | Out-Null
    Install-ADServiceAccount -Identity 'dmsa-onlyrawweb'
    Test-ADServiceAccount -Identity 'dmsa-onlyrawweb'   # Must return True!

    Import-Module WebAdministration
    Set-ItemProperty 'IIS:\AppPools\OnlyRawPool' -Name processModel -Value @{
        identityType = 3
        userName     = 'LEONIDA\dmsa-onlyrawweb$'
        password     = ''
    }
    Restart-WebAppPool -Name 'OnlyRawPool'
}

# =====================================================================
# 3. COMPLETE CUTOVER (PERMANENTLY NEUTRALIZES STATIC LEGACY PASSWORD!)
# =====================================================================
Invoke-Command -ComputerName 'VC-DC01.ad.leonida.vc' -ScriptBlock {
    Complete-ADServiceAccountMigration -Identity 'dmsa-onlyrawweb' -SupersededAccount (Get-ADUser 'svc_legacy_web').DistinguishedName

    # Verify dMSA State (2 = Completed) and inherited SPNs!
    Get-ADServiceAccount -Identity 'dmsa-onlyrawweb' -Properties msDS-DelegatedMSAState, ServicePrincipalNames, msDS-ManagedAccountPrecededByLink |
        Select-Object Name, 'msDS-DelegatedMSAState', ServicePrincipalNames
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> **🚨 DISPATCH ALERT: `Test-ADServiceAccount` Returns `False` or `Start-ADServiceAccountMigration` Rejects Target**
> - **Symptom**: Running `Install-ADServiceAccount` or `Test-ADServiceAccount 'dmsa-onlyrawweb'` on `VC-WEB01` fails with **`Cannot install service account. Error: Access is denied / KDC_ERR_TGT_REVOKED`**, IIS logs **WAS Event ID `5021` / `5057`** (*`The identity of application pool OnlyRawPool is invalid`*), or `Start-ADServiceAccountMigration` throws an unsupported functional level / schema error.
> - **Root Cause**:
>   1. **KDS Root Key Not Yet Effective**: If someone ran `Add-KdsRootKey -EffectiveImmediately` instead of `-EffectiveTime ((Get-Date).AddHours(-10))`, the KDC refuses to generate dMSA keys for 10 hours!
>   2. **Stale Machine TGT**: If you authorized `VC-WEB01` *via a security group* in `-PrincipalsAllowedToRetrieveManagedPassword`, `VC-WEB01$` won't hold that group SID until its `SYSTEM` Kerberos ticket cache is purged (`klist -li 0x3e7 purge`).
>   3. **Protected Legacy Account**: `Start-ADServiceAccountMigration` intentionally blocks superseding Tier-0 protected accounts (`Domain Admins`, `Enterprise Admins`, `adminCount=1`). If an account must be rolled back mid-test before completion, use `Undo-ADServiceAccountMigration`.
> - **🖥️ Desktop GUI Fix**: Open **`dsac.exe` (ADAC)** → `Managed Service Accounts` → `dmsa-onlyrawweb` → **Attribute Editor**: verify `PrincipalsAllowedToRetrieveManagedPassword` includes `CN=VC-WEB01...` and check `svc_legacy_web` does not have `adminCount = 1`. In **Local Security Policy (`secpol.msc`)** on `VC-WEB01`, verify `IIS AppPool` / `dmsa-onlyrawweb$` was not blocked by a *Deny log on as a service* GPO!
> - **🌐 WAC v2 Web Fix**: Open **`vc-web01.ad.leonida.vc`** → **Events** → `System` → Filter for `Microsoft-Windows-WAS` (**Event ID `5021`/`5057`**) or `Microsoft-Windows-Security-Kerberos` (**Event ID `4`**) to pinpoint whether the failure is password retrieval vs. local `SeServiceLogonRight`.
> - **⚡ PowerShell CLI Fix**:
>   ```powershell
>   # 1. Verify KDS Root Key EffectiveTime is in the past on VC-DC01:
>   Invoke-Command -ComputerName 'VC-DC01' -ScriptBlock {
>       Get-KdsRootKey | Select-Object KeyId, CreationTime, EffectiveTime
>   }
>
>   # 2. Refresh SYSTEM TGT on VC-WEB01 & re-verify dMSA password retrieval:
>   Invoke-Command -ComputerName 'VC-WEB01' -ScriptBlock {
>       klist -li 0x3e7 purge
>       Test-ADServiceAccount -Identity 'dmsa-onlyrawweb' -Verbose
>   }
>
>   # 3. Roll back an in-progress (pre-completion) dMSA migration safely if needed:
>   # Undo-ADServiceAccountMigration -Identity 'dmsa-onlyrawweb' -SupersededAccount $LegacyDN
>   ```

---

## ✅ Mission 08 Verification Checklist

Before collecting Raul Bautista's clearance and advancing to **Mission 09**, confirm every item below passes in your lab:

| # | Syndicate Objective | Verification Command / Check | Expected Result |
| :-: | :--- | :--- | :--- |
| **1** | **Offline Root Air-Gapped** | Hyper-V Manager / `Get-VM 'LEONIDA-ROOT-CA'` | State: **`Off`** (Root key offline; Root `.crt`/`.crl` published in AD). |
| **2** | **HTTP CDP & AIA Healthy** | `pkiview.msc` *or* `Invoke-WebRequest http://pki.ad.leonida.vc/pki/...+.crl` | All AIA/CDP locations **`OK`** (`HTTP 200`, double-escaping active). |
| **3** | **Fleet Auto-Enrollment** | `Get-ChildItem Cert:\LocalMachine\My` across servers | Trusted `Leonida Syndicate Issuing CA` machine certs present. |
| **4** | **LDAPS, WAC, IIS & RDS TLS** | `Test-NetConnection vc-dc01.ad.leonida.vc -Port 636` & HTTPS `:443` | TLS 1.2/1.3 handshakes succeed with zero self-signed warnings. |
| **5** | **WS 2025 dMSA Live** | `Test-ADServiceAccount 'dmsa-onlyrawweb'` on `VC-WEB01` | Returns **`True`**; `msDS-DelegatedMSAState = 2`; `svc_legacy_web` superseded! |

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../07-modern-storage-dfs-smb-quic/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../09-advanced-networking-vpn-ipam/README.md)
