"""Facts from HTTP access logs, worked out before the model sees them.

A small model miscounts and misorders long logs, so Fortis parses them itself and
gives the model a short list of detected patterns, each with its time range and
evidence, plus the indicators (IPs, user agents, accounts) to act on.
"""
import re
from collections import Counter, defaultdict
from datetime import datetime
from statistics import median
from typing import Dict, List, Optional
from urllib.parse import unquote_plus

HEADER = "=== Log analysis computed by Fortis (counts and order are exact; check the lines yourself) ==="

# client [time] "request" status rest   (with or without "- user" before the time)
_LINE = re.compile(
    r'^(?P<ip>[0-9a-fA-F:.]+)\s+(?:\S+\s+(?P<ruser>\S+)\s+)?\[(?P<time>[^\]]+)\]\s+'
    r'"(?P<method>[A-Z]+)\s+(?P<path>\S+)[^"]*"\s+(?P<status>\d{3})\s*(?P<rest>.*)$')
_KV = re.compile(r'(\w+)=("([^"]*)"|\{[^}]*\}|\S+)')
_TIME_FORMATS = ("%d/%b/%Y:%H:%M:%S %z", "%d/%b/%Y:%H:%M:%S")

_AUTH_PATH = re.compile(r"login|signin|sign-in|/auth\b|/auth/|token|session|oauth", re.I)
_OTP_PATH = re.compile(r"otp|mfa|2fa|totp|verify-code|one-time", re.I)
_ADMIN_PATH = re.compile(r"/(admin|internal|debug|actuator|metrics|config|env|console|phpmyadmin)\b", re.I)
_ID_SEGMENT = re.compile(r"^(\d{2,}|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|[a-z]+-\d{3,})$", re.I)
_INTERNAL_ADDR = re.compile(
    r"169\.254\.169\.254|metadata\.google|\blocalhost\b|127\.0\.0\.1|\b10\.\d+\.\d+\.\d+|\b192\.168\.\d+\.\d+"
    r"|\b172\.(1[6-9]|2\d|3[01])\.\d+\.\d+|file://|gopher://", re.I)
_INJECTION = re.compile(
    r"'\s*(or|and)\s+['\d]|union\s+(all\s+)?select|sleep\(\d|benchmark\(|--\s*-?$|;\s*drop\s|<script|javascript:"
    r"|\$\{jndi:|\{\{.*\}\}|;\s*(cat|id|whoami|ls)\b|\|\s*(cat|id|whoami)\b", re.I)
_TRAVERSAL = re.compile(r"\.\./|\.\.\\|/etc/passwd|/etc/shadow|win\.ini|\.env\b", re.I)
_PRIV_FIELDS = re.compile(r'"(role|is_?admin|admin|permissions?|scopes?|groups?|\w*limit\w*|kyc_status)"\s*:', re.I)
_PAYMENT_PATH = re.compile(r"payment|transfer|payout|withdraw|refund", re.I)
_TOOL_UA = re.compile(r"sqlmap|nikto|nmap|masscan|zgrab|gobuster|dirbuster|wfuzz|ffuf|hydra|burp|nuclei|"
                      r"python-requests|python-urllib|aiohttp|go-http-client|curl|wget|okhttp|java/|libwww", re.I)
_SCANNER_UA = re.compile(r"sqlmap|nikto|nmap|masscan|zgrab|gobuster|dirbuster|wfuzz|ffuf|hydra|nuclei", re.I)


def _parse_time(text: str) -> Optional[datetime]:
    for fmt in _TIME_FORMATS:
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
    return None


def parse(text: str) -> List[Dict]:
    """Access-log entries in file order; lines that aren't requests are skipped."""
    entries = []
    for n, line in enumerate((text or "").splitlines(), 1):
        m = _LINE.match(line.strip())
        if not m:
            continue
        rest = m.group("rest")
        fields = {k: (q if q is not None and v.startswith('"') else v) for k, v, q in _KV.findall(rest)}
        quoted = re.findall(r'"([^"]*)"', rest)
        size = fields.get("bytes") or (re.match(r"(\d+)\b", rest).group(1) if re.match(r"\d+\b", rest) else None)
        user = fields.get("user") or m.group("ruser")
        entries.append({
            "line": n, "ip": m.group("ip"), "time": _parse_time(m.group("time")), "raw_time": m.group("time"),
            "method": m.group("method"), "path": m.group("path"), "status": int(m.group("status")),
            "bytes": int(size) if size and size.isdigit() else None,
            "user": None if user in (None, "-", "") else user,
            "ua": fields.get("ua") or (quoted[-1] if quoted else None),
            "body": fields.get("body") or "", "fields": fields, "text": line.strip(),
        })
    return entries


def is_access_log(text: str) -> bool:
    lines = [l for l in (text or "").splitlines() if l.strip() and not l.lstrip().startswith("#")]
    return len(lines) >= 5 and len(parse(text)) >= 0.6 * len(lines)


def _template(path: str) -> str:
    segs = path.split("?")[0].split("/")
    return "/".join("{id}" if _ID_SEGMENT.match(s) else s for s in segs)


def _clock(e: Dict) -> str:
    return e["time"].strftime("%H:%M:%S") if e["time"] else e["raw_time"]


def _span(es: List[Dict]) -> str:
    a, b = _clock(es[0]), _clock(es[-1])
    return a if a == b else f"{a}-{b}"


def _lines(es: List[Dict]) -> str:
    nums = [e["line"] for e in es]
    return f"line {nums[0]}" if len(nums) == 1 else f"lines {nums[0]}-{nums[-1]}"


def _ips(es: List[Dict]) -> str:
    ips = list(dict.fromkeys(e["ip"] for e in es))
    return ips[0] if len(ips) == 1 else f"{len(ips)} addresses ({', '.join(ips)})"


def detect(entries: List[Dict]) -> List[Dict]:
    """Findings: {start, kind, text, entries}. Rules are generic; none knows a particular log."""
    out = []

    def add(kind, es, text):
        out.append({"start": es[0]["line"], "kind": kind, "entries": es, "text": f"{_span(es)} {text} ({_lines(es)})"})

    # failed logins, grouped by endpoint so attempts spread over many addresses still show
    for otp in (False, True):
        pattern = _OTP_PATH if otp else _AUTH_PATH
        by_path = defaultdict(list)
        for e in entries:
            if pattern.search(e["path"]) and (otp or not _OTP_PATH.search(e["path"])) and e["method"] in ("POST", "PUT"):
                by_path[e["path"].split("?")[0]].append(e)
        for path, es in by_path.items():
            fails = [e for e in es if e["status"] in (401, 403)]
            if len(fails) < 5:
                continue
            fail_ips = {e["ip"] for e in fails}
            after = [e for e in es if 200 <= e["status"] < 300 and e["ip"] in fail_ips and e["line"] > fails[0]["line"]]
            users = {e["user"] for e in fails if e["user"]}
            what = "one-time-code guessing" if otp else (
                "password spraying or credential stuffing" if len(users) >= 5 and len(users) >= 0.8 * len(fails)
                else "brute force")
            text = (f"{what} on {_method(es)} {path}: {_n(len(fails), 'failure')} from {_ips(fails)}"
                    + (f" against {_n(len(users), 'account')}" if users else "")
                    + (f", rotating source addresses" if len(fail_ips) >= 3 else "")
                    + "".join(f"; then success from {s['ip']}" + (f" as {s['user']}" if s["user"] else "")
                              + f" at {_clock(s)} (line {s['line']})" for s in after[:3]))
            add("auth", sorted(fails + after, key=lambda e: e["line"]), text)

    by_ip = defaultdict(list)
    for e in entries:
        by_ip[e["ip"]].append(e)

    for ip, es in by_ip.items():
        # one client reading many different objects of one kind
        by_tpl = defaultdict(list)
        for e in es:
            if e["method"] == "GET" and "{id}" in _template(e["path"]):
                by_tpl[_template(e["path"])].append(e)
        for tpl, hits in by_tpl.items():
            ids = {e["path"].split("?")[0] for e in hits}
            ok = [e for e in hits if 200 <= e["status"] < 300]
            if len(ids) >= 5 and len(ok) >= 0.6 * len(hits):
                users = {e["user"] for e in hits if e["user"]}
                add("enumeration", hits, f"object enumeration by {ip}: {len(ids)} different {tpl} objects read, "
                    f"{len(ok)} returned 200" + (f", all as {', '.join(sorted(users))}" if users else ""))

        payments = [e for e in es if e["method"] == "POST" and _PAYMENT_PATH.search(e["path"]) and e["status"] < 400]
        if len(payments) >= 3:
            amounts = [float(e["fields"]["amount"]) for e in payments if re.fullmatch(r"[\d.]+", e["fields"].get("amount", ""))]
            to = list(dict.fromkeys(e["fields"].get("to") for e in payments if e["fields"].get("to")))
            add("payments", payments, f"{len(payments)} payments from {ip} in {_span(payments)}"
                + (f", total {sum(amounts):.2f}" if amounts else "") + (f", to {', '.join(to)}" if to else ""))

    sizes = [e["bytes"] for e in entries if e["bytes"]]
    # too few sizes to compare: anything over 10 MB from an API is worth a look
    floor = max(10 * median(sizes), 1_000_000) if len(sizes) >= 5 else 10_000_000
    for e in entries:
        if e["bytes"] and e["bytes"] >= floor:
            add("volume", [e], f"large response to {e['ip']}: {e['method']} {e['path']} returned {e['bytes']:,} bytes"
                + (f" (median {int(median(sizes)):,})" if len(sizes) >= 5 else ""))

    for e in entries:
        decoded = unquote_plus(e["path"]) + " " + e["body"]
        if _ADMIN_PATH.search(e["path"].split("?")[0]) and e["status"] < 400:
            add("admin", [e], f"{e['method']} {e['path'].split('?')[0]} by {e['ip']} returned {e['status']}"
                + (" with no authenticated user" if not e["user"] else f" as {e['user']}"))
        if _INTERNAL_ADDR.search(decoded) and not _ADMIN_PATH.search(e["path"].split("?")[0]):
            add("ssrf", [e], f"internal address in a request from {e['ip']} ({e['method']} {e['path'][:80]}), status "
                f"{e['status']}: possible SSRF")
        if e["method"] in ("PATCH", "PUT", "POST") and _PRIV_FIELDS.search(e["body"]):
            add("privilege", [e], f"{e['method']} {e['path']} by {e['ip']} sets {e['body'][:80]}, status {e['status']}")

    for ip, es in by_ip.items():
        inj = [e for e in es if _INJECTION.search(unquote_plus(e["path"]) + " " + e["body"])]
        if inj:
            ok = [e for e in inj if 200 <= e["status"] < 300]
            errs = [e for e in inj if e["status"] >= 500]
            add("injection", inj, f"injection payloads from {ip}: {_n(len(inj), 'request')} to {inj[0]['path'].split('?')[0]}, "
                f"{_n(len(errs), 'server error')}, {len(ok)} returned 200"
                + (f"; e.g. {unquote_plus(ok[-1]['path'])[:110]}" if ok else ""))
        trav = [e for e in es if _TRAVERSAL.search(unquote_plus(e["path"]))]
        if trav:
            ok = [e for e in trav if 200 <= e["status"] < 300]
            add("traversal", trav, f"path traversal from {ip}: {_n(len(trav), 'request')}, {len(ok)} returned 200 ("
                + "; ".join(f"{unquote_plus(e['path'])[:70]} {e['bytes'] or '?'} bytes" for e in ok[:3]) + ")")

    return sorted(out, key=lambda f: f["start"])


def _n(count: int, noun: str) -> str:
    return f"{count} {noun}{'' if count == 1 else 's'}"


def _method(es: List[Dict]) -> str:
    return Counter(e["method"] for e in es).most_common(1)[0][0]


def _sources(entries: List[Dict], findings: List[Dict]) -> List[str]:
    flagged = Counter(e["ip"] for f in findings for e in f["entries"])
    lines = []
    for ip in sorted(flagged, key=lambda i: min(e["line"] for e in entries if e["ip"] == i)):
        es = [e for e in entries if e["ip"] == ip]
        uas = list(dict.fromkeys(e["ua"] for e in es if e["ua"]))
        users = list(dict.fromkeys(e["user"] for e in es if e["user"] and 200 <= e["status"] < 300))
        tool = any(_SCANNER_UA.search(u) for u in uas) and " (scanner)" or (
            any(_TOOL_UA.search(u) for u in uas) and " (scripted client)" or "")
        lines.append(f"{ip}: {len(es)} requests {_span(es)}, user agent {', '.join(uas[:2]) or '?'}{tool}"
                     + (f", authenticated as {', '.join(users[:3])}" if users else ""))
    return lines


def analyse(filename: str, text: str) -> str:
    entries = parse(text)
    findings = detect(entries)
    if not findings:
        return f"[{filename}] {len(entries)} requests parsed; no attack pattern detected."
    lines = [f"[{filename}] {len(entries)} requests, {_span(entries)}. Detected, in log order:"]
    lines += [f"{i}. {f['text']}" for i, f in enumerate(findings, 1)]
    lines.append("Sources involved:")
    lines += [f"- {s}" for s in _sources(entries, findings)]
    return "\n".join(lines)


def format_block(docs: Dict[str, str]) -> str:
    """Analysis for every document that reads as an access log; empty if none does."""
    parts = [analyse(name, text) for name, text in docs.items() if is_access_log(text)]
    return "\n\n".join([HEADER] + parts) if parts else ""
