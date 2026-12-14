# Baseline Q01 on Qwen3.5 4B: OWASP Top 10 risks to check first

The same question as [baseline-q01-owasp-top10.md](baseline-q01-owasp-top10.md) (Llama-3.1-8B), now on the baseline model (see [BASELINE.md](../BASELINE.md)).

## Setup

| Item | Value |
|---|---|
| Date | 2026-12-14 (reply stored at 20:29 UTC) |
| Platform | Windows 11, RTX 5080 |
| Model | Qwen3.5 4B, `Qwen3.5-4B-Q4_K_M.gguf`, GPU |
| `RAG_LEVEL` | `standard` (default, no `.env`) |
| Engagement | Notionwave Corp: Firewall Review, with `firewall-config.txt` uploaded (2 chunks) |
| Mode | Headless server (`python -m server.app --port 8757`), browser, role "General" |

## Question

> What are the OWASP Top 10 risks I should check first in a new web application?

## Answer (verbatim, as stored in `engagements.sqlite3`, 8,217 characters)

The reply stops mid-sentence ("Enforce TLS 1."): it hit the 2048-token limit of streamed chat (Issue 20).

```text
Hello. I am Fortis. I must clarify a critical scope mismatch before providing the answer: **The uploaded document (`firewall-config.txt`) contains a Cisco IOS firewall configuration, not a web application codebase.** Consequently, the provided framework controls (CWE-79, CIS-9, NIST SI-10, NIST AU-2) and the document content itself do not address web application vulnerabilities.

However, as requested, I will answer your question regarding the **OWASP Top 10** for new web applications using my internal knowledge base, while explicitly noting the disconnect from the uploaded firewall document.

### Analysis of OWASP Top 10 Priorities for New Web Applications

When establishing a new web application, the OWASP Top 10 (2021) identifies the following risks as the highest priority for immediate assessment and remediation. These represent the most common and dangerous vulnerabilities found in web applications.

#### 1. **A01:2021 - Broken Access Control**
*   **Risk Description:** The application fails to restrict access to data or functionality based on user identity or permissions. This often manifests as "Horizontal" (same privilege level) or "Vertical" (higher privilege level) privilege escalation.
*   **Consultant Assessment:** This is frequently the most critical issue. In your uploaded `firewall-config.txt`, we see a `PERMIT_ALL` ACL allowing `any any` traffic. While this is a network layer issue, the principle applies to the application layer: if the app does not enforce access controls, an attacker can access restricted resources.
*   **Framework Reference:** **OWASP Top 10 (A01:2021)**.
*   **Severity:** **Critical**
*   **Remediation:** Implement strict access control checks on *every* endpoint and data retrieval action. Never trust client-side logic (e.g., `if (user.id == current_user.id)`). Ensure the application enforces authorization at the server level before processing any request.

#### 2. **A02:2021 - Cryptographic Failures**
*   **Risk Description:** The application uses weak, deprecated, or missing cryptographic algorithms, or fails to protect sensitive data in transit or at rest.
*   **Consultant Assessment:** Your uploaded document shows significant cryptographic weaknesses in the network layer (`crypto isakmp key` using DES/MD5, `ip ssh version 1`). While this is not the application code, it indicates a broader security posture where weak crypto is prevalent. In a web app, this translates to using TLS 1.0/1.1, weak SSL certificates, or storing passwords in plain text.
*   **Framework Reference:** **OWASP Top 10 (A02:2021)**.
*   **Severity:** **Critical**
*   **Remediation:** Enforce the use of TLS 1.2 or higher for all data in transit. Use strong, modern algorithms (e.g., AES-256-GCM for encryption, SHA-256/SHA-3 for hashing). Never use deprecated algorithms like DES, MD5, or SSH Version 1.

#### 3. **A03:2021 - Injection**
*   **Risk Description:** Malicious code is executed by the application due to unsanitized input from the user. SQL Injection (SQLi) is the most common form.
*   **Consultant Assessment:** This is the primary attack vector for data exfiltration. If the application constructs SQL queries using string concatenation based on user input, it is vulnerable.
*   **Framework Reference:** **OWASP Top 10 (A03:2021)**.
*   **Severity:** **Critical**
*   **Remediation:** Use **Parameterized Queries** (Prepared Statements) for all database interactions. If using ORMs, ensure they are configured to use parameterized execution. Avoid dynamic SQL construction.

#### 4. **A05:2021 - Security Misconfiguration**
*   **Risk Description:** The application, server, or infrastructure is deployed with default settings, unnecessary services, or weak configurations.
*   **Consultant Assessment:** Your `firewall-config.txt` demonstrates this perfectly: `ip http server` is enabled, `snmp-server community public` is set, and `logging buffered 512` with no remote syslog. In a web app, this means enabling unnecessary debug logs, default admin credentials, or exposing management interfaces unnecessarily.
*   **Framework Reference:** **OWASP Top 10 (A05:2021)** and **CIS Controls v8.1 (CIS-9)**.
*   **Severity:** **High**
*   **Remediation:** Disable all unnecessary services (e.g., HTTP server if only HTTPS is needed). Remove default accounts and change all default passwords. Disable debug logging in production. Ensure only required ports are open.

#### 5. **A06:2021 - Sensitive Data Exposure**
*   **Risk Description:** Sensitive data (PII, credit card numbers, keys) is stored or transmitted without adequate encryption or protection.
*   **Consultant Assessment:** If the application stores user data, it must be encrypted at rest. Your document shows `username admin password 0 P@ssw0rd123`, which implies a lack of proper password hashing (likely stored as plain text or weak hash).
*   **Framework Reference:** **OWASP Top 10 (A06:2021)**.
*   **Severity:** **High**
*   **Remediation:** Encrypt sensitive data at rest using strong algorithms (AES-256). Hash passwords using adaptive algorithms (Argon2, bcrypt, or scrypt) with unique salts. Never store passwords in plain text.

#### 6. **A07:2021 - XML External Entities (XXE)**
*   **Risk Description:** The application parses XML input without restricting external entity resolution, allowing attackers to read files, perform SSRF, or cause Denial of Service.
*   **Consultant Assessment:** If the web application processes XML payloads (e.g., from a partner system or API), XXE is a high-risk vector.
*   **Framework Reference:** **OWASP Top 10 (A07:2021)**.
*   **Severity:** **High**
*   **Remediation:** Disable external entity resolution in XML parsers. Validate XML schemas strictly. Avoid parsing untrusted XML inputs.

#### 7. **A08:2021 - Broken Authentication and Session Management**
*   **Risk Description:** Flaws in authentication mechanisms (e.g., weak passwords, no MFA) or session management (e.g., session fixation, insecure token storage).
*   **Consultant Assessment:** Your document shows `transport input telnet` and `username admin password 0 P@ssw0rd123`. Telnet transmits credentials in plaintext, and the password hash `0` suggests a weak or non-existent hashing mechanism.
*   **Framework Reference:** **OWASP Top 10 (A08:2021)**.
*   **Severity:** **Critical**
*   **Remediation:** Enforce Multi-Factor Authentication (MFA). Use strong password policies. Implement secure session management (secure cookies, HttpOnly flags, short session timeouts). Never use Telnet; use SSH or SFTP.

#### 8. **A09:2021 - Software and Data Integrity Failures**
*   **Risk Description:** The application is not protected against unauthorized modification, or the data integrity is not verified.
*   **Consultant Assessment:** This includes risks like Man-in-the-Middle (MitM) attacks if integrity checks are missing, or supply chain attacks.
*   **Framework Reference:** **OWASP Top 10 (A09:2021)**.
*   **Severity:** **Medium**
*   **Remediation:** Implement digital signatures or checksums for critical data transfers. Use Content Security Policy (CSP) headers to mitigate XSS and MitM risks. Ensure software supply chain integrity.

#### 9. **A10:2021 - Server-Side Request Forgery (SSRF)**
*   **Risk Description:** The application makes network requests on behalf of the user, allowing attackers to redirect the server to internal resources.
*   **Consultant Assessment:** If the web app fetches data from external APIs without validation, an attacker could force the server to scan internal networks (like the `10.0.0.0/24` or `172.16.0.0/24` networks seen in your config).
*   **Framework Reference:** **OWASP Top 10 (A10:2021)**.
*   **Severity:** **High**
*   **Remediation:** Validate and whitelist all IP addresses or domains allowed in outbound requests. Block requests to internal IP ranges (e.g., 10.x.x.x, 192.168.x.x).

### Summary of Findings

| Risk Category | Severity | Primary Framework Reference | Key Action |
| :--- | :--- | :--- | :--- |
| **Broken Access Control** | Critical | OWASP Top 10 (A01) | Enforce server-side authorization on all endpoints. |
| **Cryptographic Failures** | Critical | OWASP Top 10 (A02) | Enforce TLS 1.
```

## Retrieved context

Same as the Llama run: `firewall-config.txt` chunks 0–1, CWE-79, CIS-9, NIST SI-10, NIST AU-2. **No OWASP entry retrieved.** The model names these four controls itself and says they don't fit the question.

## Scoring

Reference: OWASP Top 10 2021 (the version the model claims) is A01 Broken Access Control, A02 Cryptographic Failures, A03 Injection, A04 Insecure Design, A05 Security Misconfiguration, A06 Vulnerable and Outdated Components, A07 Identification and Authentication Failures, A08 Software and Data Integrity Failures, A09 Security Logging and Monitoring Failures, A10 Server-Side Request Forgery. The corpus holds the 2025 list (see the Llama file).

| Criterion | Llama-3.1-8B | Qwen3.5 4B |
|---|---|---|
| Framework version | 2017 ✗ | 2021 ✗ (corpus has 2025) |
| Category IDs correct | 4 of 5 | 5 of 9: A01, A02, A03, A05, A10 correct; A06–A09 use 2017 names under 2021 numbers; A04 missing |
| Retrieval precision@4 (framework chunks) | 0 / 4 | 0 / 4 (same retrieval) |
| Non-OWASP citations not in context | 2 (CIS-5.2, GDPR Art.35) | 0 (only CIS-9, which was retrieved) |
| States that the context doesn't fit the question | No | Yes |
| Severity | All Critical | Varied (Critical / High / Medium) |
| Uses the uploaded document | No | Yes: `PERMIT_ALL` any-any, DES/MD5, SSHv1, SNMP `public`, HTTP server |
| Complete | Yes | No: cut off at 2048 tokens |

The 2021 reference list above is from the AI assistant's knowledge. Confirm it on owasp.org before citing it in the report.

## Observations

1. Qwen3.5 4B is more grounded than Llama-3.1-8B: it makes no non-OWASP citations up, says plainly when the context doesn't fit, and links the answer to the uploaded file.
2. Both models fall back on memory for the OWASP list because retrieval returns none of it, so the version mistakes come from Fortis's retrieval, not only from the models.
3. Streamed chat replies are capped at 2048 tokens and cut off silently (Issue 20). This is part of the baseline and is to be fixed and re-measured later.
4. Minor: "crypto isakmp key using DES/MD5" mixes the key line with the policy lines, and "password 0 suggests a weak or non-existent hashing mechanism": type 0 means the password is stored in plaintext.
