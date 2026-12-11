---
title: "Mission 12: Zero-Trust Hardening, Secured-Core & LAPS"
nav_order: 14
---

![Mission 12 Banner](../images/chapters/ch12-banner.svg)

# 🛡️ Mission 12: Zero-Trust Hardening — Secured-Core Server, Windows LAPS & Tier-0 Silos

> 🌴 **GTA VI Syndicate Briefing — Zero-Trust Lockdown in Vice City**
>
> *"Listen up. A rival crew scraped a contractor's laptop at a Port Gellhorn dockyard and tried replaying NTLM hashes against `VC-FS01` at 03:00. Perimeter firewalls won't save you once somebody's inside the wire. Raul wants the vault airtight, and I want every single credential isolated inside hypervisor memory, every local admin password rotated into encrypted passphrases, and Lucia's Tier-0 keys physically locked to `VC-PAW01`."*
> — **Cal Hampton** (`c.hampton`, Lead SOC Analyst) & **Raul Bautista** (`r.bautista`, High-Stakes Vault Tactician), briefing **Lucia Caminos** (`adm-lucia`) & **Jason Duval** (`adm-jason`)
>
> * ⏱️ **Estimated Mission Time:** 90–120 Minutes
> * 🎯 **Target Lab Nodes:** `VC-DC01` (`10.60.10.10`), `VC-DC02-CORE` (`10.60.10.11`), `VC-WAC01` (`10.60.10.15`), `VC-FS01` (`10.60.10.20`), `VC-WEB01` (`10.60.10.25`), and `VC-PAW01` (`10.60.10.50`)
> * 📘 **Official Microsoft Learn References:**
>   * [Secured-core server in Windows Server 2025](https://learn.microsoft.com/en-us/windows-server/security/secured-core-server)
>   * [Windows Defender Credential Guard Overview](https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/)
>   * [Windows LAPS in Windows Server 2025 (Automatic Account Management & Passphrases)](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview)
>   * [Authentication Policies and Authentication Policy Silos](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/authentication-policies-and-authentication-policy-silos)
>   * [App Control for Business (WDAC) Lifecycle](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/appcontrol)

---

## 🏗️ Leonida Zero-Trust Defense-in-Depth Architecture

Traditional castle-and-moat networks assume every packet on `10.60.10.0/24` is trustworthy. **Zero-Trust** assumes breach: every hardware boot sequence, kernel driver, local administrator account, Kerberos TGT, executable binary, and east-west TCP/UDP flow must explicitly prove cryptographic integrity.

```mermaid
flowchart TB
    subgraph T0["👑 Tier 0 — Identity & PKI Control Plane (Silo: Tier0-PAW-Only)"]
        PAW["VC-PAW01 (10.60.10.50)\nWin 11 Ent • TPM 2.0 + VBS + FAST Armoring"]
        DC1["VC-DC01 (10.60.10.10)\nPrimary DC • Protected Users • KDC Claims"]
        DC2["VC-DC02-CORE (10.60.10.11)\nServer Core DC • Credential Guard VTL1"]
        CA1["VC-CA01 (10.60.10.18)\nEnterprise Issuing CA • HSM / VBS Key Guard"]
    end

    subgraph T1["🏢 Tier 1 — Production Enterprise Workloads (OU=Servers,OU=ViceCity)"]
        WAC["VC-WAC01 (10.60.10.15)\nWAC v2 Gateway • Secured-Core Blade"]
        FS1["VC-FS01 (10.60.10.20)\nOnly Raw File Server • WS 2025 LAPS Passphrase"]
        WEB["VC-WEB01 (10.60.10.25)\nIIS / Containers • App Control (WDAC) Enforced"]
    end

    subgraph T2["💻 Tier 2 — Standard User Endpoints"]
        CL1["VC-CL01 & Artist Laptops\nStandard Users: b.ike, d.priest, baeluxe, roxy"]
    end

    PAW -->|"adm-lucia & adm-jason\nCompound Kerberos TGT (4h Max)"| DC1
    PAW -->|"HTTPS :443 RBKCD SSO"| WAC
    DC1 -->|"msLAPS-EncryptedPassword\n14-Day Auto-Rotated Passphrases"| FS1
    DC2 -->|"citool.exe WDAC Policy &\nKerberos IPsec ESP (AES-GCM-256)"| WEB
    CL1 -.->|"❌ BLOCKED: Tier-0 Logon Denied\n(Event 4625 / 0xC0000413)"| DC1
```

| Zero-Trust Control Layer | Threat Neutralized | Windows Server 2025 Capability |
| :--- | :--- | :--- |
| **Hardware & Hypervisor Root** | Bootkits, malicious kernel drivers, `lsass.exe` memory scraping (Mimikatz) | **Secured-Core Server**, **VBS**, **HVCI**, & **Default-On Credential Guard (`VTL1`)** |
| **Local Admin Lateral Movement** | Shared local `Administrator` password reuse across servers | **Native Windows LAPS 2025**: Encrypted AD passphrases, Automatic Account Management, & Rollback Detection |
| **Domain Admin Credential Theft** | Pass-the-Hash, Pass-the-Ticket, NTLM downgrade, admin logon on dirty hosts | **Tier 0 / 1 / 2 Model**, **Protected Users**, & **Authentication Policy Silos (`Tier0-PAW-Only`)** |
| **Untrusted Code & Network Sniffing** | Ransomware payloads, LOLBins, rogue packet capture on internal VLANs | **App Control for Business (WDAC `citool`)** & **Firewall Kerberos IPsec ESP Isolation** |

---

## 12.1 Secured-Core Server, VBS, HVCI & Credential Guard

**Virtualization-Based Security (VBS)** uses the Hyper-V hypervisor to carve out an isolated memory enclave (**Virtual Trust Level 1 — `VTL1`**) completely inaccessible to the normal Windows OS kernel (`VTL0`)—even if an attacker achieves `NT AUTHORITY\SYSTEM`.

Inside `VTL1`, two critical bodyguards run:
1. **Hypervisor-Enforced Code Integrity (HVCI)**: Guarantees that no unsigned or tampered page in kernel memory can ever become executable (`W^X` enforcement at the SLAT page-table level).
2. **Windows Defender Credential Guard (`LsaIso.exe`)**: Moves NTLM password hashes and Kerberos Ticket Granting Tickets (TGTs) out of `lsass.exe` into `VTL1`. **New in Windows Server 2025**, Credential Guard is enabled by default on clean installations meeting hardware prerequisites (UEFI Secure Boot + TPM 2.0 + IOMMU/SLAT), excluding Domain Controllers where specified or legacy MS-CHAPv2 roles.

> 💡 **Lab Nested Hyper-V Preparation:** If `VC-FS01` or `VC-DC01` runs as a Hyper-V Generation 2 VM on your physical host, shut down the VM once and enable nested virtualization extensions + Virtual TPM on your Hyper-V host before verifying Secured-Core compliance:
> `Set-VMProcessor -VMName 'VC-FS01' -ExposeVirtualizationExtensions $true; Enable-VMTPM -VMName 'VC-FS01'`

### 🔧 Hands-On Lab: Auditing & Enforcing Secured-Core + Credential Guard

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

![Desktop GUI](../images/screenshots/ch12/desktop.svg)

1. **Enforce Fleet-Wide VBS & Credential Guard via Group Policy (`VC-PAW01` or `VC-DC01`)**:
   * Open **Group Policy Management (`gpmc.msc`)**, right-click `OU=Servers,OU=ViceCity,DC=ad,DC=leonida,DC=vc`, and select **Create a GPO in this domain, and Link it here...** → name it `GPO-SecOps-SecuredCore-VBS`.
   * Right-click the new GPO → **Edit** and navigate to:
     **Computer Configuration → Policies → Administrative Templates → System → Device Guard**.
   * Double-click **Turn On Virtualization Based Security** and set it to **Enabled**:
     * **Select Platform Security Level:** `Secure Boot and DMA Protection`
     * **Virtualization Based Protection of Code Integrity:** `Enabled with UEFI lock` *(or `Enabled without lock` if you plan to toggle it during lab testing)*
     * **Require UEFI Memory Attributes Table:** Checked
     * **Credential Guard Configuration:** `Enabled with UEFI lock` *(note: leave `Not Configured` or `Disabled` ONLY on an NPS RADIUS server requiring legacy PEAP-MSCHAPv2)*
     * **Secure Launch Configuration:** `Enabled` (System Guard DRTM)
   * Click **OK** and close the Group Policy Management Editor.
2. **Audit Running VBS Enclaves Locally via `msinfo32.exe` (`VC-FS01` / `VC-DC01`)**:
   * On `VC-FS01`, run `gpupdate /force` and restart the server once (`Restart-Computer`).
   * Press `Win + R`, type `msinfo32.exe`, and press **Enter** to launch **System Information**.
   * Scroll to the bottom of **System Summary** and confirm all Secured-Core checkpoints:
     * **BIOS Mode:** `UEFI`
     * **Secure Boot State:** `On`
     * **Kernel DMA Protection:** `On`
     * **Virtualization-based security:** `Running`
     * **Virtualization-based security Services Configured:** `Credential Guard, Hypervisor enforced Code Integrity`
     * **Virtualization-based security Services Running:** `Credential Guard, Hypervisor enforced Code Integrity`
3. **Verify `LsaIso.exe` Process Isolation**:
   * Open **Task Manager (`taskmgr.exe`) → Details** tab and verify **`LsaIso.exe`** (*LSA Isolated*) is actively running alongside `lsass.exe`.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

![WAC Web](../images/screenshots/ch12/wac.svg)

1. **Open the Dedicated Secured-Core Compliance Dashboard**:
   * From `VC-PAW01`, browse to `https://vc-wac01.ad.leonida.vc` and select **`VC-FS01.ad.leonida.vc`** (or **`VC-DC01.ad.leonida.vc`**).
   * In the left **Tools** sidebar, click **Security** and switch to the **Secured-core** tab at the top of the workspace.
2. **Inspect the 6 Hardware & OS Pillars**:
   * Windows Admin Center v2 evaluates all six Secured-Core Server controls in real time:
     1. **HVCI (Hypervisor-Enforced Code Integrity)**
     2. **Boot DMA Protection**
     3. **System Guard (Dynamic Root of Trust for Measurement / Secure Launch)**
     4. **TPM 2.0 (Trusted Platform Module)**
     5. **VBS (Virtualization-Based Security)**
     6. **Secure Boot**
   * For any OS-configurable control showing *Not Enabled* on a headless Server Core node like `VC-WEB01`, select the checkbox next to **HVCI**, **System Guard**, and **Boot DMA Protection**, click **Enable**, and trigger a scheduled maintenance reboot right from the browser!
3. **Verify Defender Antivirus & Tamper Protection**:
   * Still inside the **Security** tool, click the **Virus & threat protection** tab to confirm **Microsoft Defender Antivirus** Real-Time Protection, Cloud-Delivered Protection, and Tamper Protection are **Active**.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

![PowerShell CLI](../images/screenshots/ch12/cli.svg)

```powershell
# 1. Audit VBS, Credential Guard & HVCI status across the Leonida server fleet via CIM
$Nodes = 'VC-DC01', 'VC-DC02-CORE', 'VC-FS01', 'VC-WEB01'

Invoke-Command -ComputerName $Nodes -ScriptBlock {
    $DG = Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root\Microsoft\Windows\DeviceGuard
    $Tpm = Get-Tpm -ErrorAction SilentlyContinue
    $SB  = try { Confirm-SecureBootUEFI } catch { $false }

    # SecurityServicesRunning codes: 1 = Credential Guard, 2 = HVCI, 3 = System Guard Secure Launch
    [PSCustomObject]@{
        Server             = $env:COMPUTERNAME
        SecureBoot         = $SB
        TpmReady           = [bool]$Tpm.TpmReady
        VbsStatus          = switch ($DG.VirtualizationBasedSecurityStatus) {
                                 0 {'Not Enabled'} 1 {'Enabled (Not Running)'} 2 {'Running'}
                             }
        ConfiguredServices = ($DG.SecurityServicesConfigured -join ',')
        RunningServices    = ($DG.SecurityServicesRunning -join ',')
        LsaIsoProcess      = [bool](Get-Process -Name 'LsaIso' -ErrorAction SilentlyContinue)
    }
} | Format-Table -AutoSize

# 2. Explicitly enable VBS, HVCI, Secure Launch & Credential Guard on headless Server Core (VC-WEB01)
Invoke-Command -ComputerName 'VC-WEB01' -ScriptBlock {
    $DgPath  = 'HKLM:\SYSTEM\CurrentControlSet\Control\DeviceGuard'
    $HvciPath = "$DgPath\Scenarios\HypervisorEnforcedCodeIntegrity"
    $CgPath  = 'HKLM:\SYSTEM\CurrentControlSet\Control\Lsa'

    New-Item -Path $HvciPath -Force | Out-Null
    Set-ItemProperty -Path $DgPath   -Name 'EnableVirtualizationBasedSecurity' -Value 1 -Type DWord
    Set-ItemProperty -Path $DgPath   -Name 'RequirePlatformSecurityFeatures'   -Value 1 -Type DWord # 1=SecureBoot, 3=SecureBoot+DMA
    Set-ItemProperty -Path $HvciPath -Name 'Enabled'                           -Value 1 -Type DWord
    Set-ItemProperty -Path $CgPath   -Name 'LsaCfgFlags'                       -Value 1 -Type DWord # 1=UEFI Lock, 2=Without Lock

    Write-Host "[OK] VBS + HVCI + Credential Guard staged on $env:COMPUTERNAME. Reboot required to enter VTL1." -ForegroundColor Green
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> 🚨 **Incident Report:** Jason staged Credential Guard and HVCI on `VC-WEB01` and rebooted, yet `Win32_DeviceGuard` reports `VirtualizationBasedSecurityStatus = 1 (Enabled, Not Running)` and `SecurityServicesRunning` is empty—OR `VC-RDS01` NPS Wi-Fi clients suddenly fail PEAP-MSCHAPv2 authentication after Credential Guard went live!
>
> * **🔎 Event IDs to Hunt:**
>   * **`Event ID 12` / `15`** (`System` / `Microsoft-Windows-Wininit`): Confirms whether `LSAIso`Credential Guard successfully initialized (`12` = active) or failed due to missing hypervisor/IOMMU features.
>   * **`Event ID 7001` / `7022`** (`Microsoft-Windows-CodeIntegrity/Operational`): Incompatible non-HVCI-compliant kernel `.sys` driver blocked HVCI from starting!
>   * **`Event ID 4625` / `6273`** (`Security` / `NPS`): Credential Guard intentionally blocks **NTLMv1**, **MS-CHAPv2**, **CredSSP** unconditional delegation, and **Kerberos Unconstrained Delegation** because those protocols require exposing raw password hashes/secrets.
> * **🖥️ Desktop GUI Fix:** Open `msinfo32.exe` to check *Secure Boot State* and *Hyper-V - Virtualization Enabled in Firmware*. If running inside a Hyper-V lab VM, shut down the VM, open **VM Settings → Security** (enable **Secure Boot** + **Enable Trusted Platform Module**), and expose nested virtualization on the vCPU. For incompatible drivers, check **Windows Security → Device Security → Core isolation details → Review incompatible drivers**.
> * **🌐 WAC Web Fix:** Open `VC-WEB01` → **Security → Secured-core** to spot which exact hardware prerequisite (e.g., *TPM 2.0* or *Secure Boot*) failed validation, then check **Events → Microsoft-Windows-CodeIntegrity/Operational** for driver blocks.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # Check Wininit & CodeIntegrity events explaining why VBS / HVCI failed to enter VTL1
>   Get-WinEvent -FilterHashtable @{ LogName='System'; ProviderName='Microsoft-Windows-Wininit' } -MaxEvents 5 |
>       Format-List TimeCreated, Id, Message
>
>   # If disabling Credential Guard locked with UEFI Lock (LsaCfgFlags = 1), clear via EFI variable tool or set LsaCfgFlags = 0 when unlocked (2):
>   Set-ItemProperty -Path 'HKLM:\SYSTEM\CurrentControlSet\Control\Lsa' -Name 'LsaCfgFlags' -Value 0
>   ```

---

## 12.2 Native Windows LAPS in Windows Server 2025

In legacy environments, a single local `Administrator` password baked into a Sysprep image lets an attacker pivot across 200 servers in five minutes. **Windows Local Administrator Password Solution (Windows LAPS)** is natively compiled into Windows Server 2025 (no separate MSI download!) and introduces major **Windows Server 2025 enhancements**:

* **Automatic Account Management**: Windows LAPS automatically creates, randomizes/prefixes, enables, and rotates a dedicated local admin account (e.g., `WLaps-VC` instead of the predictable RID-500 `Administrator`).
* **Human-Readable Passphrases**: Generate high-entropy multi-word passphrases (e.g., `Sunset-Mojito-Palms-Neon-Vault`) from built-in wordlists—far easier for Lucia or Jason to type over an out-of-band BMC/Hyper-V console during emergencies while exceeding 75+ bits of entropy!
* **AD Password Encryption & History (`msLAPS-EncryptedPassword`)**: Passwords are encrypted using the `ad.leonida.vc` KDS Root Key so only `GG_Tier0_Architects` can decrypt them, keeping historical rotated passwords in `msLAPS-EncryptedPasswordHistory`.
* **Image Rollback Detection (`msLAPS-CurrentPasswordVersion`)**: Detects if a VM checkpoint or backup restore rolled `SAM` backward out of sync with Active Directory and triggers immediate rotation!
* **Post-Authentication Actions**: Automatically resets the local LAPS passphrase and terminates lingering sessions 4 hours after someone uses it!

### 🔧 Hands-On Lab: Deploying Encrypted Windows LAPS 2025 Passphrases

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Configure the Windows LAPS 2025 GPO (`gpmc.msc` on `VC-PAW01` or `VC-DC01`)**:
   * *(Prerequisite: Ensure the AD schema is extended and KDS Root Key exists—run Step 1 & 2 of Mode C PowerShell once per forest.)*
   * Open **Group Policy Management (`gpmc.msc`)**, create a new GPO named `GPO-SecOps-WindowsLAPS-2025` linked to `OU=Servers,OU=ViceCity,DC=ad,DC=leonida,DC=vc` (and `OU=Workstations,OU=ViceCity,DC=ad,DC=leonida,DC=vc`), and click **Edit**.
   * Navigate to **Computer Configuration → Policies → Administrative Templates → System → LAPS** and configure:
     * **Configure password backup directory:** `Enabled` → **`Active Directory`**
     * **Enable password encryption:** `Enabled`
     * **Configure size of encrypted password history:** `Enabled` → `5`
     * **Configure automatic account management:** `Enabled`
       * **Target account:** `Create a custom account`
       * **Account name (or prefix):** `WLapsAdmin`
       * **Enable the managed account:** Checked
       * **Randomize the name of the managed account:** Optional (adds a random numeric suffix!)
     * **Password Settings:** `Enabled`
       * **Password Complexity:** `Passphrase (long words)` *(new in WS 2025!)*
       * **Passphrase Length (in words):** `5`
       * **Password Age (Days):** `14`
     * **Post-authentication actions:** `Enabled` → Grace period: `4` hours → Actions: **`Reset the password and logoff the managed account`**
2. **Retrieve Decrypted LAPS Passphrases in ADUC (`dsa.msc`)**:
   * Sign into `VC-PAW01` as `LEONIDA\adm-lucia` (member of `GG_Tier0_Architects`).
   * Open **Active Directory Users and Computers (`dsa.msc`)**, navigate to `ViceCity → Servers`, right-click **`VC-FS01`**, and click **Properties**.
   * Select the native **LAPS** tab:
     * View the **Managed Account Name**, **Password Expiration UTC**, and click **Show** to decrypt the 5-word passphrase on demand, or click **Expire Now** to force immediate rotation!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> ⚠️ **Honest WAC Engineering Note:** Extending the Active Directory schema for Windows LAPS (`Update-LapsADSchema`) and authoring ADMX LAPS Group Policies must be performed via PowerShell or RSAT `gpmc.msc`. Once deployed, WAC v2 excels at auditing the auto-managed local account, inspecting LAPS operational logs, and retrieving decrypted passphrases via its integrated PowerShell console.

1. **Verify Automatic Account Creation on Target Server (`VC-FS01`)**:
   * Open `https://vc-wac01.ad.leonida.vc`, connect to **`VC-FS01.ad.leonida.vc`**, and click **Local users & groups** in the left Tools sidebar.
   * Under **Users**, confirm that **`WLapsAdmin`** was automatically provisioned and added to the local **Administrators** group while the built-in RID-500 `Administrator` account remains disabled.
2. **Audit Rotation Telemetry in WAC Events**:
   * Click **Events** in the left Tools blade → expand **Applications and Services Logs → Microsoft → Windows → LAPS → Operational**.
   * Verify **Event ID `10018`** (*LAPS successfully updated the Active Directory computer object with the new encrypted password*) and **Event ID `10004`** (*Policy processing succeeded*).
3. **Decrypt Passphrases Directly Inside Browser**:
   * Click the **PowerShell** tool in WAC on `VC-DC01` (authenticated via RBKCD SSO as `adm-lucia`) and run `Get-LapsADPassword -Identity 'VC-FS01' -AsPlainText`.

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Run once as Schema Admin + Enterprise Admin (adm-lucia) on VC-DC01:
# Ensure a KDS Root Key exists (needed for AD LAPS Password Encryption & dMSAs!)
if (-not (Get-KdsRootKey)) {
    Add-KdsRootKey -EffectiveTime ((Get-Date).AddHours(-10))
}

# Extend ad.leonida.vc Schema with native Windows LAPS attributes (msLAPS-EncryptedPassword, etc.)
Update-LapsADSchema -Confirm:$false

# 2. Grant computers permission to write their own LAPS encrypted passphrases in OU=ViceCity
$TargetOU = 'OU=ViceCity,DC=ad,DC=leonida,DC=vc'
Set-LapsADComputerSelfPermission -Identity $TargetOU

# 3. Delegate LAPS Decryption Read & Password Reset strictly to GG_Tier0_Architects
Set-LapsADReadPasswordPermission  -Identity $TargetOU -AllowedPrincipals 'LEONIDA\GG_Tier0_Architects'
Set-LapsADResetPasswordPermission -Identity $TargetOU -AllowedPrincipals 'LEONIDA\GG_Tier0_Architects'

# Enable Directory Service Access object-read auditing on OU=ViceCity so Cal Hampton catches every decryption!
Set-LapsADAuditing -Identity $TargetOU -AuditedPrincipals 'Everyone' -AuditMode Success,Failure

# 4. Trigger immediate LAPS policy evaluation on VC-FS01 & retrieve the decrypted WS 2025 passphrase
Invoke-Command -ComputerName 'VC-FS01' -ScriptBlock {
    gpupdate /force | Out-Null
    Invoke-LapsPolicyProcessing
}

$LapsSecret = Get-LapsADPassword -Identity 'VC-FS01' -AsPlainText
[PSCustomObject]@{
    Computer       = $LapsSecret.Account
    ExpirationDate = $LapsSecret.ExpirationTimestamp
    Passphrase     = $LapsSecret.Password
}

# 5. Cal Hampton SOC Audit: Query Security Event ID 4662 to see WHO decrypted a LAPS passphrase!
Get-WinEvent -ComputerName 'VC-DC01' -FilterHashtable @{ LogName = 'Security'; Id = 4662 } -MaxEvents 10 |
    Where-Object { $_.Message -match 'ms-LAPS-EncryptedPassword|7b8b558a' } |
    Select-Object TimeCreated, @{N='ReadBy';E={$_.Properties[1].Value}}, @{N='TargetObject';E={$_.Properties[6].Value}}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐)

> 🚨 **Incident Report:** `VC-FS01` processed `GPO-SecOps-WindowsLAPS-2025`, but `Get-LapsADPassword -Identity 'VC-FS01'` returns empty—OR Jason restored a yesterday's Hyper-V checkpoint of `VC-FS01` and the AD LAPS passphrase no longer logs in locally!
>
> * **🔎 Event IDs to Hunt (`Microsoft-Windows-LAPS/Operational`):**
>   * **`Event ID 10010` / `10013`**: *Failed to update Active Directory with the new password (`0x80070005` Access Denied).* `Set-LapsADComputerSelfPermission` was never run on the computer's parent OU!
>   * **`Event ID 10023` / `10031`**: Encryption failed because **no effective KDS Root Key** exists yet (new KDS keys take 10 hours to propagate in multi-DC forests unless lab-backdated via `(Get-Date).AddHours(-10)`), or Domain Functional Level is below Windows Server 2016.
>   * **`Event ID 10104`** *(WS 2025 Rollback Detection)*: Windows LAPS detected that `SAM` password version GUID did not match `msLAPS-CurrentPasswordVersion` in AD after a VM snapshot rollback and automatically rotated a fresh passphrase!
>   * ** Over-Permissive Read Exposure**: Standard admins outside `GG_Tier0_Architects` can still read LAPS passwords because `All Extended Rights` is inherited on the OU (`Find-LapsADExtendedRights`).
> * **🖥️ Desktop GUI Fix:** Open `dsa.msc` → click **View → Advanced Features** → right-click `OU=Servers` → **Properties → Security → Advanced** and verify `SELF` has `Write ms-LAPS-EncryptedPassword` permission, and remove unnecessary `All extended rights` ACEs from Tier-1/2 groups.
> * **🌐 WAC Web Fix:** Connect to `VC-FS01` → **Events → Microsoft-Windows-LAPS/Operational** to inspect the exact `100xx` error code, then open **PowerShell** on `VC-DC01` to fix OU permissions.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # Audit who accidentally holds Extended Rights able to decrypt LAPS passwords on OU=ViceCity
>   Find-LapsADExtendedRights -Identity 'OU=ViceCity,DC=ad,DC=leonida,DC=vc' |
>       Where-Object { $_.ExtendedRightHolders -notmatch 'Domain Admins|SYSTEM|GG_Tier0_Architects' }
>
>   # Force immediate local rotation on VC-FS01 after fixing OU self-write permissions
>   Invoke-Command -ComputerName 'VC-FS01' -ScriptBlock { Reset-LapsPassword; Invoke-LapsPolicyProcessing }
>   ```

---

## 12.3 Tiered AD Administration (Tier 0 / 1 / 2), Protected Users & Authentication Policy Silos

If Lucia (`adm-lucia`) ever types her Domain Admin credentials into an RDS session on `VC-RDS01` or a studio PC (`VC-CL01`), a single rogue process there can hijack her session token and own the entire `ad.leonida.vc` forest. We enforce strict **Tier-0 Cryptographic Boundary Isolation** using three interlocking AD DS controls:

1. **Administrative Tiering**:
   * **Tier 0 (`OU=Tier0_Infrastructure`)**: Domain Controllers (`VC-DC01`, `VC-DC02-CORE`), Enterprise PKI (`VC-CA01`), Privileged Admin Workstations (`VC-PAW01`), and `adm-lucia` / `adm-jason`.
   * **Tier 1 (`OU=Servers,OU=ViceCity`)**: Member workload servers (`VC-FS01`, `VC-WEB01`, `VC-WAC01`, `VC-RDS01`) managed by `svc-ops-jason`—never by Tier-0 accounts logging in interactively via RDP!
   * **Tier 2 (`OU=Workstations,OU=ViceCity`)**: End-user workstations (`VC-CL01`).
2. **`Protected Users` Built-in Security Group**: Any member (`adm-lucia`, `adm-jason`) immediately gets non-bypassable client & KDC protections: **no NTLM authentication**, **no DES/RC4 Kerberos**, **no CredSSP/WDigest credential caching**, and **strictly capped TGT renewal**.
3. **Authentication Policies & Authentication Policy Silos (`Tier0-PAW-Only`)**: Uses **Kerberos Armoring (`FAST` — RFC 6113)** compound device+user claims so the `VC-DC01` KDC refuses to issue or validate a Tier-0 TGT unless `adm-lucia` is physically authenticating *from* `VC-PAW01` (or a Tier-0 DC/CA)!

### 🔧 Hands-On Lab: Locking `adm-lucia` to `VC-PAW01` with Silo `Tier0-PAW-Only`

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Enable Kerberos Claims & FAST Armoring via Group Policy (`gpmc.msc`)**:
   * *Domain Controllers:* Edit **Default Domain Controllers Policy** → **Computer Configuration → Policies → Administrative Templates → System → KDC** → open **KDC support for claims, compound authentication, and Kerberos armoring** → set to **Enabled** with option **`Supported`** (or `Always provide claims`).
   * *Clients & PAWs:* Edit **Default Domain Policy** → **Computer Configuration → Policies → Administrative Templates → System → Kerberos** → open **Kerberos client support for claims, compound authentication and Kerberos armoring** → set to **Enabled**.
   * Run `gpupdate /force` on `VC-DC01`, `VC-DC02-CORE`, and `VC-PAW01` so Kerberos FAST armoring is active before enforcing the Silo!
2. **Add Tier-0 Accounts to `Protected Users` (`dsac.exe`)**:
   * Open **Active Directory Administrative Center (`dsac.exe`)** → `ad (local)` → `Users` → double-click **`Protected Users`** → **Members → Add** → add **`adm-lucia`** and **`adm-jason`** → click **OK**.
3. **Create the Authentication Policy & Silo in ADAC (`dsac.exe`)**:
   * In the left pane of **ADAC (`dsac.exe`)**, click **Authentication**.
   * Right-click **Authentication Policies → New → Authentication Policy**:
     * **Display Name:** `Pol-Tier0-Strict-240m`
     * Select **Enforce policy restrictions** *(tip: test in Audit mode first in production, then switch to Enforce!)*.
     * Under **User** settings: check **Specify a TGT lifetime (minutes)** = `240` (4 hours), and under **Access Control Conditions**, click **Edit → Add a condition**: `[AuthenticationSilo] [Equals] [Value: Tier0-PAW-Only]` → **OK**.
   * Back under **Authentication**, right-click **Authentication Policy Silos → New → Authentication Policy Silo**:
     * **Display Name:** `Tier0-PAW-Only`
     * Select **Enforce silo policies**.
     * **Permitted Accounts → Add:** add **`adm-lucia`**, **`adm-jason`**, **`VC-PAW01$`**, **`VC-DC01$`**, **`VC-DC02-CORE$`**, and **`VC-CA01$`**.
     * Under **Authentication Policy**, select **Use a single policy for all principals** → pick **`Pol-Tier0-Strict-240m`** → click **OK**.
   * Finally, in ADAC navigate to `Tier0_Infrastructure → Tier0_Admins` (and `ViceCity → Workstations` for `VC-PAW01`), open **Properties → Silo** on **`adm-lucia`**, **`adm-jason`**, and **`VC-PAW01`**, and assign them to **`Tier0-PAW-Only`**!

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> ⚠️ **Honest WAC Engineering Note:** WAC's **Active Directory** extension manages users, OUs, and group memberships (`Protected Users`), but does **not** expose GUI editors for Kerberos Claims/Armoring GPOs or Authentication Policy Silos (`msDS-AuthNPolicySilo`). Use WAC's AD tool for group membership and WAC's **PowerShell** blade on `VC-DC01` for Silo orchestration.

1. **Add `adm-lucia` & `adm-jason` to `Protected Users` in WAC**:
   * Browse to `https://vc-wac01.ad.leonida.vc`, select **`VC-DC01.ad.leonida.vc`**, and click **Active Directory** in the left Tools blade.
   * Search for **`Protected Users`**, open its **Membership** properties, and add **`adm-lucia`** and **`adm-jason`**.
2. **Provision & Audit `Tier0-PAW-Only` via WAC PowerShell & Events**:
   * Switch to the **PowerShell** blade on `VC-DC01` and run the `New-ADAuthenticationPolicy` / `New-ADAuthenticationPolicySilo` commands from Mode C.
   * Open the **Events** blade on `VC-DC01` → **Applications and Services Logs → Microsoft → Windows → Kerberos-Key-Distribution-Center → Operational** to monitor live Silo ticket validations (**Event ID `105` / `106`**).

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Place Tier-0 accounts into Protected Users (blocks NTLM, RC4 & credential caching)
Add-ADGroupMember -Identity 'Protected Users' -Members 'adm-lucia', 'adm-jason'

# 2. Create the Tier-0 Authentication Policy (4-hour TGT + mandatory Silo device claim!)
New-ADAuthenticationPolicy -Name 'Pol-Tier0-Strict-240m' `
    -Description 'Restricts Tier-0 Architects strictly to Tier0-PAW-Only hosts with 4h TGT' `
    -UserTGTLifetimeMins 240 `
    -UserAllowedToAuthenticateFrom 'O:SYG:SYD:(XA;OICI;CR;;;WD;(@USER.ad://ext/AuthenticationSilo == "Tier0-PAW-Only"))' `
    -ProtectedFromAccidentalDeletion $true `
    -Enforce $true

# 3. Create the Authentication Policy Silo & bind Pol-Tier0-Strict-240m
New-ADAuthenticationPolicySilo -Name 'Tier0-PAW-Only' `
    -Description 'Zero-Trust Tier-0 Silo for VC-PAW01, Domain Controllers & Enterprise CA' `
    -UserAuthenticationPolicy 'Pol-Tier0-Strict-240m' `
    -ComputerAuthenticationPolicy 'Pol-Tier0-Strict-240m' `
    -ServiceAuthenticationPolicy 'Pol-Tier0-Strict-240m' `
    -ProtectedFromAccidentalDeletion $true `
    -Enforce $true

# 4. Grant Silo access AND assign the Silo attribute on both Tier-0 users and Tier-0 hosts
$Tier0Accounts = 'adm-lucia', 'adm-jason', 'VC-PAW01$', 'VC-DC01$', 'VC-DC02-CORE$', 'VC-CA01$'
foreach ($Principal in $Tier0Accounts) {
    Grant-ADAuthenticationPolicySiloAccess -Identity 'Tier0-PAW-Only' -Account $Principal
    Set-ADAccountAuthenticationPolicySilo  -Identity $Principal -AuthenticationPolicySilo 'Tier0-PAW-Only'
}

# 5. Reboot VC-PAW01 (or purge SYSTEM Kerberos tickets) so VC-PAW01$ acquires its Silo claim TGT!
Invoke-Command -ComputerName 'VC-PAW01' -ScriptBlock { gpupdate /force | Out-Null }

# 6. Verify Silo enforcement: inspect Kerberos TGT lifetime & FAST flags from VC-PAW01 as adm-lucia
klist
Get-ADAuthenticationPolicySilo -Identity 'Tier0-PAW-Only' |
    Select-Object Name, Enforce, Members
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐⭐)

> 🚨 **Incident Report:** Right after enforcing `Tier0-PAW-Only`, `adm-lucia` cannot even sign into `VC-PAW01`—Windows rejects her with *"Logon failure: The machine you are logging on to is protected by an authentication firewall. The specified account is not allowed to authenticate to the machine"*! Or `adm-jason` tries connecting to `\\10.60.10.20\C$` by raw IP address and gets `Access Denied`!
>
> * **🔎 Event IDs to Hunt:**
>   * **`Event ID 4625`** (`Security` log on `VC-PAW01` / `VC-FS01`): Check `SubStatus = 0xC0000413` (*Authentication Firewall / Policy Silo violation*) or `0xC000006E` (*Account restriction — NTLM blocked by `Protected Users` when using an IP address instead of FQDN `\\vc-fs01.ad.leonida.vc\C$`!*).
>   * **`Event ID 106` / `306`** (`KdcsVC` / `Kerberos-Key-Distribution-Center/Operational` on `VC-DC01`): Authentication policy failed for user because device TGT lacked the `ad://ext/AuthenticationSilo` claim!
> * **Root Cause:** Either (1) **Kerberos client support for claims, compound authentication and Kerberos armoring** GPO hasn't applied to `VC-PAW01` yet, (2) `VC-PAW01` wasn't rebooted after being assigned to `Tier0-PAW-Only` (its computer `SYSTEM` TGT predates the Silo assignment!), or (3) the admin typed an IP address (`10.60.10.20`) forcing NTLM fallback, which `Protected Users` categorically blocks!
> * **🖥️ Desktop GUI Fix:** Log onto the `VC-DC01` local Hyper-V console using a break-glass account (or DSRM/local recovery if needed), open **`dsac.exe` → Authentication → Authentication Policy Silos → `Tier0-PAW-Only`**, temporarily uncheck **Enforce silo policies** (switching to Audit mode), run `gpupdate /force` + reboot `VC-PAW01`, confirm `VC-PAW01$` is listed under **Permitted Accounts** AND has `Silo = Tier0-PAW-Only` on its computer properties, then re-enable **Enforce**!
> * **🌐 WAC Web Fix:** Always connect to servers by **DNS FQDN** (`vc-fs01.ad.leonida.vc`), never raw IPv4, so Kerberos AES succeeds for `Protected Users`. Use WAC's **Events** blade on `VC-DC01` (`Kerberos-Key-Distribution-Center/Operational`) to confirm Audit events `105` clear before enforcing.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # Emergency Break-Glass: switch Silo & Policy to Audit Mode (-Enforce $false) while refreshing VC-PAW01 computer TGT
>   Set-ADAuthenticationPolicySilo -Identity 'Tier0-PAW-Only' -Enforce $false
>   Set-ADAuthenticationPolicy     -Identity 'Pol-Tier0-Strict-240m' -Enforce $false
>
>   # Purge VC-PAW01 SYSTEM machine TGT so it requests a fresh Silo-claim TGT without a full reboot, then re-enforce!
>   Invoke-Command -ComputerName 'VC-PAW01' -ScriptBlock { klist -li 0x3e7 purge; gpupdate /force }
>   Set-ADAuthenticationPolicy     -Identity 'Pol-Tier0-Strict-240m' -Enforce $true
>   Set-ADAuthenticationPolicySilo -Identity 'Tier0-PAW-Only' -Enforce $true
>   ```

---

## 12.4 App Control for Business (WDAC) & Firewall IPsec Domain Isolation

Even on hardened servers, two final Zero-Trust gaps remain: *What stops an exploited web app on `VC-WEB01` from dropping an unsigned ransomware binary onto `C:\Temp` and executing it?* And *what stops a rogue device plugged into a Vice City switch port from sending unauthenticated TCP packets to `VC-FS01` or `VC-DC01`?*

1. **App Control for Business** *(formerly Windows Defender Application Control / WDAC)*: Enforces kernel-level code integrity (`ci.dll`) across both kernel drivers and user-mode binaries/PowerShell scripts (`ConstrainedLanguage` mode!). In Windows Server 2025, `citool.exe --update-policy` activates multi-policy `.cip` binaries **instantly without a reboot**! Always deploy in **Audit Mode (`Event 3076`)** first before flipping to **Enforced Mode (`Event 3077`)**.
2. **Windows Defender Firewall IPsec Domain Isolation**: Uses **Connection Security Rules** with Kerberos V5 mutual computer authentication and **IPsec ESP (`AES-GCM-256`)** so non-domain or untrusted hosts cannot even complete a TCP 3-way handshake with protected Leonida servers!

### 🔧 Hands-On Lab: Deploying WDAC Code Integrity & Kerberos IPsec ESP

<details markdown="1" data-mode="desktop" open>
<summary>🖥️ Mode A: Desktop Experience GUI / MMC / RSAT</summary>

1. **Configure Kerberos IPsec Domain Isolation (`wf.msc` / `gpmc.msc`)**:
   * Open **Group Policy Management (`gpmc.msc`)**, edit `GPO-SecOps-SecuredCore-VBS` (or open local `wf.msc` on `VC-FS01` for an isolated test), and navigate to:
     **Computer Configuration → Policies → Windows Settings → Security Settings → Windows Defender Firewall with Advanced Security → Connection Security Rules**.
   * Right-click **Connection Security Rules → New Rule...**:
     * **Rule Type:** select **Isolation** → click **Next**.
     * **Requirements:** select **Request authentication for inbound and outbound connections** *(safe staged rollout across mixed subnets; upgrade to **Require authentication for inbound connections and request authentication for outbound connections** once all domain members have the rule—never set Outbound to `Require` without exempting DNS/DHCP/DCs!)*.
     * **Authentication Method:** select **Computer and User (Kerberos V5)** (or **Computer (Kerberos V5)** for server-to-server traffic) → click **Next**.
     * **Profile:** check **Domain** → **Name:** `Leonida-Domain-Isolation-IPsec-ESP` → click **Finish**.
   * Right-click **Windows Defender Firewall with Advanced Security → Properties → IPsec Settings → Customize (IPsec defaults) → Data Protection (Quick Mode) → Advanced → Customize** and add **ESP Integrity `SHA-256` / `AES-GCM 256` + Encryption `AES-GCM 256`** so all east-west payloads are encrypted on the wire!
2. **Verify Active IPsec Main Mode & Quick Mode SAs**:
   * On `VC-FS01`, run `gpupdate /force`, generate SMB traffic from `VC-PAW01` (`dir \\vc-fs01.ad.leonida.vc\StudioDrops`), then open local **`wf.msc` → Monitoring → Security Associations → Quick Mode** to observe live `AES-GCM-256` ESP encrypted tunnels!
3. **Inspect App Control (WDAC) Audit Events in Event Viewer (`eventvwr.msc`)**:
   * Open `eventvwr.msc` → **Applications and Services Logs → Microsoft → Windows → CodeIntegrity → Operational** to review **`Event ID 3076`** (Audit warnings) before enforcing WDAC.

</details>
<details markdown="1" data-mode="wac">
<summary>🌐 Mode B: Windows Admin Center v2 Web (https://vc-wac01.ad.leonida.vc)</summary>

> ⚠️ **Honest WAC Engineering Note:** WAC's **Firewall** tool manages Inbound and Outbound port/program rules and firewall profiles, while IPsec **Connection Security Rules** and WDAC `.cip` policy compilation require `wf.msc`/`gpmc.msc` or WAC's integrated **PowerShell** tool.

1. **Audit Firewall Profiles & Port Rules in WAC**:
   * Navigate to `https://vc-wac01.ad.leonida.vc` → select **`VC-FS01.ad.leonida.vc`** → click **Firewall**.
   * Verify the **Domain**, **Private**, and **Public** firewall profiles are all **Active (On)**—note that Windows IPsec Connection Security Rules *stop negotiating* if the Windows Defender Firewall service (`mpssvc`) is turned off!
   * Under **Inbound Rules**, confirm **Core Networking - Internet Key Exchange (IKEv2-In UDP/500 & UDP/4500)** is enabled.
2. **Monitor WDAC Code Integrity & IPsec Negotiation in WAC Events**:
   * Open **Events** on `VC-WEB01` → **Applications and Services Logs → Microsoft → Windows → CodeIntegrity → Operational** to filter for **`3076`** (Audit block) and **`3077`** (Enforced block).

</details>
<details markdown="1" data-mode="powershell">
<summary>⚡ Mode C: PowerShell 7 & Server Core CLI</summary>

```powershell
# 1. Author & activate a zero-reboot App Control for Business (WDAC) policy on VC-WEB01 (Audit Mode first!)
Invoke-Command -ComputerName 'VC-WEB01' -ScriptBlock {
    New-Item -Path 'C:\SecOps\WDAC' -ItemType Directory -Force | Out-Null

    # Copy Microsoft's built-in Windows Server DefaultWindows_Audit template & enable Audit Mode (Option 3)
    $Template = 'C:\Windows\schemas\CodeIntegrity\ExamplePolicies\DefaultWindows_Audit.xml'
    $PolicyXml = 'C:\SecOps\WDAC\Leonida-Web01-WDAC.xml'
    Copy-Item -Path $Template -Destination $PolicyXml -Force

    # Ensure Audit Mode (Option 3) + Unsigned System Integrity Policy (Option 6) are set for safe testing
    Set-RuleOption -FilePath $PolicyXml -Option 3
    Set-RuleOption -FilePath $PolicyXml -Option 6

    # Compile XML into binary .cip using the PolicyID GUID inside the XML & load live via citool.exe!
    [xml]$XmlDoc = Get-Content -Path $PolicyXml
    $PolicyId = $XmlDoc.SiPolicy.PolicyID
    $CipDest  = "C:\Windows\System32\CodeIntegrity\CiPolicies\Active\$PolicyId.cip"

    ConvertFrom-CIPolicy -XmlFilePath $PolicyXml -BinaryFilePath $CipDest | Out-Null
    citool.exe --update-policy $CipDest
    citool.exe --list-policies
}

# 2. Configure Kerberos V5 + AES-GCM-256 IPsec ESP Domain Isolation on VC-FS01
Invoke-Command -ComputerName 'VC-FS01' -ScriptBlock {
    # Exempt Domain Controllers / DNS / DHCP bootstrap traffic if enforcing strict inbound IPsec
    $QmProposal = New-NetIPsecQuickModeCryptoProposal -Encapsulation ESP `
                      -ESPHash SHA256 -Encryption AESGCM256
    $QmSet      = New-NetIPsecQuickModeCryptoSet -DisplayName 'Leonida-ESP-AESGCM256' -Proposal $QmProposal

    $AuthProp   = New-NetIPsecAuthProposal -Machine -Kerberos
    $Phase1Auth = New-NetIPsecPhase1AuthSet -DisplayName 'Leonida-Kerberos-MachineAuth' -Proposal $AuthProp

    New-NetIPsecRule -DisplayName 'Leonida-Tier1-IPsec-ESP-Isolation' `
        -InboundSecurity Request `
        -OutboundSecurity Request `
        -Phase1AuthSet $Phase1Auth.Name `
        -QuickModeCryptoSet $QmSet.Name `
        -Profile Domain

    # Verify active IPsec Quick Mode ESP Security Associations
    Get-NetIPsecQuickModeSA | Select-Object LocalAddress, RemoteAddress, FirstIntegrityAlgo, EncryptionAlgo
}
```

</details>

#### 🚓 Leonida PD Dispatch — Sub-Module Troubleshooting (Wanted Level ⭐⭐⭐⭐⭐)

> 🚨 **Incident Report:** Dre'Quan Priest's *Only Raw Records* deployment agent on `VC-WEB01` fails with `0x800711C7 (Your organization used App Control for Business to block this app)` after someone flipped WDAC from Audit to Enforced—OR `VC-FS01` abruptly drops all network connectivity to `VC-DC01` after an overzealous admin set IPsec `InboundSecurity = Require` AND `OutboundSecurity = Require` without a DC/DNS exemption rule!
>
> * **🔎 Event IDs to Hunt:**
>   * **`Event ID 3076`** *(Audit)* vs **`Event ID 3077`** *(Enforced Block)* in `Microsoft-Windows-CodeIntegrity/Operational`: Identifies the exact file path, SHA-256 hash, and Process Name blocked by App Control! **`Event ID 3089`** prints the file's X.509 signer certificate chain.
>   * **`Event ID 8028` / `8029`** in `Microsoft-Windows-AppLocker/MSI and Script`: Script or `.ps1` module blocked by WDAC Script Enforcement.
>   * **`Event ID 4653` / `5453`** in `Security`: *An IPsec Main Mode negotiation failed* (mismatching Quick Mode cipher suite, UDP/500 IKE blocked, or chicken-and-egg failure where `VC-FS01` required IPsec to talk to `VC-DC01` before it could obtain a Kerberos ticket from `VC-DC01`!).
> * **🖥️ Desktop GUI Fix:** For IPsec chicken-and-egg lockouts, open local **`wf.msc` → Connection Security Rules → New Rule → Authentication Exemption** and exempt your Domain Controller subnet/IPs (`10.60.10.10`, `10.60.10.11`) so hosts can always reach DNS/Kerberos KDC unencrypted to fetch tickets! For WDAC, open `Event Viewer` (`CodeIntegrity/Operational`) to inspect the blocked binary publisher.
> * **🌐 WAC Web Fix:** If WinRM to `VC-FS01` is still reachable from `VC-WAC01`, open **Events** (`CodeIntegrity/Operational`) to pull the `3077` SHA-256 hash, or use the Hyper-V VM console if IPsec blocked WinRM.
> * **⚡ PowerShell CLI Fix:**
>   ```powershell
>   # 1. Generate a supplemental WDAC policy directly from recent Event 3076/3077 CodeIntegrity logs & merge!
>   New-CIPolicy -Audit -Level Publisher -Fallback Hash -FilePath 'C:\SecOps\WDAC\Allowed-OnlyRawApp.xml' -UserPEs
>   Merge-CIPolicy -PolicyPaths 'C:\SecOps\WDAC\Leonida-Web01-WDAC.xml','C:\SecOps\WDAC\Allowed-OnlyRawApp.xml' `
>                  -OutputFilePath 'C:\SecOps\WDAC\Leonida-Web01-Merged.xml'
>
>   # Or immediately remove a rogue unsigned .cip policy without rebooting:
>   # citool.exe --remove-policy "{PolicyGUID}"
>
>   # 2. Fix IPsec chicken-and-egg DC lockout by adding a Kerberos/DNS DC Authentication Exemption rule:
>   New-NetIPsecRule -DisplayName 'Exempt-Leonida-DCs-Bootstrap' `
>       -RemoteAddress '10.60.10.10','10.60.10.11' -InboundSecurity None -OutboundSecurity None
>   ```

---

## ✅ Mission 12 Readiness Checklist

Before moving on to Hybrid Cloud & Zero-Reboot Hotpatching in Mission 13, confirm your Vice City Zero-Trust posture:

- [x] **Secured-Core & VBS (`VTL1`)**: `msinfo32.exe`, WAC **Security → Secured-core**, and `Win32_DeviceGuard` confirm HVCI + Credential Guard (`LsaIso.exe`) are actively running.
- [x] **Native Windows LAPS 2025**: `ad.leonida.vc` schema extended (`Update-LapsADSchema`), `WLapsAdmin` auto-managed with 5-word encrypted passphrases, and decryption audited via **Event ID `4662`**.
- [x] **Tier-0 Cryptographic Boundary**: `adm-lucia` and `adm-jason` added to `Protected Users` and locked strictly to `VC-PAW01` via **Authentication Policy Silo `Tier0-PAW-Only`**.
- [x] **Workload & Wire Integrity**: App Control for Business (`citool.exe`) auditing/enforcing binary integrity (`Event 3076/3077`) and Kerberos IPsec ESP (`AES-GCM-256`) protecting east-west traffic.

---

[![Previous Mission](../images/buttons/nav-prev.svg)](../11-failover-clustering-s2d-network-atc/README.md)&ensp;[![Vice City HQ](../images/buttons/nav-hq.svg)](../README.md)&ensp;[![Next Mission](../images/buttons/nav-next.svg)](../13-hybrid-cloud-azure-arc-hotpatching/README.md)
