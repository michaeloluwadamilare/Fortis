"""Run an eval dataset against the Fortis headless API and score the results.

Start the server first:  .venv\\Scripts\\python.exe -m server.app --port 8757
Then:                    .venv\\Scripts\\python.exe -m eval.run_eval --label baseline

Each fixture gets a fresh engagement, so runs don't share state. Results go to
eval/results/<timestamp>_<label>/ (results.json, summary.csv, summary.md).

After editing the dataset's ground truth, re-score a saved run without the model:
    .venv\\Scripts\\python.exe -m eval.run_eval --rescore eval/results/<run>
"""

import argparse
import csv
import glob
import hashlib
import json
import os
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone

import httpx

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from eval import scoring  # noqa: E402

TIMEOUT = httpx.Timeout(1800.0, connect=10.0)


def _git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def _expected_issues(case, issue_sets):
    issues = list(case.get("expected_issues") or [])
    for name in case.get("expected_issue_sets") or []:
        issues.extend(issue_sets[name])
    return issues


def _create_engagement(client, fixture, run_id):
    r = client.post("/engagements", json={"client_name": "Eval", "engagement_name": f"{fixture} {run_id}"})
    r.raise_for_status()
    return r.json()["id"]


def _upload(client, engagement_id, path):
    with open(os.path.join(ROOT, path), "rb") as f:
        r = client.post(
            "/upload",
            data={"engagement_id": engagement_id},
            files={"file": (os.path.basename(path), f.read())},
        )
    r.raise_for_status()
    return r.json()


def _report_findings(engagement_id, since):
    """Findings from the raw-output log the report run wrote (Issue 5)."""
    from core.analysis import _parse_json_response
    from core.config import settings
    from core.reports.schema import SecurityReport

    paths = [
        p for p in glob.glob(os.path.join(settings.report_dir, "raw", f"{engagement_id}_*.json"))
        if os.path.getmtime(p) >= since
    ]
    if not paths:
        return None, None, None
    path = max(paths, key=os.path.getmtime)
    with open(path, encoding="utf-8") as f:
        log = json.load(f)
    grounding = next((c["changes"] for c in log.get("calls", []) if c.get("stage") == "grounding"), None)
    for call in reversed(log.get("calls", [])):
        try:
            data = _parse_json_response(call.get("raw") or "")
        except Exception:
            continue
        if isinstance(data, dict) and "findings" in data:
            try:
                return [f.model_dump() for f in SecurityReport.model_validate(data).findings], path, grounding
            except Exception:
                return data["findings"], path, grounding
    return None, path, grounding


def run_chat(client, case, engagement_id, retrieve, corpus_ids, issues):
    payload = {"engagement_id": engagement_id, "message": case["question"], "role": case.get("role")}
    t0 = time.perf_counter()
    r = client.post("/chat", json=payload)
    latency = time.perf_counter() - t0
    if r.status_code != 200:
        return {"error": f"HTTP {r.status_code}: {r.text[:300]}", "latency_s": latency}
    answer = r.json().get("reply", "")

    context = retrieve(engagement_id, case["question"], role=case.get("role")) if retrieve else None
    retrieved = scoring.parse_retrieved(context) if context is not None else None
    return {
        "answer": answer,
        "latency_s": round(latency, 2),
        "answer_chars": len(answer),
        "looks_truncated": scoring.looks_truncated(answer),
        "retrieved_context": context,
        "retrieved": retrieved,
        "precision_at_k": scoring.precision_at_k(retrieved["framework_hits"], case.get("expected_frameworks")) if retrieved else None,
        "citations": scoring.citation_report(answer, context, corpus_ids),
        "issues": scoring.issue_recall(answer, issues),
        "cwe_owasp": scoring.cwe_owasp_pairs(answer),
        **({"cves": scoring.cve_report(answer, case["expected_cves"])} if case.get("expected_cves") else {}),
    }


def run_report(client, case, engagement_id, corpus_ids, issues):
    since = time.time() - 1
    t0 = time.perf_counter()
    r = client.post("/report/generate", json={"engagement_id": engagement_id, "format": case.get("format", "pdf")})
    latency = time.perf_counter() - t0
    if r.status_code != 200:
        return {"error": f"HTTP {r.status_code}: {r.text[:300]}", "latency_s": round(latency, 2)}
    meta = r.json()
    findings, raw_path, grounding = _report_findings(engagement_id, since)
    if findings is None:
        return {"error": "report generated but findings could not be read from the raw log", "latency_s": round(latency, 2), "report": meta}
    return {
        "latency_s": round(latency, 2),
        "report": meta,
        "raw_log": raw_path,
        "findings": findings,
        "findings_count": len(findings),
        "severity": scoring.severity_spread(findings),
        "mappings": scoring.mapping_validity(findings, corpus_ids),
        "mapping_fit": scoring.mapping_fit(findings, issues),
        "severity_fit": scoring.severity_fit(findings, issues),
        **({"grounding": grounding,
            "mappings_final": scoring.mapping_validity(scoring.apply_grounding(findings, grounding), corpus_ids),
            "mapping_fit_final": scoring.mapping_fit(scoring.apply_grounding(findings, grounding), issues)}
           if grounding is not None else {}),
        "issues": scoring.issue_recall(_findings_text(findings), issues),
    }


def _findings_text(findings):
    return "\n".join(
        " ".join(str(f.get(k) or "") for k in ("title", "description", "evidence", "remediation")) for f in findings
    )


def _mean(values):
    values = [v for v in values if v is not None]
    return round(statistics.mean(values), 3) if values else None


def summarise(results):
    rows = []
    for case_id in dict.fromkeys(r["case_id"] for r in results):
        runs = [r for r in results if r["case_id"] == case_id and "error" not in r["result"]]
        errors = [r for r in results if r["case_id"] == case_id and "error" in r["result"]]
        first = next(r for r in results if r["case_id"] == case_id)
        res = [r["result"] for r in runs]
        rows.append({
            "case_id": case_id,
            "type": first["type"],
            "runs": len(runs),
            "errors": len(errors),
            "latency_s": _mean([x["latency_s"] for x in res]),
            "issue_recall": _mean([x["issues"]["recall"] for x in res]),
            "issue_recall_core": _mean([x["issues"].get("recall_core") for x in res]),
            "precision_at_k": _mean([x.get("precision_at_k") for x in res]),
            "citations": _mean([x["citations"]["count"] for x in res if "citations" in x]),
            "citations_in_context": _mean([x["citations"]["in_context_rate"] for x in res if "citations" in x]),
            "citations_not_in_corpus": _mean([len(x["citations"]["not_in_corpus"]) for x in res if "citations" in x]),
            "truncated": sum(1 for x in res if x.get("looks_truncated")),
            "findings": _mean([x.get("findings_count") for x in res]),
            "mapping_valid": _mean([x["mappings"]["valid_rate"] for x in res if "mappings" in x]),
            "mapping_valid_final": _mean([x["mappings_final"]["valid_rate"] for x in res if "mappings_final" in x]),
            "mapping_fit": _mean([x["mapping_fit"]["fit_rate"] for x in res if "mapping_fit" in x]),
            "mapping_fit_final": _mean([x["mapping_fit_final"]["fit_rate"] for x in res if "mapping_fit_final" in x]),
            "cwe_owasp_consistent": _mean([x["cwe_owasp"]["consistent_rate"] for x in res if "cwe_owasp" in x]),
            "severity_fit": _mean([x["severity_fit"]["fit_rate"] for x in res if "severity_fit" in x]),
            "cve_recall": _mean([x["cves"]["recall"] for x in res if "cves" in x]),
            "cve_wrong": _mean([len(x["cves"]["wrong"]) for x in res if "cves" in x]),
        })
    return rows


def _fmt(v):
    if v is None:
        return "–"
    return f"{v:.2f}" if isinstance(v, float) else str(v)


def _read_manual(out_dir):
    """Manual scores already typed into summary.csv, so a re-score keeps them."""
    path = os.path.join(out_dir, "summary.csv")
    if not os.path.exists(path):
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {r["case_id"]: {k: r.get(k, "") for k in ("manual_correctness_0_2", "manual_notes")} for r in csv.DictReader(f)}


def rescore(run_dir, dataset_path):
    with open(os.path.join(run_dir, "results.json"), encoding="utf-8") as f:
        saved = json.load(f)
    with open(dataset_path, encoding="utf-8") as f:
        dataset = json.load(f)
    with open(dataset_path, "rb") as f:
        dataset_hash = hashlib.sha256(f.read()).hexdigest()[:12]
    cases = {c["id"]: c for c in dataset["cases"]}
    for r in saved["results"]:
        res = r["result"]
        if "error" in res:
            continue
        issues = _expected_issues(cases[r["case_id"]], dataset["issue_sets"])
        text = res["answer"] if r["type"] == "chat" else _findings_text(res["findings"])
        res["issues"] = scoring.issue_recall(text, issues)
        if r["type"] == "chat":
            res["cwe_owasp"] = scoring.cwe_owasp_pairs(text)
        else:
            res["mapping_fit"] = scoring.mapping_fit(res["findings"], issues)
            if res.get("grounding") is not None:
                res["mapping_fit_final"] = scoring.mapping_fit(scoring.apply_grounding(res["findings"], res["grounding"]), issues)
    meta = saved["meta"]
    meta["rescored"] = f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} with {dataset['name']} ({dataset_hash})"
    write_outputs(run_dir, meta, saved["results"], summarise(saved["results"]))
    print(f"Re-scored: {run_dir}")


def write_outputs(out_dir, meta, results, rows):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "results.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "results": results}, f, indent=2, ensure_ascii=False)

    with open(os.path.join(out_dir, "summary.csv"), "w", newline="", encoding="utf-8") as f:
        manual = _read_manual(out_dir)
        fields = list(rows[0].keys()) + ["manual_correctness_0_2", "manual_notes"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for row in rows:
            w.writerow({**row, **manual.get(row["case_id"], {"manual_correctness_0_2": "", "manual_notes": ""})})

    cols = ["case_id", "type", "runs", "errors", "latency_s", "issue_recall", "issue_recall_core", "precision_at_k",
            "citations", "citations_in_context", "citations_not_in_corpus", "truncated", "findings", "mapping_valid", "mapping_valid_final",
            "mapping_fit", "mapping_fit_final", "cwe_owasp_consistent", "severity_fit", "cve_recall", "cve_wrong"]
    lines = [
        f"# Eval run: {meta['label']}",
        "",
        "| Item | Value |",
        "|---|---|",
        *[f"| {k} | {v} |" for k, v in meta.items() if k != "cases"],
        "",
        "| " + " | ".join(cols) + " |",
        "|" + "---|" * len(cols),
        *["| " + " | ".join(_fmt(r[c]) for c in cols) + " |" for r in rows],
        "",
        f"Mean issue recall: {_fmt(_mean([r['issue_recall'] for r in rows]))} "
        f"(core: {_fmt(_mean([r['issue_recall_core'] for r in rows]))}) · "
        f"mean precision@k: {_fmt(_mean([r['precision_at_k'] for r in rows]))} · "
        f"mean citations in context: {_fmt(_mean([r['citations_in_context'] for r in rows]))} · "
        f"mean report mapping validity: {_fmt(_mean([r['mapping_valid'] for r in rows]))} "
        f"(after grounding: {_fmt(_mean([r['mapping_valid_final'] for r in rows]))}) · "
        f"OWASP mapping fit: {_fmt(_mean([r['mapping_fit'] for r in rows]))} "
        f"(after grounding: {_fmt(_mean([r['mapping_fit_final'] for r in rows]))}) · "
        f"chat CWE-OWASP pairs consistent: {_fmt(_mean([r['cwe_owasp_consistent'] for r in rows]))}",
        "",
        "Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand "
        "(summary.csv has columns for that). `truncated` is a heuristic.",
    ]
    with open(os.path.join(out_dir, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", default="http://127.0.0.1:8757")
    ap.add_argument("--dataset", default=os.path.join(ROOT, "eval", "datasets", "lab_v1.json"))
    ap.add_argument("--label", help="e.g. baseline, enh1-framework-retrieval")
    ap.add_argument("--rescore", metavar="RUN_DIR", help="re-score a saved run's answers with the current dataset")
    ap.add_argument("--cases", help="comma-separated case ids (default: all)")
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--skip-reports", action="store_true")
    ap.add_argument("--no-retrieval", action="store_true", help="don't reproduce retrieval in-process")
    ap.add_argument("--keep-engagements", action="store_true")
    ap.add_argument("--out", default=os.path.join(ROOT, "eval", "results"))
    args = ap.parse_args()
    if args.rescore:
        return rescore(args.rescore, args.dataset)
    if not args.label:
        ap.error("--label is required")

    with open(args.dataset, encoding="utf-8") as f:
        dataset = json.load(f)
    cases = dataset["cases"]
    if args.cases:
        wanted = set(args.cases.split(","))
        cases = [c for c in cases if c["id"] in wanted]
    if args.skip_reports:
        cases = [c for c in cases if c["type"] != "report"]
    if not cases:
        sys.exit("No cases selected.")

    client = httpx.Client(base_url=args.base_url, timeout=TIMEOUT)
    try:
        status = client.get("/api/model/status").json()
    except httpx.HTTPError as e:
        sys.exit(f"Server not reachable at {args.base_url} ({e}). Start it with: python -m server.app --port 8757")
    if not status.get("active_model"):
        sys.exit("No model selected on the server. Pick one in the app (⚙ Model) first.")

    from core.config import settings
    retrieve = None
    if not args.no_retrieval:
        from core import rag
        retrieve = rag.build_context_block
    corpus_ids = scoring.load_corpus_ids()

    run_id = datetime.now().strftime("%Y%m%d-%H%M")
    with open(args.dataset, "rb") as f:
        dataset_hash = hashlib.sha256(f.read()).hexdigest()[:12]
    meta = {
        "label": args.label,
        "run_id": run_id,
        "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": os.path.basename(str(status["active_model"].get("path") if isinstance(status["active_model"], dict) else status["active_model"])),
        "rag_level": settings.rag_level,
        "dataset": f"{dataset['name']} ({dataset_hash})",
        "repeats": args.repeats,
        "git_commit": _git("rev-parse", "--short", "HEAD") + (" (dirty)" if _git("status", "--porcelain", "--untracked-files=no") else ""),
        "hardware": {k: v for k, v in status.get("hardware", {}).items() if k in ("vram_gb", "ram_gb", "backend_wheel")},
    }
    print(f"Run {run_id} [{args.label}]: model={meta['model']} rag_level={meta['rag_level']} cases={len(cases)} repeats={args.repeats}")

    engagements = {}
    for fixture in dict.fromkeys(c["fixture"] for c in cases):
        eid = _create_engagement(client, fixture, run_id)
        for path in dataset["fixtures"][fixture]:
            info = _upload(client, eid, path)
            print(f"  {fixture}: {info['filename']} -> {info['chunks_indexed']} chunks")
        engagements[fixture] = eid

    # Warm-up so the first timed case doesn't include model loading.
    t0 = time.perf_counter()
    client.post("/chat", json={"engagement_id": next(iter(engagements.values())), "message": "Reply with OK."})
    meta["warmup_s"] = round(time.perf_counter() - t0, 1)

    results = []
    for case in cases:
        issues = _expected_issues(case, dataset["issue_sets"])
        for rep in range(1, args.repeats + 1):
            eid = engagements[case["fixture"]]
            if case["type"] == "report":
                result = run_report(client, case, eid, corpus_ids, issues)
            else:
                result = run_chat(client, case, eid, retrieve, corpus_ids, issues)
            results.append({"case_id": case["id"], "type": case["type"], "repeat": rep, "result": result})
            if "error" in result:
                print(f"  {case['id']} #{rep}: ERROR {result['error']}")
            else:
                print(f"  {case['id']} #{rep}: {result['latency_s']}s recall={_fmt(result['issues']['recall'])}")

    if not args.keep_engagements:
        for eid in engagements.values():
            client.delete(f"/engagements/{eid}")

    meta["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    rows = summarise(results)
    out_dir = os.path.join(args.out, f"{run_id}_{args.label}")
    write_outputs(out_dir, meta, results, rows)
    print(f"Results: {out_dir}")


if __name__ == "__main__":
    main()
