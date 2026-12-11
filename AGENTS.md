# AGENTS.md — AI Coding & Documentation Agent Instructions

When editing or extending **Windows Server 2025: The Leonida Syndicate Lab**, follow these project conventions:

1. **Single-Source Markdown + Jekyll (`Just the Docs`)**:
   - Every chapter lives in `XX-slug/README.md` with clean Jekyll YAML front matter (`title`, `nav_order`).
   - All relative links and image paths in `README.md` and `XX-slug/README.md` must resolve cleanly **both** on GitHub.com and in the compiled Jekyll web portal (`ws2025.senukdias.tech`).
2. **Mandatory Tri-Mode Lab Format**:
   - Every hands-on task must provide three consecutive `<details>` blocks tagged `data-mode="desktop"`, `data-mode="wac"`, and `data-mode="powershell"` so GitHub renders native accordions and `assets/js/leonida-lab.js` upgrades them into interactive Vice City Neon Mode Tabs on the web portal.
3. **GTA VI Leonida Lore Continuity**:
   - Keep all domain names (`ad.leonida.vc`, `keys.ad.leonida.vc`), server hostnames (`VC-DC01`, `VC-DC02-CORE`, `VC-WAC01`, `VC-FS01`, `VC-CA01`, `VC-WEB01`, `VC-RDS01`, `VC-PAW01`, `KEYS-RODC01`, `PG-HV01`, `PG-HV02`, `GR-EDGE01`, `GR-EDGE02`), IP subnets (`10.60.10.0/24` – `10.60.40.0/24`), and character OUs consistent with `appendices/gtavi-lore-directory-map.md`.
4. **Mandatory Troubleshooting in Every Mini-Module**:
   - Include a `🚓 Leonida PD Dispatch — Troubleshooting` block with real Event IDs and Desktop GUI + WAC Web + PowerShell diagnostic fixes.
