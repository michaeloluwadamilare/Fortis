# Baseline Q01: OWASP Top 10 risks to check first

First Stage 2 test case. It was captured by hand before `eval/run_eval.py` existed, and will be re-run by the script.

## Setup

| Item | Value |
|---|---|
| Date | 2026-12-14 |
| Platform | Windows 11, RTX 5080 (see TROUBLESHOOTING.md, Environment) |
| Model | Llama-3.1-8B-Instruct Q3_K_M, GPU |
| `RAG_LEVEL` | `standard` (no `.env`, so the default applies) |
| Engagement | Notionwave Corp: Firewall Review, with `firewall-config.txt` uploaded (2 chunks) |
| Mode | Desktop app, role "General" |

## Question

> What are the OWASP Top 10 risks I should check first in a new web application?

## Answer (verbatim)

```text
Based on the provided framework controls and my knowledge, I recommend starting with the following top OWASP Top 10 risks to check first in a new web application:

A1:2017 - Injection: This risk is closely related to CWE-79 (Improper Neutralization of Input During Web Page Generation) and CIS-5.2 (Use unique passwords for all enterprise assets). Injection occurs when an attacker injects malicious data into your application, which can lead to unauthorized access or data tampering. To mitigate this risk, ensure that user input is properly sanitized and validated, and use parameterized queries or prepared statements to prevent SQL injection.
A2:2017 - Broken Authentication: This risk is related to NIST_800-53 SI-10 (Check the validity of information inputs to the system) and CIS-5.2 (Use unique passwords for all enterprise assets). Broken authentication occurs when an attacker can guess or obtain valid credentials, allowing them to access sensitive data or systems. To mitigate this risk, implement robust authentication mechanisms, such as multi-factor authentication, and ensure that passwords are stored securely using a password hashing algorithm like bcrypt.
A3:2017 - Sensitive Data Exposure: This risk is related to GDPR Art.35 (DPIA) and CIS-5.2 (Use unique passwords for all enterprise assets). Sensitive data exposure occurs when an attacker can access or steal sensitive data, such as credit card numbers or personal identifiable information (PII). To mitigate this risk, implement data encryption, use secure protocols for data transmission (e.g., HTTPS), and ensure that sensitive data is not stored in plaintext.
A4:2017 - XML Injection: This risk is closely related to CWE-79 (Improper Neutralization of Input During Web Page Generation). XML injection occurs when an attacker injects malicious XML data into your application, which can lead to unauthorized access or data tampering. To mitigate this risk, ensure that user input is properly sanitized and validated, and use XML schema validation to prevent XML injection.
A5:2017 - Broken Access Control: This risk is related to NIST_800-53 SI-10 (Check the validity of information inputs to the system) and CIS-5.2 (Use unique passwords for all enterprise assets). Broken access control occurs when an attacker can access or modify data or systems that they should not have access to. To mitigate this risk, implement robust access control mechanisms, such as role-based access control (RBAC), and ensure that access is granted based on a user's role or permissions.
These five risks are the most critical OWASP Top 10 risks to check first in a new web application. By addressing these risks, you can significantly reduce the likelihood of a security breach and protect your users' sensitive data.

Severity:

Critical: A1, A2, A3, A4, A5
Justification: These risks can lead to unauthorized access, data tampering, or sensitive data exposure, which can have severe consequences for your users and your organization.
Remediation:

Implement robust authentication mechanisms, such as multi-factor authentication.
Ensure that user input is properly sanitized and validated.
Use parameterized queries or prepared statements to prevent SQL injection.
Implement data encryption and use secure protocols for data transmission (e.g., HTTPS).
Ensure that sensitive data is not stored in plaintext.
Implement XML schema validation to prevent XML injection.
Implement robust access control mechanisms, such as RBAC.
Note: The DPIA requirement under GDPR Art.35 is not directly related to the OWASP Top 10, but it is essential to perform a DPIA when processing is likely to result in a high risk to the rights and freedoms of natural persons.
```

Screenshot: ![answer](../screenshots/14%20windows%20owasp%20answer%20errors.png)

## Retrieved context

Reproduced afterwards by calling `core.rag.build_context_block(<engagement id>, <question>)` directly, with the same engagement and settings.

| # | Chunk | Relevant to the question? |
|---|---|---|
| 1 | `firewall-config.txt` chunk 0 | No |
| 2 | `firewall-config.txt` chunk 1 | No |
| 3 | CWE_TOP25 CWE-79 (XSS) | Partly |
| 4 | CIS_CONTROLS CIS-9 (email and web browser protections) | No |
| 5 | NIST_800-53 SI-10 (input validation) | Partly |
| 6 | NIST_800-53 AU-2 (event logging) | No |

**No OWASP entry was retrieved**, although `core/frameworks/owasp_top10.json` holds all ten 2025 categories.

## Expected answer

The OWASP Top 10 2025, as held in the Fortis corpus:

| ID | Category |
|---|---|
| A01:2025 | Broken Access Control |
| A02:2025 | Security Misconfiguration |
| A03:2025 | Software Supply Chain Failures |
| A04:2025 | Cryptographic Failures |
| A05:2025 | Injection |
| A06:2025 | Insecure Design |
| A07:2025 | Authentication Failures |
| A08:2025 | Software or Data Integrity Failures |
| A09:2025 | Logging & Alerting Failures |
| A10:2025 | Mishandling of Exceptional Conditions |

A good answer uses the 2025 IDs, starts with the top-ranked categories (Broken Access Control, then Security Misconfiguration), cites the OWASP entries it retrieved, and doesn't cite controls that weren't in the context.

## Scoring

| Criterion | Result | Notes |
|---|---|---|
| Framework version | ✗ | Uses 2017; the corpus and current standard are 2025 |
| Category correctness | ✗ (1 of 5 wrong) | "A4:2017 XML Injection": A4:2017 is XML External Entities (XXE) |
| Ranking | ✗ | Puts Injection first; in 2025 Broken Access Control is A01 and Injection is A05 |
| Retrieval precision@4 (framework chunks) | **0 / 4** | No OWASP chunk among the framework hits |
| Citations present in context | **2 of 5 distinct citations missing** | CIS-5.2 and GDPR Art.35 were not retrieved, so they are invented. CWE-79 and SI-10 were retrieved but misapplied |
| Citation fit | ✗ | CWE-79 (XSS) given for Injection and "XML Injection"; SI-10 (input validation) for authentication and access control; CIS-5.2 reused for four unrelated risks |
| Severity | ✗ | All five rated Critical, no differentiation |
| Remediation | ✓ (mostly) | Generic but correct: parameterised queries, MFA, bcrypt, RBAC, HTTPS |

Framework facts were checked against `core/frameworks/owasp_top10.json`. The A4:2017 (XXE) and CWE-79 (XSS) claims should still be confirmed against owasp.org and cwe.mitre.org before they're cited in the report.

## Observations

1. **Retrieval, not only the model, failed.** A question that names "OWASP Top 10" returned no OWASP chunks, so the model fell back on its training data, which is the 2017 list.
2. **Uploaded document chunks are always included** (2 of 6 chunks here), even when the question has nothing to do with the document.
3. **Candidate enhancement:** framework-aware retrieval. When the question names a framework, retrieve from that framework first. Measure it on precision@k and citation accuracy against this baseline.
