"""Builds nvd_cves.json, the bundled CVE snapshot, from the NVD API 2.0.

    python -m core.frameworks.fetch_nvd

Run by hand when the list changes; Fortis itself never calls NVD. NVD data is
U.S. government public domain, so descriptions are kept verbatim.
"""
import json
import os
import time
import urllib.request
from datetime import date

API = "https://services.nvd.nist.gov/rest/json/cves/2.0?cveId="
OUT = os.path.join(os.path.dirname(__file__), "nvd_cves.json")

# CVE -> (package name as written in an inventory, CPE product)
CVES = {
    "CVE-2022-29217": ("pyjwt", "pyjwt"),
    "CVE-2023-30861": ("flask", "flask"),
    "CVE-2023-25577": ("werkzeug", "werkzeug"),
    "CVE-2023-46136": ("werkzeug", "werkzeug"),
    "CVE-2024-34069": ("werkzeug", "werkzeug"),
    "CVE-2023-32681": ("requests", "requests"),
    "CVE-2024-35195": ("requests", "requests"),
    "CVE-2021-33503": ("urllib3", "urllib3"),
    "CVE-2023-43804": ("urllib3", "urllib3"),
    "CVE-2023-45803": ("urllib3", "urllib3"),
    "CVE-2020-14343": ("pyyaml", "pyyaml"),
    "CVE-2020-28493": ("jinja2", "jinja"),
    "CVE-2024-22195": ("jinja2", "jinja"),
    "CVE-2020-36242": ("cryptography", "cryptography"),
    "CVE-2024-1135": ("gunicorn", "gunicorn"),
    "CVE-2021-23017": ("nginx", "nginx"),
    "CVE-2021-3711": ("openssl", "openssl"),
    "CVE-2021-3712": ("openssl", "openssl"),
    "CVE-2022-0778": ("openssl", "openssl"),
}


def _score(metrics):
    for key in ("cvssMetricV31", "cvssMetricV30"):
        entries = metrics.get(key) or []
        entry = next((m for m in entries if m.get("type") == "Primary"), entries[0] if entries else None)
        if entry:
            d = entry["cvssData"]
            return d["baseScore"], d["baseSeverity"], d["vectorString"]
    return None, None, None


def _ranges(cve, product):
    out = []
    for cfg in cve.get("configurations", []):
        for node in cfg["nodes"]:
            for m in node["cpeMatch"]:
                parts = m["criteria"].split(":")
                if not m.get("vulnerable") or parts[4] != product:
                    continue
                r = {k: m[k] for k in ("versionStartIncluding", "versionStartExcluding",
                                       "versionEndIncluding", "versionEndExcluding") if k in m}
                if not r and parts[5] not in ("*", "-"):
                    r = {"version": parts[5] + ("" if parts[6] in ("*", "-") else parts[6])}
                if r and r not in out:
                    out.append(r)
    return out


def fetch(cve_id):
    with urllib.request.urlopen(API + cve_id, timeout=60) as resp:
        return json.load(resp)["vulnerabilities"][0]["cve"]


def main():
    entries = []
    for i, (cve_id, (package, product)) in enumerate(CVES.items()):
        if i:
            time.sleep(6.5)  # unauthenticated limit: 5 requests per 30 s
        cve = fetch(cve_id)
        score, severity, vector = _score(cve.get("metrics", {}))
        cwes = sorted({d["value"] for w in cve.get("weaknesses", []) for d in w["description"]
                       if d["value"].startswith("CWE-")})
        desc = next(d["value"] for d in cve["descriptions"] if d["lang"] == "en")
        ranges = _ranges(cve, product)
        if not ranges:
            # NVD hasn't analysed it yet; left out rather than guessed
            print(cve_id, "skipped: no vulnerable CPE range for", product, flush=True)
            continue
        entries.append({
            "id": cve_id, "package": package, "affected": ranges, "cvss": score, "severity": severity,
            "vector": vector, "cwe": cwes, "published": cve["published"][:10], "text": desc,
            "source_url": f"https://nvd.nist.gov/vuln/detail/{cve_id}",
        })
        print(cve_id, package, ranges, score, severity, cwes, flush=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"source": f"NVD API 2.0, fetched {date.today().isoformat()}", "cves": entries},
                  f, indent=1, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
