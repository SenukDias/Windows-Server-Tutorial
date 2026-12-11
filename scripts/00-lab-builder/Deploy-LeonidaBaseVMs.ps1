<#
.SYNOPSIS
    Deploys the Leonida Syndicate Hyper-V Lab topology using fast Differencing VHDX disks.
.DESCRIPTION
    Modeled on Microsoft MSLab & Mission 00. Creates an isolated Internal Virtual Switch
    (Leonida-Internal-vSwitch) and clones Generation 2 VMs with Secure Boot and vTPM 2.0 enabled
    from Sysprepped Windows Server 2025 Desktop, Server Core, and Windows 11 Golden VHDX images.
.PARAMETER LabRoot
    Destination folder for differencing disks and VM configurations.
.PARAMETER GoldenDesktopVhdx
    Path to a Sysprep-generalized Windows Server 2025 Desktop Experience parent VHDX.
.PARAMETER GoldenCoreVhdx
    Path to a Sysprep-generalized Windows Server 2025 Server Core parent VHDX.
.PARAMETER Profile
    'Starter' (4 VMs - 16GB Host RAM) or 'Standard' (7 VMs - 32GB Host RAM).
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [string]$LabRoot = 'D:\LeonidaLab',
    [Parameter(Mandatory = $true)]
    [string]$GoldenDesktopVhdx,
    [Parameter(Mandatory = $true)]
    [string]$GoldenCoreVhdx,
    [ValidateSet('Starter', 'Standard')]
    [string]$Profile = 'Starter'
)

$ErrorActionPreference = 'Stop'

Write-Host '🌴 [LEONIDA LAB BUILDER] Verifying Golden Parent VHDX files...' -ForegroundColor Cyan
foreach ($Parent in @($GoldenDesktopVhdx, $GoldenCoreVhdx)) {
    if (-not (Test-Path -Path $Parent)) {
        throw "Golden parent VHDX not found: $Parent. Complete Mission 00.3 Sysprep first!"
    }
    Set-ItemProperty -Path $Parent -Name IsReadOnly -Value $true
}

$SwitchName = 'Leonida-Internal-vSwitch'
if (-not (Get-VMSwitch -Name $SwitchName -ErrorAction SilentlyContinue)) {
    if ($PSCmdlet.ShouldProcess($SwitchName, 'Create Internal Hyper-V Switch + NAT Gateway 10.60.10.1')) {
        New-VMSwitch -Name $SwitchName -SwitchType Internal | Out-Null
        $IfIndex = (Get-NetAdapter -Name "vEthernet ($SwitchName)").ifIndex
        New-NetIPAddress -InterfaceIndex $IfIndex -IPAddress '10.60.10.1' -PrefixLength 24 | Out-Null
        if (-not (Get-NetNat -Name 'Leonida-NAT' -ErrorAction SilentlyContinue)) {
            New-NetNat -Name 'Leonida-NAT' -InternalIPInterfaceAddressPrefix '10.60.0.0/16' | Out-Null
        }
    }
}

$VmSpecs = @(
    @{ Name = 'VC-DC01';      Parent = $GoldenDesktopVhdx; StartupMB = 4096; MinMB = 2048; MaxMB = 4096; vCPU = 2 }
    @{ Name = 'VC-DC02-CORE'; Parent = $GoldenCoreVhdx;    StartupMB = 2048; MinMB = 1024; MaxMB = 2048; vCPU = 2 }
    @{ Name = 'VC-FS01';      Parent = $GoldenDesktopVhdx; StartupMB = 4096; MinMB = 2048; MaxMB = 4096; vCPU = 2 }
    @{ Name = 'VC-WEB01';     Parent = $GoldenCoreVhdx;    StartupMB = 2048; MinMB = 1024; MaxMB = 3072; vCPU = 2 }
)

if ($Profile -eq 'Standard') {
    $VmSpecs += @(
        @{ Name = 'VC-WAC01';    Parent = $GoldenCoreVhdx;    StartupMB = 3072; MinMB = 2048; MaxMB = 4096; vCPU = 2 }
        @{ Name = 'VC-CA01';     Parent = $GoldenDesktopVhdx; StartupMB = 2048; MinMB = 1536; MaxMB = 3072; vCPU = 2 }
        @{ Name = 'KEYS-RODC01'; Parent = $GoldenCoreVhdx;    StartupMB = 2048; MinMB = 1024; MaxMB = 2048; vCPU = 2 }
    )
}

foreach ($Spec in $VmSpecs) {
    $VmName  = $Spec.Name
    $VmDir   = Join-Path -Path $LabRoot -ChildPath $VmName
    $DiffVhd = Join-Path -Path $VmDir -ChildPath "$VmName-OS.vhdx"

    if (Get-VM -Name $VmName -ErrorAction SilentlyContinue) {
        Write-Host "  [SKIP] VM $VmName already exists." -ForegroundColor Yellow
        continue
    }

    if ($PSCmdlet.ShouldProcess($VmName, 'Create Gen2 VM with Differencing Disk & vTPM 2.0')) {
        New-Item -ItemType Directory -Path $VmDir -Force | Out-Null
        New-VHD -Path $DiffVhd -ParentPath $Spec.Parent -Differencing | Out-Null
        New-VM -Name $VmName -Generation 2 -MemoryStartupBytes ($Spec.StartupMB * 1MB) `
               -VHDPath $DiffVhd -Path $LabRoot -SwitchName $SwitchName | Out-Null
        Set-VMProcessor -VMName $VmName -Count $Spec.vCPU
        Set-VMMemory -VMName $VmName -DynamicMemoryEnabled $true `
                     -MinimumBytes ($Spec.MinMB * 1MB) -MaximumBytes ($Spec.MaxMB * 1MB)
        Set-VMFirmware -VMName $VmName -EnableSecureBoot On
        Set-VMKeyProtector -VMName $VmName -NewLocalKeyProtector
        Enable-VMTPM -VMName $VmName
        Checkpoint-VM -Name $VmName -SnapshotName '00-Clean-PostSysprep'
        Write-Host "  [OK] Provisioned $VmName (Gen2 + vTPM + Differencing Disk)" -ForegroundColor Green
    }
}

Write-Host '✅ Leonida Hyper-V Base Fleet Ready! Proceed to Mission 01.' -ForegroundColor Cyan
