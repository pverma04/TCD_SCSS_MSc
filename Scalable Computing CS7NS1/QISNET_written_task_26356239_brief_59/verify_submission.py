#!/usr/bin/env python3
"""Verifier for the QIS-NET final written task (repaired release, v2).

Checks everything that can be checked without judgement, so that the marker
only spends effort on the parts that need it, and so that students get the
mechanical feedback before submitting.

    python verify_submission.py --page memo.txt --brief brief_07.json \
        --artefact student_artefact.json

The page may be plain text, Markdown, or a digital (text-bearing) PDF; PDF
text is extracted with the bounded standard-library extractor in this file.
A scanned PDF has no extractable text and cannot be read.

Exit status: 0 = all gates pass (warnings allowed), 1 = at least one FAIL.

Checks (each PASS message states exactly what was verified)
  G1  the page is 500-650 words (whitespace-separated tokens)
  G2  the six blocks A-F are each present exactly once, in order, none empty;
      headings may be `A. Framing`, `**A. Framing**` or `## A. Framing`
  G3  at least three distinct citations, every citation resolving inside the
      module's citation universe (W01-W10/L1-L2, T-W01-W10/L1-L2,
      P1:T1-T6, P2:T1-T6); nothing else is claimed
  G4  exactly one of the brief's four item ids is named in block A
  G5  the artefact is supplied and is valid JSON, and at least one number in
      block C equals a number stored in it (the artefact key is reported;
      whether the figure is *relevant* is the marker's judgement, not this
      gate's). A missing or unreadable artefact FAILS this gate.
  G6  block E contains a 'This would be falsified if ...' sentence; a
      comparison term (>, <, exceeds, below, ...) must also be present for a
      PASS, otherwise the gate WARNs and the marker scores C5 accordingly
"""
import argparse
import base64
import binascii
import json
import os
import re
import sys
import zlib

BLOCKS = "ABCDEF"
WORD_MIN, WORD_MAX = 500, 650
CITATION = re.compile(
    r"\bW(\d{2})/L(\d)\b|\bT-W(\d{2})/L(\d)\b|\bP(\d):([A-Za-z0-9_]+)\b")
ITEM_ID = re.compile(r"\b(?:IMG|SEN|NET|SEC|COM|DAT|MAT|MED|SUS|ART)-\d{2}\b")
NUMBER = re.compile(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")
# 'falsif' is deliberately NOT a comparator: the word 'falsified' is not an
# observable comparison.
COMPARATORS = (">", "<", "≤", "≥", "exceeds", "below", "above",
               "more than", "less than", "smaller than", "larger than",
               "better than", "worse than", "at least", "at most",
               "within", "chance")
VALID_WEEKS = range(1, 11)      # W01..W10
VALID_LECTURES = (1, 2)         # L1, L2
VALID_PROJECTS = (1, 2)         # P1, P2
VALID_STAGES = range(1, 7)      # T1..T6

# Bounded PDF extraction limits (defence against decompression bombs).
PDF_MAX_FILE_BYTES = 5_000_000
PDF_MAX_STREAM_BYTES = 8_000_000
PDF_MAX_TOTAL_BYTES = 32_000_000


class Report:
    def __init__(self):
        self.fails = []
        self.warns = []
        self.passes = []

    def fail(self, gate, message):
        self.fails.append({"gate": gate, "message": message})

    def warn(self, gate, message):
        self.warns.append({"gate": gate, "message": message})

    def ok(self, gate, message):
        self.passes.append({"gate": gate, "message": message})

    def as_dict(self):
        return {"pass": self.passes, "warn": self.warns, "fail": self.fails,
                "compliant": not self.fails}


# --------------------------------------------------------------------------
# Bounded digital-PDF text extraction (standard library only)
# --------------------------------------------------------------------------

def _flate_decode(raw, cap):
    """Bounded zlib decompression: raise if the stream expands past cap."""
    obj = zlib.decompressobj()
    try:
        out = obj.decompress(raw, cap + 1)
    except zlib.error:
        raise ValueError("not a flate stream")
    if len(out) > cap:
        raise ValueError("decompressed stream exceeds the safety bound")
    return out


def _ascii85_decode(raw):
    cleaned = re.sub(rb"\s+", b"", raw)
    if cleaned.endswith(b"~>"):
        cleaned = cleaned[:-2]
    return base64.a85decode(cleaned, adobe=False)


def _asciihex_decode(raw):
    cleaned = re.sub(rb"\s+", b"", raw).rstrip(b">")
    if len(cleaned) % 2:
        cleaned += b"0"
    return binascii.unhexlify(cleaned)


def _runlength_decode(raw):
    out = bytearray()
    i = 0
    while i < len(raw):
        length = raw[i]
        i += 1
        if length == 128:
            break
        if length < 128:
            out += raw[i:i + length + 1]
            i += length + 1
        else:
            if i >= len(raw):
                break
            out += raw[i:i + 1] * (257 - length)
            i += 1
    return bytes(out)


def _decode_stream(raw, filters, cap):
    data = raw.rstrip(b"\r\n")
    for name in filters:
        if name == b"FlateDecode":
            data = _flate_decode(data, cap)
        elif name == b"ASCII85Decode":
            data = _ascii85_decode(data)
        elif name == b"ASCIIHexDecode":
            data = _asciihex_decode(data)
        elif name == b"RunLengthDecode":
            data = _runlength_decode(data)
        else:
            raise ValueError("unsupported filter %s" % name.decode("latin-1"))
        if len(data) > cap:
            raise ValueError("decoded stream exceeds the safety bound")
    return data


def _read_literal_string(data, i):
    """Parse a PDF literal string starting at data[i] == '('."""
    out = bytearray()
    depth = 1
    i += 1
    while i < len(data) and depth:
        ch = data[i]
        if ch == 0x5C:  # backslash
            i += 1
            if i >= len(data):
                break
            esc = data[i]
            mapping = {ord("n"): 10, ord("r"): 13, ord("t"): 9,
                       ord("b"): 8, ord("f"): 12, ord("("): 40,
                       ord(")"): 41, ord("\\"): 92}
            if esc in mapping:
                out.append(mapping[esc])
                i += 1
            elif 48 <= esc <= 55:  # octal, up to 3 digits
                digits = bytes([esc])
                i += 1
                for _ in range(2):
                    if i < len(data) and 48 <= data[i] <= 55:
                        digits += bytes([data[i]])
                        i += 1
                    else:
                        break
                out.append(int(digits, 8) & 0xFF)
            elif esc in (10, 13):  # line continuation
                if esc == 13 and i + 1 < len(data) and data[i + 1] == 10:
                    i += 1
                i += 1
            else:
                out.append(esc)
                i += 1
        elif ch == 40:
            depth += 1
            out.append(ch)
            i += 1
        elif ch == 41:
            depth -= 1
            if depth:
                out.append(ch)
            i += 1
        else:
            out.append(ch)
            i += 1
    return bytes(out), i


def _read_hex_string(data, i):
    """Parse a PDF hex string starting at data[i] == '<' (not '<<')."""
    j = data.find(b">", i + 1)
    if j < 0:
        return b"", len(data)
    cleaned = re.sub(rb"\s+", b"", data[i + 1:j])
    if len(cleaned) % 2:
        cleaned += b"0"
    try:
        return binascii.unhexlify(cleaned), j + 1
    except binascii.Error:
        return b"", j + 1


def _extract_text_from_content(data):
    """Pull text-showing operators out of a decoded content stream."""
    out = []
    pending = []          # strings waiting for a show operator
    i = 0
    n = len(data)
    while i < n:
        ch = data[i]
        if ch == 40:                       # literal string
            value, i = _read_literal_string(data, i)
            pending.append(value)
        elif ch == 60 and i + 1 < n and data[i + 1] != 60:   # hex string
            value, i = _read_hex_string(data, i)
            pending.append(value)
        elif ch in b" \t\r\n\x0c\x00":
            i += 1
        elif ch == 37:                     # comment
            j = data.find(b"\n", i)
            i = n if j < 0 else j + 1
        elif ch in b"[]":
            i += 1
        elif ch in b"+-./0123456789":
            while i < n and data[i] in b"+-./0123456789eE":
                i += 1
        else:                              # operator or keyword
            j = i
            while j < n and data[j] not in b" \t\r\n\x0c[]()<>{}/%":
                j += 1
            op = data[i:j]
            if op in (b"Tj", b"'", b'"'):
                if pending:
                    out.append(b"".join(pending))
                pending = []
                if op in (b"'", b'"'):
                    out.append(b"\n")
            elif op == b"TJ":
                if pending:
                    out.append(b"".join(pending))
                pending = []
            elif op in (b"Td", b"TD", b"T*"):
                out.append(b"\n")
                pending = []
            else:
                pending = []
            i = j
    return b"".join(out)


def extract_pdf_text(path):
    """Extract text from a digital PDF, with hard resource bounds.

    Handles the ordinary encodings produced by common generators (uncompressed,
    Flate, ASCII85+Flate, ASCIIHex, RunLength content streams) and the standard
    text-showing operators (Tj, TJ, ', "). Returns '' when no digital text can
    be recovered (for example a scanned page). Never raises on malformed input:
    the caller treats '' as 'no extractable text'.
    """
    try:
        with open(path, "rb") as handle:
            raw = handle.read(PDF_MAX_FILE_BYTES + 1)
    except OSError:
        return ""
    if len(raw) > PDF_MAX_FILE_BYTES or not raw.startswith(b"%PDF"):
        return ""
    total = 0
    pieces = []
    for match in re.finditer(rb"<<(.*?)>>\s*stream\r?\n", raw, re.S):
        dictionary, start = match.group(1), match.end()
        end = raw.find(b"endstream", start)
        if end < 0:
            continue
        filter_block = re.search(rb"/Filter\s*(\[[^\]]*\]|/[A-Za-z0-9]+)",
                                 dictionary)
        filters = []
        if filter_block:
            filters = re.findall(rb"/([A-Za-z0-9]+)", filter_block.group(1))
            filters = [f for f in filters if f != b"Filter"]
        try:
            decoded = _decode_stream(raw[start:end], filters,
                                     PDF_MAX_STREAM_BYTES)
        except (ValueError, zlib.error, binascii.Error):
            continue
        total += len(decoded)
        if total > PDF_MAX_TOTAL_BYTES:
            return ""       # aggregate bound: refuse the document
        pieces.append(decoded)
    text = b"".join(_extract_text_from_content(piece) for piece in pieces)
    decoded = text.decode("cp1252", "replace")
    if len(decoded.split()) < 3:
        return ""
    return decoded


# --------------------------------------------------------------------------
# Page loading and block structure
# --------------------------------------------------------------------------

def load_page_text(path):
    """Return (text, error). PDF files go through the bounded extractor."""
    if path.lower().endswith(".pdf"):
        text = extract_pdf_text(path)
        if not text:
            return None, ("no extractable text in the PDF: it is a scan, an "
                          "unsupported encoding, or over the size bound. Upload "
                          "memo.txt or memo.md, or export a digital PDF.")
        return text, None
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as handle:
            return handle.read(), None
    except OSError as exc:
        return None, "could not read the page: %s" % exc


def split_blocks(text):
    """Return ({letter: text}, error). Each block must appear exactly once.

    Accepted headings, at the start of a line: `A. Framing`, `**A. Framing**`,
    `## A. Framing` (any markdown heading depth), and the `A:` / `A)` forms.
    """
    matches = []
    for letter in BLOCKS:
        pattern = re.compile(
            r"(?m)^[ \t]*(?:#{1,6}[ \t]*)?(?:\*\*)?" + letter
            + r"(?:\*\*)?[ \t]*[\.\):—-]")
        found = list(pattern.finditer(text))
        if len(found) > 1:
            return None, ("duplicate block label %s: each block A-F must appear "
                          "exactly once" % letter)
        if found:
            matches.append((found[0].start(), letter))
    matches.sort()
    present = [letter for _pos, letter in matches]
    missing = [letter for letter in BLOCKS if letter not in present]
    if missing:
        return None, ("missing block(s): %s (head each block like 'A. Framing' "
                      "at the start of a line)" % ", ".join(missing))
    if present != list(BLOCKS):
        return None, "blocks are out of order: %s" % "".join(present)
    blocks = {}
    for index, (start, letter) in enumerate(matches):
        end = matches[index + 1][0] if index + 1 < len(matches) else len(text)
        blocks[letter] = text[start:end]
    empty = [letter for letter in BLOCKS if len(blocks[letter].split()) < 4]
    if empty:
        return None, "block(s) with no content: %s" % ", ".join(empty)
    return blocks, None


def _masked_number_tokens(text):
    """Numbers in text, excluding citations, item ids, project references and
    letter-glued tokens."""
    masked = list(text)
    for pattern in (CITATION, ITEM_ID, re.compile(r"\bProjects?\s+\d")):
        for match in pattern.finditer(text):
            for i in range(match.start(), match.end()):
                masked[i] = " "
    cleaned = "".join(masked)
    tokens = []
    for match in NUMBER.finditer(cleaned):
        start = match.start()
        if start > 0 and (cleaned[start - 1].isalpha() or cleaned[start - 1] == "_"):
            continue    # part of an identifier such as T2 or h(Q)
        try:
            tokens.append(float(match.group(0)))
        except ValueError:
            continue
    return tokens


def _json_numbers(node, path="$"):
    """Yield (json-path, float) for every number stored in parsed JSON."""
    if isinstance(node, bool):
        return
    if isinstance(node, (int, float)):
        yield path, float(node)
    elif isinstance(node, dict):
        for key, value in node.items():
            yield from _json_numbers(value, "%s.%s" % (path, key))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _json_numbers(value, "%s[%d]" % (path, index))


# --------------------------------------------------------------------------
# The six gates
# --------------------------------------------------------------------------

def run_checks(page_text, brief, artefact_path=None, page_name="page"):
    """Run all six gates. `brief` is a parsed brief dict (trusted source).

    Returns the machine report as a dict. Pure: performs no I/O except reading
    the artefact file when a path is given.
    """
    report = Report()
    words = len(page_text.split())

    # G1 - length
    if WORD_MIN <= words <= WORD_MAX:
        report.ok("G1", "%d words, within %d-%d" % (words, WORD_MIN, WORD_MAX))
    else:
        report.fail("G1", "%d words; the brief requires %d-%d"
                    % (words, WORD_MIN, WORD_MAX))

    # G2 - block structure
    blocks, structure_error = split_blocks(page_text)
    if structure_error:
        report.fail("G2", structure_error)
        blocks = {}
    else:
        report.ok("G2", "six blocks A-F each present exactly once, in order, "
                        "none empty")

    # G3 - citations: every citation must resolve inside the module universe
    citations = CITATION.findall(page_text)
    if not citations:
        report.fail("G3", "no module citations found; use W05/L1, T-W06/L2 or "
                          "P2:T4")
    else:
        bad = []
        for week, lecture, tweek, tlecture, project, stage in citations:
            if week and (int(week) not in VALID_WEEKS
                         or int(lecture) not in VALID_LECTURES):
                bad.append("W%s/L%s" % (week, lecture))
            if tweek and (int(tweek) not in VALID_WEEKS
                          or int(tlecture) not in VALID_LECTURES):
                bad.append("T-W%s/L%s" % (tweek, tlecture))
            if project:
                label = "P%s:%s" % (project, stage)
                if int(project) not in VALID_PROJECTS:
                    bad.append(label)
                elif not re.fullmatch(r"T\d+", stage or ""):
                    bad.append(label)
                elif int(stage[1:]) not in VALID_STAGES:
                    bad.append(label)
        total = len(set(citations))
        if bad:
            report.fail("G3", "unresolvable citation(s): %s (the module has "
                              "weeks W01-W10, lectures L1-L2, projects P1/P2, "
                              "tasks T1-T6)" % ", ".join(sorted(set(bad))))
        elif total >= 3:
            report.ok("G3", "%d distinct citations, all inside the module "
                            "citation universe W01-W10/L1-L2, T-W../L.., "
                            "P1:T1-6, P2:T1-6" % total)
        else:
            report.fail("G3", "only %d distinct citation(s); at least 3 "
                              "required" % total)

    # G4 - exactly one of the brief's items named in block A
    item_ids = list(brief.get("items", []))
    opening = blocks.get("A", "")
    chosen = [item for item in item_ids
              if re.search(r"\b" + re.escape(item) + r"\b", opening)]
    anywhere = [item for item in item_ids
                if re.search(r"\b" + re.escape(item) + r"\b", page_text)]
    if structure_error:
        report.warn("G4", "not checkable until the block structure (G2) is "
                          "fixed; block A must name exactly one of %s"
                    % ", ".join(item_ids))
    elif len(chosen) == 1:
        report.ok("G4", "block A names exactly one of the brief's items: %s"
                  % chosen[0])
    elif len(chosen) > 1:
        report.fail("G4", "block A names several items (%s); name exactly one "
                          "- the one you chose" % ", ".join(chosen))
    elif anywhere:
        report.fail("G4", "block A does not name your chosen item; it must open "
                          "with the item id (found %s elsewhere on the page)"
                    % ", ".join(anywhere))
    else:
        report.fail("G4", "none of the brief's items (%s) appears on the page"
                    % ", ".join(item_ids))

    # G5 - the quoted figure must trace to a structured artefact
    if not artefact_path:
        report.fail("G5", "no artefact supplied; upload your project artefact "
                          "as student_artefact.json so the figure in block C "
                          "can be traced (an untraceable figure caps the mark "
                          "at 30)")
    elif not os.path.isfile(artefact_path):
        report.fail("G5", "artefact not found: %s" % artefact_path)
    else:
        try:
            with open(artefact_path, encoding="utf-8-sig") as handle:
                artefact = json.load(handle)
        except (OSError, ValueError) as exc:
            report.fail("G5", "artefact is not valid JSON (%s); the figure "
                              "cannot be traced to structured data"
                        % exc.__class__.__name__)
        else:
            if structure_error:
                report.warn("G5", "artefact is valid JSON, but traceability of "
                                  "the block C figure is not checkable until "
                                  "the block structure (G2) is fixed")
            else:
                stored = list(_json_numbers(artefact))
                traced = []
                for value in _masked_number_tokens(blocks.get("C", "")):
                    for path, stored_value in stored:
                        if math_close(value, stored_value):
                            traced.append((value, path))
                            break
                if traced:
                    shown = ", ".join("%g at %s" % (value, path)
                                      for value, path in traced[:4])
                    report.ok("G5", "figure(s) in block C also occur in the "
                                    "artefact: %s (occurrence only; whether the "
                                    "figure supports the claim is the marker's "
                                    "judgement)" % shown)
                else:
                    report.fail("G5", "no number in block C appears in %s; quote a "
                                      "figure exactly as it appears in your own "
                                      "artefact (an untraceable figure caps the "
                                      "mark at 30)" % os.path.basename(artefact_path))

    # G6 - falsifier with an observable comparison
    contribution = blocks.get("E", "").lower()
    if structure_error:
        report.warn("G6", "not checkable until the block structure (G2) is "
                          "fixed; block E must end with 'This would be "
                          "falsified if ...' naming an observable and a "
                          "comparison")
    elif not contribution:
        report.fail("G6", "block E is missing, so there is no falsifier")
    elif "falsif" not in contribution:
        report.fail("G6", "block E has no 'This would be falsified if ...' "
                          "sentence")
    elif not any(token in contribution for token in COMPARATORS):
        report.warn("G6", "'falsified' is present but no observable comparison "
                          "(>, <, exceeds, below, at least, ...) was found; "
                          "the marker will score C5 accordingly")
    else:
        report.ok("G6", "'This would be falsified if ...' sentence present "
                        "with a comparison term (its scientific adequacy is "
                        "the marker's judgement)")

    payload = {"page": os.path.basename(page_name),
               "brief": brief.get("brief_id"),
               "words": words,
               "citations": len(set(citations)),
               "chosen_item": chosen or anywhere,
               **report.as_dict()}
    return payload


def math_close(a, b):
    return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--page", required=True)
    parser.add_argument("--brief", required=True)
    parser.add_argument("--artefact", default=None)
    parser.add_argument("--json", default=None)
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    page_text, error = load_page_text(args.page)
    if error:
        print("[FAIL] G0 %s" % error)
        return 1
    with open(args.brief, encoding="utf-8-sig") as handle:
        brief = json.load(handle)

    payload = run_checks(page_text, brief, artefact_path=args.artefact,
                         page_name=args.page)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)

    if not args.quiet:
        for entry in payload["pass"]:
            print("[PASS] %s %s" % (entry["gate"], entry["message"]))
        for entry in payload["warn"]:
            print("[WARN] %s %s" % (entry["gate"], entry["message"]))
        for entry in payload["fail"]:
            print("[FAIL] %s %s" % (entry["gate"], entry["message"]))
        print("\n%s (%d words, %d citations)"
              % ("COMPLIANT" if payload["compliant"] else "NOT COMPLIANT",
                 payload["words"], payload["citations"]))
    return 0 if payload["compliant"] else 1


if __name__ == "__main__":
    sys.exit(main())
