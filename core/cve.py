"""Known CVEs for component versions named in documents, from the bundled NVD snapshot."""
import json
import os
import re
from functools import lru_cache
from typing import Dict, List, Optional, Tuple

_SNAPSHOT = os.path.join(os.path.dirname(__file__), "frameworks", "nvd_cves.json")
HEADER = "=== Known CVEs for component versions in these documents (NVD snapshot) ==="
_VERSION = r"v?(\d+(?:\.\d+)+[a-z]{0,2})\b"


@lru_cache(maxsize=1)
def snapshot() -> Dict:
    with open(_SNAPSHOT, encoding="utf-8") as f:
        return json.load(f)


def _key(version: str) -> Tuple:
    """'1.1.1k' -> ((1, 1, 1), (1, 'k')); letter suffixes order as OpenSSL's do (z < za)."""
    m = re.fullmatch(r"(\d+(?:\.\d+)*)([a-z]*)", version.lower())
    if not m:
        return ((), (0, version))
    nums = tuple(int(n) for n in m.group(1).split("."))
    return (nums + (0,) * (4 - len(nums)), (len(m.group(2)), m.group(2)))


def matching_range(version: str, ranges: List[Dict]) -> Optional[Dict]:
    """The NVD range that contains the version, or None."""
    v = _key(version)
    for r in ranges:
        if "version" in r:
            if v == _key(r["version"]):
                return r
            continue
        if "versionStartIncluding" in r and v < _key(r["versionStartIncluding"]):
            continue
        if "versionStartExcluding" in r and v <= _key(r["versionStartExcluding"]):
            continue
        if "versionEndIncluding" in r and v > _key(r["versionEndIncluding"]):
            continue
        if "versionEndExcluding" in r and v >= _key(r["versionEndExcluding"]):
            continue
        return r
    return None


def affected(version: str, ranges: List[Dict]) -> bool:
    return matching_range(version, ranges) is not None


def components(text: str) -> Dict[str, str]:
    """Snapshot packages named with a version: 'werkzeug==2.2.2', 'nginx/1.18.0', 'OpenSSL 1.1.1k'."""
    found = {}
    for package in sorted({c["package"] for c in snapshot()["cves"]}):
        m = re.search(rf"(?<![\w-]){re.escape(package)}\s*(?:==|/|:|\s)\s*{_VERSION}", text or "", re.I)
        if m:
            found[package] = m.group(1)
    return found


def known_cves(texts: List[str]) -> List[Tuple[Dict, str]]:
    """(CVE entry, version found) for every snapshot CVE that affects a version in the texts."""
    found = {}
    for text in texts:
        for package, version in components(text).items():
            found.setdefault(package, version)
    return [(c, found[c["package"]]) for c in snapshot()["cves"]
            if c["package"] in found and affected(found[c["package"]], c["affected"])]


def summary(text: str, limit: int = 220) -> str:
    """Opening sentences of an NVD description, without the 'X is a ... library.' preamble."""
    sentences = re.split(r"(?<=[.!?])\s+", " ".join(text.split()))
    if len(sentences) > 1 and re.match(r"^\S+ (is|are) an? [^.]{0,80}\.$", sentences[0]):
        sentences = sentences[1:]
    out = ""
    for s in sentences:
        if out and len(out) + len(s) > limit:
            break
        out = f"{out} {s}".strip()
        if len(out) >= limit // 2:
            break
    return out


def format_cve(entry: Dict, version: str) -> str:
    fixed = (matching_range(version, entry["affected"]) or {}).get("versionEndExcluding")
    return (f"[NVD {entry['id']}] {entry['package']} {version} is affected"
            f"{f' (fixed in {fixed})' if fixed else ''}. CVSS {entry['cvss']} {entry['severity']}"
            f"{', ' + ', '.join(entry['cwe']) if entry['cwe'] else ''}. {summary(entry['text'])}")


def format_block(texts: List[str]) -> str:
    matches = known_cves(texts)
    if not matches:
        return ""
    return "\n".join([HEADER, f"Source: {snapshot()['source']}. Only these CVEs are confirmed for these versions."]
                     + [format_cve(c, v) for c, v in matches])
