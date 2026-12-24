"""Severity scale for report findings, so reports rate a finding the same way each run."""

# reports only: in the chat prompt these examples pulled unrelated questions towards the uploaded files
SEVERITY_RUBRIC = (
    "Severity scale: Critical = exploitable from the internet or by any principal without "
    "credentials, leading to full compromise or broad data exposure (e.g. a permit-any rule "
    "inbound from the internet, admin rights granted to any principal, remote code execution). "
    "High = serious but needs a foothold, valid credentials or traffic interception (e.g. "
    "plaintext or default credentials, broken or weak cryptography, Telnet or SSHv1 management, "
    "injection behind authentication). Medium = weakens defence or detection without direct "
    "compromise (e.g. missing remote logging, unauthenticated routing protocol, debug mode). "
    "Low = hardening or best-practice gap. Informational = no direct risk."
)
