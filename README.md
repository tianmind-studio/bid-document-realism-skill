# Bid Document Realism Skill

Codex skill for creating, expanding, repairing, and reviewing Chinese 招标书 / 投标书 documents. It is designed for formal DOCX deliverables that need realistic procurement structure, natural Chinese prose, attachment logic, qualification support, implementation planning, and a self-audit loop.

## What It Helps With

- Drafting 招标书 and 投标书 from a brief or incomplete outline.
- Expanding thin drafts without obvious AI-generated rhythm.
- Building real bid-document sections: 投标函、投标人须知、采购需求、商务响应表、技术响应表、90天实施计划、人员组织架构、验收、培训、售后、持续提升建议、资质附件.
- Reviewing whether a draft feels close to a real scoring/submission standard.
- Inventorying user-provided images or archives before inserting them into a bid document.

## Install

Copy the `bid-document-realism/` folder into your Codex skills directory:

```bash
cp -R bid-document-realism ~/.codex/skills/
```

Then ask Codex to use the skill when writing or reviewing a Chinese bid/tender document.

## Optional Dependencies

The bundled audit script requires `python-docx`:

```bash
python3 -m pip install python-docx
```

The attachment inventory script can run without Pillow, but Pillow enables image dimensions:

```bash
python3 -m pip install Pillow
```

For `.rar` and `.7z` extraction, install `unar` if needed.

## Scripts

Run a realism audit on a DOCX:

```bash
python3 bid-document-realism/scripts/bid_realism_audit.py path/to/file.docx --kind bid
python3 bid-document-realism/scripts/bid_realism_audit.py path/to/file.docx --kind tender
```

Inventory attachment images and archives before inserting them:

```bash
python3 bid-document-realism/scripts/inventory_bid_attachments.py path/to/assets_or_archive --json
```

## Hardening Docs

Additional guidance documents for quality control and risk mitigation:

- [企业数字化／网络安全标书"水分"自查清单](bid-document-realism/hardening/01-enterprise-digital-security-bid-water-checklist.md) — 识别五类虚浮内容，提供可验证证据改写方法和 10 个自查问题。
- [边界显示：公开能力展示的绿灯/红灯/灰区](bid-document-realism/hardening/02-bianyi-xianshi-public-capability-boundary.md) — 定义可公开内容的边界，区分开源贡献与商业案例，不虚构客户。
- [月度服务合同 SOW 骨架](bid-document-realism/hardening/03-monthly-retainer-sow-skeleton.md) — 一页式 SOW 模板，包含范围、验收、排除事项、变更控制。

## Safety Boundary

This skill is suitable for coursework, internal drafting, and proposal-document quality review. For real procurement submission, replace all simulated materials with valid company credentials, signed authorizations, seals, and verified certificates.

Do not use this skill to fabricate official certificates, seals, identity documents, qualification claims, or winning guarantees. The attachment helper avoids OCR and does not print personal identifiers; sensitive IDs and financial images should be handled with care and excluded unless the bid format truly requires them.

## Validation

The skill folder was validated with Codex's skill validator:

```bash
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py bid-document-realism
```
