#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

from docx import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph


META_PHRASES = [
    "材料落点",
    "输出物说明",
    "本页用于",
    "本章节用于",
    "用于确定",
    "说明说明",
    "框架如下",
    "本文从以下方面",
    "从投标响应角度看",
    "从采购评审角度看",
    "需要同时回答",
    "不宜只写成原则要求",
    "构建",
    "赋能",
    "闭环",
    "过关",
    "包过",
    "糊弄",
    "伪造",
]

REAL_TENDER_SECTIONS = [
    "招标公告",
    "投标人须知",
    "投标人须知前附表",
    "采购需求",
    "技术规格",
    "评标办法",
    "合同",
    "验收",
    "投标文件格式",
]

REAL_BID_SECTIONS = [
    "投标函",
    "开标一览表",
    "分项报价",
    "授权委托",
    "资格声明",
    "承诺函",
    "商务响应",
    "技术响应",
    "实施计划",
    "人员组织",
    "验收",
    "售后",
    "技术偏离",
    "商务偏离",
]


def iter_blocks(doc: Document):
    body = doc.element.body
    for child in body.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, doc)
        elif isinstance(child, CT_Tbl):
            yield Table(child, doc)


def table_text(table: Table) -> str:
    return "\n".join(cell.text.strip() for row in table.rows for cell in row.cells if cell.text.strip())


def page_units(path: Path):
    doc = Document(path)
    units = []
    current = []
    for block in iter_blocks(doc):
        if isinstance(block, Paragraph):
            text = block.text.strip()
            if text:
                current.append((block.style.name if block.style else "", text))
            for br in block._p.xpath(".//w:br"):
                if br.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}type") == "page":
                    units.append(current)
                    current = []
        else:
            text = table_text(block)
            if text:
                current.append(("Table", text))
    if current:
        units.append(current)
    return units


def media_count(path: Path) -> int:
    with zipfile.ZipFile(path) as zf:
        return len([n for n in zf.namelist() if n.startswith("word/media/")])


def audit(path: Path, kind: str) -> dict:
    doc = Document(path)
    units = page_units(path)
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    headings = [p.text.strip() for p in doc.paragraphs if p.style and p.style.name.startswith("Heading") and p.text.strip()]
    text = "\n".join(paragraphs + [table_text(t) for t in doc.tables])
    page_chars = [sum(len(t) for _, t in unit) for unit in units]
    table_rows = [len(t.rows) for t in doc.tables]
    table_chars = [
        sum(len(cell.text.strip()) for row in t.rows for cell in row.cells)
        for t in doc.tables
    ]

    meta_hits = {phrase: text.count(phrase) for phrase in META_PHRASES if phrase in text}
    repeats = [(n, s[:80]) for s, n in Counter([p for p in paragraphs if len(p) >= 35]).most_common() if n >= 4]
    short_units = [i + 1 for i, n in enumerate(page_chars) if i >= 2 and n < 260]

    page_card_units = []
    for i, unit in enumerate(units, start=1):
        unit_headings = [t for style, t in unit if style.startswith("Heading")]
        unit_tables = [t for style, t in unit if style == "Table"]
        unit_chars = sum(len(t) for _, t in unit)
        if i > 2 and len(unit_headings) >= 1 and len(unit_tables) >= 1 and unit_chars < 520:
            page_card_units.append(i)

    required = REAL_TENDER_SECTIONS if kind == "tender" else REAL_BID_SECTIONS
    missing_sections = [section for section in required if section not in text]
    mock_mentions = ("模拟" in text or "样张" in text or "课程" in text)
    mock_boundary_ok = (not mock_mentions) or ("不得用于真实投标" in text and "真实有效" in text)

    pages = len(units)
    manual_page_break_style = pages >= 70
    heading_density = round(len(headings) / max(pages, 1), 3)
    table_density = round(len(doc.tables) / max(pages, 1), 3)
    compact_unit_share = round(sum(1 for n in page_chars[2:] if n < 520) / max(len(page_chars[2:]), 1), 3)

    issues = []
    if meta_hits:
        issues.append({"severity": "fail", "name": "generator_trace_phrases", "detail": meta_hits})
    if heading_density > 0.75 and pages >= 30:
        issues.append({"severity": "warn", "name": "high_heading_density", "detail": heading_density})
    if table_density > 0.85 and pages >= 30:
        issues.append({"severity": "warn", "name": "possible_table_overuse", "detail": table_density})
    if len(short_units) > max(5, int(pages * 0.08)):
        issues.append({"severity": "warn", "name": "many_low_density_page_units", "detail": short_units[:30]})
    if len(page_card_units) > max(5, int(pages * 0.08)):
        issues.append({"severity": "fail", "name": "page_card_pattern", "detail": page_card_units[:30]})
    if manual_page_break_style and compact_unit_share > 0.55:
        issues.append({"severity": "fail", "name": "forced_page_unit_generator", "detail": {"page_units": pages, "compact_unit_share": compact_unit_share}})
    mega_tables = [n for n in table_rows if n >= 100]
    synthetic_table_dump = len(mega_tables) >= 2 or (max(table_chars or [0]) >= 12000 and len(table_rows) >= 10)
    if synthetic_table_dump:
        issues.append({
            "severity": "fail",
            "name": "mega_table_warehouse_pattern",
            "detail": {
                "tables_100_plus_rows": len(mega_tables),
                "top_table_rows": sorted(table_rows, reverse=True)[:5],
                "top_table_chars": sorted(table_chars, reverse=True)[:5],
            },
        })
    if repeats:
        issues.append({"severity": "warn", "name": "repeated_paragraphs", "detail": repeats[:10]})
    if missing_sections:
        issues.append({"severity": "fail", "name": "missing_real_bid_sections", "detail": missing_sections})
    if not mock_boundary_ok:
        issues.append({"severity": "fail", "name": "mock_credential_boundary_missing", "detail": "mock/coursework credential wording lacks explicit real-bid replacement boundary"})

    status = "PASS"
    if any(i["severity"] == "fail" for i in issues):
        status = "FAIL"
    elif issues:
        status = "WARN"

    return {
        "path": str(path),
        "kind": kind,
        "status": status,
        "metrics": {
            "pages_by_breaks": pages,
            "paragraphs": len(paragraphs),
            "tables": len(doc.tables),
            "images": media_count(path),
            "headings": len(headings),
            "characters": len(text),
            "heading_density": heading_density,
            "table_density": table_density,
            "avg_page_chars": round(sum(page_chars) / max(len(page_chars), 1), 1),
            "compact_unit_share": compact_unit_share,
            "top_table_rows": sorted(table_rows, reverse=True)[:5],
            "top_table_chars": sorted(table_chars, reverse=True)[:5],
        },
        "issues": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("docx", type=Path)
    parser.add_argument("--kind", choices=["tender", "bid"], required=True)
    args = parser.parse_args()
    result = audit(args.docx, args.kind)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["status"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
