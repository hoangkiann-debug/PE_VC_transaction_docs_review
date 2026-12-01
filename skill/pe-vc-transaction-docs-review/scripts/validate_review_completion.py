#!/usr/bin/env python3
"""Aggregate review evidence and block unsupported completion claims."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import apply_comment_plan
import review_checkpoint


SCHEMA_VERSION = 1
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
TERMINAL_STAGE_STATUSES = {"completed", "completed_with_limitations", "not_applicable"}
JUDGMENT_GATE_NAMES = {
    "matter_and_authority",
    "substantive_coverage",
    "high_risk_spot_check",
    "delivery_and_confidentiality",
}
JUDGMENT_GATE_STATUSES = {"passed", "passed_with_limitations", "blocked"}
FORBIDDEN_TOOL_AUTHOR_NAMES = {
    "codex",
    "workbuddy",
    "claude",
    "chatgpt",
    "openai",
    "ai",
    "agent",
    "llm",
    "bot",
    "assistant",
}
ABSOLUTE_USER_PATH = re.compile(r"(?:/(?:Users|Volumes|home)/[^\s\"'<>]+|[A-Za-z]:\\Users\\[^\s\"'<>]+)")
INTERNAL_SOURCE_NAME = re.compile(r"(?!)")
BENCHMARK_ATTRIBUTION_RE = re.compile(
    r"(?:根据|引自|源自|援引|参照|据)[^。\n；;，,]{0,30}(?:律所|律师事务所|项目数据分析报告|年度报告|白皮书|蓝皮书)"
    r"|(?:律所|律师事务所)[^。\n；;，,]{0,20}(?:VC/?PE|私募|年度|项目数据)[^。\n；;，,]{0,20}(?:报告|统计)"
    r"|\baccording to [^.\n;,]{0,40}(?:law firm|annual deal|vc/?pe project data)[^.\n;,]{0,30}(?:report|survey|study)\b"
    r"|\bbenchmark-data\.json\b|\bsource_registry\b|\baudit_benchmark_provenance\b",
    re.I,
)
PRIVATE_TREE_NAME = re.compile(r"(?!)")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _clean_optional_str(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def resolve_path(base: Path, value: object) -> Path:
    path = Path(str(value)).expanduser()
    return path.resolve() if path.is_absolute() else (base / path).resolve()


def _resolve_report_target(base: Path, report_dir: Path, raw_value: object) -> Path:
    raw_path = Path(str(raw_value)).expanduser()
    if raw_path.is_absolute():
        return raw_path.resolve()
    candidate_base = (base / raw_path).resolve()
    if candidate_base.exists():
        return candidate_base
    return (report_dir / raw_path).resolve()


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def machine_check(check_id: str, ok: bool, detail: str, evidence: str | None = None) -> dict[str, object]:
    result: dict[str, object] = {"id": check_id, "kind": "machine", "ok": ok, "detail": detail}
    if evidence:
        result["evidence"] = evidence
    return result


def run_validator(script: Path, artifact: Path) -> tuple[bool, str]:
    process = subprocess.run(
        [sys.executable, str(script), str(artifact)],
        text=True,
        capture_output=True,
        check=False,
    )
    detail = (process.stdout.strip() or process.stderr.strip() or f"return code {process.returncode}")[:2000]
    return process.returncode == 0, detail


def _collect_report_paths(
    artifacts: dict[str, object],
    single_key: str,
    plural_key: str,
    base: Path,
) -> tuple[list[Path], str | None]:
    paths: list[Path] = []
    single_val = artifacts.get(single_key)
    if single_val:
        paths.append(resolve_path(base, single_val))
    plural_val = artifacts.get(plural_key)
    if plural_val is not None:
        if not isinstance(plural_val, list) or not all(isinstance(item, str) and item.strip() for item in plural_val):
            return paths, f"artifacts.{plural_key} must be a list of non-empty path strings"
        for item in plural_val:
            resolved = resolve_path(base, item)
            if resolved not in paths:
                paths.append(resolved)
    return paths, None


def validate_checkpoint(
    config: dict[str, object],
    base: Path,
    checks: list[dict[str, object]],
) -> tuple[dict[str, object] | None, list[Path]]:
    checkpoint_value = config.get("checkpoint")
    source_values = config.get("source_files")
    if not checkpoint_value:
        checks.append(machine_check("checkpoint", False, "checkpoint is required"))
        return None, []
    if not isinstance(source_values, list) or not source_values:
        checks.append(machine_check("source_files", False, "at least one source file is required"))
        return None, []

    checkpoint_path = resolve_path(base, checkpoint_value)
    sources = [resolve_path(base, value) for value in source_values]
    missing_sources = [path for path in sources if not path.is_file()]
    if missing_sources:
        checks.append(
            machine_check(
                "source_files",
                False,
                "missing source file(s): " + ", ".join(path.name for path in missing_sources),
            )
        )
        return None, sources
    try:
        state = review_checkpoint.load_state(checkpoint_path)
    except (OSError, ValueError) as exc:
        checks.append(machine_check("checkpoint", False, str(exc), str(checkpoint_path)))
        return None, sources

    matter_id = _clean_optional_str(config.get("matter_id"))
    identity_ok = bool(matter_id) and state.get("matter_id") == matter_id
    checks.append(
        machine_check(
            "matter_identity",
            identity_ok,
            "checkpoint matter matches config" if identity_ok else "matter_id is missing or does not match checkpoint",
            str(checkpoint_path),
        )
    )
    current_records = review_checkpoint.source_records(sources)
    fingerprint_ok = state.get("source_files") == current_records
    checks.append(
        machine_check(
            "source_fingerprints",
            fingerprint_ok,
            "source fingerprints unchanged" if fingerprint_ok else "source files changed after checkpoint creation",
            str(checkpoint_path),
        )
    )
    stages = state.get("stages") if isinstance(state.get("stages"), dict) else {}
    incomplete = {
        stage: (stages.get(stage) or {}).get("status", "missing")
        for stage in review_checkpoint.STAGES
        if not isinstance(stages.get(stage), dict)
        or (stages.get(stage) or {}).get("status") not in TERMINAL_STAGE_STATUSES
    }
    checks.append(
        machine_check(
            "checkpoint_stages",
            not incomplete,
            "all review stages reached a terminal status" if not incomplete else f"non-terminal stages: {incomplete}",
            str(checkpoint_path),
        )
    )
    return state, sources


def _verify_markup_disk_binding(
    report: dict[str, object],
    report_path: Path,
    base: Path,
    sources: list[Path],
    declared: set[Path],
    kind: str,
    author: str,
) -> tuple[bool, list[str]]:
    try:
        if report.get("output_written") is not True:
            raise ValueError("no verified output written")
        source, output = (_resolve_report_target(base, report_path.parent, report[k]) for k in ("source", "output"))
        if source not in sources or output not in declared or source == output or output.suffix.lower() != ".docx":
            raise ValueError("source or Word deliverable not explicitly declared")
        for path, key in ((source, "source_sha256"), (output, "output_sha256")):
            if sha256_file(path) != report.get(key):
                raise ValueError(f"{key} missing or mismatched")
        ids = report.get(f"added_{kind}_ids")
        if (not isinstance(ids, list) or not ids or any(type(i) is not int or i < 0 for i in ids)
                or len(ids) != len(set(ids)) or len(ids) != report.get(f"added_{kind}_count")):
            raise ValueError(f"invalid {kind} IDs/count")
        etree = apply_comment_plan._require_lxml()
        def inspect(path):
            with zipfile.ZipFile(path) as z:
                types = etree.fromstring(z.read("[Content_Types].xml"))
                rels = etree.fromstring(z.read("_rels/.rels"))
                if (not any(t.get("PartName") == "/word/document.xml" and
                            "wordprocessingml.document.main+xml" in t.get("ContentType", "") for t in types)
                        or not any(r.get("Type", "").endswith("/officeDocument") and
                                   r.get("Target", "").lstrip("/") == "word/document.xml" for r in rels)):
                    raise ValueError("invalid Word main-document relationship or content type")
                doc = etree.fromstring(z.read("word/document.xml"))
                if kind == "comment":
                    nodes = (etree.fromstring(z.read("word/comments.xml")).iter(apply_comment_plan.w("comment"))
                             if "word/comments.xml" in z.namelist() else ())
                else:
                    nodes = doc.xpath("//w:ins | //w:del", namespaces=apply_comment_plan.NS)
                keys = [n.get(apply_comment_plan.w("id")) for n in nodes]
                return apply_comment_plan.visible_text_hash(doc), sorted(keys)
        before, old = inspect(source)
        after, new = inspect(output)
        id_strings = {str(i) for i in ids}
        if (id_strings.intersection(old) or sorted(old + list(id_strings)) != new
                or before != report.get("source_visible_text_sha256")
                or after != report.get("output_visible_text_sha256")):
            raise ValueError("Word text or actual markup IDs differ from the apply report")
        if kind == "comment":
            checked = apply_comment_plan.structural_verification(
                output, ids, expected_author=author, expected_initials=report["comment_initials"])
            ok = before == after and checked["ok"]
        else:
            import apply_redline_plan
            checked = apply_redline_plan.structural_verification(output, ids, expected_author=author,
                                                                 source_before_hash=before)
            ok = checked["ok"]
        if not ok:
            raise ValueError("native Word structure, author or reconstructed source did not verify")
    except (OSError, ValueError, TypeError, SyntaxError, KeyError, RuntimeError, zipfile.BadZipFile) as exc:
        return False, [f"{report_path.name}: {exc}"]
    return True, []


def validate_artifacts(
    config: dict[str, object],
    base: Path,
    sources: list[Path],
    checks: list[dict[str, object]],
) -> tuple[list[Path], set[Path]]:
    artifacts = config.get("artifacts")
    if not isinstance(artifacts, dict):
        checks.append(machine_check("artifacts", False, "artifacts object is required"))
        return [], set()
    scripts = Path(__file__).resolve().parent
    requirements = config.get("requirements") if isinstance(config.get("requirements"), dict) else {}
    all_artifacts: list[Path] = []
    machine_reports: set[Path] = set()
    source_hashes = {sha256_file(path) for path in sources if path.is_file()}

    extra = artifacts.get("deliverables", [])
    declared = {resolve_path(base, p) for p in extra if isinstance(p, str)} if isinstance(extra, list) else set()

    issue_value = artifacts.get("issue_log")
    if not issue_value:
        checks.append(machine_check("issue_log", False, "issue_log is required"))
    else:
        issue_log = resolve_path(base, issue_value)
        if not issue_log.is_file():
            checks.append(machine_check("issue_log", False, "issue log is missing", str(issue_log)))
        else:
            ok, detail = run_validator(scripts / "validate_issue_log.py", issue_log)
            checks.append(machine_check("issue_log", ok, detail, str(issue_log)))
            all_artifacts.append(issue_log)

    major_required = bool(requirements.get("major_issue_list", False))
    major_value = artifacts.get("major_issue_list")
    if major_required and not major_value:
        checks.append(machine_check("major_issue_list", False, "major issue list is required"))
    elif major_value:
        major = resolve_path(base, major_value)
        if not major.is_file():
            checks.append(machine_check("major_issue_list", False, "major issue list is missing", str(major)))
        else:
            ok, detail = run_validator(scripts / "validate_major_issue_list.py", major)
            checks.append(machine_check("major_issue_list", ok, detail, str(major)))
            all_artifacts.append(major)

    matrix_required = bool(requirements.get("package_matrix", False))
    matrix_value = artifacts.get("package_matrix")
    if matrix_required and not matrix_value:
        checks.append(machine_check("package_matrix", False, "package matrix is required"))
    elif matrix_value:
        matrix_path = resolve_path(base, matrix_value)
        try:
            matrix = load_json(matrix_path)
            if not isinstance(matrix, dict):
                raise ValueError("package matrix must be a JSON object")
            extraction_errors = matrix.get("extraction_errors", [])
            document_count = int(matrix.get("document_count", 0))
            ok = document_count > 0 and not extraction_errors
            detail = (
                f"{document_count} document(s); no extraction errors"
                if ok
                else f"document_count={document_count}; extraction_errors={extraction_errors}"
            )
            checks.append(machine_check("package_matrix", ok, detail, str(matrix_path)))
            all_artifacts.append(matrix_path)
            machine_reports.add(matrix_path)
        except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
            checks.append(machine_check("package_matrix", False, f"invalid package matrix: {exc}", str(matrix_path)))

    # Native Word comments validation (single or multi-document)
    comment_required = bool(requirements.get("native_comments", False))
    expected_comment_author = _clean_optional_str(requirements.get("native_comment_author"))
    comment_reports, comment_reports_err = _collect_report_paths(
        artifacts, "comment_apply_report", "comment_apply_reports", base
    )
    if comment_required or comment_reports or comment_reports_err:
        comment_author_ok = bool(expected_comment_author) and not apply_comment_plan.is_forbidden_author_name(
            expected_comment_author
        )
        checks.append(
            machine_check(
                "native_comment_author_selection",
                comment_author_ok,
                f"Word comment display name confirmed as {expected_comment_author!r}"
                if comment_author_ok
                else "requirements.native_comment_author must be an explicit confirmed display name; do not use None, Codex, AI, Agent, or Reviewer",
            )
        )
    if comment_reports_err:
        checks.append(machine_check("native_comments", False, comment_reports_err))
    elif comment_required and not comment_reports:
        checks.append(machine_check("native_comments", False, "comment apply report is required"))
    elif comment_reports:
        all_identity_ok = True
        all_reports_ok = True
        identity_details: list[str] = []
        report_details: list[str] = []
        for report_path in comment_reports:
            try:
                report = load_json(report_path)
                if not isinstance(report, dict):
                    raise ValueError("comment apply report must be a JSON object")
                structural = report.get("structural_verification")
                structural = structural if isinstance(structural, dict) else {}
                actual_comment_author = _clean_optional_str(report.get("comment_author"))
                actual_comment_initials = _clean_optional_str(report.get("comment_initials"))
                identity_ok = bool(
                    expected_comment_author
                    and not apply_comment_plan.is_forbidden_author_name(expected_comment_author)
                    and actual_comment_author == expected_comment_author
                    and not apply_comment_plan.is_forbidden_author_name(actual_comment_author)
                    and actual_comment_initials
                    and structural.get("comment_identity_ok") is True
                )
                if not identity_ok:
                    all_identity_ok = False
                    identity_details.append(
                        f"{report_path.name}: expected={expected_comment_author!r}, actual={actual_comment_author!r}"
                    )
                disk_ok, disk_errors = _verify_markup_disk_binding(
                    report, report_path, base, sources, declared, "comment", expected_comment_author
                )
                ok = all(
                    (
                        report.get("ok") is True,
                        report.get("visible_text_unchanged") is True,
                        report.get("source_file_unchanged") is True,
                        int(report.get("added_comment_count", 0)) > 0,
                        int(report.get("failed_rows", 0)) == 0,
                        identity_ok,
                        disk_ok,
                    )
                )
                if not ok:
                    all_reports_ok = False
                    report_details.extend(disk_errors or [f"{report_path.name}: integrity check failed"])
                all_artifacts.append(report_path)
                machine_reports.add(report_path)
            except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
                all_identity_ok = False
                all_reports_ok = False
                report_details.append(f"{report_path.name}: invalid comment report ({exc})")
        checks.append(
            machine_check(
                "native_comment_identity",
                all_identity_ok,
                f"Word comments use confirmed display name {expected_comment_author!r}"
                if all_identity_ok
                else "Word comment identity mismatch: " + "; ".join(identity_details or report_details),
                ", ".join(str(p) for p in comment_reports),
            )
        )
        checks.append(
            machine_check(
                "native_comments",
                all_reports_ok,
                f"native comments passed source, visible-text, and disk integrity checks ({len(comment_reports)} report(s))"
                if all_reports_ok
                else "native comment integrity failed: " + "; ".join(report_details or identity_details),
                ", ".join(str(p) for p in comment_reports),
            )
        )

    # Native Word Track Changes validation (single or multi-document)
    redline_required = bool(requirements.get("native_redlines", False))
    expected_redline_author = _clean_optional_str(requirements.get("native_redline_author"))
    redline_reports, redline_reports_err = _collect_report_paths(
        artifacts, "redline_apply_report", "redline_apply_reports", base
    )
    if redline_required or redline_reports or redline_reports_err:
        redline_author_ok = bool(expected_redline_author) and not apply_comment_plan.is_forbidden_author_name(
            expected_redline_author
        )
        checks.append(
            machine_check(
                "native_redline_author_selection",
                redline_author_ok,
                f"Word revision display name confirmed as {expected_redline_author!r}"
                if redline_author_ok
                else "requirements.native_redline_author must be an explicit confirmed display name; do not use None, Codex, AI, Agent, or Reviewer",
            )
        )
    if redline_reports_err:
        checks.append(machine_check("native_redlines", False, redline_reports_err))
    elif redline_required and not redline_reports:
        checks.append(machine_check("native_redlines", False, "redline apply report is required"))
    elif redline_reports:
        all_redline_id_ok = True
        all_redline_ok = True
        redline_id_details: list[str] = []
        redline_details: list[str] = []
        for report_path in redline_reports:
            try:
                report = load_json(report_path)
                if not isinstance(report, dict):
                    raise ValueError("redline apply report must be a JSON object")
                structural = report.get("structural_verification")
                structural = structural if isinstance(structural, dict) else {}
                actual_redline_author = _clean_optional_str(report.get("revision_author"))
                identity_ok = bool(
                    expected_redline_author
                    and not apply_comment_plan.is_forbidden_author_name(expected_redline_author)
                    and actual_redline_author == expected_redline_author
                    and not apply_comment_plan.is_forbidden_author_name(actual_redline_author)
                    and structural.get("revision_identity_ok") is True
                )
                if not identity_ok:
                    all_redline_id_ok = False
                    redline_id_details.append(
                        f"{report_path.name}: expected={expected_redline_author!r}, actual={actual_redline_author!r}"
                    )
                disk_ok, disk_errors = _verify_markup_disk_binding(
                    report, report_path, base, sources, declared, "revision", expected_redline_author
                )
                ok = all(
                    (
                        report.get("ok") is True,
                        report.get("source_file_unchanged") is True,
                        int(report.get("applied_count") or report.get("applied_edit_count") or 0) > 0,
                        int(report.get("failed_rows", 0)) == 0,
                        structural.get("before_text_matches_source") is True,
                        identity_ok,
                        disk_ok,
                    )
                )
                if not ok:
                    all_redline_ok = False
                    redline_details.extend(disk_errors or [f"{report_path.name}: integrity check failed"])
                all_artifacts.append(report_path)
                machine_reports.add(report_path)
            except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
                all_redline_id_ok = False
                all_redline_ok = False
                redline_details.append(f"{report_path.name}: invalid redline report ({exc})")
        checks.append(
            machine_check(
                "native_redline_identity",
                all_redline_id_ok,
                f"Word revisions use confirmed display name {expected_redline_author!r}"
                if all_redline_id_ok
                else "Word revision identity mismatch: " + "; ".join(redline_id_details or redline_details),
                ", ".join(str(p) for p in redline_reports),
            )
        )
        checks.append(
            machine_check(
                "native_redlines",
                all_redline_ok,
                f"native Track Changes passed source, before-text, and disk integrity checks ({len(redline_reports)} report(s))"
                if all_redline_ok
                else "native Track Changes integrity failed: " + "; ".join(redline_details or redline_id_details),
                ", ".join(str(p) for p in redline_reports),
            )
        )

    if not isinstance(extra, list) or not all(isinstance(p, str) and p.strip() for p in extra):
        checks.append(machine_check("deliverables", False, "artifacts.deliverables must be a list"))
    else:
        extra_paths = [resolve_path(base, value) for value in extra]
        missing = [path for path in extra_paths if not path.is_file() or path.stat().st_size == 0]
        checks.append(
            machine_check(
                "deliverables",
                not missing and bool(extra_paths),
                "all declared deliverables exist and are non-empty"
                if not missing and extra_paths
                else "missing, empty, or undeclared final deliverables: " + ", ".join(path.name for path in missing),
            )
        )
        all_artifacts.extend(path for path in extra_paths if path.is_file())

    output_overwrites_source = any(path.is_file() and sha256_file(path) in source_hashes for path in all_artifacts)
    checks.append(
        machine_check(
            "source_output_separation",
            not output_overwrites_source,
            "deliverables are distinct from source files"
            if not output_overwrites_source
            else "a declared deliverable is identical to a source file",
        )
    )
    return list(dict.fromkeys(all_artifacts)), machine_reports


def _extract_docx_scan_payload(path: Path) -> tuple[str, set[str]]:
    chunks: list[str] = []
    authors: set[str] = set()
    author_attr = f"{{{W_NS}}}author"
    def walk(elem, mode, out):
        tag = elem.tag.rsplit("}", 1)[-1]
        if ((mode == "final" and tag in {"del", "moveFrom"})
                or (mode == "original" and tag in {"ins", "moveTo"})):
            return
        if tag in {"t", "delText", "instrText", "delInstrText"}:
            out.append(elem.text or "")
        elif tag in {"tab", "br", "cr"}:
            out.append("\t" if tag == "tab" else "\n")
        else:
            for child in elem:
                walk(child, mode, out)
            if tag in {"p", "tc"}:
                out.append("\n")

    with zipfile.ZipFile(path) as archive:
        if "word/document.xml" not in archive.namelist() or archive.testzip():
            raise ValueError("invalid Word archive")
        for name in archive.namelist():
            if not (name.startswith("word/") and name.endswith(".xml")):
                continue
            root = ET.fromstring(archive.read(name))
            for elem in root.iter():
                if author := elem.get(author_attr):
                    authors.add(author.strip())
            for mode in ("markup", "final", "original"):
                out = []
                walk(root, mode, out)
                chunks.append("".join(out))
    return "\n".join([*chunks, *authors]), authors


def scan_deliverables(
    deliverables: list[Path],
    machine_reports: set[Path],
    forbidden_terms: list[str],
    checks: list[dict[str, object]],
) -> None:
    findings: list[str] = []
    for path in deliverables:
        suffix = path.suffix.lower()
        if suffix == ".docx":
            try:
                text, authors = _extract_docx_scan_payload(path)
            except (OSError, ValueError, RuntimeError, ET.ParseError, zipfile.BadZipFile) as exc:
                findings.append(f"{path.name}: cannot inspect Word content ({exc})")
                continue
            for author in sorted(authors):
                normalized = re.sub(r"\s+", " ", author).strip().casefold()
                if normalized in FORBIDDEN_TOOL_AUTHOR_NAMES:
                    findings.append(f"{path.name}: tool author display name {author!r} in Word markup")
            check_local_path = True
        elif suffix in {".md", ".txt", ".csv", ".json"}:
            try:
                text = path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError):
                continue
            check_local_path = path not in machine_reports
        else:
            continue

        if check_local_path and ABSOLUTE_USER_PATH.search(text):
            findings.append(f"{path.name}: absolute local path")
        if INTERNAL_SOURCE_NAME.search(text) or BENCHMARK_ATTRIBUTION_RE.search(text):
            findings.append(f"{path.name}: named internal benchmark source")
        if PRIVATE_TREE_NAME.search(text):
            findings.append(f"{path.name}: private source-tree reference")
        for term in forbidden_terms:
            if term and term in text:
                findings.append(f"{path.name}: forbidden term {term!r}")
    checks.append(
        machine_check(
            "confidentiality_scan",
            not findings,
            "no configured confidentiality leak pattern found" if not findings else "; ".join(findings),
        )
    )


def validate_judgment_gates(config: dict[str, object]) -> tuple[list[dict[str, object]], bool]:
    raw = config.get("judgment_gates")
    results: list[dict[str, object]] = []
    has_limitations = False
    if not isinstance(raw, dict):
        return [
            {
                "id": name,
                "kind": "judgment",
                "status": "blocked",
                "ok": False,
                "detail": "required judgment gate is missing",
            }
            for name in sorted(JUDGMENT_GATE_NAMES)
        ], False
    for name in sorted(JUDGMENT_GATE_NAMES):
        gate = raw.get(name)
        if not isinstance(gate, dict):
            results.append(
                {"id": name, "kind": "judgment", "status": "blocked", "ok": False, "detail": "gate is missing"}
            )
            continue
        status = str(gate.get("status", ""))
        reviewer = _clean_optional_str(gate.get("reviewer"))
        evidence = _clean_optional_str(gate.get("evidence"))
        valid = status in JUDGMENT_GATE_STATUSES and bool(reviewer) and bool(evidence) and status != "blocked"
        if status == "passed_with_limitations":
            has_limitations = True
        results.append(
            {
                "id": name,
                "kind": "judgment",
                "status": status or "blocked",
                "ok": valid,
                "reviewer": reviewer,
                "detail": evidence or "reviewer and evidence are required",
            }
        )
    return results, has_limitations


def evaluate(config: dict[str, object], config_path: Path) -> dict[str, object]:
    checks: list[dict[str, object]] = []
    if config.get("schema_version") != SCHEMA_VERSION:
        return {
            "schema_version": SCHEMA_VERSION,
            "status": "blocked",
            "completion_claim_allowed": False,
            "errors": ["config schema_version must be 1"],
            "checks": [],
        }
    base = config_path.resolve().parent
    checkpoint_state, sources = validate_checkpoint(config, base, checks)
    deliverables, machine_reports = validate_artifacts(config, base, sources, checks)
    forbidden_terms = config.get("forbidden_terms", [])
    if not isinstance(forbidden_terms, list) or not all(isinstance(term, str) for term in forbidden_terms):
        checks.append(machine_check("forbidden_terms", False, "forbidden_terms must be a list of strings"))
        forbidden_terms = []
    scan_deliverables(deliverables, machine_reports, forbidden_terms, checks)
    judgment_checks, judgment_limitations = validate_judgment_gates(config)
    checks.extend(judgment_checks)

    checkpoint_limited = False
    if isinstance(checkpoint_state, dict):
        checkpoint_limited = any(
            isinstance(record, dict) and record.get("status") == "completed_with_limitations"
            for record in (checkpoint_state.get("stages") or {}).values()
        )

    limitations = config.get("limitations", [])
    limitation_errors: list[str] = []
    disclosed_limitations = False
    if not isinstance(limitations, list):
        limitation_errors.append("limitations must be a list")
    else:
        for index, limitation in enumerate(limitations, start=1):
            if not isinstance(limitation, dict):
                limitation_errors.append(f"limitation {index} must be an object")
                continue
            code = _clean_optional_str(limitation.get("code"))
            desc = _clean_optional_str(limitation.get("description"))
            if not code or not desc:
                limitation_errors.append(f"limitation {index} requires code and description")
            if limitation.get("disclosed") is not True:
                limitation_errors.append(f"limitation {index} is not marked disclosed")
            disclosed_in = limitation.get("disclosed_in")
            if disclosed_in is not None:
                target = resolve_path(base, disclosed_in)
                if not target.is_file():
                    limitation_errors.append(f"limitation {index} disclosed_in file missing: {target.name}")
                else:
                    try:
                        target_text = target.read_text(encoding="utf-8-sig")
                        if code not in target_text and desc not in target_text:
                            limitation_errors.append(
                                f"limitation {index} ({code}) not found in {target.name}"
                            )
                    except (OSError, UnicodeError):
                        limitation_errors.append(f"limitation {index} disclosed_in unreadable: {target.name}")
            disclosed_limitations = True
        if (judgment_limitations or checkpoint_limited) and not disclosed_limitations:
            limitation_errors.append("checkpoint or judgment gates report limitations, but limitations list is empty")

    checks.append(
        machine_check(
            "limitations",
            not limitation_errors,
            "limitations are disclosed and structured" if disclosed_limitations and not limitation_errors else (
                "no limitations declared" if not limitation_errors else "; ".join(limitation_errors)
            ),
        )
    )

    failed = [check for check in checks if not check.get("ok")]
    has_limitations = judgment_limitations or disclosed_limitations or checkpoint_limited
    status = "blocked" if failed else ("passed_with_limitations" if has_limitations else "passed")
    return {
        "schema_version": SCHEMA_VERSION,
        "matter_id": config.get("matter_id"),
        "status": status,
        "completion_claim_allowed": status == "passed",
        "limited_completion_claim_allowed": status == "passed_with_limitations",
        "summary": {
            "check_count": len(checks),
            "failed_count": len(failed),
            "limitation_count": len(limitations) if isinstance(limitations, list) else 0,
        },
        "checks": checks,
        "errors": [str(check.get("detail")) for check in failed],
        "completion_rule": (
            "Only status=passed permits an unqualified completion claim. "
            "status=passed_with_limitations must be delivered as completed with prominently disclosed limitations. "
            "status=blocked prohibits any completion claim."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        config = load_json(args.config)
        if not isinstance(config, dict):
            raise ValueError("config must be a JSON object")
        report = evaluate(config, args.config)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Could not run completion gate: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    if report["status"] == "passed":
        return 0
    if report["status"] == "passed_with_limitations":
        return 3
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
