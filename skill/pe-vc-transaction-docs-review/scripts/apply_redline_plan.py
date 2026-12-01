#!/usr/bin/env python3
"""Apply or roll back deterministic native Word Track Changes (<w:del>/<w:ins>)."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import sys
import tempfile
import zipfile
from copy import deepcopy
from pathlib import Path
from typing import TYPE_CHECKING

import apply_comment_plan as comment_engine
from review_schema import norm_key

if TYPE_CHECKING:
    from lxml import etree


W_NS = comment_engine.W_NS
XML_SPACE = comment_engine.XML_SPACE
NS = comment_engine.NS

REDLINE_FIELDS = {
    "file": ["file", "文件"],
    "location": ["location", "clause", "agreement location", "位置", "条款", "协议位置"],
    "anchor_text": [
        "anchor text",
        "anchor_text",
        "target text",
        "target_text",
        "original text",
        "current text",
        "当前原文锚点",
        "锚定文本",
        "锚点文本",
        "当前文本",
        "原文本",
        "原文",
    ],
    "replacement_text": [
        "replacement text",
        "replacement_text",
        "proposed revised wording",
        "proposed_revised_wording",
        "proposed revision",
        "替换文本",
        "修改后文本",
        "新文本",
        "建议修改",
        "修改建议",
    ],
    "operation": ["operation", "action", "操作", "修改动作"],
}
DELETE_DIRECTIVE_RE = re.compile(
    r"^\s*(?:\[delete\]|delete\s+(?:this\s+)?(?:clause|sentence|provision)|删除(?:本[条款项句]|该[条款项句])?)\s*[。.!！]?\s*$",
    re.I,
)


def _require_lxml():
    return comment_engine._require_lxml()


def w(tag: str) -> str:
    return f"{{{W_NS}}}{tag}"


def redline_value_for(row: dict[str, str], semantic: str) -> str:
    mapped = {norm_key(k): v for k, v in row.items() if k is not None}
    for alias in REDLINE_FIELDS[semantic]:
        value = mapped.get(norm_key(alias))
        if value is not None and str(value).strip():
            return str(value).strip()
    return ""


def read_plan(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    if path.suffix.lower() == ".json":
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
        rows = payload.get("edits", payload) if isinstance(payload, dict) else payload
        if not isinstance(rows, list) or not all(isinstance(item, dict) for item in rows):
            raise ValueError("JSON redline plan must be a list of objects or {'edits': [...]}")
        headers = sorted({str(key) for item in rows for key in item})
        return headers, [{str(k): str(v or "") for k, v in item.items()} for item in rows]
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames or [], list(reader)


def reject_batch(root, ids):
    keys = {str(i) for i in ids}
    for node in root.xpath("//w:ins | //w:del", namespaces=NS):
        if node.get(w("id")) not in keys:
            continue
        parent = node.getparent()
        if node.tag == w("del"):
            for child in list(node):
                for t in child.iter(w("delText")):
                    t.tag = w("t")
                node.addprevious(child)
        parent.remove(node)


def next_revision_id(document_root: etree._Element, comments_root: etree._Element | None = None) -> int:
    ids: list[int] = []
    elements = list(document_root.xpath("//*[@w:id]", namespaces=NS))
    if comments_root is not None:
        elements.extend(comments_root.xpath("//*[@w:id]", namespaces=NS))
    for element in elements:
        try:
            ids.append(int(element.get(w("id"))))
        except (TypeError, ValueError):
            continue
    return max(ids, default=0) + 1


def _make_text_run(etree, rpr: etree._Element | None, text: str, *, deleted: bool) -> etree._Element:
    run = etree.Element(w("r"))
    if rpr is not None:
        run.append(deepcopy(rpr))
    tag_name = "delText" if deleted else "t"
    for part in re.split(r"([\n\t])", text):
        if part in {"\n", "\t"}:
            etree.SubElement(run, w("br" if part == "\n" else "tab"))
        elif part:
            value = etree.SubElement(run, w(tag_name))
            value.set(XML_SPACE, "preserve")
            value.text = part
    return run


def _slice_run(run, lo, hi, deleted=False):
    """Preserve run attributes, per-run formatting and original break/tab elements."""
    copy = deepcopy(run)
    cursor = 0
    for child in list(copy):
        if child.tag == w("rPr"):
            continue
        size = len(comment_engine._visible_node_text(child))
        left, right = max(0, lo - cursor), min(size, hi - cursor)
        if left >= right:
            copy.remove(child)
        elif child.tag == w("t"):
            if left or right != size:
                child.text = (child.text or "")[left:right]
                child.set(XML_SPACE, "preserve")
            if deleted:
                child.tag = w("delText")
        cursor += size
    return copy


def apply_revision_to_paragraph(paragraph, anchor, replacement, *, author, date_iso, next_id, pos):
    etree = _require_lxml()
    end = pos + len(anchor)
    if comment_engine.paragraph_text(paragraph)[pos:end] != anchor:
        return False, "anchor_changed", [], next_id
    touched = []
    cursor = 0
    for child in paragraph:
        size = len(comment_engine._visible_node_text(child))
        if (cursor < end and cursor + size > pos) or (not size and pos < cursor < end):
            if (child.tag != w("r") or not size or
                    any(sub.tag not in {w(t) for t in ("rPr", "t", "tab", "br", "cr")} for sub in child)):
                return False, "unsupported_markup_inside_anchor", [], next_id
            touched.append((child, cursor, size))
        cursor += size
    if not touched:
        return False, "no_matching_runs", [], next_id
    first, start, _ = touched[0]
    last, tail, length = touched[-1]
    nodes = []
    if start < pos:
        nodes.append(_slice_run(first, 0, pos - start))
    ids = []
    def revision(tag):
        node = etree.Element(w(tag))
        node.set(w("id"), str(next_id + len(ids)))
        node.set(w("author"), author)
        node.set(w("date"), date_iso)
        ids.append(next_id + len(ids))
        nodes.append(node)
        return node
    deletion = revision("del")
    for run, offset, size in touched:
        deletion.append(_slice_run(run, max(0, pos-offset), min(size, end-offset), deleted=True))
    if replacement:
        revision("ins").append(_make_text_run(etree, first.find(w("rPr")), replacement, deleted=False))
    if end < tail + length:
        nodes.append(_slice_run(last, end-tail, length))
    for node in nodes:
        first.addprevious(node)
    for run, _, _ in touched:
        paragraph.remove(run)
    return True, "matched", ids, next_id + len(ids)


def structural_verification(
    path: Path,
    added_ids: list[int],
    *,
    expected_author: str,
    source_before_hash: str,
) -> dict[str, object]:
    etree = _require_lxml()
    with zipfile.ZipFile(path) as archive:
        bad_member = archive.testzip()
        document_root = etree.fromstring(archive.read("word/document.xml"))

    restored = deepcopy(document_root)
    reject_batch(restored, added_ids)
    reconstructed_before_hash = comment_engine.visible_text_hash(restored)
    after_hash = comment_engine.visible_text_hash(document_root)
    revision_checks: dict[str, dict[str, object]] = {}
    for rev_id in added_ids:
        key = str(rev_id)
        nodes = document_root.xpath("//w:del[@w:id=$id] | //w:ins[@w:id=$id]", namespaces=NS, id=key)
        revision_checks[key] = {
            "present": len(nodes) == 1,
            "author": nodes[0].get(w("author")) if nodes else None,
            "matches_expected": len(nodes) == 1 and nodes[0].get(w("author")) == expected_author,
        }
    all_present = bool(added_ids) and all(item["present"] for item in revision_checks.values())
    identity_ok = bool(added_ids) and all(item["matches_expected"] for item in revision_checks.values())
    before_matches = reconstructed_before_hash == source_before_hash
    return {
        "zip_ok": bad_member is None,
        "bad_zip_member": bad_member,
        "reconstructed_before_sha256": reconstructed_before_hash,
        "after_visible_text_sha256": after_hash,
        "before_text_matches_source": before_matches,
        "revisions": revision_checks,
        "revision_identity_ok": identity_ok,
        "ok": bad_member is None and all_present and identity_ok and before_matches,
    }


def apply_redlines(
    source: Path,
    plan: Path,
    output: Path,
    *,
    author: str | None = None,
    initials: str | None = None,
    allow_partial: bool = False,
    allow_ambiguous: bool = False,
) -> dict[str, object]:
    etree = _require_lxml()
    identity = comment_engine.normalize_comment_identity(author, initials)
    if identity is None:
        return {
            "source": str(source),
            "output": str(output),
            "ok": False,
            "output_written": False,
            "errors": [
                "REDLINE-AUTHOR-001: an explicit non-placeholder Word revision author display name is required; "
                "do not use Codex, AI, Agent, Reviewer, WorkBuddy, or empty values"
            ],
        }
    norm_author, norm_initials = identity
    if output.resolve() in {source.resolve(), plan.resolve()}:
        return {
            "source": str(source),
            "output": str(output),
            "ok": False,
            "output_written": False,
            "errors": ["source and output must be different paths; in-place redline writes are prohibited"],
        }

    source_hash = comment_engine.sha256_file(source)
    plan_hash = comment_engine.sha256_file(plan)
    headers, rows = read_plan(plan)
    report: dict[str, object] = {
        "source": str(source),
        "output": str(output),
        "plan": str(plan),
        "source_sha256": source_hash,
        "plan_sha256": plan_hash,
        "revision_author": norm_author,
        "revision_initials": norm_initials,
        "rows": [],
        "added_revision_ids": [],
        "output_written": False,
    }
    if not headers or not rows:
        report["ok"] = False
        report["errors"] = ["redline plan must contain headers and at least one row"]
        return report

    date_iso = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    with zipfile.ZipFile(source, "r") as archive:
        names = set(archive.namelist())
        if "word/document.xml" not in names:
            report["ok"] = False
            report["errors"] = ["invalid DOCX; missing word/document.xml"]
            return report
        document_root = etree.fromstring(archive.read("word/document.xml"))
        comments_root = etree.fromstring(archive.read("word/comments.xml")) if "word/comments.xml" in names else None
        paragraphs = comment_engine.main_story_paragraphs(document_root)
        clauses = comment_engine.clause_ranges(paragraphs)
        source_before_hash = comment_engine.visible_text_hash(document_root)
        rev_id = next_revision_id(document_root, comments_root)
        source_name = source.name.casefold()
        applicable = 0
        failures = 0
        planned_edits = []
        spans = {}

        for row_index, row in enumerate(rows, start=2):
            row_file = redline_value_for(row, "file")
            location = redline_value_for(row, "location")
            anchor = redline_value_for(row, "anchor_text")
            replacement = redline_value_for(row, "replacement_text")
            operation = redline_value_for(row, "operation").lower()
            row_report: dict[str, object] = {
                "row": row_index,
                "file": row_file,
                "location": location,
                "anchor_text": anchor,
            }
            if row_file and Path(row_file).name.casefold() != source_name:
                row_report["status"] = "skipped_other_file"
                report["rows"].append(row_report)
                continue
            applicable += 1
            is_delete = operation in {"delete", "remove", "删除"} or bool(DELETE_DIRECTIVE_RE.match(replacement))
            effective_replacement = "" if is_delete else replacement
            if not anchor or (not effective_replacement and not is_delete):
                row_report["status"] = "missing_anchor_or_replacement"
                failures += 1
                report["rows"].append(row_report)
                continue
            if anchor == effective_replacement:
                row_report["status"] = "noop_identical_text"
                failures += 1
                report["rows"].append(row_report)
                continue

            candidates = comment_engine.find_candidates(paragraphs, anchor, location, clauses)
            exact_candidates = [item for item in candidates if anchor in comment_engine.paragraph_text(item[1])]
            if not exact_candidates:
                row_report["status"] = "anchor_not_found"
                failures += 1
                report["rows"].append(row_report)
                continue
            if len(exact_candidates) > 1 and not allow_ambiguous:
                row_report["status"] = "ambiguous_anchor"
                row_report["candidate_paragraphs"] = [item[0] for item in exact_candidates]
                failures += 1
                report["rows"].append(row_report)
                continue
            selected = exact_candidates[0]
            original = comment_engine.paragraph_text(selected[1])
            start = original.index(anchor)
            stop = start + len(anchor)
            if original.find(anchor, start + 1) >= 0:
                row_report["status"] = "duplicate_anchor_within_paragraph"
                failures += 1
            elif any(start < b and stop > a for a, b in spans.get(selected[0], [])):
                row_report["status"] = "overlapping_source_anchors"
                failures += 1
            else:
                spans.setdefault(selected[0], []).append((start, stop))
                planned_edits.append((selected[0], start, row_report, selected[1], anchor, effective_replacement))
            report["rows"].append(row_report)

        if applicable == 0:
            failures += 1
            report["errors"] = ["redline plan contains no rows applicable to this file"]
        if failures and not allow_partial:
            report.update(
                {
                    "ok": False,
                    "source_visible_text_sha256": source_before_hash,
                    "applicable_rows": applicable,
                    "failed_rows": failures,
                }
            )
            return report

        applied_count = 0
        for paragraph_index, start, row_report, paragraph, anchor, effective_replacement in sorted(
            planned_edits, key=lambda item: (item[0], -item[1])
        ):
            ok, status_detail, ids, rev_id = apply_revision_to_paragraph(
                paragraph,
                anchor,
                effective_replacement,
                author=norm_author,
                date_iso=date_iso,
                next_id=rev_id,
                pos=start,
            )
            if not ok:
                row_report["status"] = status_detail
                failures += 1
                if not allow_partial:
                    report.update(
                        {
                            "ok": False,
                            "source_visible_text_sha256": source_before_hash,
                            "applicable_rows": applicable,
                            "failed_rows": failures,
                        }
                    )
                    return report
                continue
            row_report.update(
                {
                    "status": status_detail,
                    "paragraph": paragraph_index,
                    "revision_ids": ids,
                }
            )
            report["added_revision_ids"].extend(ids)
            applied_count += 1

        if applied_count == 0:
            report.update(
                {
                    "ok": False,
                    "source_visible_text_sha256": source_before_hash,
                    "applicable_rows": applicable,
                    "failed_rows": failures,
                    "errors": ["no redline rows could be applied"],
                }
            )
            return report

        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
            staged = Path(scratch) / "checked.docx"
            comment_engine.write_docx(archive, staged, {"word/document.xml": comment_engine.xml_bytes(document_root)})

            verification = structural_verification(
                staged,
                report["added_revision_ids"],
                expected_author=norm_author,
                source_before_hash=source_before_hash,
            )
            report.update(
                {
                    "source_visible_text_sha256": source_before_hash,
                    "reconstructed_before_sha256": verification["reconstructed_before_sha256"],
                    "output_visible_text_sha256": verification["after_visible_text_sha256"],
                    "before_text_matches_source": verification["before_text_matches_source"],
                    "source_file_unchanged": source_hash == comment_engine.sha256_file(source),
                    "output_sha256": comment_engine.sha256_file(staged),
                    "applicable_rows": applicable,
                    "failed_rows": failures,
                    "applied_count": applied_count,
                    "applied_edit_count": applied_count,
                    "added_revision_count": len(report["added_revision_ids"]),
                    "structural_verification": verification,
                    "output_written": False,
                }
            )
            report["ok"] = bool(
                verification["ok"]
                and report["before_text_matches_source"]
                and report["source_file_unchanged"]
                and applied_count > 0
                and (failures == 0 or allow_partial)
            )
            if report["ok"]:
                staged.replace(output)
                report["output_written"] = True
    return report


def rollback_redlines(redlined: Path, report_path: Path, output: Path) -> dict[str, object]:
    etree = _require_lxml()
    report = json.loads(report_path.read_text(encoding="utf-8"))
    ids = {str(value) for value in report.get("added_revision_ids", [])}
    result: dict[str, object] = {
        "redlined": str(redlined),
        "output": str(output),
        "removed_revision_ids": sorted(ids),
    }
    if output.resolve() in {redlined.resolve(), report_path.resolve(), Path(report.get("source") or redlined).resolve()}:
        result.update({"ok": False, "errors": ["redlined and output must be different paths"]})
        return result
    raw_ids = report.get("added_revision_ids")
    if (report.get("ok") is not True or report.get("output_written") is not True or not isinstance(raw_ids, list)
            or not ids or len(ids) != len(raw_ids) or any(type(i) is not int or i < 0 for i in raw_ids)
            or len(ids) != report.get("added_revision_count")):
        result.update({"ok": False, "errors": ["apply report is incomplete or has inconsistent revision IDs"]})
        return result
    actual_hash = comment_engine.sha256_file(redlined)
    expected_hash = str(report.get("output_sha256", ""))
    if not expected_hash or actual_hash != expected_hash:
        result.update(
            {
                "ok": False,
                "redlined_sha256": actual_hash,
                "expected_redlined_sha256": expected_hash or None,
                "errors": ["redlined file hash does not match the apply report; refusing rollback"],
            }
        )
        return result

    with zipfile.ZipFile(redlined, "r") as archive:
        document_root = etree.fromstring(archive.read("word/document.xml"))
        checked = structural_verification(redlined, list(ids), expected_author=report["revision_author"],
                                          source_before_hash=report["source_visible_text_sha256"])
        if not checked["ok"]:
            result.update(ok=False, errors=["revision batch does not match report"])
            return result
        reject_batch(document_root, ids)
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
            staged = Path(scratch) / "rollback.docx"
            comment_engine.write_docx(archive, staged, {"word/document.xml": comment_engine.xml_bytes(document_root)})
            with zipfile.ZipFile(staged) as restored:
                restored_hash = comment_engine.visible_text_hash(etree.fromstring(restored.read("word/document.xml")))
                zip_ok = restored.testzip() is None
            matches = restored_hash == report["source_visible_text_sha256"]
            result.update(output_visible_text_sha256=restored_hash, visible_text_matches_source=matches,
                          zip_ok=zip_ok, ok=zip_ok and matches)
            if result["ok"]:
                result["output_sha256"] = comment_engine.sha256_file(staged)
                staged.replace(output)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    apply_parser = subparsers.add_parser("apply", help="Apply deterministic Track Changes to a separate DOCX.")
    apply_parser.add_argument("source", type=Path)
    apply_parser.add_argument("plan", type=Path)
    apply_parser.add_argument("--output", required=True, type=Path)
    apply_parser.add_argument("--report", type=Path)
    apply_parser.add_argument("--author", required=True, help="Explicitly confirmed Word revision author display name.")
    apply_parser.add_argument("--initials")
    apply_parser.add_argument("--allow-partial", action="store_true")
    apply_parser.add_argument("--allow-ambiguous", action="store_true")

    rollback_parser = subparsers.add_parser("rollback", help="Roll back revisions listed in a prior apply report.")
    rollback_parser.add_argument("redlined", type=Path)
    rollback_parser.add_argument("report", type=Path)
    rollback_parser.add_argument("--output", required=True, type=Path)
    rollback_parser.add_argument("--result", type=Path)

    args = parser.parse_args()
    paths = [v.expanduser().resolve() for v in vars(args).values() if isinstance(v, Path)]
    if len(paths) != len(set(paths)):
        parser.error("source, plan, reports and output must have distinct paths")
    try:
        if args.command == "apply":
            result = apply_redlines(
                args.source.expanduser(),
                args.plan.expanduser(),
                args.output.expanduser(),
                author=args.author,
                initials=args.initials,
                allow_partial=args.allow_partial,
                allow_ambiguous=args.allow_ambiguous,
            )
            comment_engine.write_report(args.report, result)
        else:
            if args.result:
                meta = json.loads(args.report.expanduser().read_text(encoding="utf-8"))
                if any(meta.get(k) and Path(meta[k]).resolve() == args.result.expanduser().resolve()
                       for k in ("source", "plan")):
                    parser.error("rollback result must not overwrite the source or plan")
            result = rollback_redlines(args.redlined.expanduser(), args.report.expanduser(), args.output.expanduser())
            comment_engine.write_report(args.result, result)
    except Exception as exc:
        print(f"Redline operation failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
