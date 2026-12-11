---
title: Security Policy
nav_exclude: true
---

# 🔒 Security Policy & Lab Isolation Warning

## ⚠️ Crucial Lab Safety Notice

All scripts, Group Policy templates, PKI configurations, and **Chaos Engineering drills** (`Invoke-LeonidaChaos.ps1`) in this repository are designed **strictly for isolated, non-production sandbox environments** (Hyper-V internal switches, isolated VLANs, or dedicated Azure lab VNets).

* **NEVER** execute lab promotion, FSMO seizure, or chaos scripts inside a corporate or production Active Directory forest.
* Always change example lab passwords (`Leonida#2025!Vc`) when exposing any VM to a public or bridged network, even temporarily for Azure Arc onboarding.

## Reporting Vulnerabilities in Lab Scripts

If you discover an unintended security issue or command injection bug in any automation script under `scripts/`, please open a private security advisory on GitHub rather than a public issue.
