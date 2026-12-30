#!/usr/bin/env python3
"""Deterministic Markdown Importer, OCR Sanitizer, & Key Rebalancer (DG-02).

Parses the 7 bank soal Markdown files in `bank_soal_twk_dhedi_ghazali/` (429 cards):
  - Quarantines exact 20 `Rekonstruksi Parsial Transkrip` cards -> `data/dhedi_quarantine_20.json`
  - Emits exact 409 `Verbatim Layar` cards -> 7 `data/dhedi_draft_*.json` files

Applies safe OCR cleanup + broad `_needs_ocr_check` flagging, deterministic A-E key
rebalancing (with immutable-order guards), and SequenceMatcher >= 0.78 similarity
detection against `bank_soal/bank_twk_v1.json` and intra-409 stems.

Uses Python 3.12 standard library only.
"""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from difflib import SequenceMatcher
import json
import math
from pathlib import Path
import random
import re
import sys
from typing import Any


REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SEED = 20261230
OPTION_KEYS: tuple[str, ...] = ("A", "B", "C", "D", "E")
SIMILARITY_THRESHOLD = 0.78


@dataclass(frozen=True)
class SourceSpec:
    rel_path: str
    subskill: str
    draft_filename: str
    id_start: int
    expected_total: int
    expected_quarantine: int
    expected_verbatim: int


SOURCE_SPECS: tuple[SourceSpec, ...] = (
    SourceSpec(
        rel_path="02_BANK_SOAL_NASIONALISME.md",
        subskill="TWK-NAS",
        draft_filename="dhedi_draft_01_nasionalisme.json",
        id_start=101,
        expected_total=72,
        expected_quarantine=2,
        expected_verbatim=70,
    ),
    SourceSpec(
        rel_path="03_BANK_SOAL_INTEGRITAS.md",
        subskill="TWK-INT",
        draft_filename="dhedi_draft_02_integritas.json",
        id_start=101,
        expected_total=37,
        expected_quarantine=1,
        expected_verbatim=36,
    ),
    SourceSpec(
        rel_path="04_BANK_SOAL_BELA_NEGARA.md",
        subskill="TWK-BEL",
        draft_filename="dhedi_draft_03_bela_negara.json",
        id_start=101,
        expected_total=51,
        expected_quarantine=0,
        expected_verbatim=51,
    ),
    SourceSpec(
        rel_path="06_BANK_SOAL_BAHASA_INDONESIA.md",
        subskill="TWK-BIN",
        draft_filename="dhedi_draft_04_bahasa_indonesia.json",
        id_start=101,
        expected_total=37,
        expected_quarantine=6,
        expected_verbatim=31,
    ),
    SourceSpec(
        rel_path="05_BANK_SOAL_PILAR_NEGARA/05a_pancasila.md",
        subskill="TWK-PIL",
        draft_filename="dhedi_draft_05a_pancasila.json",
        id_start=101,
        expected_total=106,
        expected_quarantine=5,
        expected_verbatim=101,
    ),
    SourceSpec(
        rel_path="05_BANK_SOAL_PILAR_NEGARA/05b_uud_1945.md",
        subskill="TWK-PIL",
        draft_filename="dhedi_draft_05b_uud_1945.json",
        id_start=202,
        expected_total=99,
        expected_quarantine=5,
        expected_verbatim=94,
    ),
    SourceSpec(
        rel_path="05_BANK_SOAL_PILAR_NEGARA/05c_nkri_dan_bti.md",
        subskill="TWK-PIL",
        draft_filename="dhedi_draft_05c_nkri_bti.json",
        id_start=296,
        expected_total=27,
        expected_quarantine=1,
        expected_verbatim=26,
    ),
)

# Video-frame OCR header prefixes to strip safely from the start of stems
_HEADER_PREFIX_PATTERNS: tuple[re.Pattern[str], ...] = (
    # Explicit Bahasa Negara / Pilar / Topic video-frame banners
    re.compile(r"^(?:go:eo|ao22|soaL[nN]os\s+MM)\s*\|\s*BAHASA NEGARA\s+"),
    re.compile(r"^TWK\s*-\s*PANCASILA\s+(?:al|Ie|rei\)|3)\s+"),
    re.compile(r"^SoALNOMORS\s+"),
    re.compile(r"^SOALNOS\s+(?=1\.\s+Sila)"),
    re.compile(r"^NOMOR\s+HA\s+Pa\s+aa\s+Ora\s+One\s+"),
    re.compile(r"^(?:1\s+PERTANYAAN\s+|p\s+SOAL\s+)?DARI\s+SUBCRIBER\s+"),
    re.compile(r"^NASIONALISME\s+(?:In\)|5\.\s*\||ka|\(Stde\s+Lama)\s+"),
    re.compile(r"^NASIONALISME\s+(?=[A-Z][a-z])"),
    re.compile(r"^(?:p\s+)?INTEGRITAS\s+(?:'\s+BY\s+|na\s+)?(?=[A-Z][a-z])"),
    re.compile(r"^NEGARA\s+(?:Ie\)|B3\)|Ig|kal|Bl)\s+"),
    re.compile(r"^NEGARA\s+(?=[A-Z][a-z])"),
    # Complex OCR watermark / slide-number banners (sonno*, soaLnos*, soatnos*, somnoe*, etc.)
    re.compile(r"^(?:wi\s+)?\(?[o0]*\s*s[o0](?:a[Lt]n|on|mn|an)[a-z0-9]*[^A-Z\"\n]{0,18}[A-Z0-9 )]*\|\s*N\s+"),
    re.compile(
        r"^(?:(?:wi|p)\s*\|?\s*)?\(?[o0]*\s*(?:s[o0](?:a[Lt]n|an|on|mn)[no][a-z0-9]*|somnoe|son[a-z0-9]+)"
        r"(?:\s*(?:-\s*[A-Z]{3,8}\)?|\d*\s*(?:MM[A-Z0-9]*|MUKA|MUAL|MUA)\s*\d*|\)|[A-Z]{2,8}\s*\|?\s*N?))"
        r"?\s*(?:\.\s*)?(?=[A-Z1\"])"
    ),
    re.compile(r"^&\s+GB\s*\.\s+"),
    re.compile(r"^igai[ii,g]+\s+(?=[A-Z])"),
    re.compile(r"^0025\s*\|\s*N\s+"),
    re.compile(r"^b\s+SOAL\s+NOS\s+"),
    re.compile(r"^oo--etanecara\s+oU\s+\d+\s+"),
    # Specific gibberish OCR prefixes observed on frames
    re.compile(r"^ga\$ziaii\s+GI\s+"),
    re.compile(r'^V-owowow"wowo"oowo\s+GL\s+'),
    re.compile(r'^jo\s+pancasua\s+"-U\s+da\s+'),
    re.compile(r"^o\.uiveka\s+TunccaLika\s+-\s+3\s+a\s+"),
    re.compile(r"^onci\s+tawanan\s+"),
    re.compile(r"^kunciawasan\s+"),
    re.compile(r"^NO\s*,\s*(?:igaiadaidi|igai\s+GL|zii\s+GL\s+\d+|h)\s+"),
    re.compile(r"^NS\s+,igii\s+GL\s+\d+\s+"),
    re.compile(r"^Mw\s+GI\s+\d+\s+"),
    re.compile(r"^I\s+Il\s+"),
    re.compile(r"^y'\s+'\s+'\s+AAA\s+"),
    re.compile(r'^"\s+GIA\s+Ie\s+'),
    re.compile(r"^www\s+(?:iks|s,s')?\s*(?=[A-Z])"),
    re.compile(r"^(?:igai[ii,]*|iaiI)\s+(?:GL\s+\d+\s+)?(?=[A-Z])"),
    re.compile(r"^Gi\s+\d+\s+(?=[A-Z])"),
    re.compile(r"^p\s+(?:GI|GL|GB)\s+\d+(?:\s+\d)?\s+(?=[A-Z])"),
    re.compile(r'^aa\s+"?[-.]+\s*(?:G[LI]\s*(?:\d+\s+)?)?(?=[A-Z])'),
    re.compile(r"^(?:102|1120|10)\s*\.\s+(?=[A-Z])"),
    re.compile(r"^112\s+1\s+(?=[A-Z])"),
    re.compile(r"^5\s+\|\s+(?=[A-Z])"),
    re.compile(r"^5\s+but\s+(?=[A-Z])"),
    re.compile(r"^v\s+(?:10\||a)\s+(?=[A-Z])"),
    re.compile(r"^ra\s+N\s+(?=[A-Z])"),
    re.compile(r"^n\s+P3\s+(?=[A-Z])"),
    re.compile(r"^(?:0|1|4)\s+(?=[A-Z1])"),
    re.compile(r"^(?:p|v|g|o|n|N|A|El|Ie|Je|Nk)\s+(?=[A-Z\"])"),
    re.compile(r"^(?:wi|gt|ee(?:\s+GI)?|st|ket|ass|kj|aw|sri|kl\))\s+(?=[A-Z\"])"),
)

# Safe deterministic typo replacements for non-TWK-BIN items only
_SAFE_TYPO_REPLACEMENTS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bsesame\b"), "sesama"),
    (re.compile(r"\bmenganggu\b"), "mengganggu"),
    (re.compile(r"\bpegerakan\b"), "pergerakan"),
    (re.compile(r"\bmewujud-\s+tujuan\b"), "mewujudkan tujuan"),
    (re.compile(r"\bBhineka\b"), "Bhinneka"),
    (re.compile(r"\bPasal 248\b"), "Pasal 24B"),
    (re.compile(r"\bkeutahan\b"), "keutuhan"),
    (re.compile(r"\bmerupkan\b"), "merupakan"),
    (re.compile(r"\bprofokator\b"), "provokator"),
    (re.compile(r"\bNkaidah\b"), "kaidah"),
    (re.compile(r"\bprkasis\b"), "praksis"),
    (re.compile(r"\bLUUD 1945\b"), "UUD 1945"),
    (re.compile(r"^sesi enderal\b"), "Jenderal"),
    (re.compile(r"\bsesi enderal\b"), "Jenderal"),
)

# Trailing option garbage tokens observed in non-TWK-BIN frames
_NON_BIN_TRAILING_ARTIFACT_RE = re.compile(
    r"(?:\s+\|\s+ea|\.\s+(?:He|Ti|Te|Sk|Nk|ai|in|5)|(?<!daerah)(?<!etnik)(?<!huruf)(?<!opsi)\s+(?:He|Ti|Te|Sk|Nk|ai|in|F|H|L|S|T|d|g|n|z|7))$"
)
# Trailing option artifact for TWK-BIN (ONLY `. 1` / `. 5`)
_BIN_TRAILING_ARTIFACT_RE = re.compile(r"\.\s+[15]$")

# Valid Indonesian alphanumeric tokens that should NOT trigger `\b\d+[A-Za-z]+\b` OCR flag
_VALID_NUMALPHA_RE = re.compile(
    r"^(?:22E|23E|24[A-C]|28[A-J]|36[A-C]|3T|[45]G|1945an|\d+(?:an|ke|nya))$",
    re.IGNORECASE,
)

_RESIDUAL_TYPO_RE = re.compile(
    r"\b(?:LUUD|sesi\s+enderal|s6sial|wrha|kerakayatan|kunciawasan|onci\s+tawanan|"
    r"Kompos\.id|SUBCRIBER|teperlajar|alinya|berdifat|Imperalisme|Rohingnya|"
    r"Jhonny|komsumtif|memperat|Kebanggan)\b",
    re.IGNORECASE,
)


def normalize_text(text: str) -> str:
    """Lowercase and collapse whitespace for duplicate/similarity comparison."""
    return " ".join(text.strip().lower().split())


def extract_citations(raw_sumber: str) -> list[str]:
    """Extract verbatim `[Title | MM:SS–MM:SS]` citations (handles `;`-separated backticks)."""
    cleaned = raw_sumber.replace("\\|", "|")
    citations: list[str] = []
    for bracket_body in re.findall(r"\[([^\[\]]+)\]", cleaned):
        for piece in bracket_body.split(";"):
            token = piece.strip()
            if token:
                citations.append(f"[{token}]")
    return citations


def parse_markdown_cards(md_path: Path, repo_root: Path) -> list[dict[str, Any]]:
    """Parse all `### <CARD_ID> — <TOPIC_RAW>` question cards from a Markdown bank file."""
    text = md_path.read_text(encoding="utf-8")
    try:
        source_rel = md_path.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        source_rel = md_path.as_posix()

    raw_blocks = [b.strip() for b in re.split(r"(?=^### )", text, flags=re.MULTILINE) if b.strip().startswith("### ")]
    cards: list[dict[str, Any]] = []

    for block in raw_blocks:
        lines = block.splitlines()
        hdr_m = re.match(r"^###\s+([A-Z0-9-]+)\s+[—-]\s+(.+?)\s*$", lines[0])
        if not hdr_m:
            raise ValueError(f"Malformed card header in {source_rel}: {lines[0]!r}")
        old_id, topic_raw = hdr_m.group(1), hdr_m.group(2).strip()

        sumber_m = re.search(r"^- \*\*Sumber:\*\*\s+(.+)$", block, re.MULTILINE)
        tipe_m = re.search(r"^- \*\*Tipe Soal:\*\*\s+`([^`]+)`", block, re.MULTILINE)
        status_m = re.search(r"^- \*\*Status Teks Soal:\*\*\s+`([^`]+)`", block, re.MULTILINE)
        tag_m = re.search(r"^- \*\*Tag Sekunder:\*\*\s+`([^`]+)`", block, re.MULTILINE)
        catatan_m = re.search(r"^- \*\*Catatan Verifikasi:\*\*\s+(.+)$", block, re.MULTILINE)

        if not (sumber_m and tipe_m and status_m and tag_m):
            raise ValueError(f"Missing required metadata bullet(s) on {old_id} in {source_rel}")

        citations = extract_citations(sumber_m.group(1))
        if not citations:
            raise ValueError(f"No citations extracted for {old_id} in {source_rel}")

        soal_m = re.search(r"\*\*Soal:\*\*\s*\n(.*?)\n\n\*\*Opsi Jawaban:\*\*", block, re.DOTALL)
        opsi_m = re.search(r"\*\*Opsi Jawaban:\*\*\s*\n(.*?)\n\n\*\*Kunci Jawaban:\*\*", block, re.DOTALL)
        kunci_m = re.search(r"^\*\*Kunci Jawaban:\*\*\s+`([A-E])`(?:\s+[—-]\s*(.*))?$", block, re.MULTILINE)

        if not (soal_m and opsi_m and kunci_m):
            raise ValueError(f"Missing Soal/Opsi/Kunci block on {old_id} in {source_rel}")

        stem = " ".join(soal_m.group(1).strip().splitlines()).strip()

        options: dict[str, str] = {}
        for opt_line in opsi_m.group(1).strip().splitlines():
            om = re.match(r"^- \*\*([A-E])\.\*\*\s*(.+?)\s*$", opt_line)
            if not om:
                raise ValueError(f"Malformed option line on {old_id} in {source_rel}: {opt_line!r}")
            options[om.group(1)] = om.group(2).strip()
        if set(options.keys()) != set(OPTION_KEYS):
            raise ValueError(f"Expected options A..E on {old_id} in {source_rel}, got {sorted(options.keys())}")

        correct_key = kunci_m.group(1)

        konsep_m = re.search(r"^- \*\*Konsep & Kata Kunci Penentu:\*\*\s*(.*)$", block, re.MULTILINE)
        alasan_m = re.search(r"^- \*\*Alasan Opsi Benar:\*\*\s*(.*)$", block, re.MULTILINE)
        elim_block_m = re.search(
            r"^- \*\*Analisis Eliminasi Pengecoh:\*\*\s*\n((?:  - `[A-E]:`.*\n?)*)",
            block,
            re.MULTILINE,
        )

        eliminasi: dict[str, str] = {}
        if elim_block_m:
            for em in re.finditer(r"^  - `([A-E]):`\s*(.*)$", elim_block_m.group(1), re.MULTILINE):
                eliminasi[em.group(1)] = em.group(2).strip()

        catatan = catatan_m.group(1).strip() if catatan_m else None

        cards.append(
            {
                "old_id": old_id,
                "topic_raw": topic_raw,
                "source_file": source_rel,
                "citations": citations,
                "tipe_soal": tipe_m.group(1).strip(),
                "status_teks_soal": status_m.group(1).strip(),
                "tag_sekunder": tag_m.group(1).strip(),
                "catatan_verifikasi": catatan,
                "stem": stem,
                "options": options,
                "correct_key": correct_key,
                "raw_pembahasan": {
                    "konsep_kunci": konsep_m.group(1).strip() if konsep_m else "",
                    "alasan_benar": alasan_m.group(1).strip() if alasan_m else "",
                    "eliminasi": eliminasi,
                },
            }
        )

    return cards


def strip_frame_header(stem: str) -> str:
    """Strip leading video-frame OCR banner/watermark artifacts from stem."""
    cleaned = stem.strip()
    # Apply up to 3 passes in case two banner fragments were stacked
    for _ in range(3):
        prev = cleaned
        for pat in _HEADER_PREFIX_PATTERNS:
            cleaned = pat.sub("", cleaned, count=1).lstrip()
        if cleaned == prev:
            break
    return cleaned


def clean_stem_and_options(
    stem: str,
    options: dict[str, str],
    subskill: str,
) -> tuple[str, dict[str, str]]:
    """Apply safe OCR cleanup; preserve tested spelling/punctuation on TWK-BIN."""
    cleaned_stem = strip_frame_header(stem)
    cleaned_options = {k: options[k].strip() for k in OPTION_KEYS}

    if subskill == "TWK-BIN":
        for k in OPTION_KEYS:
            cleaned_options[k] = _BIN_TRAILING_ARTIFACT_RE.sub("", cleaned_options[k]).strip()
        return cleaned_stem, cleaned_options

    # Non-TWK-BIN safe cleanup
    # Remove stray trailing number after question mark like `... di atas? 3`
    cleaned_stem = re.sub(r"\?\s+\d+$", "?", cleaned_stem).strip()

    for pat, repl in _SAFE_TYPO_REPLACEMENTS:
        cleaned_stem = pat.sub(repl, cleaned_stem)
        for k in OPTION_KEYS:
            cleaned_options[k] = pat.sub(repl, cleaned_options[k])

    for k in OPTION_KEYS:
        val = cleaned_options[k]
        # Strip known trailing OCR artifact markers safely
        prev = None
        while prev != val:
            prev = val
            val = _NON_BIN_TRAILING_ARTIFACT_RE.sub("", val).strip()
        cleaned_options[k] = val

    return cleaned_stem, cleaned_options


def detect_ocr_flags(
    stem: str,
    options: dict[str, str],
    subskill: str,
    catatan_verifikasi: str | None,
) -> list[str]:
    """Return broad diagnostic OCR/curation review flags for `_ocr_flags`."""
    flags: list[str] = []

    if catatan_verifikasi:
        flags.append("catatan_verifikasi")

    for k in OPTION_KEYS:
        if len(options[k].strip()) < 5:
            flags.append(f"short_option:{k}")

    if subskill == "TWK-BIN":
        norm_opts = [" ".join(options[k].strip().split()) for k in OPTION_KEYS]
    else:
        norm_opts = [normalize_text(options[k]) for k in OPTION_KEYS]
    if len(set(norm_opts)) < 5:
        flags.append("duplicate_option")

    # Suspicious stem start (truncated word / leading lowercase / pipe / stray digit)
    if stem:
        first_ch = stem[0]
        if first_ch.islower() or first_ch in "|$&":
            flags.append("suspicious_stem_start")
        elif first_ch.isdigit() and not re.match(r"^\d+[.)]\s", stem):
            flags.append("suspicious_stem_start")

    if len(stem) < 40:
        flags.append("short_stem")

    # Check residual OCR artifacts across stem and options
    combined_texts = [("stem", stem)] + [(f"opt_{k}", options[k]) for k in OPTION_KEYS]
    for loc, txt in combined_texts:
        if "$" in txt or ("&" in txt and "NKRI & BTI" not in txt):
            flags.append(f"stray_symbol:{loc}")

        for tok in re.findall(r"\b\d+[A-Za-z]+\b", txt):
            if not _VALID_NUMALPHA_RE.fullmatch(tok):
                flags.append(f"num_alpha_ocr:{tok}")

        if _RESIDUAL_TYPO_RE.search(txt):
            flags.append(f"residual_ocr_word:{loc}")

        if loc.startswith("opt_") and txt.strip() == "S":
            flags.append(f"ocr_option_S:{loc}")

    if subskill == "TWK-BIN":
        # Flag TWK-BIN cards that still have OCR punctuation/artifacts or require manual EYD check
        if any(
            options[k].endswith(("!", " Pe"))
            or any(ch in options[k] for ch in "$&")
            for k in OPTION_KEYS
        ) or any(ch in stem for ch in "$&") or "Kompos.id" in stem:
            flags.append("twk_bin_ocr_review")
        elif flags:
            flags.append("twk_bin_review")

    # Deduplicate preserving order
    return list(dict.fromkeys(flags))


def is_immutable_order(stem: str, options: dict[str, str]) -> bool:
    """Return True if A-E option order must NOT be permuted."""
    vals = [options[k].strip() for k in OPTION_KEYS]
    # Purely ordered numbers/sequences: 1..5, (1)..(5), 1..4 (including OCR 'S'/'dan 3')
    if all(re.fullmatch(r"\(?[1-5S]\)?", v) or v == "dan 3" for v in vals):
        return True

    combined = stem + " " + " ".join(vals)
    if re.search(r"\b(?:opsi|pilihan|huruf)\s+[A-E]\b", combined, re.IGNORECASE):
        return True

    return False


def rebalance_batch_keys(
    items: list[dict[str, Any]],
    rng: random.Random,
) -> dict[str, int]:
    """Rebalance correct_key across A..E in `items` to [floor(N/5), ceil(N/5)].

    Respects `is_immutable_order`; remaps `options`, `scoring.correct_key`, and
    `_raw_pembahasan.eliminasi` keys consistently.
    """
    n = len(items)
    if n == 0:
        return {k: 0 for k in OPTION_KEYS}

    base = n // 5
    rem = n % 5
    extra_keys = list(OPTION_KEYS)
    rng.shuffle(extra_keys)
    target_counts: dict[str, int] = {
        k: base + (1 if k in extra_keys[:rem] else 0) for k in OPTION_KEYS
    }

    fixed_counts: Counter[str] = Counter()
    mutable_indices: list[int] = []

    for idx, item in enumerate(items):
        cur_key = item["scoring"]["correct_key"]
        if is_immutable_order(item["stem"], item["options"]):
            fixed_counts[cur_key] += 1
        else:
            mutable_indices.append(idx)

    # Check remaining budget per letter after immutable items
    remaining_slots: list[str] = []
    for k in OPTION_KEYS:
        needed = target_counts[k] - fixed_counts[k]
        if needed < 0:
            # Extremely unlikely fallback: raise target cap by absorbing overflow
            needed = 0
        remaining_slots.extend([k] * needed)

    if len(remaining_slots) != len(mutable_indices):
        raise ValueError(
            f"Immutable overflow prevents exact balance: {dict(fixed_counts)} vs {target_counts}"
        )

    rng.shuffle(remaining_slots)

    for idx, target_key in zip(mutable_indices, remaining_slots):
        item = items[idx]
        old_key = item["scoring"]["correct_key"]
        old_options = dict(item["options"])

        # Construct bijection new_key -> old_key where new_to_old[target_key] = old_key
        other_old = [k for k in OPTION_KEYS if k != old_key]
        other_new = [k for k in OPTION_KEYS if k != target_key]
        rng.shuffle(other_old)

        new_to_old: dict[str, str] = {target_key: old_key}
        for nk, ok in zip(other_new, other_old):
            new_to_old[nk] = ok
        old_to_new: dict[str, str] = {ok: nk for nk, ok in new_to_old.items()}

        item["options"] = {nk: old_options[new_to_old[nk]] for nk in OPTION_KEYS}
        item["scoring"]["correct_key"] = target_key

        old_elim = item["_raw_pembahasan"]["eliminasi"]
        new_elim: dict[str, str] = {}
        for ok, reason in old_elim.items():
            if ok in old_to_new:
                new_elim[old_to_new[ok]] = reason
        # Keep deterministic A..E key order
        item["_raw_pembahasan"]["eliminasi"] = {
            k: new_elim[k] for k in OPTION_KEYS if k in new_elim
        }

    final_counts = Counter(item["scoring"]["correct_key"] for item in items)
    return {k: final_counts[k] for k in OPTION_KEYS}


def map_difficulty(tipe_soal: str) -> str:
    if tipe_soal in ("Penerapan/Narasi Panjang", "Identifikasi Pernyataan 1–5"):
        return "hard"
    return "medium"


def build_draft_item(
    card: dict[str, Any],
    new_id: str,
    subskill: str,
) -> dict[str, Any]:
    """Convert a parsed Markdown card into a canonical+metadata draft JSON object."""
    cleaned_stem, cleaned_options = clean_stem_and_options(
        card["stem"],
        card["options"],
        subskill=subskill,
    )

    raw_konsep = card["raw_pembahasan"]["konsep_kunci"]
    raw_alasan = card["raw_pembahasan"]["alasan_benar"]
    raw_elim = card["raw_pembahasan"]["eliminasi"]
    ck = card["correct_key"]

    option_analysis = {}
    for k in OPTION_KEYS:
        if k == ck:
            option_analysis[k] = raw_alasan or "[DRAFT] Opsi benar sesuai kunci pemateri."
        else:
            option_analysis[k] = raw_elim.get(k) or "[DRAFT] Perlu penulisan ulang analisis eliminasi."

    return {
        "id": new_id,
        "domain": "TWK",
        "subskill": subskill,
        "topic_tag": card["topic_raw"],
        "item_type": "cat_5opt",
        "pair_id": None,
        "pair_variable": None,
        "difficulty": map_difficulty(card["tipe_soal"]),
        "stem": cleaned_stem,
        "options": cleaned_options,
        "scoring": {
            "correct_key": ck,
        },
        "discriminator_axis": f"Draft {subskill} ({card['topic_raw']})",
        "decision_tree_node": "Draft",
        "trap_tags": ["draft_needs_curation"],
        "rule_confidence": "HEURISTIK_PEMATERI",
        "grounding": {
            "source_files": [card["source_file"]],
            "citations": list(card["citations"]),
            "primary_ref": f"Dhedi R Ghazali ({card['source_file']})",
        },
        "rationale": {
            "key_reason": raw_alasan or raw_konsep or "[DRAFT] Perlu penulisan ulang pembahasan.",
            "option_analysis": option_analysis,
            "mnemonic": "[DRAFT] Perlu jembatan keledai ringkas.",
            "point_5_vs_4_diff": None,
        },
        "seed_id": f"DG-{card['old_id']}",
        "_needs_ocr_check": False,
        "_ocr_flags": [],
        "_catatan_verifikasi": card["catatan_verifikasi"],
        "_raw_pembahasan": {
            "konsep_kunci": raw_konsep,
            "alasan_benar": raw_alasan,
            "eliminasi": {k: raw_elim[k] for k in OPTION_KEYS if k in raw_elim},
        },
        "_similar_to": [],
    }


def build_quarantine_item(card: dict[str, Any]) -> dict[str, Any]:
    """Convert a `Rekonstruksi Parsial Transkrip` card into a quarantine record."""
    catatan = card["catatan_verifikasi"]
    reason = (
        f"Status '{card['status_teks_soal']}' — {catatan}"
        if catatan
        else f"Status '{card['status_teks_soal']}' — teks soal/opsi belum terverifikasi verbatim layar."
    )
    return {
        "seed_id": f"DG-{card['old_id']}",
        "source_file": card["source_file"],
        "citations": list(card["citations"]),
        "topic_raw": card["topic_raw"],
        "status_teks_soal": card["status_teks_soal"],
        "quarantine_reason": reason,
        "stem": card["stem"],
        "options": dict(card["options"]),
        "correct_key": card["correct_key"],
        "catatan_verifikasi": catatan,
        "raw_pembahasan": {
            "konsep_kunci": card["raw_pembahasan"]["konsep_kunci"],
            "alasan_benar": card["raw_pembahasan"]["alasan_benar"],
            "eliminasi": dict(card["raw_pembahasan"]["eliminasi"]),
        },
    }


def load_v1_items(v1_bank_path: Path) -> list[dict[str, Any]]:
    if not v1_bank_path.is_file():
        return []
    parsed = json.loads(v1_bank_path.read_text(encoding="utf-8"))
    return [
        it
        for it in parsed
        if isinstance(it, dict)
        and isinstance(it.get("stem"), str)
        and not str(it.get("seed_id") or "").startswith("DG-")
    ]


def detect_similarities(
    draft_items: list[dict[str, Any]],
    v1_items: list[dict[str, Any]],
    threshold: float = SIMILARITY_THRESHOLD,
) -> list[dict[str, Any]]:
    """Attach `_similar_to` matches (>= threshold) against v1.0 and intra-409 stems."""
    v1_norm = [(str(it["id"]), normalize_text(str(it["stem"]))) for it in v1_items]
    draft_norm = [(str(it["id"]), str(it["seed_id"]), normalize_text(str(it["stem"]))) for it in draft_items]

    matches_by_idx: list[list[dict[str, Any]]] = [[] for _ in draft_items]
    summary_pairs: list[dict[str, Any]] = []

    def _upper_bound_ok(la: int, lb: int) -> bool:
        total = la + lb
        return total == 0 or (2.0 * (la if la < lb else lb) / total) >= threshold

    # Compare against v1.0 (outer loop over v1_stem so SequenceMatcher caches b2j once per v1 item)
    sm_v1 = SequenceMatcher(None, "", "")
    for v1_id, v1_stem in v1_norm:
        lb = len(v1_stem)
        sm_v1.set_seq2(v1_stem)
        for idx, (id_a, seed_a, stem_a) in enumerate(draft_norm):
            if not _upper_bound_ok(len(stem_a), lb):
                continue
            sm_v1.set_seq1(stem_a)
            if sm_v1.quick_ratio() >= threshold:
                ratio = sm_v1.ratio()
                if ratio >= threshold:
                    r = round(ratio, 4)
                    matches_by_idx[idx].append(
                        {"target_id": v1_id, "corpus": "v1.0", "similarity": r}
                    )
                    summary_pairs.append(
                        {
                            "id_a": id_a,
                            "seed_a": seed_a,
                            "id_b": v1_id,
                            "corpus_b": "v1.0",
                            "similarity": r,
                        }
                    )

    # Compare intra-409 (upper triangle only, mirror to both sides)
    sm_intra = SequenceMatcher(None, "", "")
    for jdx in range(len(draft_norm)):
        id_b, seed_b, stem_b = draft_norm[jdx]
        lb = len(stem_b)
        sm_intra.set_seq2(stem_b)
        for idx in range(jdx):
            id_a, seed_a, stem_a = draft_norm[idx]
            if not _upper_bound_ok(len(stem_a), lb):
                continue
            sm_intra.set_seq1(stem_a)
            if sm_intra.quick_ratio() >= threshold:
                ratio = sm_intra.ratio()
                if ratio >= threshold:
                    r = round(ratio, 4)
                    matches_by_idx[idx].append(
                        {
                            "target_id": id_b,
                            "target_seed_id": seed_b,
                            "corpus": "dhedi_v2",
                            "similarity": r,
                        }
                    )
                    matches_by_idx[jdx].append(
                        {
                            "target_id": id_a,
                            "target_seed_id": seed_a,
                            "corpus": "dhedi_v2",
                            "similarity": r,
                        }
                    )
                    summary_pairs.append(
                        {
                            "id_a": id_a,
                            "seed_a": seed_a,
                            "id_b": id_b,
                            "seed_b": seed_b,
                            "corpus_b": "dhedi_v2",
                            "similarity": r,
                        }
                    )

    for item, matches in zip(draft_items, matches_by_idx):
        matches.sort(key=lambda m: (-m["similarity"], m["target_id"]))
        item["_similar_to"] = matches

    summary_pairs.sort(key=lambda p: (-p["similarity"], p["id_a"], p["id_b"]))
    return summary_pairs


def run_import(
    input_dir: Path,
    out_dir: Path,
    v1_bank_path: Path,
    seed: int = DEFAULT_SEED,
    repo_root: Path = REPO_ROOT,
) -> dict[str, Any]:
    """Execute the full deterministic import pipeline and write JSON artifacts."""
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)

    quarantine_items: list[dict[str, Any]] = []
    all_draft_items: list[dict[str, Any]] = []
    file_reports: list[dict[str, Any]] = []
    draft_batches: list[tuple[SourceSpec, list[dict[str, Any]]]] = []

    for spec in SOURCE_SPECS:
        md_path = input_dir / spec.rel_path
        cards = parse_markdown_cards(md_path, repo_root=repo_root)
        if len(cards) != spec.expected_total:
            raise ValueError(
                f"{spec.rel_path}: expected {spec.expected_total} cards, got {len(cards)}"
            )

        batch_drafts: list[dict[str, Any]] = []
        batch_quarantine = 0
        seq = spec.id_start

        for card in cards:
            status = card["status_teks_soal"]
            if status == "Rekonstruksi Parsial Transkrip":
                quarantine_items.append(build_quarantine_item(card))
                batch_quarantine += 1
            elif status == "Verbatim Layar":
                new_id = f"{spec.subskill}-{seq:03d}"
                seq += 1
                batch_drafts.append(build_draft_item(card, new_id=new_id, subskill=spec.subskill))
            else:
                raise ValueError(f"Unexpected Status Teks Soal {status!r} on {card['old_id']}")

        if batch_quarantine != spec.expected_quarantine:
            raise ValueError(
                f"{spec.rel_path}: expected {spec.expected_quarantine} quarantine, got {batch_quarantine}"
            )
        if len(batch_drafts) != spec.expected_verbatim:
            raise ValueError(
                f"{spec.rel_path}: expected {spec.expected_verbatim} verbatim, got {len(batch_drafts)}"
            )

        key_counts = rebalance_batch_keys(batch_drafts, rng=rng)
        for it in batch_drafts:
            flags = detect_ocr_flags(
                it["stem"],
                it["options"],
                subskill=it["subskill"],
                catatan_verifikasi=it["_catatan_verifikasi"],
            )
            it["_ocr_flags"] = flags
            it["_needs_ocr_check"] = bool(flags)

        n = len(batch_drafts)
        lo, hi = n // 5, math.ceil(n / 5)
        for k, cnt in key_counts.items():
            if not (lo <= cnt <= hi):
                raise ValueError(
                    f"{spec.draft_filename}: key {k} count {cnt} outside [{lo}, {hi}]"
                )

        draft_batches.append((spec, batch_drafts))
        all_draft_items.extend(batch_drafts)
        file_reports.append(
            {
                "draft_filename": spec.draft_filename,
                "subskill": spec.subskill,
                "count": n,
                "quarantined": batch_quarantine,
                "id_range": f"{batch_drafts[0]['id']}..{batch_drafts[-1]['id']}",
                "key_counts": key_counts,
                "ocr_flagged": sum(1 for it in batch_drafts if it["_needs_ocr_check"]),
            }
        )

    v1_items = load_v1_items(v1_bank_path)
    similarity_pairs = detect_similarities(all_draft_items, v1_items, threshold=SIMILARITY_THRESHOLD)

    # Write outputs deterministically
    for spec, batch_drafts in draft_batches:
        dest = out_dir / spec.draft_filename
        dest.write_text(
            json.dumps(batch_drafts, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    quarantine_dest = out_dir / "dhedi_quarantine_20.json"
    quarantine_dest.write_text(
        json.dumps(quarantine_items, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    agg_keys = Counter(it["scoring"]["correct_key"] for it in all_draft_items)
    total_draft = len(all_draft_items)
    return {
        "total_parsed": total_draft + len(quarantine_items),
        "total_draft": total_draft,
        "total_quarantine": len(quarantine_items),
        "total_ocr_flagged": sum(1 for it in all_draft_items if it["_needs_ocr_check"]),
        "aggregate_key_counts": {k: agg_keys[k] for k in OPTION_KEYS},
        "file_reports": file_reports,
        "similarity_pairs": similarity_pairs,
    }


def format_summary(report: dict[str, Any]) -> str:
    lines: list[str] = [
        "=== Dhedi R Ghazali TWK Importer Summary (DG-02) ===",
        f"Parsed: {report['total_parsed']} | Draft (Verbatim): {report['total_draft']} | "
        f"Quarantine (Parsial): {report['total_quarantine']} | OCR flagged: {report['total_ocr_flagged']}",
        "\n-- Per-File Draft Metrics --",
    ]
    for fr in report["file_reports"]:
        n = fr["count"]
        dist = " ".join(
            f"{k}:{fr['key_counts'][k]}({fr['key_counts'][k] / n * 100:.1f}%)"
            for k in OPTION_KEYS
        )
        lines.append(
            f"  {fr['draft_filename']} ({fr['id_range']}): {n} items | "
            f"quarantine={fr['quarantined']} | ocr_check={fr['ocr_flagged']} | keys=[{dist}]"
        )

    total = report["total_draft"]
    agg = " ".join(
        f"{k}:{report['aggregate_key_counts'][k]}({report['aggregate_key_counts'][k] / total * 100:.1f}%)"
        for k in OPTION_KEYS
    )
    lines.append(f"\nAggregate (409): [{agg}]")

    sims = report["similarity_pairs"]
    lines.append(f"\n-- Similarity Hits (SequenceMatcher >= {SIMILARITY_THRESHOLD:.2f}): {len(sims)} --")
    for s in sims:
        b_label = f"{s['id_b']} ({s['corpus_b']})" if "seed_b" not in s else f"{s['id_b']} [{s['seed_b']}]"
        lines.append(f"  {s['similarity']:.4f}: {s['id_a']} [{s['seed_a']}] <-> {b_label}")

    return "\n".join(lines)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Import Dhedi R Ghazali TWK Markdown banks into draft & quarantine JSONs."
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=REPO_ROOT / "bank_soal_twk_dhedi_ghazali",
        help="Input directory containing Dhedi TWK markdown bank files.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=REPO_ROOT / "data",
        help="Output directory for draft and quarantine JSON files.",
    )
    parser.add_argument(
        "--v1-bank",
        type=Path,
        default=REPO_ROOT / "bank_soal" / "bank_twk_v1.json",
        help="Path to v1.0 TWK bank JSON for similarity detection.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_SEED,
        help="Deterministic PRNG seed for A-E key rebalancing.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    report = run_import(
        input_dir=args.input_dir,
        out_dir=args.out_dir,
        v1_bank_path=args.v1_bank,
        seed=args.seed,
        repo_root=REPO_ROOT,
    )
    print(format_summary(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
