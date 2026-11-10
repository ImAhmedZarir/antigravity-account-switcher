# Security & Privacy Policy

## 1. Architectural Privacy Model

Antigravity Account Switcher is built with a zero-telemetry, zero-cloud architecture:

* Local Execution: All processes, API endpoints, and token storage operations execute strictly on localhost (127.0.0.1).
* Zero Telemetry: No user analytics, metrics, session details, or email addresses are ever transmitted to any remote servers.
* OS-Level Token Isolation: Accounts and OAuth refresh tokens are stored locally in the user's home directory (`%USERPROFILE%\.gemini\antigravity\switcher\accounts.json`) and Windows Credential Manager (`gemini:antigravity`) using standard Windows DPAPI and Advapi32 credential protection.
* Detached Process Sandboxing: Relaunched Antigravity instances inherit clean OS environment variables without leaking credentials across processes.

## 2. Token Security & Best Practices

* Never share or commit your `accounts.json` file or any file containing Google OAuth refresh tokens.
* The provided `.gitignore` file strictly excludes local account databases, session tokens, and browser cache profiles.
* To revoke any authorized token at any time, visit Google Account Permissions at:
  https://myaccount.google.com/permissions

## 3. Reporting a Vulnerability

If you identify a security issue, vulnerability, or unexpected credential exposure:

1. Please do not open a public issue on GitHub.
2. Send an email directly to the lead developer:
   * Developer: Ahmed Ishtiaque Zarir
   * Contact / Portfolio: https://ahmedishtiaquezarir.pro.bd/
3. Include a description of the issue, affected version, and reproduction steps.
4. Vulnerability disclosures will be addressed promptly.
