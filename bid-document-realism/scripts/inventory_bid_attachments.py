#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

try:
    from PIL import Image
except Exception:
    Image = None


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
ARCHIVE_EXTS = {".zip", ".rar", ".7z"}

KEYWORDS = {
    "exclude_financial": [
        "银行卡",
        "银行",
        "账户",
        "开户",
        "转账",
        "收款",
        "付款",
        "invoice",
        "payment",
        "bank",
    ],
    "sensitive_id": [
        "身份证",
        "居民身份",
        "身份",
        "id_card",
        "id-card",
        "idcard",
        "identity",
        "法人",
        "授权",
        "委托",
    ],
    "topology": [
        "拓扑",
        "网络",
        "架构",
        "部署",
        "方案图",
        "topology",
        "network",
        "architecture",
    ],
    "certificate": [
        "证书",
        "资质",
        "营业执照",
        "认证",
        "信用",
        "安全证",
        "安全",
        "合格",
        "iso",
        "itss",
        "ccrc",
        "certificate",
        "license",
    ],
}


def classify(path: Path) -> str:
    name = str(path).lower()
    for category, words in KEYWORDS.items():
        if any(word.lower() in name for word in words):
            return category
    return "attachment"


def image_info(path: Path) -> dict:
    item = {
        "path": str(path),
        "name": path.name,
        "suffix": path.suffix.lower(),
        "category": classify(path),
        "width": None,
        "height": None,
        "insert_hint": "",
    }
    if Image is None:
        item["note"] = "install Pillow to read dimensions"
    else:
        try:
            with Image.open(path) as img:
                item["width"], item["height"] = img.size
        except Exception as exc:
            item["note"] = f"dimension_read_failed: {exc}"

    category = item["category"]
    if category == "exclude_financial":
        item["insert_hint"] = "exclude unless explicitly required by the bid format"
    elif category == "sensitive_id":
        item["insert_hint"] = "appendix only; redact or avoid quoting personal details"
    elif category == "topology":
        item["insert_hint"] = "technical solution/project understanding"
    elif category == "certificate":
        item["insert_hint"] = "qualification appendix; verify holder, scope, and validity"
    else:
        item["insert_hint"] = "review manually and place near the supported claim"
    return item


def extract_archive(path: Path, out_dir: Path) -> list[Path]:
    target = out_dir / path.stem
    target.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as zf:
            zf.extractall(target)
        return [p for p in target.rglob("*") if p.is_file()]

    unar = shutil.which("unar")
    if not unar:
        return []
    subprocess.run([unar, "-quiet", "-force-overwrite", "-o", str(target), str(path)], check=False)
    return [p for p in target.rglob("*") if p.is_file()]


def iter_candidates(paths: list[Path], scratch: Path):
    for path in paths:
        if not path.exists():
            continue
        if path.is_dir():
            yield from (p for p in path.rglob("*") if p.is_file())
        elif path.suffix.lower() in ARCHIVE_EXTS:
            yield from extract_archive(path, scratch)
        else:
            yield path


def inventory(paths: list[Path]) -> dict:
    with tempfile.TemporaryDirectory(prefix="bid-attachments-") as tmp:
        scratch = Path(tmp)
        images = [
            image_info(path)
            for path in iter_candidates(paths, scratch)
            if path.suffix.lower() in IMAGE_EXTS
        ]

    summary: dict[str, int] = {}
    for item in images:
        summary[item["category"]] = summary.get(item["category"], 0) + 1

    return {
        "summary": summary,
        "images": sorted(images, key=lambda x: (x["category"], x["name"])),
        "warnings": [
            "This helper does not OCR or verify certificate authenticity.",
            "Do not insert financial account images or personal identifiers unless the bid format truly requires them.",
            "For coursework mock materials, label samples clearly and do not use them for real tender submission.",
        ],
    }


def print_markdown(result: dict) -> None:
    print("# Bid Attachment Inventory")
    print()
    if result["summary"]:
        print("## Summary")
        for category, count in sorted(result["summary"].items()):
            print(f"- {category}: {count}")
        print()
    print("## Images")
    for item in result["images"]:
        dims = "unknown size"
        if item.get("width") and item.get("height"):
            dims = f"{item['width']}x{item['height']}"
        print(f"- `{item['name']}` | {item['category']} | {dims} | {item['insert_hint']}")
    print()
    print("## Warnings")
    for warning in result["warnings"]:
        print(f"- {warning}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Inventory images/archives before inserting them into bid documents.")
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    args = parser.parse_args()

    result = inventory(args.paths)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_markdown(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
