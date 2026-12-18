# VPN Setup and Password Reset Policy

**Category:** IT  
**Effective Date:** January 1, 2026

## Overview

All remote access to internal engineering environments, staging databases, and internal dashboards requires the corporate **WireGuard / GlobalProtect VPN** client with MFA enabled.

## Initial VPN Setup

1. Download the approved VPN client from the **Internal Software Center** (macOS / Windows / Linux).
2. Import the corporate gateway profile (`vpn.company.com`).
3. Sign in using your corporate SSO credentials and approve the MFA push prompt.

## How to Reset Your VPN Password

Your VPN uses **separate gateway credentials** synced with your SSO identity or a dedicated VPN PIN depending on your access group:

1. Open the **IT Self-Service Portal** at `https://it-portal.company.com` (accessible over corporate Wi-Fi or after authenticating via SSO).
2. Go to **Security & Access → VPN Credentials**.
3. Click **Reset VPN Password** and complete the **MFA verification** prompt on your registered device.
4. Choose a new password (minimum **14 characters**, no spaces) or regenerate your VPN token.
5. Restart the VPN client and reconnect using the updated password. Changes take effect within **2 minutes**.

If your SSO account is also locked or you cannot access the IT Self-Service Portal, raise an IT Support ticket with priority **High**.
