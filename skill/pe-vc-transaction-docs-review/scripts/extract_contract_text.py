#!/usr/bin/env python3
"""Extract review-ready text or tracked changes from transaction documents."""

from __future__ import annotations

import argparse
import json
import logging
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}
REVISION_TYPES = {
    "ins": "inserted",
    "del": "deleted",
    "moveFrom": "moved_from",
    "moveTo": "moved_to",
}
STORY_PART_PATTERN = re.compile(r"^word/(?:document|footnotes|endnotes|header\d+|footer\d+)\.xml$")
ZH_DIGITS_SMALL = ("零", "一", "二", "三", "四", "五", "六", "七", "八", "九")


def _local_tag(element: ET.Element) -> str:
    return element.tag.rsplit("}", 1)[-1]


def _w_attr(element: ET.Element, name: str) -> str | None:
    return element.get(f"{{{W_NS}}}{name}")


def _text_view(element: ET.Element, view: str = "all") -> str:
    tag = _local_tag(element)
    if view == "after" and tag in {"del", "moveFrom"}:
        return ""
    if view == "before" and tag in {"ins", "moveTo"}:
        return ""
    if tag in {"t", "delText"}:
        return element.text or ""
    if tag == "tab":
        return "\t"
    if tag in {"br", "cr"}:
        return "\n"
    return "".join(_text_view(child, view) for child in element)


def _text_from_element(element: ET.Element) -> str:
    return _text_view(element, "all")


def _para_text(paragraph: ET.Element, include_deleted: bool = False) -> str:
    view = "all" if include_deleted else "after"
    return _text_view(paragraph, view).strip()


def _join_change_parts(parts: list[str]) -> str:
    return re.sub(r"\s+", " ", "".join(parts)).strip()


def _story_parts(zf: zipfile.ZipFile) -> list[str]:
    parts = [name for name in zf.namelist() if STORY_PART_PATTERN.match(name)]
    return sorted(parts, key=lambda name: (name != "word/document.xml", name))


def _error(path: Path, scope: str, message: str) -> dict:
    return {"file": str(path), "scope": scope, "error": message}


def _add_warning(result: dict, message: str) -> None:
    warnings = result.setdefault("warnings", [])
    if message not in warnings:
        warnings.append(message)
    result["warning"] = " ".join(warnings)


def _int_to_chinese(n: int) -> str:
    if n <= 0:
        return str(n)
    if n < 10:
        return ZH_DIGITS_SMALL[n]
    if n < 20:
        return "十" + (ZH_DIGITS_SMALL[n % 10] if n % 10 else "")
    if n < 100:
        tens, rem = divmod(n, 10)
        return ZH_DIGITS_SMALL[tens] + "十" + (ZH_DIGITS_SMALL[rem] if rem else "")
    if n < 1000:
        hundreds, rem = divmod(n, 100)
        if rem == 0:
            return ZH_DIGITS_SMALL[hundreds] + "百"
        if rem < 10:
            return ZH_DIGITS_SMALL[hundreds] + "百零" + ZH_DIGITS_SMALL[rem]
        return ZH_DIGITS_SMALL[hundreds] + "百" + _int_to_chinese(rem)
    return str(n)


def _int_to_roman(n: int) -> str:
    if n <= 0 or n >= 4000:
        return str(n)
    pairs = (
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    )
    out: list[str] = []
    remaining = n
    for value, symbol in pairs:
        while remaining >= value:
            out.append(symbol)
            remaining -= value
    return "".join(out)


def _int_to_alpha(n: int) -> str:
    if n <= 0:
        return str(n)
    chars: list[str] = []
    cur = n
    while cur > 0:
        cur, rem = divmod(cur - 1, 26)
        chars.append(chr(ord("A") + rem))
    return "".join(reversed(chars))


def _format_num_value(val: int, num_fmt: str) -> str:
    fmt = (num_fmt or "decimal").strip()
    if fmt in {"chineseCounting", "chineseCountingThousand", "ideographTraditional", "taiwaneseCounting", "japaneseCounting"}:
        return _int_to_chinese(val)
    if fmt == "upperRoman":
        return _int_to_roman(val)
    if fmt == "lowerRoman":
        return _int_to_roman(val).lower()
    if fmt == "upperLetter":
        return _int_to_alpha(val)
    if fmt == "lowerLetter":
        return _int_to_alpha(val).lower()
    if fmt == "decimalZero":
        return f"{val:02d}"
    if fmt == "bullet":
        return "•"
    return str(val)


def _parse_numbering_and_styles(zf: zipfile.ZipFile) -> tuple[dict[str, dict[int, dict[str, object]]], dict[str, tuple[str, int]]]:
    num_defs: dict[str, dict[int, dict[str, object]]] = {}
    style_num_map: dict[str, tuple[str, int]] = {}

    if "word/numbering.xml" in zf.namelist():
        try:
            num_root = ET.fromstring(zf.read("word/numbering.xml"))
            abstract_map: dict[str, dict[int, dict[str, object]]] = {}
            for abstract in num_root.findall("w:abstractNum", NS):
                abs_id = _w_attr(abstract, "abstractNumId")
                if abs_id is None:
                    continue
                levels: dict[int, dict[str, object]] = {}
                for lvl in abstract.findall("w:lvl", NS):
                    ilvl_raw = _w_attr(lvl, "ilvl")
                    if ilvl_raw is None or not ilvl_raw.isdigit():
                        continue
                    ilvl = int(ilvl_raw)
                    start_el = lvl.find("w:start", NS)
                    fmt_el = lvl.find("w:numFmt", NS)
                    txt_el = lvl.find("w:lvlText", NS)
                    is_lgl = lvl.find("w:isLgl", NS) is not None
                    start_val = int(_w_attr(start_el, "val") or "1") if start_el is not None and (_w_attr(start_el, "val") or "").lstrip("-").isdigit() else 1
                    num_fmt = (_w_attr(fmt_el, "val") if fmt_el is not None else None) or "decimal"
                    lvl_text = (_w_attr(txt_el, "val") if txt_el is not None else None) or f"%{ilvl + 1}."
                    levels[ilvl] = {"start": start_val, "numFmt": num_fmt, "lvlText": lvl_text, "isLgl": is_lgl}
                abstract_map[abs_id] = levels

            for num_el in num_root.findall("w:num", NS):
                num_id = _w_attr(num_el, "numId")
                abs_ref = num_el.find("w:abstractNumId", NS)
                abs_id = _w_attr(abs_ref, "val") if abs_ref is not None else None
                if not num_id or not abs_id or abs_id not in abstract_map:
                    continue
                resolved = {lvl_idx: dict(cfg) for lvl_idx, cfg in abstract_map[abs_id].items()}
                for override in num_el.findall("w:lvlOverride", NS):
                    ilvl_raw = _w_attr(override, "ilvl")
                    if ilvl_raw is None or not ilvl_raw.isdigit():
                        continue
                    ilvl = int(ilvl_raw)
                    entry = dict(resolved.get(ilvl, {"start": 1, "numFmt": "decimal", "lvlText": f"%{ilvl + 1}."}))
                    start_ovr = override.find("w:startOverride", NS)
                    if start_ovr is not None and (_w_attr(start_ovr, "val") or "").lstrip("-").isdigit():
                        entry["start"] = int(_w_attr(start_ovr, "val") or "1")
                    lvl_ovr = override.find("w:lvl", NS)
                    if lvl_ovr is not None:
                        fmt_el = lvl_ovr.find("w:numFmt", NS)
                        txt_el = lvl_ovr.find("w:lvlText", NS)
                        if fmt_el is not None and _w_attr(fmt_el, "val"):
                            entry["numFmt"] = _w_attr(fmt_el, "val")
                        if txt_el is not None and _w_attr(txt_el, "val") is not None:
                            entry["lvlText"] = _w_attr(txt_el, "val")
                    resolved[ilvl] = entry
                num_defs[num_id] = resolved
        except (KeyError, ET.ParseError, ValueError):
            pass

    if "word/styles.xml" in zf.namelist():
        try:
            styles_root = ET.fromstring(zf.read("word/styles.xml"))
            for style_el in styles_root.findall("w:style", NS):
                style_id = _w_attr(style_el, "styleId")
                if not style_id:
                    continue
                num_pr = style_el.find("w:pPr/w:numPr", NS)
                if num_pr is None:
                    continue
                num_id_el = num_pr.find("w:numId", NS)
                ilvl_el = num_pr.find("w:ilvl", NS)
                num_id = _w_attr(num_id_el, "val") if num_id_el is not None else None
                ilvl = int(_w_attr(ilvl_el, "val") or "0") if ilvl_el is not None and (_w_attr(ilvl_el, "val") or "").isdigit() else 0
                if num_id and num_id != "0":
                    style_num_map[style_id] = (num_id, ilvl)
        except (KeyError, ET.ParseError, ValueError):
            pass

    return num_defs, style_num_map


def _render_auto_number(
    paragraph: ET.Element,
    part_name: str,
    num_defs: dict[str, dict[int, dict[str, object]]],
    style_num_map: dict[str, tuple[str, int]],
    counters: dict[tuple[str, str], dict[int, int]],
) -> str | None:
    if not num_defs:
        return None
    p_pr = paragraph.find("w:pPr", NS)
    if p_pr is None:
        return None
    num_id: str | None = None
    ilvl = 0
    num_pr = p_pr.find("w:numPr", NS)
    if num_pr is not None:
        num_id_el = num_pr.find("w:numId", NS)
        ilvl_el = num_pr.find("w:ilvl", NS)
        num_id = _w_attr(num_id_el, "val") if num_id_el is not None else None
        if ilvl_el is not None and (_w_attr(ilvl_el, "val") or "").isdigit():
            ilvl = int(_w_attr(ilvl_el, "val") or "0")
    else:
        p_style = p_pr.find("w:pStyle", NS)
        style_id = _w_attr(p_style, "val") if p_style is not None else None
        if style_id and style_id in style_num_map:
            num_id, ilvl = style_num_map[style_id]
    if not num_id or num_id == "0" or num_id not in num_defs:
        return None
    levels = num_defs[num_id]
    if ilvl not in levels:
        return None

    state = counters.setdefault((part_name, num_id), {})
    for lvl_idx in range(ilvl):
        if lvl_idx not in state and lvl_idx in levels:
            state[lvl_idx] = int(levels[lvl_idx].get("start", 1))
    if ilvl in state:
        state[ilvl] += 1
    else:
        state[ilvl] = int(levels[ilvl].get("start", 1))
    for deeper in [k for k in state if k > ilvl]:
        del state[deeper]

    lvl_cfg = levels[ilvl]
    num_fmt = str(lvl_cfg.get("numFmt", "decimal"))
    if num_fmt == "none":
        return None
    if num_fmt == "bullet":
        return "•"
    template = str(lvl_cfg.get("lvlText", f"%{ilvl + 1}."))
    if not template:
        return None

    def replace_token(match: re.Match[str]) -> str:
        ref_lvl = int(match.group(1)) - 1
        ref_cfg = levels.get(ref_lvl, lvl_cfg)
        ref_val = state.get(ref_lvl, int(ref_cfg.get("start", 1)))
        effective_fmt = (
            "decimal"
            if (lvl_cfg.get("isLgl") or (ilvl > 0 and num_fmt == "decimal" and "." in template))
            else str(ref_cfg.get("numFmt", "decimal"))
        )
        return _format_num_value(ref_val, effective_fmt)

    rendered = re.sub(r"%([1-9])", replace_token, template).strip()
    return rendered or None


def _combine_auto_number(rendered: str, text: str) -> str:
    if text.startswith(rendered):
        return text
    if rendered[-1] in {"、", "：", ":", "）"}:
        return f"{rendered}{text}"
    return f"{rendered} {text}"


def _extract_tables_from_root(part_name: str, root: ET.Element) -> list[dict]:
    tables: list[dict] = []
    for tbl_idx, tbl in enumerate(root.findall(".//w:tbl", NS), start=1):
        rows: list[list[str]] = []
        max_cols = 0
        for tr in tbl.findall("w:tr", NS):
            row_cells: list[str] = []
            for tc in tr.findall("w:tc", NS):
                cell_paras = [_para_text(p) for p in tc.findall(".//w:p", NS)]
                cell_text = " ".join(val for val in cell_paras if val).strip()
                row_cells.append(cell_text)
            if any(row_cells):
                rows.append(row_cells)
                max_cols = max(max_cols, len(row_cells))
        if rows:
            tables.append({
                "source_part": part_name,
                "table_index": tbl_idx,
                "row_count": len(rows),
                "col_count": max_cols,
                "rows": rows,
            })
    return tables


def extract_docx(path: Path, scope: str, high_volume_threshold: int = 500) -> dict:
    try:
        with zipfile.ZipFile(path) as zf:
            part_names = _story_parts(zf)
            if "word/document.xml" not in part_names:
                return _error(path, scope, "DOCX is missing word/document.xml")
            roots: list[tuple[str, ET.Element]] = []
            for part_name in part_names:
                try:
                    roots.append((part_name, ET.fromstring(zf.read(part_name))))
                except (KeyError, ET.ParseError) as exc:
                    return _error(path, scope, f"Could not parse {part_name}: {exc}")
            num_defs, style_num_map = _parse_numbering_and_styles(zf)
    except (OSError, zipfile.BadZipFile) as exc:
        return _error(path, scope, f"DOCX could not be opened: {exc}")

    if scope == "track-changes":
        changes: list[dict] = []
        changed_paragraphs: list[dict] = []
        revision_marker_count = 0
        global_index = 0
        for part_name, root in roots:
            for part_index, paragraph in enumerate(root.findall(".//w:p", NS), start=1):
                global_index += 1
                revisions = [node for node in paragraph.iter() if _local_tag(node) in REVISION_TYPES]
                revision_marker_count += len(revisions)
                if not revisions:
                    continue

                grouped: dict[str, list[str]] = {"inserted": [], "deleted": [], "moved_from": [], "moved_to": []}
                authors: list[str] = []
                dates: list[str] = []
                text_change_count = 0
                for revision in revisions:
                    revision_type = REVISION_TYPES[_local_tag(revision)]
                    text = _text_from_element(revision).strip()
                    author = _w_attr(revision, "author")
                    date = _w_attr(revision, "date")
                    revision_id = _w_attr(revision, "id")
                    if author and author not in authors:
                        authors.append(author)
                    if date and date not in dates:
                        dates.append(date)
                    if not text:
                        continue
                    text_change_count += 1
                    grouped[revision_type].append(text)
                    changes.append({
                        "paragraph": global_index,
                        "part_paragraph": part_index,
                        "source_part": part_name,
                        "type": revision_type,
                        "text": text,
                        "author": author,
                        "date": date,
                        "revision_id": revision_id,
                    })

                if text_change_count:
                    before_text = _text_view(paragraph, "before").strip()
                    after_text = _text_view(paragraph, "after").strip()
                    changed_paragraphs.append({
                        "paragraph": global_index,
                        "part_paragraph": part_index,
                        "source_part": part_name,
                        "before_text": before_text,
                        "after_text": after_text,
                        "inserted_text": _join_change_parts(grouped["inserted"]),
                        "deleted_text": _join_change_parts(grouped["deleted"]),
                        "moved_from_text": _join_change_parts(grouped["moved_from"]),
                        "moved_to_text": _join_change_parts(grouped["moved_to"]),
                        "context": after_text or _text_view(paragraph, "all").strip(),
                        "authors": authors,
                        "dates": dates,
                        "revision_marker_count": len(revisions),
                        "text_change_count": text_change_count,
                    })

        result = {
            "file": str(path),
            "scope": scope,
            "docx_parts": part_names,
            "track_changes_present": revision_marker_count > 0,
            "revision_marker_count": revision_marker_count,
            "changes": changes,
            "change_count": len(changes),
            "raw_change_count": len(changes),
            "changed_paragraphs": changed_paragraphs,
            "changed_paragraph_count": len(changed_paragraphs),
        }
        if revision_marker_count and not changes:
            _add_warning(
                result,
                "Revision markers are present, but no substantive text-bearing changes were detected; compare against a prior draft or run a full review.",
            )
        if high_volume_threshold >= 0 and len(changed_paragraphs) > high_volume_threshold:
            _add_warning(
                result,
                "High-volume Track Changes detected; use staged review, filter by core clauses, or confirm whether a full redline review is needed.",
            )
        return result

    paragraphs: list[dict] = []
    tables: list[dict] = []
    counters: dict[tuple[str, str], dict[int, int]] = {}
    global_index = 0
    for part_name, root in roots:
        tables.extend(_extract_tables_from_root(part_name, root))
        for part_index, paragraph in enumerate(root.findall(".//w:p", NS), start=1):
            global_index += 1
            raw_text = _para_text(paragraph)
            if not raw_text:
                continue
            rendered_num = _render_auto_number(paragraph, part_name, num_defs, style_num_map, counters)
            full_text = _combine_auto_number(rendered_num, raw_text) if rendered_num else raw_text
            entry: dict[str, object] = {
                "paragraph": global_index,
                "part_paragraph": part_index,
                "source_part": part_name,
                "text": full_text,
            }
            if rendered_num:
                entry["auto_number"] = rendered_num
            paragraphs.append(entry)
    return {
        "file": str(path),
        "scope": scope,
        "method": "docx-ooxml",
        "docx_parts": part_names,
        "paragraphs": paragraphs,
        "paragraph_count": len(paragraphs),
        "tables": tables,
        "table_count": len(tables),
        "text_char_count": sum(len(str(item["text"])) for item in paragraphs),
    }


def _paragraphs_from_pages(pages: list[str]) -> list[dict]:
    paragraphs: list[dict] = []
    index = 0
    for page_number, page_text in enumerate(pages, start=1):
        blocks = [block.strip() for block in re.split(r"\n\s*\n", page_text) if block.strip()]
        for block_number, block in enumerate(blocks, start=1):
            index += 1
            paragraphs.append({
                "paragraph": index,
                "page": page_number,
                "page_block": block_number,
                "text": block,
            })
    return paragraphs


def _pdftotext_pages(path: Path, executable: str) -> tuple[list[str], str | None]:
    proc = subprocess.run(
        [executable, "-layout", str(path), "-"],
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        return [], proc.stderr.strip() or f"pdftotext exited with {proc.returncode}"
    if not proc.stdout.strip():
        return [], None
    pages = proc.stdout.split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    return pages or [proc.stdout], None


def extract_pdf(path: Path) -> dict:
    errors: list[str] = []
    pages: list[str] = []
    method = ""
    pdftotext = shutil.which("pdftotext")
    if pdftotext:
        pages, error = _pdftotext_pages(path, pdftotext)
        if error:
            errors.append(error)
        if pages:
            method = "pdftotext"

    if not pages or not any(page.strip() for page in pages):
        try:
            logging.getLogger("pypdf").setLevel(logging.ERROR)
            from pypdf import PdfReader  # type: ignore

            reader = PdfReader(str(path))
            pypdf_pages = [(page.extract_text() or "") for page in reader.pages]
            if pypdf_pages and (not pages or any(page.strip() for page in pypdf_pages)):
                pages = pypdf_pages
                method = "pypdf"
        except Exception as exc:  # pragma: no cover - environment dependent
            errors.append(str(exc))

    if not pages or not any(page.strip() for page in pages):
        try:
            import fitz  # type: ignore

            with fitz.open(str(path)) as doc:
                fitz_pages = [(page.get_text("text") or "") for page in doc]
            if fitz_pages and (not pages or any(page.strip() for page in fitz_pages)):
                pages = fitz_pages
                method = "pymupdf"
        except Exception as exc:  # pragma: no cover - environment dependent
            if not pages:
                errors.append(str(exc))

    if not pages and errors:
        return _error(path, "full", f"PDF text extraction failed; use OCR or manual review: {'; '.join(errors)}")

    paragraphs = _paragraphs_from_pages(pages)
    result = {
        "file": str(path),
        "scope": "full",
        "method": method or "pdf-empty",
        "page_count": len(pages),
        "paragraphs": paragraphs,
        "paragraph_count": len(paragraphs),
        "text_char_count": sum(len(item["text"]) for item in paragraphs),
    }
    if not paragraphs:
        _add_warning(
            result,
            "No text extracted; this may be a scanned or image-only PDF. Run scripts/ocr_pdf.py or perform manual/OCR review.",
        )
    return result


def _paragraphs_from_text(text: str) -> list[dict]:
    blocks = [block.strip() for block in re.split(r"\n\s*\n", text) if block.strip()]
    return [{"paragraph": index, "text": block} for index, block in enumerate(blocks, start=1)]


def extract_doc_or_other(path: Path) -> dict:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            return _error(path, "full", f"plain-text extraction failed: {exc}")
        paragraphs = _paragraphs_from_text(text)
        return {
            "file": str(path),
            "scope": "full",
            "method": "plain-text",
            "paragraphs": paragraphs,
            "paragraph_count": len(paragraphs),
            "text_char_count": sum(len(item["text"]) for item in paragraphs),
        }

    textutil = shutil.which("textutil")
    if textutil and suffix in {".doc", ".rtf"}:
        proc = subprocess.run(
            [textutil, "-convert", "txt", "-stdout", str(path)],
            text=True,
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0:
            paragraphs = _paragraphs_from_text(proc.stdout)
            return {
                "file": str(path),
                "scope": "full",
                "method": "textutil",
                "paragraphs": paragraphs,
                "paragraph_count": len(paragraphs),
                "text_char_count": sum(len(item["text"]) for item in paragraphs),
            }
        return _error(path, "full", proc.stderr.strip() or "textutil failed")
    return _error(path, "full", f"unsupported file type: {path.suffix}")


def print_text(result: dict) -> None:
    if result.get("error"):
        print(result["error"], file=sys.stderr)
        return
    for warning in result.get("warnings", []):
        print(f"WARNING: {warning}", file=sys.stderr)
    if "changed_paragraphs" in result:
        for item in result["changed_paragraphs"]:
            print(
                f"[{item['source_part']} p{item['part_paragraph']}] "
                f"before: {item['before_text'] or '-'} | after: {item['after_text'] or '-'}"
            )
        return
    for paragraph in result.get("paragraphs", []):
        location = f"page {paragraph['page']} " if paragraph.get("page") else ""
        print(f"[{location}p{paragraph['paragraph']}] {paragraph['text']}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", type=Path)
    ap.add_argument("--scope", choices=["full", "track-changes"], default="full")
    ap.add_argument("--format", choices=["json", "text"], default="json")
    ap.add_argument("--high-volume-threshold", type=int, default=500)
    args = ap.parse_args()

    if args.high_volume_threshold < 0:
        print("--high-volume-threshold must be zero or greater", file=sys.stderr)
        return 2
    path = args.file.expanduser()
    if not path.is_file():
        print(f"file not found or not a regular file: {path}", file=sys.stderr)
        return 2

    try:
        suffix = path.suffix.lower()
        if suffix == ".docx":
            result = extract_docx(path, args.scope, args.high_volume_threshold)
        elif suffix == ".pdf":
            result = extract_pdf(path)
            if args.scope == "track-changes":
                _add_warning(result, "PDF Track Changes cannot be structurally extracted; inspect the redline manually or compare versions.")
        else:
            result = extract_doc_or_other(path)
            if args.scope == "track-changes":
                _add_warning(result, f"{suffix or 'This file type'} does not expose structural Track Changes; compare versions instead.")
    except Exception as exc:  # defensive CLI boundary
        result = _error(path, args.scope, f"Unexpected extraction failure: {exc}")

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_text(result)
    if result.get("error"):
        return 1
    if args.scope == "full" and not result.get("paragraph_count"):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
