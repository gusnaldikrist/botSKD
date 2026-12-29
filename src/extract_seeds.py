#!/usr/bin/env python3
"""Deterministic Seed Manifest Extractor & Corpus Alert Sanitizer (SKD-02).

Parses TWK (`twk_skd_cpns_berasn/*.md`) and TKP (`tkp_skd_cpns_fandiap/*.md`)
Markdown tables and verification alert sources into deterministic JSON manifests:
  - data/seeds_twk.json
  - data/seeds_tkp.json

Uses Python 3.12 standard library only.
"""

from __future__ import annotations

import argparse
from difflib import SequenceMatcher
import json
from pathlib import Path
import re
import sys


REPO_ROOT = Path(__file__).resolve().parent.parent

TWK_MODULE_MAP: dict[str, str] = {
    "01_META_STRATEGI_DAN_JEBAKAN_TWK.md": "TWK-META",
    "02_NASIONALISME.md": "TWK-NAS",
    "03_INTEGRITAS.md": "TWK-INT",
    "04_BELA_NEGARA.md": "TWK-BEL",
    "05_PILAR_NEGARA.md": "TWK-PIL",
    "06_BAHASA_INDONESIA.md": "TWK-BIN",
}

TKP_MODULE_MAP: dict[str, str] = {
    "02_PELAYANAN_PUBLIK.md": "TKP-PP",
    "03_JEJARING_KERJA.md": "TKP-JK",
    "04_SOSIAL_BUDAYA.md": "TKP-SB",
    "05_TIK_TEKNOLOGI_INFORMASI.md": "TKP-TIK",
    "06_PROFESIONALISME.md": "TKP-PRO",
    "07_ANTI_RADIKALISME.md": "TKP-AR",
}

# Canonical assignment of the 18 TWK minimal pairs (12 used in MVP slots)
# Key: mp_index (1..18) -> (subskill, pair_variable, topic_group)
TWK_MP_META: dict[int, tuple[str, str, str]] = {
    1: ("TWK-PIL", "Tujuan dan cakupan perlindungan vaksinasi (privat vs nasional)", "Pancasila"),
    2: ("TWK-BEL", "Ada tidaknya pengorbanan fisik melampaui kewajiban profesi", "Bela Negara"),
    3: ("TWK-BEL", "Ada tidaknya pengorbanan biaya dan waktu pribadi di atas kewajiban biasa", "Bela Negara"),
    4: ("TWK-PIL", "Objek sasaran tindakan kekerasan/radikalisme (ibadah vs publik)", "Pancasila"),
    5: ("TWK-PIL", "Skala dampak pelanggaran hak (antarpribadi vs publik/negara)", "Pancasila"),
    6: ("TWK-INT", "Ada tidaknya pembanding biaya dan gaya hidup sederhana vs kepatuhan aturan", "Integritas"),
    7: ("TWK-INT", "Fokus keterbukaan fakta laporan vs kesiapan menanggung konsekuensi tugas", "Integritas"),
    8: ("TWK-INT", "Ide pokok aksi puncak saat menabung vs menolong kerabat yang kesulitan", "Integritas"),
    9: ("TWK-INT", "Menanggung sanksi atas kesalahan sendiri vs membuka fakta kasus ke publik", "Integritas"),
    10: ("TWK-INT", "Kemandirian ekonomi tanpa bergantung vs kegigihan membangun capaian baru", "Integritas"),
    11: ("TWK-NAS", "Kehadiran simbol identitas resmi negara vs promosi produk lokal", "Nasionalisme"),
    12: ("TWK-BEL", "Ada tidaknya unsur spionase/ancaman bersenjata vs kejahatan nonmiliter", "Bela Negara"),
    13: ("TWK-PIL", "Subjek pasal kesehatan (hak warga negara vs kewajiban negara)", "UUD-1945"),
    14: ("TWK-PIL", "Garis waktu akar nilai Pancasila (era kerajaan vs proklamasi pendirian NKRI)", "Pancasila"),
    15: ("TWK-PIL", "Ruang lingkup kedudukan Pancasila (ketatanegaraan vs perilaku harian)", "Pancasila"),
    16: ("TWK-NAS", "Wilayah pengakuan de facto dan garis demarkasi perundingan diplomasi", "Nasionalisme"),
    17: ("TWK-BIN", "Kehadiran adjektiva/penjelas kesamaan eksplisit sebelum kata pembanding", "Bahasa-Indonesia"),
    18: ("TWK-NAS", "Keseimbangan bahasa pemersatu dengan ruang pelestarian bahasa daerah", "Nasionalisme"),
}

# Canonical MVP minimal-pair selection for TWK (12 pairs = 24 slots)
TWK_MVP_MP_SELECTION: dict[str, list[int]] = {
    "TWK-NAS": [11, 16, 18],   # 3 pairs = 6 slots
    "TWK-INT": [6, 7, 9],      # 3 pairs = 6 slots
    "TWK-BEL": [3, 12],        # 2 pairs = 4 slots
    "TWK-BIN": [17],           # 1 pair  = 2 slots
    "TWK-PIL": [1, 15, 13],    # 3 pairs = 6 slots (2 Pancasila + 1 UUD-1945)
}

# Canonical assignment of the 18 TKP minimal pairs (12 used in MVP slots)
# Key: mp_index (1..18) -> (subskill, pair_variable)
TKP_MP_META: dict[int, tuple[str, str]] = {
    1: ("TKP-PP", "Peran petugas loket layanan vs staf non-loket saat kantor sibuk"),
    2: ("TKP-JK", "Urgensi kebutuhan layanan besok pagi vs perbaikan sistem jangka panjang"),
    3: ("TKP-JK", "Peran pemimpin proyek vs rekan sejajar saat anggota tim berhalangan"),
    4: ("TKP-PRO", "Legalitas perintah mendadak atasan (sah mendesak vs melanggar aturan)"),
    5: ("TKP-AR", "Kewenangan peran (rekan sejajar/diskusi internal vs satpam/auditor pelaporan)"),
    6: ("TKP-SB", "Batas adaptasi budaya lokal terhadap aturan agama dan negara"),
    7: ("TKP-AR", "Tingkat bukti ancaman radikalisme (dugaan tertutup vs paparan nyata ruang resmi)"),
    8: ("TKP-PRO", "Derajat urgensi konflik kepentingan dinas vs urusan keluarga mendadak"),
    9: ("TKP-PP", "Status jam buka resmi loket layanan saat warga datang"),
    10: ("TKP-TIK", "Kapasitas beban kerja dan pengulangan pertanyaan bantuan aplikasi rekan"),
    11: ("TKP-PP", "Verifikasi data sumber sebelum memperbaiki kesalahan surat warga"),
    12: ("TKP-PP", "Kepatuhan prosedur resmi vs jalur kenalan pada percepatan izin"),
    13: ("TKP-PP", "Batas kewenangan tupoksi resepsionis saat sistem pusat gangguan"),
    14: ("TKP-SB", "Motif kesadaran pelestarian budaya vs kepatuhan pasif aturan kantor"),
    15: ("TKP-SB", "Penerimaan tulus budaya antrean lokal vs ungkapan belum ikhlas"),
    16: ("TKP-AR", "Prioritas rekonsiliasi pemulihan konflik akut vs pembinaan toleransi umum"),
    17: ("TKP-TIK", "Keteladanan kolektif memakai aplikasi legal vs kepatuhan pribadi saja"),
    18: ("TKP-PRO", "Tindakan pencegahan kondusivitas di awal rapat vs reaksi sesudah terganggu"),
}

# Canonical MVP minimal-pair selection for TKP (12 pairs = 24 slots)
TKP_MVP_MP_SELECTION: dict[str, list[int]] = {
    "TKP-PP": [1, 11],    # 2 pairs = 4 slots
    "TKP-JK": [2, 3],     # 2 pairs = 4 slots
    "TKP-SB": [6, 15],    # 2 pairs = 4 slots
    "TKP-TIK": [10, 17],  # 2 pairs = 4 slots
    "TKP-PRO": [4, 18],   # 2 pairs = 4 slots
    "TKP-AR": [5, 7],     # 2 pairs = 4 slots
}

TWK_TARGET_CORPUS_COUNTS: dict[str, int] = {
    "TWK-NAS": 8,
    "TWK-INT": 8,
    "TWK-BEL": 10,
    "TWK-BIN": 5,  # + 2 MP + 5 EYD-V = 12
}

TWK_PIL_SUBPILLAR_COUNTS: list[tuple[str, int, int]] = [
    # (subpillar_name, total_slots, mp_indices_count_or_slots)
    ("Pancasila", 7, 2),   # 2 MP pairs (4 slots) + 3 corpus = 7 (001..007)
    ("UUD-1945", 8, 1),    # 1 MP pair  (2 slots) + 6 corpus = 8 (008..015)
    ("NKRI", 3, 0),        # 0 MP pairs           + 3 corpus = 3 (016..018)
    ("Bhinneka", 3, 0),    # 0 MP pairs           + 3 corpus = 3 (019..021)
]

TKP_TARGET_CORPUS_COUNTS: dict[str, int] = {
    "TKP-PP": 10,   # + 4 MP = 14
    "TKP-JK": 8,    # + 4 MP = 12
    "TKP-SB": 8,    # + 4 MP = 12
    "TKP-TIK": 7,   # + 4 MP = 11
    "TKP-PRO": 10,  # + 4 MP = 14
    "TKP-AR": 8,    # + 4 MP = 12
}

# Curated TWK alert keywords mapped cleanly to factual/ASR/slide verification notes
TWK_ALERT_KEYWORD_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Diponegoro", re.compile(r"\bdiponegoro\b", re.IGNORECASE)),
    ("Linggarjati", re.compile(r"\blinggarjati\b", re.IGNORECASE)),
    ("PPKI", re.compile(r"\bppki\b", re.IGNORECASE)),
    ("PKI", re.compile(r"\bpki\b", re.IGNORECASE)),
    ("sukuisme", re.compile(r"\bsukuisme\b", re.IGNORECASE)),
    ("Pasal 33", re.compile(r"\bpasal\s+33\b", re.IGNORECASE)),
    ("agama", re.compile(r"\bagama\b", re.IGNORECASE)),
    ("Permenhan", re.compile(r"\bpermenhan\b", re.IGNORECASE)),
    ("Asian Games", re.compile(r"\basian\s+games\b", re.IGNORECASE)),
    ("Perpres 7/2021", re.compile(r"perpres\s*(?:no\.?\s*)?7(?:\s+tahun\s+|/)2021", re.IGNORECASE)),
    ("Perpres 14/2021", re.compile(r"perpres\s*(?:no\.?\s*)?14(?:\s+tahun\s+|/)2021", re.IGNORECASE)),
    ("PP No. 66/1951", re.compile(r"pp\s*(?:no\.?\s*)?66(?:\s+tahun\s+|/)1951", re.IGNORECASE)),
    ("UU No. 3/2002", re.compile(r"uu\s*(?:no\.?\s*|nomor\s*)?3(?:\s+tahun\s+|/)20(?:02|22)", re.IGNORECASE)),
    ("UU No. 23/2019", re.compile(r"uu\s*(?:no\.?\s*|nomor\s*)?23(?:\s+tahun\s+|/)2019", re.IGNORECASE)),
    ("Pasal 28E", re.compile(r"\bpasal\s+28e\b", re.IGNORECASE)),
    ("Pasal 28H", re.compile(r"\bpasal\s+28h\b", re.IGNORECASE)),
    ("Pasal 27", re.compile(r"\bpasal\s+27\b", re.IGNORECASE)),
    ("Pasal 31", re.compile(r"\bpasal\s+31\b", re.IGNORECASE)),
    ("Pasal 1", re.compile(r"\bpasal\s+1\b", re.IGNORECASE)),
    ("Pasal 29", re.compile(r"\bpasal\s+29\b", re.IGNORECASE)),
    ("Pasal 23", re.compile(r"\bpasal\s+23\b", re.IGNORECASE)),
    ("Bhinneka Tunggal Ika", re.compile(r"bhinneka\s+tunggal\s+ika", re.IGNORECASE)),
    ("Sneevliet", re.compile(r"\bsneevliet\b", re.IGNORECASE)),
    ("ISDV", re.compile(r"\bisdv\b", re.IGNORECASE)),
    ("eufemisme", re.compile(r"\beufemisme\b", re.IGNORECASE)),
    ("siskamling", re.compile(r"\bsiskamling\b", re.IGNORECASE)),
    ("way of life", re.compile(r"way\s+of\s+life", re.IGNORECASE)),
    ("BPJS", re.compile(r"\bbpjs\b", re.IGNORECASE)),
    ("KPK", re.compile(r"\bkpk\b", re.IGNORECASE)),
    ("kapten sepak bola", re.compile(r"kapten\s+sepak\s+bola", re.IGNORECASE)),
    ("Teks slide tidak dibacakan utuh", re.compile(r"teks\s+slide\s+tidak\s+dibacakan\s+utuh", re.IGNORECASE)),
    ("1825", re.compile(r"\b1825\b")),
    ("1925", re.compile(r"\b1925\b")),
    ("18 provinsi", re.compile(r"\b18\s+provinsi\b", re.IGNORECASE)),
    ("38 provinsi", re.compile(r"\b38\s+provinsi\b", re.IGNORECASE)),
    ("Subtes Bahasa Indonesia", re.compile(r"subtes\s+bahasa\s+indonesia", re.IGNORECASE)),
    ("EYD V", re.compile(r"\beyd\s*v\b", re.IGNORECASE)),
]

TKP_ALERT_KEYWORD_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("V085", re.compile(r"\bV085\b")),
    ("V093", re.compile(r"\bV093\b")),
    ("V068", re.compile(r"\bV068\b")),
    ("V071", re.compile(r"\bV071\b")),
    ("V075", re.compile(r"\bV075\b")),
    ("V026", re.compile(r"\bV026\b")),
    ("V028", re.compile(r"\bV028\b")),
    ("V002", re.compile(r"\bV002\b")),
    ("V147", re.compile(r"\bV147\b")),
    ("V148", re.compile(r"\bV148\b")),
    ("V149", re.compile(r"\bV149\b")),
    ("V154", re.compile(r"\bV154\b")),
    ("V160", re.compile(r"\bV160\b")),
    ("Teks opsi di layar tidak dibacakan utuh", re.compile(r"teks\s+opsi\s+di\s+layar\s+tidak\s+dibacakan\s+utuh", re.IGNORECASE)),
    ("UU ASN 5/2014", re.compile(r"uu\s+asn(?:\s+nomor)?\s+5(?:\s+tahun\s+|/)2014", re.IGNORECASE)),
    ("UU ASN 20/2023", re.compile(r"uu\s+asn(?:\s+nomor)?\s+20(?:\s+tahun\s+|/)2023", re.IGNORECASE)),
    ("35 soal", re.compile(r"\b35\s+soal\b", re.IGNORECASE)),
    ("5 aspek", re.compile(r"\b5\s+(?:aspek|tema)\b", re.IGNORECASE)),
    ("Permenpan RB 23/2019", re.compile(r"permenpan\s*rb\s*23/2019", re.IGNORECASE)),
    ("Permenpan RB 27/2021", re.compile(r"permenpan\s*rb\s*27/2021", re.IGNORECASE)),
]


def unescape_cell(cell: str) -> str:
    """Unescape Markdown pipe escapes and strip backticks/outer whitespace."""
    cleaned = cell.replace(r"\|", "|").strip()
    return cleaned


def split_md_row(line: str) -> list[str]:
    """Split a Markdown pipe table row on unescaped pipes."""
    stripped = line.strip()
    parts = re.split(r"(?<!\\)\|", stripped)
    # Leading and trailing empty cells from outer pipes
    if parts and parts[0].strip() == "":
        parts = parts[1:]
    if parts and parts[-1].strip() == "":
        parts = parts[:-1]
    return [unescape_cell(p) for p in parts]


def is_separator_row(cols: list[str]) -> bool:
    """Return True if parsed table cells represent a Markdown separator row."""
    if not cols:
        return False
    return all(bool(re.fullmatch(r":?-{3,}:?", c.replace(" ", ""))) for c in cols)


def extract_section_table(path: Path, heading_prefix: str) -> list[tuple[int, list[str]]]:
    """Extract data rows (line_no, cols) from the Markdown table under heading_prefix."""
    lines = path.read_text(encoding="utf-8").splitlines()
    in_section = False
    is_sub = heading_prefix.startswith("### ")
    table_rows: list[tuple[int, list[str]]] = []

    for line_no, raw_line in enumerate(lines, start=1):
        if raw_line.startswith(heading_prefix):
            in_section = True
            continue
        if in_section:
            if raw_line.startswith("## ") and not raw_line.startswith(heading_prefix):
                break
            if is_sub and raw_line.startswith("### ") and not raw_line.startswith(heading_prefix):
                break
            if raw_line.strip().startswith("|"):
                cols = split_md_row(raw_line)
                table_rows.append((line_no, cols))
            elif table_rows:
                # End of table block inside section
                break

    if len(table_rows) < 2:
        raise ValueError(f"Expected Markdown table under {heading_prefix!r} in {path}")
    # Skip header (index 0) and separator (index 1)
    if not is_separator_row(table_rows[1][1]):
        raise ValueError(f"Expected separator row at line {table_rows[1][0]} in {path}")
    return table_rows[2:]


def parse_twk_citations(raw: str) -> list[str]:
    """Normalize TWK citations to canonical `[Part #X | MM:SS]` strings."""
    cleaned = raw.replace("`", "").replace(r"\|", "|")
    citations: list[str] = []
    for bracket_body in re.findall(r"\[([^\]]+)\]", cleaned):
        for piece in bracket_body.split(";"):
            candidate = re.sub(r"\s*\|\s*", " | ", piece.strip())
            if re.fullmatch(r"Part #\d+\s*\|\s*\d{2}:\d{2}", candidate):
                citations.append(f"[{candidate}]")
    return citations


def parse_tkp_citations(raw: str) -> list[str]:
    """Normalize TKP citations to canonical `[VXXX | YYYY | MM:SS]` strings."""
    cleaned = raw.replace("`", "").replace(r"\|", "|")
    citations: list[str] = []
    for bracket_body in re.findall(r"\[([^\]]+)\]", cleaned):
        for piece in bracket_body.split(";"):
            candidate = re.sub(r"\s*\|\s*", " | ", piece.strip())
            if re.fullmatch(r"V\d{3}\s*\|\s*\d{4}\s*\|\s*\d{2}:\d{2}", candidate):
                citations.append(f"[{candidate}]")
    return citations


def normalize_for_dedup(text: str) -> str:
    """Lowercase, strip punctuation, and collapse whitespace for similarity checks."""
    lowered = text.lower()
    no_punct = re.sub(r"[^\w\s]", " ", lowered)
    return re.sub(r"\s+", " ", no_punct).strip()


def extract_keywords(text: str, patterns: list[tuple[str, re.Pattern[str]]]) -> list[str]:
    """Extract sorted unique matching keywords from text."""
    found = [label for label, pat in patterns if pat.search(text)]
    return found


def extract_part_numbers(text: str) -> list[str]:
    """Extract unique sorted `Part #N` labels from text."""
    nums = sorted({int(m) for m in re.findall(r"Part #(\d+)", text)})
    return [f"Part #{n}" for n in nums]


def extract_v_codes(text: str) -> list[str]:
    """Extract unique sorted `VXXX` codes from text."""
    codes = sorted(set(re.findall(r"\bV\d{3}\b", text)))
    return codes


def classify_pilar_subtopic(scenario: str, correct_direction: str) -> str:
    """Classify a `05_PILAR_NEGARA.md` seed into Pancasila, UUD-1945, NKRI, or Bhinneka."""
    combined = f"{scenario} {correct_direction}".lower()
    if "bhinneka" in combined or "sampit" in combined or "keberagaman" in combined:
        return "Bhinneka"
    if any(
        kw in combined
        for kw in (
            "otonomi daerah",
            "pasal 18",
            "wawasan nusantara",
            "wawasan kebangsaan",
            "nkri",
            "negara kesatuan",
        )
    ):
        return "NKRI"
    if any(
        kw in combined
        for kw in (
            "pasal ",
            "uud",
            "pembukaan",
            "pokok pikiran",
            "amandemen",
            "putusan mk",
            "uji materi",
        )
    ):
        return "UUD-1945"
    return "Pancasila"


def extract_twk_alerts(root: Path) -> list[dict[str, object]]:
    """Extract all TWK verification alerts (45 index rows + 29 inline blockquotes)."""
    twk_dir = root / "twk_skd_cpns_berasn"
    alerts: list[dict[str, object]] = []
    idx = 0

    index_path = twk_dir / "00_INDEX_DAN_METODOLOGI.md"
    index_rel = index_path.relative_to(root).as_posix()
    for line_no, cols in extract_section_table(index_path, "## 7."):
        idx += 1
        part_raw = cols[0].strip()
        part_label = f"Part {part_raw}" if part_raw.startswith("#") else part_raw
        text = cols[1].strip()
        cits = parse_twk_citations(text)
        parts = extract_part_numbers(f"{part_label} {text}")
        kws = extract_keywords(text, TWK_ALERT_KEYWORD_PATTERNS)
        alerts.append(
            {
                "alert_id": f"TWK-ALERT-{idx:03d}",
                "alert_type": "index_table",
                "source_file": index_rel,
                "line_no": line_no,
                "part_or_code": part_label,
                "parts": parts,
                "citations": cits,
                "text": text,
                "keywords": kws,
            }
        )

    for md_path in sorted(twk_dir.glob("0[2-7]_*.md")):
        rel = md_path.relative_to(root).as_posix()
        lines = md_path.read_text(encoding="utf-8").splitlines()
        for line_no, raw_line in enumerate(lines, start=1):
            stripped = raw_line.strip()
            if stripped.startswith(">") and "[Catatan Verifikasi]" in stripped:
                idx += 1
                text = stripped.lstrip(">").strip()
                cits = parse_twk_citations(text)
                parts = extract_part_numbers(text)
                kws = extract_keywords(text, TWK_ALERT_KEYWORD_PATTERNS)
                alerts.append(
                    {
                        "alert_id": f"TWK-ALERT-{idx:03d}",
                        "alert_type": "inline_blockquote",
                        "source_file": rel,
                        "line_no": line_no,
                        "part_or_code": ", ".join(parts) if parts else "GENERAL",
                        "parts": parts,
                        "citations": cits,
                        "text": text,
                        "keywords": kws,
                    }
                )

    return alerts


def extract_tkp_alerts(root: Path) -> list[dict[str, object]]:
    """Extract all TKP verification alerts (7 limitation + 6 cross-year + 8 risk calibration)."""
    tkp_dir = root / "tkp_skd_cpns_fandiap"
    alerts: list[dict[str, object]] = []
    idx = 0

    index_path = tkp_dir / "00_INDEX_DAN_AUDIT_KANAL.md"
    index_rel = index_path.relative_to(root).as_posix()

    for line_no, cols in extract_section_table(index_path, "## 7."):
        idx += 1
        text = " — ".join(c for c in cols[1:] if c).strip()
        v_codes = extract_v_codes(text)
        cits = parse_tkp_citations(text)
        kws = extract_keywords(text, TKP_ALERT_KEYWORD_PATTERNS)
        alerts.append(
            {
                "alert_id": f"TKP-ALERT-{idx:03d}",
                "alert_type": "limitation_log",
                "source_file": index_rel,
                "line_no": line_no,
                "part_or_code": ", ".join(v_codes) if v_codes else f"LIMIT-{cols[0].strip()}",
                "v_codes": v_codes,
                "citations": cits,
                "text": text,
                "keywords": kws,
            }
        )

    for line_no, cols in extract_section_table(index_path, "## 8."):
        idx += 1
        text = " — ".join(c for c in cols[1:] if c).strip()
        v_codes = extract_v_codes(text)
        cits = parse_tkp_citations(text)
        kws = extract_keywords(text, TKP_ALERT_KEYWORD_PATTERNS)
        alerts.append(
            {
                "alert_id": f"TKP-ALERT-{idx:03d}",
                "alert_type": "cross_year_table",
                "source_file": index_rel,
                "line_no": line_no,
                "part_or_code": ", ".join(v_codes) if v_codes else f"XHIST-{cols[0].strip()}",
                "v_codes": v_codes,
                "citations": cits,
                "text": text,
                "keywords": kws,
            }
        )

    playbook_path = tkp_dir / "09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md"
    playbook_rel = playbook_path.relative_to(root).as_posix()
    for line_no, cols in extract_section_table(playbook_path, "### 5.1"):
        idx += 1
        text = f"{cols[0]} [{cols[1]}]: {cols[2]}".strip()
        src_col = cols[3] if len(cols) > 3 else ""
        cits = parse_tkp_citations(src_col)
        v_codes = extract_v_codes(f"{text} {src_col}")
        kws = extract_keywords(f"{text} {src_col}", TKP_ALERT_KEYWORD_PATTERNS)
        alerts.append(
            {
                "alert_id": f"TKP-ALERT-{idx:03d}",
                "alert_type": "risk_calibration",
                "source_file": playbook_rel,
                "line_no": line_no,
                "part_or_code": ", ".join(v_codes) if v_codes else cols[1].strip("[]"),
                "v_codes": v_codes,
                "citations": cits,
                "text": text,
                "keywords": kws,
            }
        )

    return alerts


def match_twk_alerts(
    seed_citations: list[str],
    seed_text: str,
    alerts: list[dict[str, object]],
) -> list[str]:
    """Return matching TWK verification alert IDs for a seed.

    Matching rules:
      - Exact `[Part #X | MM:SS]` citation overlap against any alert
      - `Part #N` overlap against inline `> [Catatan Verifikasi]` blockquotes
      - Alert keyword match in the seed text (case-insensitive)
    """
    seed_cit_set = set(seed_citations)
    seed_parts = set(extract_part_numbers(" ".join(seed_citations)))
    seed_kws = set(extract_keywords(seed_text, TWK_ALERT_KEYWORD_PATTERNS))
    matched_ids: list[str] = []

    for alert in alerts:
        alert_cits = set(alert["citations"])  # type: ignore[arg-type]
        alert_parts = set(alert["parts"])     # type: ignore[arg-type]
        alert_kws = set(alert["keywords"])    # type: ignore[arg-type]

        hit = False
        if seed_cit_set and (seed_cit_set & alert_cits):
            hit = True
        if alert["alert_type"] == "inline_blockquote" and (seed_parts & alert_parts):
            hit = True
        if seed_kws & alert_kws:
            hit = True

        if hit:
            matched_ids.append(str(alert["alert_id"]))

    return matched_ids


def match_tkp_alerts(
    seed_citations: list[str],
    seed_text: str,
    alerts: list[dict[str, object]],
) -> list[str]:
    """Return matching TKP verification alert IDs for a seed."""
    seed_v_codes = set(extract_v_codes(" ".join(seed_citations)))
    legacy_codes = {"V085", "V093", "V068", "V071"}
    seed_legacy_codes = seed_v_codes & legacy_codes
    seed_cits = set(seed_citations)
    seed_kws = set(extract_keywords(f"{seed_text} {' '.join(seed_citations)}", TKP_ALERT_KEYWORD_PATTERNS))
    has_incomplete_opt = "teks opsi di layar tidak dibacakan utuh" in seed_text.lower()

    matched_ids: list[str] = []
    for alert in alerts:
        alert_v_codes = set(alert["v_codes"])   # type: ignore[arg-type]
        alert_cits = set(alert["citations"])    # type: ignore[arg-type]
        alert_kws = set(alert["keywords"])      # type: ignore[arg-type]
        alert_text = str(alert["text"]).lower()

        hit = False
        if seed_legacy_codes & alert_v_codes:
            hit = True
        if "V071" in seed_legacy_codes and alert["alert_type"] in ("cross_year_table", "risk_calibration"):
            if "2021" in alert_text or "historis" in alert_text:
                hit = True
        if seed_cits & alert_cits:
            hit = True
        if has_incomplete_opt and "Teks opsi di layar tidak dibacakan utuh" in alert_kws:
            hit = True
        if seed_kws & alert_kws & (legacy_codes | {"Teks opsi di layar tidak dibacakan utuh", "UU ASN 5/2014", "35 soal", "5 aspek", "Permenpan RB 23/2019", "V147", "V148", "V149", "V154", "V160"}):
            hit = True

        if hit:
            matched_ids.append(str(alert["alert_id"]))

    return matched_ids


def deduplicate_matrix_seeds(seeds: list[dict[str, object]]) -> list[dict[str, object]]:
    """Detect and mark cross-module near-duplicate matrix rows, returning dedup_log."""
    kept: list[dict[str, object]] = []
    dedup_log: list[dict[str, object]] = []

    for seed in seeds:
        n_scen = normalize_for_dedup(str(seed["scenario"]))
        cit_key = tuple(sorted(set(seed["citations"])))  # type: ignore[arg-type]
        matched_canonical: dict[str, object] | None = None
        reason = ""
        sim_score = 0.0

        for canon in kept:
            if canon["module_code"] == seed["module_code"]:
                continue
            c_scen = str(canon["_norm_scenario"])
            c_cits = canon["_cit_key"]

            if n_scen == c_scen:
                matched_canonical = canon
                reason = "identical_normalized_scenario"
                sim_score = 1.0
                break

            ratio = SequenceMatcher(None, n_scen, c_scen).ratio()
            if ratio >= 0.85:
                matched_canonical = canon
                reason = "near_duplicate_scenario"
                sim_score = round(ratio, 4)
                break

            if cit_key and c_cits and cit_key == c_cits:
                matched_canonical = canon
                reason = "identical_cross_module_citations"
                sim_score = round(ratio, 4)
                break

        if matched_canonical is not None:
            seed["is_duplicate"] = True
            seed["duplicate_of"] = matched_canonical["seed_id"]
            dedup_log.append(
                {
                    "duplicate_seed_id": seed["seed_id"],
                    "canonical_seed_id": matched_canonical["seed_id"],
                    "duplicate_module": seed["module_code"],
                    "canonical_module": matched_canonical["module_code"],
                    "duplicate_file": seed["source_file"],
                    "duplicate_line": seed["line_no"],
                    "canonical_file": matched_canonical["source_file"],
                    "canonical_line": matched_canonical["line_no"],
                    "reason": reason,
                    "similarity": sim_score,
                    "scenario": seed["scenario"],
                }
            )
        else:
            seed["is_duplicate"] = False
            seed["duplicate_of"] = None
            seed["_norm_scenario"] = n_scen
            seed["_cit_key"] = cit_key
            kept.append(seed)

    for seed in kept:
        seed.pop("_norm_scenario", None)
        seed.pop("_cit_key", None)

    return dedup_log


def pick_corpus_seeds(
    candidates: list[dict[str, object]],
    needed: int,
    mp_used_cits: set[str],
    used_seed_ids: set[str],
) -> list[dict[str, object]]:
    """Deterministically pick `needed` unique corpus seeds, avoiding MP citation overlap first."""
    eligible = [
        s for s in candidates
        if not s["is_duplicate"] and s["seed_id"] not in used_seed_ids
    ]
    non_mp = [
        s for s in eligible
        if not (set(s["citations"]) & mp_used_cits)  # type: ignore[arg-type]
    ]
    overlapping = [
        s for s in eligible
        if set(s["citations"]) & mp_used_cits  # type: ignore[arg-type]
    ]
    ordered = non_mp + overlapping
    if len(ordered) < needed:
        raise ValueError(f"Insufficient unique corpus seeds: needed {needed}, found {len(ordered)}")
    selected = ordered[:needed]
    for s in selected:
        used_seed_ids.add(str(s["seed_id"]))
    return selected


def build_twk_manifest(root: Path) -> dict[str, object]:
    """Parse TWK corpus and allocate all 75 MVP slots deterministically."""
    twk_dir = root / "twk_skd_cpns_berasn"
    alerts = extract_twk_alerts(root)

    generated_from = sorted(
        p.relative_to(root).as_posix() for p in twk_dir.glob("0[0-8]_*.md")
    )

    # 1. Matrix seeds (01_..06_) -> 134 rows
    matrix_seeds: list[dict[str, object]] = []
    mat_idx = 0
    for md_path in sorted(twk_dir.glob("0[1-6]_*.md")):
        rel = md_path.relative_to(root).as_posix()
        module_code = TWK_MODULE_MAP[md_path.name]
        for line_no, cols in extract_section_table(md_path, "## 3."):
            mat_idx += 1
            scenario, correct_dir, distractor_pat, raw_src = cols[:4]
            cits = parse_twk_citations(raw_src)
            combined_text = f"{scenario} {correct_dir} {distractor_pat} {raw_src}"
            alert_ids = match_twk_alerts(cits, combined_text, alerts)
            pilar_subtopic = (
                classify_pilar_subtopic(scenario, correct_dir)
                if module_code == "TWK-PIL"
                else None
            )
            matrix_seeds.append(
                {
                    "seed_id": f"TWK-MAT-{mat_idx:03d}",
                    "module_code": module_code,
                    "pilar_subtopic": pilar_subtopic,
                    "source_file": rel,
                    "line_no": line_no,
                    "scenario": scenario,
                    "correct_direction": correct_dir,
                    "distractor_pattern": distractor_pat,
                    "citations": cits,
                    "verification_required": bool(alert_ids),
                    "verification_alert_ids": alert_ids,
                }
            )

    dedup_log = deduplicate_matrix_seeds(matrix_seeds)
    unique_count = sum(1 for s in matrix_seeds if not s["is_duplicate"])

    # 2. Minimal-pair seeds (08_ ## 3.) -> 18 rows
    playbook_path = twk_dir / "08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md"
    playbook_rel = playbook_path.relative_to(root).as_posix()
    minimal_pair_seeds: list[dict[str, object]] = []
    for line_no, cols in extract_section_table(playbook_path, "## 3."):
        mp_idx = int(cols[0].strip())
        subskill, pair_var, topic_group = TWK_MP_META[mp_idx]
        context, var_a, var_b, reason, raw_src = cols[1:6]
        cits = parse_twk_citations(raw_src)
        combined_text = f"{context} {var_a} {var_b} {reason} {raw_src}"
        alert_ids = match_twk_alerts(cits, combined_text, alerts)
        minimal_pair_seeds.append(
            {
                "seed_id": f"TWK-MP-{mp_idx:02d}",
                "mp_index": mp_idx,
                "mp_kind": "shift",
                "subskill": subskill,
                "topic_group": topic_group,
                "pair_variable": pair_var,
                "source_file": playbook_rel,
                "line_no": line_no,
                "context": context,
                "variant_a": var_a,
                "variant_b": var_b,
                "discriminator_reason": reason,
                "citations": cits,
                "verification_required": bool(alert_ids),
                "verification_alert_ids": alert_ids,
            }
        )

    # 3. Mini-drill seeds (08_ ### 5.2) -> 10 rows
    mini_drill_seeds: list[dict[str, object]] = []
    for line_no, cols in extract_section_table(playbook_path, "### 5.2"):
        drill_idx = int(cols[0].strip())
        scenario, options_text, winner_text, raw_src = cols[1:5]
        cits = parse_twk_citations(raw_src)
        combined_text = f"{scenario} {options_text} {winner_text} {raw_src}"
        alert_ids = match_twk_alerts(cits, combined_text, alerts)
        mini_drill_seeds.append(
            {
                "seed_id": f"TWK-DRILL-{drill_idx:02d}",
                "drill_index": drill_idx,
                "source_file": playbook_rel,
                "line_no": line_no,
                "scenario": scenario,
                "competing_options": options_text,
                "winner_analysis": winner_text,
                "citations": cits,
                "verification_required": bool(alert_ids),
                "verification_alert_ids": alert_ids,
            }
        )

    # 4. Allocate 75 TWK MVP slots per SPEC.md §6.1
    mp_by_idx = {int(m["mp_index"]): m for m in minimal_pair_seeds}
    mp_used_cits: set[str] = set()
    for indices in TWK_MVP_MP_SELECTION.values():
        for mp_i in indices:
            mp_used_cits.update(mp_by_idx[mp_i]["citations"])  # type: ignore[arg-type]

    used_seed_ids: set[str] = set()
    mvp_slots: list[dict[str, object]] = []

    def append_mp_pair_slots(
        subskill: str,
        pair_num: int,
        mp_idx: int,
        seq_start: int,
        topic_group: str | None = None,
    ) -> int:
        mp = mp_by_idx[mp_idx]
        pair_id = f"MP-{subskill}-{pair_num:02d}"
        tg = topic_group or str(mp["topic_group"])
        for variant_label, variant_key in (("A", "variant_a"), ("B", "variant_b")):
            slot_id = f"{subskill}-{seq_start:03d}"
            mvp_slots.append(
                {
                    "slot_id": slot_id,
                    "subskill": subskill,
                    "topic_group": tg,
                    "item_type": "minimal_pair",
                    "pair_id": pair_id,
                    "pair_variant": variant_label,
                    "pair_variable": mp["pair_variable"],
                    "source_seed_id": mp["seed_id"],
                    "eyd_v_slot": False,
                    "verification_required": mp["verification_required"],
                    "verification_alert_ids": list(mp["verification_alert_ids"]),  # type: ignore[arg-type]
                    "scenario_summary": f"{mp['context']} | {mp[variant_key]}",
                    "citations": list(mp["citations"]),  # type: ignore[arg-type]
                }
            )
            seq_start += 1
        return seq_start

    def append_corpus_slot(
        subskill: str,
        seq: int,
        seed: dict[str, object],
        topic_group: str,
    ) -> int:
        mvp_slots.append(
            {
                "slot_id": f"{subskill}-{seq:03d}",
                "subskill": subskill,
                "topic_group": topic_group,
                "item_type": "cat_5opt",
                "pair_id": None,
                "pair_variant": None,
                "pair_variable": None,
                "source_seed_id": seed["seed_id"],
                "eyd_v_slot": False,
                "verification_required": seed["verification_required"],
                "verification_alert_ids": list(seed["verification_alert_ids"]),  # type: ignore[arg-type]
                "scenario_summary": seed["scenario"],
                "citations": list(seed["citations"]),  # type: ignore[arg-type]
            }
        )
        return seq + 1

    # TWK-NAS (14), TWK-INT (14), TWK-BEL (14)
    for subskill in ("TWK-NAS", "TWK-INT", "TWK-BEL"):
        seq = 1
        for pair_num, mp_idx in enumerate(TWK_MVP_MP_SELECTION[subskill], start=1):
            seq = append_mp_pair_slots(subskill, pair_num, mp_idx, seq)
        pool = [s for s in matrix_seeds if s["module_code"] == subskill]
        picked = pick_corpus_seeds(
            pool, TWK_TARGET_CORPUS_COUNTS[subskill], mp_used_cits, used_seed_ids
        )
        for seed in picked:
            seq = append_corpus_slot(subskill, seq, seed, subskill)

    # TWK-BIN (12): 1 MP pair (001..002) + 5 corpus (003..007) + 5 EYD V (008..012)
    seq = 1
    seq = append_mp_pair_slots("TWK-BIN", 1, TWK_MVP_MP_SELECTION["TWK-BIN"][0], seq)
    bin_pool = [s for s in matrix_seeds if s["module_code"] == "TWK-BIN"]
    bin_picked = pick_corpus_seeds(
        bin_pool, TWK_TARGET_CORPUS_COUNTS["TWK-BIN"], mp_used_cits, used_seed_ids
    )
    for seed in bin_picked:
        seq = append_corpus_slot("TWK-BIN", seq, seed, "Bahasa-Indonesia")
    for eyd_idx in range(1, 6):
        mvp_slots.append(
            {
                "slot_id": f"TWK-BIN-{seq:03d}",
                "subskill": "TWK-BIN",
                "topic_group": "EYD-V",
                "item_type": "cat_5opt",
                "pair_id": None,
                "pair_variant": None,
                "pair_variable": None,
                "source_seed_id": f"EYD-V-NEW-{eyd_idx:02d}",
                "eyd_v_slot": True,
                "verification_required": False,
                "verification_alert_ids": [],
                "scenario_summary": f"EYD V / KBBI VI contextual ASN memo/policy HOTS slot #{eyd_idx}",
                "citations": [],
            }
        )
        seq += 1

    # TWK-PIL (21): 7 Pancasila (001..007), 8 UUD-1945 (008..015), 3 NKRI (016..018), 3 Bhinneka (019..021)
    pil_mp_by_subpillar: dict[str, list[int]] = {
        "Pancasila": [1, 15],
        "UUD-1945": [13],
        "NKRI": [],
        "Bhinneka": [],
    }
    seq = 1
    pair_counter = 1
    pil_pool = [s for s in matrix_seeds if s["module_code"] == "TWK-PIL"]
    for subpillar, total_slots, _ in TWK_PIL_SUBPILLAR_COUNTS:
        mp_list = pil_mp_by_subpillar[subpillar]
        for mp_idx in mp_list:
            seq = append_mp_pair_slots("TWK-PIL", pair_counter, mp_idx, seq, topic_group=subpillar)
            pair_counter += 1
        corpus_needed = total_slots - (len(mp_list) * 2)
        sub_pool = [s for s in pil_pool if s["pilar_subtopic"] == subpillar]
        picked = pick_corpus_seeds(sub_pool, corpus_needed, mp_used_cits, used_seed_ids)
        for seed in picked:
            seq = append_corpus_slot("TWK-PIL", seq, seed, subpillar)

    return {
        "domain": "TWK",
        "generated_from": generated_from,
        "counts": {
            "matrix_rows_raw": len(matrix_seeds),
            "matrix_rows_unique": unique_count,
            "minimal_pairs": len(minimal_pair_seeds),
            "mini_drills": len(mini_drill_seeds),
            "verification_alerts": len(alerts),
            "mvp_total_slots": len(mvp_slots),
        },
        "verification_alerts": alerts,
        "matrix_seeds": matrix_seeds,
        "minimal_pair_seeds": minimal_pair_seeds,
        "mini_drill_seeds": mini_drill_seeds,
        "dedup_log": dedup_log,
        "mvp_slots": mvp_slots,
    }


def build_tkp_manifest(root: Path) -> dict[str, object]:
    """Parse TKP corpus and allocate all 75 MVP slots deterministically."""
    tkp_dir = root / "tkp_skd_cpns_fandiap"
    alerts = extract_tkp_alerts(root)

    generated_from = sorted(
        [
            "tkp_skd_cpns_fandiap/00_INDEX_DAN_AUDIT_KANAL.md",
            *[
                p.relative_to(root).as_posix()
                for p in tkp_dir.glob("0[2-7]_*.md")
            ],
            "tkp_skd_cpns_fandiap/09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md",
        ]
    )

    # 1. Matrix seeds (02_..07_) -> 112 rows
    matrix_seeds: list[dict[str, object]] = []
    mat_idx = 0
    for md_path in sorted(tkp_dir.glob("0[2-7]_*.md")):
        rel = md_path.relative_to(root).as_posix()
        module_code = TKP_MODULE_MAP[md_path.name]
        for line_no, cols in extract_section_table(md_path, "## 3."):
            mat_idx += 1
            scenario, correct_dir, distractor_pat, raw_src = cols[:4]
            cits = parse_tkp_citations(raw_src)
            combined_text = f"{scenario} {correct_dir} {distractor_pat} {raw_src}"
            alert_ids = match_tkp_alerts(cits, combined_text, alerts)
            matrix_seeds.append(
                {
                    "seed_id": f"TKP-MAT-{mat_idx:03d}",
                    "module_code": module_code,
                    "source_file": rel,
                    "line_no": line_no,
                    "scenario": scenario,
                    "correct_direction": correct_dir,
                    "distractor_pattern": distractor_pat,
                    "citations": cits,
                    "verification_required": bool(alert_ids),
                    "verification_alert_ids": alert_ids,
                }
            )

    dedup_log = deduplicate_matrix_seeds(matrix_seeds)
    unique_count = sum(1 for s in matrix_seeds if not s["is_duplicate"])

    # 2. Minimal-pair seeds (09_ ### 3.1 + ### 3.2) -> 18 rows
    playbook_path = tkp_dir / "09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md"
    playbook_rel = playbook_path.relative_to(root).as_posix()
    minimal_pair_seeds: list[dict[str, object]] = []
    for heading, mp_kind in (("### 3.1", "shift"), ("### 3.2", "contrast")):
        for line_no, cols in extract_section_table(playbook_path, heading):
            mp_idx = int(cols[0].strip())
            subskill, pair_var = TKP_MP_META[mp_idx]
            context, var_a, var_b, reason, raw_src = cols[1:6]
            cits = parse_tkp_citations(raw_src)
            combined_text = f"{context} {var_a} {var_b} {reason} {raw_src}"
            alert_ids = match_tkp_alerts(cits, combined_text, alerts)
            minimal_pair_seeds.append(
                {
                    "seed_id": f"TKP-MP-{mp_idx:02d}",
                    "mp_index": mp_idx,
                    "mp_kind": mp_kind,
                    "subskill": subskill,
                    "pair_variable": pair_var,
                    "source_file": playbook_rel,
                    "line_no": line_no,
                    "context": context,
                    "variant_a": var_a,
                    "variant_b": var_b,
                    "discriminator_reason": reason,
                    "citations": cits,
                    "verification_required": bool(alert_ids),
                    "verification_alert_ids": alert_ids,
                }
            )

    # 3. Mini-drill seeds (09_ ### 5.2) -> 10 rows
    mini_drill_seeds: list[dict[str, object]] = []
    for line_no, cols in extract_section_table(playbook_path, "### 5.2"):
        drill_idx = int(cols[0].strip())
        scenario, options_text, winner_text, raw_src = cols[1:5]
        cits = parse_tkp_citations(raw_src)
        combined_text = f"{scenario} {options_text} {winner_text} {raw_src}"
        alert_ids = match_tkp_alerts(cits, combined_text, alerts)
        mini_drill_seeds.append(
            {
                "seed_id": f"TKP-DRILL-{drill_idx:02d}",
                "drill_index": drill_idx,
                "source_file": playbook_rel,
                "line_no": line_no,
                "scenario": scenario,
                "competing_options": options_text,
                "winner_analysis": winner_text,
                "citations": cits,
                "verification_required": bool(alert_ids),
                "verification_alert_ids": alert_ids,
            }
        )

    # 4. Allocate 75 TKP MVP slots per SPEC.md §6.2
    mp_by_idx = {int(m["mp_index"]): m for m in minimal_pair_seeds}
    mp_used_cits: set[str] = set()
    for indices in TKP_MVP_MP_SELECTION.values():
        for mp_i in indices:
            mp_used_cits.update(mp_by_idx[mp_i]["citations"])  # type: ignore[arg-type]

    used_seed_ids: set[str] = set()
    mvp_slots: list[dict[str, object]] = []

    for subskill in ("TKP-PP", "TKP-JK", "TKP-SB", "TKP-TIK", "TKP-PRO", "TKP-AR"):
        seq = 1
        for pair_num, mp_idx in enumerate(TKP_MVP_MP_SELECTION[subskill], start=1):
            mp = mp_by_idx[mp_idx]
            pair_id = f"MP-{subskill}-{pair_num:02d}"
            for variant_label, variant_key in (("A", "variant_a"), ("B", "variant_b")):
                mvp_slots.append(
                    {
                        "slot_id": f"{subskill}-{seq:03d}",
                        "subskill": subskill,
                        "topic_group": subskill,
                        "item_type": "minimal_pair",
                        "pair_id": pair_id,
                        "pair_variant": variant_label,
                        "pair_variable": mp["pair_variable"],
                        "source_seed_id": mp["seed_id"],
                        "eyd_v_slot": False,
                        "verification_required": mp["verification_required"],
                        "verification_alert_ids": list(mp["verification_alert_ids"]),  # type: ignore[arg-type]
                        "scenario_summary": f"{mp['context']} | {mp[variant_key]}",
                        "citations": list(mp["citations"]),  # type: ignore[arg-type]
                    }
                )
                seq += 1

        pool = [s for s in matrix_seeds if s["module_code"] == subskill]
        picked = pick_corpus_seeds(
            pool, TKP_TARGET_CORPUS_COUNTS[subskill], mp_used_cits, used_seed_ids
        )
        for seed in picked:
            mvp_slots.append(
                {
                    "slot_id": f"{subskill}-{seq:03d}",
                    "subskill": subskill,
                    "topic_group": subskill,
                    "item_type": "cat_5opt",
                    "pair_id": None,
                    "pair_variant": None,
                    "pair_variable": None,
                    "source_seed_id": seed["seed_id"],
                    "eyd_v_slot": False,
                    "verification_required": seed["verification_required"],
                    "verification_alert_ids": list(seed["verification_alert_ids"]),  # type: ignore[arg-type]
                    "scenario_summary": seed["scenario"],
                    "citations": list(seed["citations"]),  # type: ignore[arg-type]
                }
            )
            seq += 1

    return {
        "domain": "TKP",
        "generated_from": generated_from,
        "counts": {
            "matrix_rows_raw": len(matrix_seeds),
            "matrix_rows_unique": unique_count,
            "minimal_pairs": len(minimal_pair_seeds),
            "mini_drills": len(mini_drill_seeds),
            "verification_alerts": len(alerts),
            "mvp_total_slots": len(mvp_slots),
        },
        "verification_alerts": alerts,
        "matrix_seeds": matrix_seeds,
        "minimal_pair_seeds": minimal_pair_seeds,
        "mini_drill_seeds": mini_drill_seeds,
        "dedup_log": dedup_log,
        "mvp_slots": mvp_slots,
    }


def write_manifest(path: Path, payload: dict[str, object]) -> None:
    """Write deterministic formatted JSON manifest to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    path.write_text(serialized, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Extract deterministic TWK and TKP seed manifests from corpus Markdown files."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=REPO_ROOT,
        help="Repository root directory containing corpus folders (default: repo root).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory for seeds_twk.json and seeds_tkp.json (default: <root>/data).",
    )
    args = parser.parse_args(argv)

    root = args.root.resolve()
    out_dir = (args.out_dir if args.out_dir is not None else root / "data").resolve()

    twk_manifest = build_twk_manifest(root)
    tkp_manifest = build_tkp_manifest(root)

    twk_out = out_dir / "seeds_twk.json"
    tkp_out = out_dir / "seeds_tkp.json"
    write_manifest(twk_out, twk_manifest)
    write_manifest(tkp_out, tkp_manifest)

    summary = {
        "twk": twk_manifest["counts"],
        "tkp": tkp_manifest["counts"],
        "outputs": [str(twk_out), str(tkp_out)],
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
