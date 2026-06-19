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

## Safety Boundary

This skill is suitable for coursework, internal drafting, and proposal-document quality review. For real procurement submission, replace all simulated materials with valid company credentials, signed authorizations, seals, and verified certificates.

Do not use this skill to fabricate official certificates, seals, identity documents, qualification claims, or winning guarantees. The attachment helper avoids OCR and does not print personal identifiers; sensitive IDs and financial images should be handled with care and excluded unless the bid format truly requires them.

## Validation

The skill folder was validated with Codex's skill validator:

```bash
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py bid-document-realism
```
