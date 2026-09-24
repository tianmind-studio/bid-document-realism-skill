---
name: bid-document-realism
description: Use when creating, expanding, repairing, or reviewing Chinese 招标书、投标书、标书、投标文件、招投标课程作业 or bid/proposal DOCX deliverables, especially from scratch or when the user asks for 资格支撑、证书附件、人员组织架构、90天系统实施计划、持续提升建议、图片多一点、200页/100页要求、能否中标水平审核, or says the draft is 太机械、不像人写的、AI感太强、像小卡片、内容不足. Builds realistic tender/bid documents with natural prose, real-form structure, attachment handling, and self-audit loops.
---

# Bid Document Realism

## Purpose

Create or repair Chinese 招标书/投标书 so they read like credible procurement files rather than AI-expanded outlines. The deliverable should connect requirements, response, evidence, responsibility, timeline, acceptance, service, and attachments in a way a reviewer can score.

## Always Pair

- Use `document-quality-gate` for DOCX/formal-document creation, source-level checks, and render/PDF rules.
- If the user explicitly says PDF is not needed, do not export PDF; do source-level DOCX validation and state residual layout risk.
- If the user provides a benchmark sample such as 昆药, imitate structure and material logic, not company-specific facts.

## Full Creation Workflow

1. Fix the document target.
   - Clarify whether the task is 招标书, 投标书, or both.
   - Capture hard requirements: page total, implementation period, project name, budget/limit price, buyer, bidder, required attachments, images, and whether PDF is forbidden.
   - If details are missing and the user wants action, choose conservative placeholders and make the boundary explicit.

2. Build real bid-file structure before writing volume.
   - 招标书 required flow: 招标公告/邀请书, 投标人须知, 投标人须知前附表, 采购需求, 技术规格, 实施与验收要求, 资格条件, 评标办法, 合同主要条款, 投标文件格式.
   - 投标书 required flow: 投标函, 法定代表人/授权委托材料, 开标一览表, 分项报价表, 资格声明, 承诺函, 商务响应表, 技术响应表, 项目理解, 架构/方案, 90天实施计划, 人员组织, 质量/验收, 培训, 售后/SLA, 持续提升, 偏离表, 资质附件.
   - Use page breaks before major chapters, forms, and attachment groups, not after every small thought.

3. Write content as a procurement chain.
   - Every important claim should map to one or more of: response table, schedule, role, acceptance record, service record, proof material, or appendix item.
   - Use continuous prose for understanding, scenario analysis, implementation reasoning, risks, acceptance, training, and service.
   - Use tables only for comparable fields, quote tables, schedules, scoring, response matrices, forms, and acceptance checks.
   - Avoid solving page count with one-card-per-page loops or warehouse-sized synthetic tables.

4. Include realistic domain sections.
   - Project understanding: current-state assumptions, business scenarios, network/security boundaries, data center/office/dorm/library/training-lab differences.
   - Technical solution: topology, security domains, DDI, access control, endpoint/server protection, logging, configuration backup, cutover rollback.
   - 90-day implementation plan: startup, survey, design, delivery, installation, integration test, cutover, trial run, training, acceptance, handover.
   - Organization: project manager, site lead, network/security engineers, data/documentation role, after-sales role, RACI or responsibility narrative.
   - Acceptance and evidence: arrival check, installation record, integration test, cutover record, training record, handover list, problem ledger, service record.
   - Continuous improvement: strategy cleanup, address governance, log alerting, training refresh, inspection system, and next-stage optimization based on trial run/inspection records.

## Attachment And Image Handling

1. Preserve user assets in the project.
   - Copy WeChat/temp/download files to `assets/user_supplied/` or an equivalent project-local folder.
   - Extract archives into a project-local subfolder.
   - Integrate images through the generator/source when possible so regeneration does not lose them.

2. Classify before inserting.
   - topology/network diagrams -> technical solution or project understanding.
   - business license, qualification, credit, security, integration, ISO/ITSS/CCRC-like certificates -> qualification appendix.
   - legal representative ID, authorization/personnel proof -> legal representative, authorization, or personnel appendix.
   - bank cards, payment accounts, unrelated financial records -> exclude by default unless the user explicitly requires them and the document truly needs them.
   - Never quote ID numbers, addresses, bank/card numbers, phone numbers, or raw OCR-like personal details in chat or visible body text.

3. Phrase attachment boundaries honestly.
   - If materials are mock/coursework samples, label them clearly as `课程作业模拟样张` and `不得用于真实投标`.
   - If user-provided images appear real but provenance is not verified, use neutral captions such as `用户提供附件图片` or `待正式核验材料`.
   - Formal bidding must check subject name, certificate number, validity, scope, authorization object, signatures/seals, and project applicability.
   - Never fabricate real certificates, authorizations, seals, identity documents, official qualifications, or winning guarantees.

4. Size images for readability.
   - Wide topology diagrams: usually 14-15 cm.
   - Portrait certificates: usually 9-11.5 cm.
   - ID-card images: usually 8-13 cm, not stretched.
   - Keep images in color by default.

Optional helper:

```bash
python3 scripts/inventory_bid_attachments.py /path/to/assets_or_archive --json
```

## Anti-Mechanical Writing Rules

Ban or rewrite generator traces unless quoted from a source:

- `材料落点`, `输出物说明`, `本页用于`, `本章节用于`, `专题页`, `框架如下`, `本文从以下方面`, `细化说明`, `深化说明`.
- Repeated repair phrases: `从投标响应角度看`, `从采购评审角度看`, `需要同时回答`, `不宜只写成原则要求`.
- Repeated course/external-review perspective: do not keep saying 老师、课堂、课程作业版、课程作业评审口径.
- Repeated tail sentences like “如果……因此……” across many sections.

Humanize by making each paragraph answer a concrete review question:

- What site condition or requirement is being handled?
- Who is responsible?
- What record proves it?
- How is it checked at acceptance?
- How is it used after handover?

Keep some formal bid tone, but avoid uniform paragraph starts and repeated long sentences. Exact duplicate paragraphs or long sentences are a failure even when the document is long enough.

## Page-Count Requirements

When the user asks for 100 or 200 pages, meet the requirement with substantive material:

- Extend project understanding, technical solution, implementation records, acceptance evidence, training, service, attachments, and continuous improvement.
- Prefer appendix-book style process records over decorative pages.
- Do not inflate with huge generic tables, repeated headings, or page-card loops.
- Track estimated pages by body length, images, and table count if PDF render is not allowed.

## Self-Audit Loop

Do not treat generation as completion. Run an audit loop:

1. Generate or revise the DOCX/source.
2. Update a project-local revision/self-audit note.
3. Run structural checks: required sections, table count, image count, page estimate, package contents.
4. Run realism checks:
   - `python scripts/bid_realism_audit.py path/to/file.docx --kind tender`
   - `python scripts/bid_realism_audit.py path/to/file.docx --kind bid`
5. Scan for mechanical flags, risky handoff terms, repeated paragraphs, repeated long sentences, and unsupported qualification claims.
6. Fix and rerun until GO or clearly explained CONDITIONAL GO.

## Quality Bar

GO for coursework or simulated delivery means:

- Structure resembles a real procurement file.
- Required forms, 90-day plan, organization, acceptance, service, continuous improvement, and qualification appendix are present.
- Page target is supported by meaningful text, figures, forms, and attachment logic.
- Simulated materials are clearly bounded.
- The document avoids obvious AI-generated page-card rhythm.

Real procurement remains CONDITIONAL until real valid credentials, authorizations, seals, signatures, and official submission formatting are supplied and verified.

## Hardening References

For additional quality control guidance, see `hardening/`:

- `01-enterprise-digital-security-bid-water-checklist.md` — 五类水分识别 + 可验证证据改写 + 10 问自查
- `02-bianyi-xianshi-public-capability-boundary.md` — 绿灯/红灯/灰区边界；开源≠商业案例；不虚构客户
- `03-monthly-retainer-sow-skeleton.md` — 一页式 SOW：范围、验收、排除、变更控制

## Scripts

Use the bundled realism audit:

```bash
python scripts/bid_realism_audit.py path/to/file.docx --kind bid
python scripts/bid_realism_audit.py path/to/file.docx --kind tender
```

Use the attachment inventory helper when the user gives many images or archives:

```bash
python scripts/inventory_bid_attachments.py /path/to/folder_or_archive --json
```
