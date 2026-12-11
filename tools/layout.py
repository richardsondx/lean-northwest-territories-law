#!/usr/bin/env python3
"""Coordinate-first bilingual column split for GNWT consolidation PDFs.

Poppler emits positioned word boxes. Each box is assigned to the left
(English) or right (French) page half before any line or paragraph is
assembled, so a bilingual text line is never passed to the structure
parser as a mixed-language string.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path


def pdf_words(path: Path):
    proc = subprocess.run(
        ["pdftotext", "-bbox", str(path), "-"],
        check=True, capture_output=True, text=True,
    )
    root = ET.fromstring(proc.stdout)
    page_nodes = [node for node in root.iter() if node.tag.rsplit("}", 1)[-1] == "page"]
    for page_no, page in enumerate(page_nodes, 1):
        width = float(page.attrib["width"])
        height = float(page.attrib["height"])
        midpoint = width / 2
        words = []
        centered = []
        for w in page:
            if w.tag.rsplit("}", 1)[-1] != "word":
                continue
            box = {k: float(w.attrib[k]) for k in ("xMin", "yMin", "xMax", "yMax")}
            item = {**box, "text": "".join(w.itertext())}
            # A line on the left column can end at the exact gutter (the
            # Poppler boxes often overshoot the midpoint by <1 point), so
            # classify by word centre rather than requiring the whole box to
            # sit on one side.
            center_x = (box["xMin"] + box["xMax"]) / 2
            if center_x < midpoint:
                words.append(("en", item))
            elif center_x > midpoint:
                words.append(("fr", item))
            else:
                centered.append(item)
        yield page_no, width, height, words, centered


def make_lines(words):
    ordered = sorted(words, key=lambda pair: (pair[1]["yMin"], pair[1]["xMin"]))
    rows = []
    for lang, word in ordered:
        if rows and abs(rows[-1]["y"] - word["yMin"]) <= 2.5:
            rows[-1]["words"].append((lang, word))
        else:
            rows.append({"y": word["yMin"], "words": [(lang, word)]})
    out = {"en": [], "fr": []}
    for row in rows:
        for lang in ("en", "fr"):
            side = sorted((w for key, w in row["words"] if key == lang), key=lambda w: w["xMin"])
            if side:
                out[lang].append({
                    "y": round(row["y"], 2),
                    "text": " ".join(w["text"] for w in side),
                    "boxes": [[round(w["xMin"], 2), round(w["xMax"], 2)] for w in side],
                    "wordBoxes": [{"text": w["text"], "xMin": round(w["xMin"], 2),
                                  "xMax": round(w["xMax"], 2)} for w in side],
                })
    return out


def layout_mode(words, width):
    """Classify layout from coordinates only, before assembling any line text."""
    midpoint = width / 2
    ordered = sorted((word for _, word in words), key=lambda w: (w["yMin"], w["xMin"]))
    rows = []
    for word in ordered:
        if rows and abs(rows[-1]["y"] - word["yMin"]) <= 2.5:
            rows[-1]["words"].append(word)
        else:
            rows.append({"y": word["yMin"], "words": [word]})
    aligned = close = separated = deep_crossings = 0
    for row in rows:
        left = [w for w in row["words"] if (w["xMin"] + w["xMax"]) / 2 < midpoint]
        right = [w for w in row["words"] if (w["xMin"] + w["xMax"]) / 2 > midpoint]
        deep_crossings += sum(w["xMin"] < midpoint - 3 and w["xMax"] > midpoint + 3 for w in row["words"])
        if left and right:
            aligned += 1
            gap = min(w["xMin"] for w in right) - max(w["xMax"] for w in left)
            if gap <= 8:
                close += 1
            else:
                separated += 1
    # Wide tables and forms can create many aligned left/right text runs, which
    # look like two columns geometrically. A strong single-language lexical
    # signal resolves that ambiguity after collecting coordinate evidence.
    # Genuine bilingual pages normally contain substantial EN and FR tokens.
    lexical_lang, lexical_scores = page_language(words, width)
    strongest = max(lexical_scores.values())
    other = min(lexical_scores.values())
    strongly_single_language = strongest >= 6 and (other == 0 or strongest >= 3 * other)
    if strongly_single_language and aligned >= 4:
        return "single-language-wide", {
            "alignedRows": aligned, "continuousRows": close,
            "gutterRows": separated, "deepCrossings": deep_crossings,
            "languageEvidence": lexical_scores, "detectedLanguage": lexical_lang,
        }
    if aligned >= 4 and (close >= 4 or deep_crossings >= 4) and close / aligned >= 0.35:
        return "single-language-wide", {"alignedRows": aligned, "continuousRows": close, "gutterRows": separated, "deepCrossings": deep_crossings}
    if aligned >= 4 and separated / aligned >= 0.35:
        return "side-by-side", {"alignedRows": aligned, "continuousRows": close, "gutterRows": separated, "deepCrossings": deep_crossings}
    if deep_crossings >= 4:
        return "single-language-wide", {"alignedRows": aligned, "continuousRows": close, "gutterRows": separated, "deepCrossings": deep_crossings}
    return "single-column-or-sparse", {"alignedRows": aligned, "continuousRows": close, "gutterRows": separated, "deepCrossings": deep_crossings}


def page_language(words, width):
    """Infer the language of a whole-page appendix after wide layout is known."""
    en = {"the", "of", "and", "to", "in", "for", "shall", "is", "are", "that", "this", "by", "with", "or", "any", "an"}
    fr = {"le", "la", "les", "de", "des", "du", "et", "à", "pour", "dans", "est", "sont", "que", "qui", "ou", "un", "une", "aux", "par", "tout"}
    text_words = [w["text"].lower().strip(".,;:()[]{}«»\"'’") for _, w in words]
    scores = {"en": sum(token in en for token in text_words), "fr": sum(token in fr for token in text_words)}
    if scores["en"] == scores["fr"]:
        centers = [w["xMin"] + w["xMax"] for _, w in words]
        left = sum(x < width for x in centers)
        right = len(centers) - left
        lang = "en" if left > right else "fr" if right > left else None
    else:
        lang = "en" if scores["en"] > scores["fr"] else "fr"
    return lang, scores


def split_pdf(path: Path):
    pages = []
    for page_no, width, height, words, centered in pdf_words(path):
        mode, mode_evidence = layout_mode(words, width)
        whole_page_lang, language_scores = (None, {"en": 0, "fr": 0})
        if mode == "single-language-wide":
            whole_page_lang, language_scores = page_language(words, width)
        if mode == "single-column-or-sparse" and words:
            whole_page_lang, language_scores = page_language(words, width)
        counts = {lang: sum(1 for side, _ in words if side == lang) for lang in ("en", "fr")}
        if whole_page_lang:
            line_data = make_lines([(whole_page_lang, word) for _, word in words])
        else:
            line_data = make_lines(words)
        classes = []
        if not words:
            classes.append("no-extractable-text")
        elif mode == "single-language-wide" and not whole_page_lang:
            classes.append("wide-page-language-ambiguous")
        elif mode == "single-column-or-sparse" and not whole_page_lang:
            classes.append("sparse-page-language-ambiguous")
        if centered:
            classes.append("word-centre-on-gutter")
        pages.append({
            "page": page_no, "width": width, "height": height,
            "layoutMode": mode,
            "modeEvidence": mode_evidence,
            "wholePageLanguage": whole_page_lang,
            "languageScores": language_scores,
            "columns": line_data,
            "columnWordCounts": counts,
            "centeredWordCount": len(centered),
            "centeredWords": [w["text"] for w in centered],
            "splitClasses": classes,
        })
    return {"source": path.name, "pages": pages}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    result = split_pdf(args.pdf)
    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
