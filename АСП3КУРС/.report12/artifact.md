# Report 12 template contract

Reference: C:\Users\Denis\Desktop\ycheba\АSP(Осипян)\АСП3КУРС\Практическая работа №3 Баранов Денис Алексеевич.docx
SHA256: 2d9ceb3cca335e7f91c3770ac3c70fe18a53e9e5edaecb8d4d13c1cb44254e11
Reference rendering: reference.pdf and reference-render/page-1.png through page-7.png, Microsoft Word export then documents/render_docx.py rasterizer. Standard LibreOffice conversion failed because no bundled soffice exists in this Windows runtime.

## Page system and typography

One A4 portrait section, 210 x 297 mm. Margins top/bottom 20 mm, left 30 mm, right 15 mm. Header and footer distances 12.488 mm. No recurring header, footer or page number. No separate first page setting. Title leaf has university, college, specialty, qualification, discipline, sheet count, author and reviewer table, Moscow 2026. Preserve title table dimensions, invisible borders, alignment, names and underlining.

Body: source normal style a, directly formatted Times New Roman inherited from document defaults, black 14 pt, justified, no first-line indent, single line spacing, after 6 pt, keep lines. Goal and conclusion begin with bold labels; "Ход работы:" is bold. No numbered body headings, contents or bibliography. Source style a6 captions are overridden to black 12 pt nonitalic, centered. Image paragraphs centered with inline drawings. Clone body and caption paragraph properties. Allow images to grow to readable width up to 16.5 cm; source images were unusually small. Pair image with caption. Keep explanations beside corresponding figures and avoid captions at page tops separated from images.

## Slots and content flow

word/document.xml /w:document/w:body: first 21 direct paragraph children plus author table form the title leaf. Preserve source title except p[12] becomes practical work No 12, p[13] becomes API versioning theme and p[15] sheet count becomes NUMPAGES field. Keep Moscow paragraph's page break. Replace all body content from direct paragraph 21 onward with goal, "Ход работы:", connected descriptions and screenshots, conclusion. Remove all old authentication report body prose, old drawings and old placeholders. Reuse source patterns to add approximately 12-16 figures. New subject text must describe actual ProductsController, DTO mappings, API version settings, neutral Auth, narrow conflict resolver, operation dropdown, Swagger UI and verified responses/errors.

## Captions and fields

User explicitly requires Word native captions. Each figure caption must be Caption/a6 paragraph with "Рисунок " + SEQ Рисунок \\* ARABIC field + " - " + description, with cached sequential result. Refresh in Microsoft Word. Add Russian caption label to settings/w:captions if missing. Do not flatten fields. No em dash U+2014 anywhere in new report.

## Package preservation

Baseline inventory in reference-parts.json classifies every original zip member by SHA256 and size. Preserve every original member byte for byte except word/document.xml, word/_rels/document.xml.rels, word/settings.xml, docProps/core.xml, docProps/app.xml and [Content_Types].xml, which are editable for content, captions, metadata, new images. Existing styles, theme, numbering, font table, customXml items and relationships are preserve-only. Existing media parts can remain unused to avoid changing unrelated parts. Clone source document as zip and patch only editable parts; generate new image paragraphs in a staging document and append their image parts with unique names and relationships. Keep reference unchanged.

## Fidelity gates

Inspect every final page. Compare title leaf with reference; only number, theme and accurate sheet count may differ. Check all source preserve-only parts retain exact hashes; same page geometry and one section; no long dash, no placeholders or old auth report paragraphs. Number of drawings equals SEQ Рисунок fields, correctly cached and caption-styled; refresh Word fields and sheet count. Final DOCX is a new root-level file. Output only requested DOCX, QA images/PDF internal.
