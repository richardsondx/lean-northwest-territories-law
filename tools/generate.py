#!/usr/bin/env python3
"""Generate NWT structure and position-based reference records from GNWT PDFs.

Input law text is read only from the official PDF paths in sources/catalogue.json.
Poppler word coordinates determine language/page mode before line text is assembled.
"""
from __future__ import annotations

import collections
import importlib.util
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import layout  # noqa: E402

CATALOGUE = ROOT / "sources" / "catalogue.json"
MANIFEST = ROOT / "src-data" / "download-manifest.json"
OUT = ROOT / "results" / "generated.json"
COUNT_OUT = ROOT / "results" / "counts.json"
STATUS_OUT = ROOT / "results" / "status.json"

SECTION_RE = re.compile(r"^\s*(\d+(?:\.\d+)*(?:[A-Z])?)\.\s+(.*)$")
SECTION_INLINE_RE = re.compile(r"^\s*(.{1,58}?)\s+(\d+(?:\.\d+)*(?:[A-Z])?)\.\s+(?=[A-Za-zÀ-Ý(])")
SECTION_PLAIN_RE = re.compile(r"^\s*(\d+(?:\.\d+)+)\s+([A-ZÀ-Ý].*)$")
PART_RE = re.compile(r"^\s*(?:PART|PARTIE)\s+([IVXLCDM]+|\d+[A-Z]?)\b", re.I)
SCHEDULE_RE = re.compile(r"^\s*(?:SCHEDULE|ANNEXE)\s+([A-Z0-9]+(?:[.-][A-Z0-9]+)*)\b", re.I)
REF_RE = re.compile(
    r"\b(?:sections?|ss?\.?|subsections?|articles?|paragraphs?|paragraphes?|alin[eé]as?|clauses?|sous-alin[eé]as?)\s+"
    r"(\d+(?:\.\d+)*(?:\([A-Za-z0-9]+\))?)", re.I)
PART_REF_RE = re.compile(r"\b(?:parts?|parties?)\s+([IVXLCDM]+|\d+)\b", re.I)
LABEL_RE = re.compile(r"\d+(?:\.\d+)*(?:\([A-Za-z0-9]+\))?")
CHAPTER_RE = re.compile(r"\b(?:S\.?N\.?W\.?T\.?|L\.?T\.?N\.?O\.?)\s*(\d{4})\s*,?\s*(?:c\.?|ch\.?)\s*([A-Z0-9.-]+)", re.I)
BLOCK_PATTERNS = [
    ("relatedProvisions", re.compile(r"related\s+provisions|dispositions\s+connexes", re.I)),
    ("amendmentsNotInForce", re.compile(r"amendments?\s+not\s+in\s+force|modifications?\s+non\s+en\s+vigueur", re.I)),
    ("historicalNote", re.compile(r"historical\s+note|note\s+historique", re.I)),
]


def normalize(text: str) -> str:
    raw = unicodedata.normalize("NFKD", text.casefold())
    plain = "".join(c for c in raw if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", plain).strip()


def slug(text: str) -> str:
    return normalize(text).replace(" ", "-") or "instrument"


def page_language_lines(document: dict) -> tuple[dict[str, list[dict]], list[dict]]:
    out = {"en": [], "fr": []}
    classes = []
    for page in document["pages"]:
        mode = page["layoutMode"]
        for fault in page["splitClasses"]:
            classes.append({"page": page["page"], "class": fault})
        if any(fault.endswith("language-ambiguous") for fault in page["splitClasses"]):
            # Do not invent a bilingual split for a page whose whole-page
            # language could not be established. Keep it in the audit log.
            continue
        for lang in ("en", "fr"):
            for line in page["columns"][lang]:
                x_min = line["boxes"][0][0] if line["boxes"] else 0.0
                out[lang].append({"page": page["page"], "y": line["y"], "xMin": x_min,
                                  "mode": mode, "text": line["text"], "boxes": line["boxes"],
                                  "wordBoxes": line.get("wordBoxes", [])})
    return out, classes


def is_toc_page(lines: list[dict], page: int) -> bool:
    page_text = " ".join(x["text"] for x in lines if x["page"] == page)
    folded = normalize(page_text)
    return "table of contents" in folded or "table des matieres" in folded


def split_cited_labels(label: str, text: str, after: int) -> list[str]:
    labels = [label]
    tail = text[after:after + 48]
    range_match = re.match(r"\s*(?:to|through|a|jusqu a)\s+(\d+(?:\.\d+)*(?:\([A-Za-z0-9]+\))?)", normalize_range_text(tail), re.I)
    if range_match:
        end = range_match.group(1)
        # Provincial assessment manuals use fixed-width dotted item codes,
        # not a continuous sequence of NWT section numbers. Preserve the
        # cited endpoints instead of expanding every code between them.
        if "." in label and any(len(component) >= 3 for component in label.split(".")):
            return [label, end]
        labels.extend(expand_range(label, end))
        return list(dict.fromkeys(labels))
    # Numbered lists commonly share one introductory "sections/articles" word.
    list_match = re.match(r"\s*(?:(?:and|et|or|ou|,)\s*(?:sections?\s+|articles?\s+)?(\d+(?:\.\d+)*(?:\([A-Za-z0-9]+\))?))", tail, re.I)
    if list_match:
        labels.append(list_match.group(1))
    return list(dict.fromkeys(labels))


def normalize_range_text(text: str) -> str:
    return text.replace("à", "a").replace("’", "'")


def box_x_at_char(line: dict, text: str, offset: int) -> float:
    boxes = line.get("boxes", [])
    word_index = len(text[:offset].split())
    return boxes[word_index][0] if word_index < len(boxes) else (boxes[-1][0] if boxes else 0.0)


def expand_range(start: str, end: str) -> list[str]:
    if "(" in start or "(" in end:
        return [end]
    a = start.split(".")
    b = end.split(".")
    if len(a) == len(b) and a[:-1] == b[:-1]:
        try:
            lo, hi = int(a[-1]), int(b[-1])
            if 0 <= hi - lo <= 100:
                return [".".join(a[:-1] + [str(n)]) for n in range(lo + 1, hi + 1)]
        except ValueError:
            pass
    if len(a) == 1 and len(b) == 1:
        try:
            lo, hi = int(a[0]), int(b[0])
            if 0 <= hi - lo <= 100:
                return [str(n) for n in range(lo + 1, hi + 1)]
        except ValueError:
            pass
    return [end]


def heading_context(text: str, current_schedule: str | None) -> tuple[str | None, str | None, str | None]:
    # Only an all-caps printed heading changes statutory context. Ordinary
    # prose such as "Schedule A, and ..." is not a heading, even at line start.
    if text != text.upper():
        return None, current_schedule, None
    schedule = SCHEDULE_RE.match(text)
    if schedule:
        token = schedule.group(1).upper()
        return f"schedule:{token}", token, None
    part = PART_RE.match(text)
    if part:
        token = part.group(1).upper()
        if current_schedule:
            return f"schedule:{current_schedule}/part:{token}", current_schedule, token
        return f"part:{token}", None, token
    return None, current_schedule, None


def subdivision_markers(text: str, indent_x: float = 0.0, parent_indent: float | None = None) -> list[dict]:
    out = []
    rest = text.lstrip()
    patterns = [re.compile(r"^\((\d+[A-Za-z]?(?:\.\d+)*)\)\s*"),
                re.compile(r"^\(([IVXLCDMivxlcdm]{2,})\)\s*"),
                re.compile(r"^\(([A-Za-z])\)\s*"), re.compile(r"^([A-Za-z])\)\s*")]
    parent = None
    while rest:
        found = False
        for pattern in patterns:
            match = pattern.match(rest)
            if match:
                token = match.group(1)
                if token[0].isdigit():
                    kind = "ss"
                else:
                    lower = token.lower()
                    roman = len(lower) > 1 and all(c in "ivxlcdm" for c in lower)
                    roman_single_nested = lower in "ivxlcdm" and (parent == "p" or
                                                                   (parent_indent is not None and indent_x > parent_indent + 5))
                    kind = "sp" if roman or roman_single_nested else "p"
                marker = {"kind": kind, "label": match.group(0).strip()}
                out.append(marker)
                parent = kind
                rest = rest[match.end():]
                found = True
                break
        if not found:
            break
    return out


def named_aliases(catalogue_rows: list[dict], parsed: list[dict]) -> dict[str, set[str]]:
    aliases = collections.defaultdict(set)
    for row, rec in zip(catalogue_rows, parsed):
        inst_id = rec["id"]
        for alias in (row["title"], rec.get("titleFr")):
            if alias and len(normalize(alias)) > 5:
                aliases[normalize(alias)].add(inst_id)
    return aliases


def named_target(text: str, citation_end: int, aliases: dict[str, set[str]]) -> str | None:
    around = normalize(text if citation_end >= len(text)
                       else text[max(0, citation_end - 120):citation_end + 220])
    matches = []
    for alias, ids in aliases.items():
        if alias in around:
            # Prefer the longest exact instrument title in the citation's local text.
            matches.extend((len(alias), inst_id) for inst_id in ids)
        elif len(alias) > 30 and alias[:30] in around:
            # Long French titles can wrap at the language-column edge. A
            # distinctive 30-character prefix is enough to identify a unique
            # instrument without requiring the final words to be on the same
            # extracted line.
            matches.extend((30, inst_id) for inst_id in ids)
        elif len(alias) > 35 and len(ids) == 1:
            # In a bilingual PDF, another line in the same language can be
            # interleaved between the beginning and end of a wrapped title.
            # Match a long, distinctive prefix and suffix with at most eight
            # intervening words in the local citation window.
            words = alias.split()
            prefix = " ".join(words[:3])
            suffix = " ".join(words[-6:])
            if prefix in around:
                pattern = re.escape(prefix) + r"(?:\s+[a-z0-9]+){0,8}\s+" + re.escape(suffix)
                if re.search(pattern, around):
                    matches.append((30, next(iter(ids))))
    return max(matches)[1] if matches else None


def unresolved_external_target(text: str) -> str | None:
    """Keep named predecessor statutes outside the current catalogue external."""
    if re.search(r"\bChild Welfare Act\b", text):
        return "external-child-welfare-act"
    if re.search(r"\bLoi sur la protection de l’enfance\b|\bLoi sur la protection de l'enfance\b", text, re.I):
        return "external-child-welfare-act"
    return None


def infer_parent_act(row: dict, catalogue_rows: list[dict], records: list[dict]) -> str | None:
    """Infer a regulation's Act alias only when one catalogue Act is the unique lexical match."""
    if row.get("instrument_type") == "Act":
        return None
    sibling = re.sub(r"\.r\d+\.pdf$", ".a.pdf", row.get("source_filename", ""), flags=re.I)
    sibling_match = [record["id"] for candidate, record in zip(catalogue_rows, records)
                     if candidate.get("instrument_type") == "Act" and candidate.get("source_filename") == sibling]
    if len(sibling_match) == 1:
        return sibling_match[0]
    ignored = {"act", "regulation", "regulations", "order", "delegation", "the", "and", "of", "for", "to", "territorial"}
    source = set(normalize(row["title"]).split()) - ignored
    scores = []
    for candidate, record in zip(catalogue_rows, records):
        if candidate.get("instrument_type") != "Act" or record.get("error"):
            continue
        target = set(normalize(candidate["title"]).split()) - ignored
        overlap = len(source & target)
        if overlap:
            scores.append((overlap, record["id"]))
    if not scores:
        return None
    maximum = max(score for score, _ in scores)
    best = {inst_id for score, inst_id in scores if score == maximum}
    return next(iter(best)) if len(best) == 1 else None


def parse_language(lines: list[dict], lang: str, own_id: str, aliases: dict[str, set[str]]) -> dict:
    pages = sorted({x["page"] for x in lines})
    toc_pages = {page for page in pages if is_toc_page(lines, page)}
    sections = []
    parts = []
    raw_refs = []
    chapter_mentions = []
    defined_act_title = None
    context = "body"
    schedule_token = None
    part_token = None
    current_section = None
    current_block = "operative"
    table_mode = False
    form_mode = False
    fee_list_mode = False
    toc_mode = False

    for line_index, line in enumerate(lines):
        text = re.sub(r"\s+", " ", line["text"]).strip()
        if not text:
            continue
        alias_context = " ".join(
            re.sub(r"\s+", " ", neighbor["text"]).strip()
            for neighbor in lines[max(0, line_index-2):line_index+3]
            if neighbor["page"] == line["page"]
        )
        if line["page"] in toc_pages:
            toc_mode = True
            continue

        base_x = 324.0 if lang == "fr" and line["mode"] == "side-by-side" else 72.0
        section_match = SECTION_RE.match(text)
        inline_match = SECTION_INLINE_RE.match(text) if line["xMin"] <= base_x + 4 else None
        if inline_match:
            prefix = inline_match.group(1)
            # A trailing number in a printed amendment/citation sentence can
            # mimic an inline marginal designation (e.g., "articles 56 et 57.").
            if (re.search(r"\b(?:articles?|sections|paragraphs|paragraphes|alin[eé]as?|sous-alin[eé]as)\b", prefix, re.I)
                    or re.search(r"\$\s*\d*\s*$", prefix)):
                inline_match = None
            elif box_x_at_char(line, text, inline_match.start(2)) > base_x + 40:
                inline_match = None
        plain_match = SECTION_PLAIN_RE.match(text)
        body_start = bool(section_match or inline_match or plain_match)
        enactment = re.search(r"\b(?:enacts?\s+as\s+follows|makes?\s+(?:these|the\s+following|this)\s+(?:act|regulations?)|édicte\s+ce\s+qui\s+suit|prend\s+le\s+présent\s+règlement)\b", text, re.I)
        if toc_mode:
            if body_start or enactment:
                toc_mode = False
            else:
                continue
        for match in CHAPTER_RE.finditer(text):
            chapter_mentions.append({"year": match.group(1), "chapter": match.group(2), "page": line["page"]})
        act_def = re.search(r'["“]Act["”]\s+means\s+(?:the\s+)?([^;,.]+)', text, re.I)
        loi_def = re.search(r'«Loi»\s+(?:La\s+)?([^;,.]+)', text, re.I)
        if act_def:
            defined_act_title = act_def.group(1).strip()
        elif loi_def:
            defined_act_title = loi_def.group(1).strip()

        new_block = next((name for name, pattern in BLOCK_PATTERNS if pattern.search(text)), None)
        if new_block:
            current_block = new_block
            table_mode = False
        elif re.match(r"^\s*(?:TABLE|TABLEAU)\s+\d+\b", text, re.I) and line["xMin"] >= base_x + 70:
            table_mode = True
        elif text == text.upper() and re.match(r"^\s*(?:COLUMN\s+I(?:\s+COLUMN\s+II)?|PUBLIC\s+BODY\b|MAXIMUM\s+FEES\b|COLONNE\s+I(?:\s+COLONNE\s+II)?|ORGANISME\s+PUBLIC\b|FRAIS\s+MAXIMAUX\b)\s*$", text):
            # GNWT schedules often contain tabular lists without a TABLE label.
            # Their column headings still identify the subsequent numerals as
            # row/item numbers rather than statutory section designations.
            table_mode = True
        if schedule_token and context.startswith("schedule:") and re.match(r"^\s*(?:FORM|FORMULE)\s+\d+", text, re.I):
            form_mode = True
        next_context, schedule_token, part_token = heading_context(text, schedule_token)
        if next_context:
            part_heading = PART_RE.match(text)
            if part_heading:
                part_context = f"schedule:{schedule_token}" if schedule_token else "body"
                marker = {"context": part_context, "label": part_token}
                if marker not in parts:
                    parts.append(marker)
            context = next_context
            current_section = None
            table_mode = False
            form_mode = False
            fee_list_mode = False
        group_heading = re.match(r"^\s*([A-Z](?:\.\d+)?)\.\s+[A-ZÀ-Ý]", text)
        if schedule_token and group_heading and not text.upper().startswith(("SCHEDULE", "ANNEXE")):
            # Lettered schedule groups (often source Acts or tariff classes)
            # restart item 1. Keep that enclosing group in the identity so
            # list item 1 under group A differs from item 1 under group B.
            context = f"schedule:{schedule_token}/group:{group_heading.group(1)}"
            current_section = None

        # The first printed word of a section heading is aligned with the
        # instrument's section-number margin, unlike paragraph/subsection text.
        # Numbered rows beneath a printed TABLE/TABLEAU heading are table
        # data, not section designations (e.g. Petroleum Lands Royalty Regs,
        # Schedule B, Tables 1–4).
        starts_numbered_item = bool(re.match(r"^\s*\d+\.\s+", text))
        fee_evidence = bool(starts_numbered_item and
                            ("$" in text or re.search(r"\.{4,}|\bcost incurred\b|\bfrais engag[eé]s?\b", text, re.I)))
        if schedule_token and fee_evidence:
            fee_list_mode = True
        fee_or_dotted_item = fee_evidence or (schedule_token is not None and fee_list_mode and starts_numbered_item)
        if table_mode or form_mode or fee_or_dotted_item:
            section_match = inline_match = plain_match = None
        if section_match:
            label, heading = section_match.group(1), section_match.group(2)
        elif inline_match:
            heading, label = inline_match.group(1).strip(), inline_match.group(2)
        elif plain_match:
            label, heading = plain_match.group(1), plain_match.group(2)
        else:
            label = heading = None
        if label and heading and line.get("mode") == "side-by-side" and line.get("wordBoxes") and not inline_match:
            # In GNWT's tabular bilingual typography, the section number and
            # operative sentence start at the inner edge of each language
            # column while the marginal heading sits at its outer edge on the
            # same baseline. Use the positioned words at that outer edge for
            # the heading instead of folding the body sentence into it.
            title_x = base_x + (212 if lang == "fr" else 160)
            title_words = [w["text"] for w in line["wordBoxes"] if w["xMin"] >= title_x]
            if title_words:
                for following in lines[line_index + 1:line_index + 20]:
                    if following["page"] != line["page"] or following["y"] - line["y"] > 90:
                        break
                    next_text = re.sub(r"\s+", " ", following["text"]).strip()
                    if SECTION_RE.match(next_text) or SECTION_PLAIN_RE.match(next_text) or SECTION_INLINE_RE.match(next_text):
                        break
                    next_words = following.get("wordBoxes", [])
                    trailing_words = [w for w in next_words if w["xMin"] >= title_x]
                    if trailing_words:
                        title_words.extend(w["text"] for w in trailing_words)
                    elif following["xMin"] < base_x - 10:
                        break
                candidate_heading = " ".join(title_words)
                if re.search(r"[A-Za-zÀ-ÿ]", candidate_heading):
                    heading = candidate_heading
        elif label and heading and inline_match and line.get("mode") == "side-by-side":
            # In the other common layout, the marginal title precedes the
            # section number at the outer edge (e.g. “Best interests 3.”).
            # Join its wrapped caption lines, which remain outside the body
            # column, while leaving the operative sentence after the number
            # out of the heading.
            title_words = heading.split()
            for following in lines[line_index + 1:line_index + 20]:
                if following["page"] != line["page"] or following["y"] - line["y"] > 90:
                    break
                next_text = re.sub(r"\s+", " ", following["text"]).strip()
                if SECTION_RE.match(next_text) or SECTION_PLAIN_RE.match(next_text) or SECTION_INLINE_RE.match(next_text):
                    break
                next_boxes = following.get("wordBoxes", [])
                outer_words = [w for w in next_boxes if w["xMin"] < base_x + 20]
                if outer_words:
                    title_words.extend(w["text"] for w in outer_words)
                    if len(title_words) >= 12:
                        break
            heading = " ".join(title_words)
        if label and int(re.match(r"\d+", label).group(0)) > 999:
            # Four-digit years in amendment credits can sit on the same line
            # as a marginal heading; they are not statutory section labels.
            label = heading = None
        if label and "." in label and any(len(component) >= 3 for component in label.split(".")):
            # Dotted codes with three-digit components in quoted provincial
            # schedules are not NWT section designations (e.g. Alberta
            # 1.160.020 in a tax table).
            label = heading = None
        if label and heading and not re.search(r"[A-Za-zÀ-ÿ]", heading):
            # Numbered rows/page counters have no statutory heading text.
            label = heading = None
        if label:
            current_section = {
                "context": context, "label": label,
                "heading": re.sub(r"(?<=[A-Za-zÀ-ÿ])-\s+(?=[a-zà-ÿ])", "", heading.strip(" .–—")) if heading else "",
                "subdivisions": [], "page": line["page"],
            }
            sections.append(current_section)

        is_table_heading = bool(re.match(r"^\s*(?:TABLE|TABLEAU)\s+\d+\b", text, re.I))
        if current_section or is_table_heading:
            subdivision_text = (section_match.group(2) if section_match else
                                text[inline_match.end(2):] if inline_match else
                                plain_match.group(2) if plain_match else text)
            marker_indent = line["xMin"]
            initial_marker = re.search(r"\(\d+[A-Za-z]?(?:\.\d+)*\)\s+(?=[A-ZÀ-Ý])", subdivision_text) if label else None
            if initial_marker:
                subdivision_text = subdivision_text[initial_marker.start():]
            elif current_section and not label:
                # On some side-by-side pages an English marginal title is
                # followed by the subsection number before the operative
                # sentence (e.g. “Sealed (2) After ...”). Recover only the
                # number in the narrow gutter between the title and body text;
                # amendment citations elsewhere on the line do not qualify.
                gutter_marker = None
                if line.get("mode") == "side-by-side" and line.get("wordBoxes"):
                    words = line["wordBoxes"]
                    for wi, word in enumerate(words):
                        if (base_x + 25 <= word["xMin"] <= base_x + 55
                                and re.fullmatch(r"\(\d+(?:\.\d+)*[A-Za-z]?\)", word["text"])
                                and any(w["xMin"] < base_x - 10 for w in words[:wi])
                                and any(w["xMin"] > base_x + 55 for w in words[wi + 1:])):
                            gutter_marker = word["text"]
                            break
                if gutter_marker:
                    subdivision_text = gutter_marker
                    marker_indent = base_x + 25
                marginal_subsection = re.search(r":\s*(\(\d+[A-Za-z]?(?:\.\d+)*\))\s+(?=[A-ZÀ-Ý])", text)
                if gutter_marker:
                    pass
                elif marginal_subsection:
                    subdivision_text = text[marginal_subsection.start(1):]
                else:
                    marginal_paragraph = re.search(r"\(([A-Za-z])\)\s+", text)
                    if (marginal_paragraph and line["xMin"] < base_x and
                            box_x_at_char(line, text, marginal_paragraph.start()) >= base_x + 35):
                        subdivision_text = text[marginal_paragraph.start():]
                        marker_indent = box_x_at_char(line, text, marginal_paragraph.start())
            markers = subdivision_markers(subdivision_text, marker_indent, current_section.get("_lastParagraphIndent") if current_section else None)
            if current_section and markers:
                current_section["subdivisions"].extend(markers)
                if any(marker["kind"] == "p" for marker in markers):
                    current_section["_lastParagraphIndent"] = marker_indent
            table_flag = table_mode or is_table_heading
            for cite in REF_RE.finditer(text):
                cited_label = cite.group(1)
                dotted_label = re.sub(r"\([A-Za-z0-9]+\)$", "", cited_label)
                external_hint = (unresolved_external_target(text)
                                 or unresolved_external_target(alias_context))
                alberta_schedule = bool(re.search(
                    r"\bAlberta\s+Schedule\b|\bannexe(?:\s+\d+)?\s+(?:de\s+)?l['’]?\s*Alberta\b",
                    text + " " + alias_context, re.I))
                dotted_provincial_code = "." in dotted_label and any(
                    len(component) >= 3 for component in dotted_label.split("."))
                if dotted_provincial_code and not alberta_schedule:
                    continue
                target_id = None
                cite_tail = text[cite.end():cite.end() + 120]
                if not re.search(r"\bof the Act\b|\bde la Loi\b|\bde cette Loi\b|\bof this Act\b|\bde la présente loi\b", cite_tail, re.I):
                    target_id = ("external-alberta-assessment-manual-schedule"
                                 if alberta_schedule and dotted_provincial_code else
                                 named_target(text, cite.end(), aliases) or external_hint)
                elif external_hint:
                    # An old statute can be named after a generic “of the Act”
                    # phrase. Retain it as a predecessor citation instead of
                    # resolving the number against the current instrument.
                    target_id = external_hint
                if target_id is None:
                    target_id = own_id
                labels = split_cited_labels(cited_label, text, cite.end())
                if alberta_schedule and dotted_provincial_code and len(labels) == 1:
                    wrapped_range = re.search(
                        re.escape(cited_label) + r"\s*(?:to|through|à|jusqu['’]?à)\s+(\d+(?:\.\d+){2})",
                        alias_context, re.I)
                    if wrapped_range:
                        labels.append(wrapped_range.group(1))
                for target_label in labels:
                    raw_refs.append({
                        "sourceSectionPos": len(sections) - 1 if current_section and not is_table_heading else None,
                        "sourceContext": current_section["context"] if current_section and not is_table_heading else context,
                        "sourceLabel": current_section["label"] if current_section and not is_table_heading else (re.match(r"^\s*((?:TABLE|TABLEAU)\s+\d+)", text, re.I).group(1)),
                        "targetInstrument": target_id,
                        "targetSectionContext": current_section["context"] if current_section and target_id == own_id else context if target_id == own_id else "body",
                        "targetSection": re.match(r"\d+(?:\.\d+)*", target_label).group(0),
                        "kind": "internal" if target_id == own_id else "external",
                        "block": "table" if table_flag else current_block,
                        "page": line["page"], "text": text, "aliasContext": alias_context,
                        "citationEnd": cite.end(),
                    })
            if current_section and not is_table_heading:
                for cite in PART_REF_RE.finditer(text):
                    target_part = cite.group(1)
                    if target_part.isalpha() and not target_part.isupper():
                        continue
                    target_id = (named_target(text, cite.end(), aliases)
                                 or named_target(alias_context, len(alias_context), aliases)
                                 or own_id)
                    target_part = target_part.upper()
                    raw_refs.append({
                        "sourceSectionPos": len(sections) - 1,
                        "sourceContext": current_section["context"], "sourceLabel": current_section["label"],
                        "targetInstrument": target_id, "targetPartPos": None,
                        "targetSectionContext": "body", "targetSection": target_part,
                        "targetPositionKind": "part", "kind": "internal" if target_id == own_id else "external",
                        "block": current_block, "page": line["page"], "text": text,
                        "aliasContext": alias_context, "citationEnd": cite.end(),
                    })

    # Preserve repeated labels: (a) may restart under a later subsection.
    for section in sections:
        section.pop("_lastParagraphIndent", None)
    return {"parts": parts, "sections": sections, "definedActTitle": defined_act_title, "rawReferences": raw_refs,
            "chapterMentions": chapter_mentions, "tocPagesSkipped": sorted(toc_pages)}


def chapter_id(lines: list[dict], language: str) -> str | None:
    for line in lines[:40]:
        text = line["text"]
        match = CHAPTER_RE.search(text)
        if match:
            return f"{match.group(1)}:{match.group(2).upper()}"
    return None


def french_cover_title(lines: list[dict], source_title: str) -> str | None:
    """Join wrapped all-caps French cover titles for cross-language aliases."""
    page_one = [line for line in lines if line["page"] <= 3]
    source_folded = normalize(source_title)
    if "regulation" in source_folded:
        prefixes = ("reglement",)
    elif "order" in source_folded:
        prefixes = ("arrete", "ordonnance", "decret")
    elif "act" in source_folded:
        prefixes = ("loi", "charte")
    else:
        prefixes = ("loi", "reglement", "arrete", "ordonnance", "decret", "charte")
    start = None
    for i, line in enumerate(page_one):
        text = line["text"].strip()
        folded = normalize(text)
        if (text and any(ch.isalpha() for ch in text) and text == text.upper()
                and any(re.match(rf"^{prefix}\b", folded) for prefix in prefixes)):
            start = i
            break
    if start is None:
        return next((line["text"] for line in page_one[:20] if len(line["text"]) > 5), None)
    title = [page_one[start]["text"].strip()]
    previous = page_one[start]
    for line in page_one[start + 1:]:
        text = line["text"].strip()
        if line["page"] != previous["page"] or line["y"] - previous["y"] > 18:
            break
        if (not text or text != text.upper()
                or re.match(r"^(?:LTNO|SNWT|TR|SI|R(?:\.R\.)?|D|A)-?\s*\d", text, re.I)):
            break
        title.append(text)
        previous = line
    return " ".join(title)


def parse_instrument(index: int, row: dict, manifest: dict, aliases: dict[str, set[str]], chapters: list[dict]) -> dict:
    rec = manifest.get(index)
    if not rec or rec.get("error") or not rec.get("file"):
        return {"id": f"missing-{index:04d}-{slug(row['title'])}", "title": row["title"], "type": row["instrument_type"],
                "source": row["pdf_url"], "sourcePathClass": row["path_class"], "error": (rec or {}).get("error", "not downloaded"),
                "en": {"sections": [], "references": []}, "fr": {"sections": [], "references": []}}
    inst_id = f"{row['instrument_type'].lower()}-{slug(row['title'])}-{index:04d}"
    doc = layout.split_pdf(ROOT / rec["file"])
    lines_by_lang, split_classes = page_language_lines(doc)
    parsed = {}
    for lang in ("en", "fr"):
        parsed[lang] = parse_language(lines_by_lang[lang], lang, inst_id, aliases)
    chapter = chapter_id(lines_by_lang["en"], "en") or chapter_id(lines_by_lang["fr"], "fr")
    for key, value in parsed.items():
        value["chapterMentions"] = list({(m["year"], m["chapter"], m["page"]): m for m in value["chapterMentions"]}.values())
    mode_counts = collections.Counter(p["layoutMode"] for p in doc["pages"])
    language_counts = collections.Counter(p["wholePageLanguage"] for p in doc["pages"] if p["wholePageLanguage"])
    return {
        "id": inst_id, "catalogueIndex": index, "title": row["title"], "type": row["instrument_type"],
        "source": row["pdf_url"], "catalogueUrl": row["catalogue_url"],
        "sourcePathClass": row["path_class"], "sourceFilename": row["source_filename"],
        "retrievalSha256": rec.get("sha256"), "pdfPages": len(doc["pages"]), "chapter": chapter,
        "titleFr": french_cover_title(lines_by_lang["fr"], row["title"]),
        "splitClasses": split_classes, "pageModes": dict(mode_counts), "wholePageLanguages": dict(language_counts),
        "pageLayoutAudit": [{"page": p["page"], "mode": p["layoutMode"],
                             "language": p["wholePageLanguage"], "languageScores": p["languageScores"],
                             "coordinateEvidence": p["modeEvidence"], "splitClasses": p["splitClasses"]}
                            for p in doc["pages"]],
        "en": parsed["en"], "fr": parsed["fr"], "error": None,
    }


def resolve_references(records: list[dict], aliases: dict[str, set[str]]) -> dict:
    directories = {}
    for lang in ("en", "fr"):
        entries = [x for x in records if not x.get("error")]
        directories[lang] = {x["id"]: (position, x[lang]["sections"], x[lang].get("parts", [])) for position, x in enumerate(entries)}
        for instrument in entries:
            for ref in instrument[lang]["rawReferences"]:
                citation_end = ref.get("citationEnd", len(ref["text"]))
                tail = ref["text"][citation_end:citation_end + 120]
                local_context = ref.get("aliasContext", ref["text"])
                normalized_context = " ".join(local_context.split())
                normalized_line = " ".join(ref["text"].split())
                line_start = normalized_context.find(normalized_line)
                if line_start >= 0:
                    citation_at = line_start + min(citation_end, len(normalized_line))
                    local_window = normalized_context[max(line_start, citation_at - 120):citation_at + 260]
                else:
                    local_window = ref["text"]
                if re.search(r"\bof this Act\b|\bof these Regulations?\b|\bde la présente loi\b|\bdu présent règlement\b", tail, re.I):
                    named_id = instrument["id"]
                else:
                    named_id = unresolved_external_target(ref["text"])
                    if not named_id:
                        named_id = named_target(ref["text"], citation_end, aliases)
                    if not named_id:
                        # Titles and generic Act references can wrap to an
                        # adjacent line. Keep the lookup close to the citation
                        # so an unrelated neighbouring title cannot take over.
                        named_id = named_target(local_window, len(local_window), aliases)
                    if not named_id:
                        named_id = unresolved_external_target(local_window)
                    if not named_id and re.search(
                            r"\bof the Act\b|\bde la Loi\b|\bde cette Loi\b", local_window, re.I):
                        named_id = instrument[lang].get("definedActTarget")
                if not named_id:
                    named_id = unresolved_external_target(ref["text"])
                if not named_id:
                    named_id = unresolved_external_target(local_context)
                if named_id and named_id != instrument["id"]:
                    ref["targetInstrument"] = named_id
                    ref["targetSectionContext"] = "body"
                    ref["kind"] = "external"
                target_id = ref["targetInstrument"]
                target = directories[lang].get(target_id)
                target_context = ref["targetSectionContext"]
                target_label = ref["targetSection"]
                target_pos = len(target[1]) if target else 0
                target_part_pos = None
                if ref.get("targetPositionKind") == "part":
                    part_candidates = [(i, p) for i, p in enumerate(target[2]) if p["label"] == target_label] if target else []
                    exact_parts = [(i, p) for i, p in part_candidates if p["context"] == target_context]
                    chosen = exact_parts if exact_parts else part_candidates
                    if len(chosen) == 1:
                        target_part_pos, target_part = chosen[0]
                        target_context = target_part["context"]
                    else:
                        target_part_pos = len(target[2]) if target else 0
                    target_pos = 0
                else:
                    if target:
                        candidates = [(i, s) for i, s in enumerate(target[1]) if s["label"] == target_label]
                        exact = [(i, s) for i, s in candidates if s["context"] == target_context]
                        if len(exact) == 1:
                            target_pos, target_context = exact[0][0], exact[0][1]["context"]
                        elif ref.get("block") == "table":
                            # Tables are often in a later schedule while their
                            # headings cite the operative body provisions. If
                            # an exact schedule-local label is absent, prefer
                            # the unique non-schedule provision; schedule
                            # amendment text with the same number stays
                            # separate and is never guessed as the target.
                            operative = [(i, s) for i, s in candidates
                                         if not s["context"].startswith("schedule:")]
                            if len(operative) == 1:
                                target_pos, target_context = operative[0][0], operative[0][1]["context"]
                            elif len(candidates) == 1:
                                target_pos, target_context = candidates[0][0], candidates[0][1]["context"]
                            else:
                                target_pos = len(target[1])
                        elif len(candidates) == 1:
                            target_pos, target_context = candidates[0][0], candidates[0][1]["context"]
                        elif candidates:
                            same_family = [(i, s) for i, s in candidates if s["context"].startswith("body") == ref["sourceContext"].startswith("body")]
                            if len(same_family) == 1:
                                target_pos, target_context = same_family[0][0], same_family[0][1]["context"]
                            else:
                                target_pos = len(target[1])
                        else:
                            target_pos = len(target[1])
                ref["targetSectionContext"] = target_context
                ref["targetInstrumentPos"] = target[0] if target else len(directories[lang])
                ref["targetSectionPos"] = target_pos
                ref["targetPartPos"] = target_part_pos
                if ref.get("targetPositionKind") == "part":
                    ref["dangling"] = not bool(target and target_part_pos is not None and target_part_pos < len(target[2]) and target[2][target_part_pos]["context"] == target_context and target[2][target_part_pos]["label"] == target_label)
                else:
                    ref["dangling"] = not bool(target and target_pos < len(target[1]) and target[1][target_pos]["context"] == target_context and target[1][target_pos]["label"] == target_label)
                del ref["text"]
                ref.pop("aliasContext", None)
                ref.pop("citationEnd", None)
    return directories


def build_faults(records: list[dict], directories: dict, rows: list[dict]) -> dict:
    result = {"duplicates": [], "structuralDifferences": [], "namedChaptersNotInIndex": []}
    for instrument in records:
        if instrument.get("error"):
            continue
        for lang in ("en", "fr"):
            seen = set()
            for s in instrument[lang]["sections"]:
                key = (s["context"], s["label"])
                if key in seen:
                    result["duplicates"].append({"instrument": instrument["id"], "language": lang, "context": key[0], "label": key[1]})
                seen.add(key)
        en = [(s["context"], s["label"]) for s in instrument["en"]["sections"]]
        fr = [(s["context"], s["label"]) for s in instrument["fr"]["sections"]]
        if en != fr:
            result["structuralDifferences"].append({"instrument": instrument["id"], "englishOnly": [list(x) for x in en if x not in fr], "frenchOnly": [list(x) for x in fr if x not in en]})

    act_chapters = {x["chapter"] for x in records if x.get("type") == "Act" and x.get("chapter")}
    for instrument in records:
        if instrument.get("error"):
            continue
        for lang in ("en", "fr"):
            for m in instrument[lang]["chapterMentions"]:
                code = f"{m['year']}:{m['chapter'].upper()}"
                if code not in act_chapters:
                    result["namedChaptersNotInIndex"].append({"instrument": instrument["id"], "language": lang, "year": m["year"], "chapter": m["chapter"], "page": m["page"]})
    return result


def count_results(records: list[dict], faults: dict, directories: dict) -> dict:
    counts = {"byLanguage": {}, "byKind": {}, "sections": {}, "subdivisions": {}, "references": {},
              "faults": {k: len(v) for k, v in faults.items()}, "pageModes": {}, "pageSplitClasses": {}, "sourcePathClasses": {}, "generationErrors": sum(bool(x.get("error")) for x in records)}
    mode_counts = collections.Counter()
    split_counts = collections.Counter()
    for instrument in records:
        if instrument.get("error"):
            continue
        counts["byKind"][instrument["type"]] = counts["byKind"].get(instrument["type"], 0) + 1
        counts["sourcePathClasses"][instrument["sourcePathClass"]] = counts["sourcePathClasses"].get(instrument["sourcePathClass"], 0) + 1
        mode_counts.update(instrument["pageModes"])
        split_counts.update(x["class"] for x in instrument["splitClasses"])
        for lang in ("en", "fr"):
            data = instrument[lang]
            counts["byLanguage"][lang] = counts["byLanguage"].get(lang, 0) + 1
            counts["sections"][lang] = counts["sections"].get(lang, 0) + len(data["sections"])
            counts["subdivisions"][lang] = counts["subdivisions"].get(lang, 0) + sum(len(s["subdivisions"]) for s in data["sections"])
            refs = data["rawReferences"]
            counts["references"][lang] = counts["references"].get(lang, 0) + len(refs)
            counts.setdefault("danglingReferences", {})[lang] = counts.setdefault("danglingReferences", {}).get(lang, 0) + sum(r["dangling"] for r in refs)
            counts.setdefault("referencesByKind", {}).setdefault(lang, {})
            counts["referencesByKind"][lang]["internal"] = counts["referencesByKind"][lang].get("internal", 0) + sum(r["kind"] == "internal" for r in refs)
            counts["referencesByKind"][lang]["external"] = counts["referencesByKind"][lang].get("external", 0) + sum(r["kind"] == "external" for r in refs)
            counts["referencesByBlock"] = counts.get("referencesByBlock", {})
            for r in refs:
                counts["referencesByBlock"][r["block"]] = counts["referencesByBlock"].get(r["block"], 0) + 1
    counts["pageModes"] = dict(mode_counts)
    counts["pageSplitClasses"] = dict(split_counts)
    counts["totalInstruments"] = sum(counts["byLanguage"].values()) // 2
    return counts


def main():
    rows = json.loads(CATALOGUE.read_text())
    law_rows = [row for row in rows if row.get("instrument_type") != "Unclassified"]
    manifest_rows = json.loads(MANIFEST.read_text())
    manifest = {x["index"]: x for x in manifest_rows}
    if len(law_rows) != 806:
        print(f"Catalogue has {len(law_rows)} modelled PDFs (expected 806 law PDFs; inspect the source index).", file=sys.stderr)
    # Parse each PDF once for chapter/title aliases, then resolve citations
    # against the complete bilingual language-specific instrument index.
    print(f"Reading {len(law_rows)} official PDFs in catalogue order.", flush=True)
    parsed = []
    for index, row in enumerate(law_rows):
        parsed.append(parse_instrument(index, row, manifest, {}, []))
        if index % 25 == 24:
            print(f"Parsed {index + 1}/{len(law_rows)} PDFs.", flush=True)
    aliases = collections.defaultdict(set)
    for row, rec in zip(law_rows, parsed):
        for alias in (row["title"], rec.get("titleFr")):
            if alias and len(normalize(alias)) > 5:
                aliases[normalize(alias)].add(rec["id"])
    for row, rec in zip(law_rows, parsed):
        for lang in ("en", "fr"):
            title = rec[lang].get("definedActTitle")
            matches = aliases.get(normalize(title), set()) if title else set()
            rec[lang]["definedActTarget"] = next(iter(matches)) if len(matches) == 1 else None
        inferred_act = infer_parent_act(row, law_rows, parsed)
        if inferred_act:
            for lang in ("en", "fr"):
                if not rec[lang].get("definedActTarget"):
                    rec[lang]["definedActTarget"] = inferred_act
        # The Act/Loi definition is a bilingual alias for the same instrument.
        # Some official consolidations print the alias definition on only one
        # language side; carry that resolved target across the paired record.
        if rec["en"].get("definedActTarget") and not rec["fr"].get("definedActTarget"):
            rec["fr"]["definedActTarget"] = rec["en"]["definedActTarget"]
        elif rec["fr"].get("definedActTarget") and not rec["en"].get("definedActTarget"):
            rec["en"]["definedActTarget"] = rec["fr"]["definedActTarget"]
    directories = resolve_references(parsed, aliases)
    faults = build_faults(parsed, directories, law_rows)
    document = {
        "schema": "nwt-structure-1",
        "jurisdiction": "Northwest Territories",
        "repo": "richardsondx/lean-northwest-territories-law",
        "sourceCatalogue": "sources/catalogue.json",
        "sourceNotice": "LICENSE-NOTE.md",
        "instruments": parsed,
        "faults": faults,
        "directoryPositions": {lang: {inst: pos for inst, (pos, _, _) in index.items()} for lang, index in directories.items()},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n")
    counts = count_results(parsed, faults, directories)
    COUNT_OUT.write_text(json.dumps(counts, ensure_ascii=False, indent=2) + "\n")
    status = {
        "slug": "lean-northwest-territories-law",
        "repo": "https://github.com/richardsondx/lean-northwest-territories-law",
        "claimIssue": "https://github.com/richardsondx/lean-canadian-law/issues/250",
        "buildState": "source generation complete; independent audit pending",
        "leanVersion": "4.23.0",
        "lakeVersion": "5.0.0",
        "countsPointer": "results/counts.json",
        "shardCount": 0,
        "buildResult": "core library only; generated reference shards not yet built",
        "verifierVerdict": "pending",
        "judgeVerdict": "pending",
        "updatedAt": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
    }
    STATUS_OUT.write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"instruments": counts["totalInstruments"], "sections": counts["sections"], "references": counts["references"], "faults": counts["faults"], "pageSplitClasses": counts["pageSplitClasses"], "generated": str(OUT)}))


if __name__ == "__main__":
    main()
