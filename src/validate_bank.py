#!/usr/bin/env python3
"""Deterministic linter and validator for botSKD question banks (TWK & TKP).

Uses Python 3.12 standard library only. Enforces structural equivalence with
schema/question_twk.schema.json and schema/question_tkp.schema.json, plus all
anti-bias, uniqueness, grounding, minimal-pair, and bahasa-indonesia-plain rules.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from difflib import SequenceMatcher
import glob
import json
from pathlib import Path
import re
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent

OPTION_KEYS = ("A", "B", "C", "D", "E")
REQUIRED_TOP_LEVEL_KEYS = (
    "id",
    "domain",
    "subskill",
    "topic_tag",
    "item_type",
    "pair_id",
    "pair_variable",
    "difficulty",
    "stem",
    "options",
    "scoring",
    "discriminator_axis",
    "decision_tree_node",
    "trap_tags",
    "rule_confidence",
    "grounding",
    "rationale",
    "seed_id",
)

TWK_SUBSKILLS = {"TWK-NAS", "TWK-INT", "TWK-BEL", "TWK-PIL", "TWK-BIN"}
TKP_SUBSKILLS = {"TKP-PP", "TKP-JK", "TKP-SB", "TKP-TIK", "TKP-PRO", "TKP-AR"}
ITEM_TYPES = {"cat_5opt", "minimal_pair"}
DIFFICULTIES = {"medium", "hard"}
RULE_CONFIDENCES = {"HARD_RULE", "HEURISTIK_PEMATERI"}

TWK_ID_RE = re.compile(r"\ATWK-(NAS|INT|BEL|PIL|BIN)-\d{3}\Z")
TKP_ID_RE = re.compile(r"\ATKP-(PP|JK|SB|TIK|PRO|AR)-\d{3}\Z")
TWK_PAIR_ID_RE = re.compile(r"\AMP-TWK-(NAS|INT|BEL|PIL|BIN)-\d{2}\Z")
TKP_PAIR_ID_RE = re.compile(r"\AMP-TKP-(PP|JK|SB|TIK|PRO|AR)-\d{2}\Z")
TWK_CITATION_RE = re.compile(
    r"\A(?:\[Part #\d+ \| \d{2}:\d{2}\]|\[[^\[\]|]+ \| \d{2,3}:\d{2}[–-]\d{2,3}:\d{2}\])\Z"
)
TKP_CITATION_RE = re.compile(
    r"\A(?:\[V\d{3} \| \d{4} \| \d{2}:\d{2}\]|\[PART #[A-Za-z0-9-]+ \| \d{2}:\d{2}[–-]\d{2}:\d{2}\])\Z"
)

EYD_PREFIX = "EYD-V/KBBI-VI"

# Abbreviation & numeric protection before sentence splitting
_DOT_PLACEHOLDER = "\u0000"
_PROTECTED_PATTERNS = (
    re.compile(r"\bs\.d\.", re.IGNORECASE),
    re.compile(r"\ba\.n\.", re.IGNORECASE),
    re.compile(r"\b(?:No|no|Dr|Ir|Moh|H|jo|Jo)\."),
    re.compile(r"\bPasal\s+\d+[A-Z]?\.(?=\s+[a-z(])"),
    re.compile(r"(?<=\d)\.(?=\d)"),
)
_SENTENCE_SPLIT_RE = re.compile(r"[.!?]+(?:\s+|\Z)")
_WORD_RE = re.compile(r"\S+")

FORBIDDEN_TOKEN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("vs", re.compile(r"\bvs\b", re.IGNORECASE)),
    ("info", re.compile(r"\binfo\b", re.IGNORECASE)),
    ("terkait", re.compile(r"\bterkait\b", re.IGNORECASE)),
    ("mis.", re.compile(r"\bmis\.", re.IGNORECASE)),
    ("yang mana", re.compile(r"\byang\s+mana\b", re.IGNORECASE)),
    ("yaitu adalah", re.compile(r"\byaitu\s+adalah\b", re.IGNORECASE)),
    ("yg", re.compile(r"\byg\b", re.IGNORECASE)),
    ("dgn", re.compile(r"\bdgn\b", re.IGNORECASE)),
    ("utk", re.compile(r"\butk\b", re.IGNORECASE)),
    ("dll", re.compile(r"\bdll(?:\.|\b)", re.IGNORECASE)),
    ("dsb", re.compile(r"\bdsb(?:\.|\b)", re.IGNORECASE)),
)

RATIONALE_PLACEHOLDER_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("tidak dibahas eksplisit", re.compile(r"tidak dibahas eksplisit", re.IGNORECASE)),
    ("direenshot/screenshot", re.compile(r"direenshot|\bscreenshot\b", re.IGNORECASE)),
    ("soal nomor", re.compile(r"\bsoal nomor\b", re.IGNORECASE)),
    ("bos", re.compile(r"\bbos\b", re.IGNORECASE)),
    ("dalam transkrip/oleh pemateri", re.compile(r"dalam transkrip|oleh pemateri", re.IGNORECASE)),
    ("kata kunci pembahasan di atas", re.compile(r"kata kunci pembahasan di atas", re.IGNORECASE)),
    ("kita lanjut/next soal", re.compile(r"\bkita lanjut\b|\bnext soal\b", re.IGNORECASE)),
)

TKP_PLACEHOLDER_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("Tidak terverifikasi", re.compile(r"tidak\s+terverifikasi", re.IGNORECASE)),
    (
        "Pemateri tidak menyebutkan skor",
        re.compile(r"pemateri\s+tidak\s+menyebutkan\s+skor", re.IGNORECASE),
    ),
)

SCORE_TAG_PLACEHOLDER_RE = re.compile(
    r"\A(?:placeholder|todo|tbd|n/?a|-+|kosong|tidak\s+terverifikasi|pemateri\s+tidak\s+menyebutkan\s+skor)\Z",
    re.IGNORECASE,
)


@dataclass
class Issue:
    severity: str  # "ERROR" | "WARNING"
    code: str
    file: str
    item_id: str | None
    message: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "severity": self.severity,
            "code": self.code,
            "file": self.file,
            "item_id": self.item_id,
            "message": self.message,
        }


@dataclass
class ValidationResult:
    errors: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)
    skipped_files: list[dict[str, str]] = field(default_factory=list)
    file_metrics: list[dict[str, Any]] = field(default_factory=list)
    domain_metrics: dict[str, dict[str, Any]] = field(default_factory=dict)
    total_items: int = 0
    files_checked: int = 0

    def add_error(self, code: str, file: str, item_id: str | None, message: str) -> None:
        self.errors.append(Issue("ERROR", code, file, item_id, message))

    def add_warning(self, code: str, file: str, item_id: str | None, message: str) -> None:
        self.warnings.append(Issue("WARNING", code, file, item_id, message))

    def to_dict(self) -> dict[str, Any]:
        return {
            "summary": {
                "files_checked": self.files_checked,
                "files_skipped": len(self.skipped_files),
                "total_items": self.total_items,
                "twk_count": self.domain_metrics.get("TWK", {}).get("count", 0),
                "tkp_count": self.domain_metrics.get("TKP", {}).get("count", 0),
                "error_count": len(self.errors),
                "warning_count": len(self.warnings),
                "passed": len(self.errors) == 0,
            },
            "skipped_files": self.skipped_files,
            "files": self.file_metrics,
            "domains": self.domain_metrics,
            "errors": [e.to_dict() for e in self.errors],
            "warnings": [w.to_dict() for w in self.warnings],
        }


def _is_str_min(val: Any, min_len: int) -> bool:
    return isinstance(val, str) and len(val.strip()) >= min_len


def _is_strict_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def _normalize_text(text: str) -> str:
    return " ".join(text.strip().lower().split())


def split_protected_sentences(text: str) -> list[str]:
    """Split Indonesian rationale text into sentences while protecting abbreviations."""
    protected = text.strip()
    if not protected:
        return []
    for pat in _PROTECTED_PATTERNS:
        protected = pat.sub(lambda m: m.group(0).replace(".", _DOT_PLACEHOLDER), protected)
    raw_parts = _SENTENCE_SPLIT_RE.split(protected)
    sentences: list[str] = []
    for part in raw_parts:
        restored = part.replace(_DOT_PLACEHOLDER, ".").strip()
        if restored:
            sentences.append(restored)
    return sentences


def count_words(sentence: str) -> int:
    return len(_WORD_RE.findall(sentence))


def extract_md_citations(md_path: Path) -> set[str]:
    """Extract canonical citation tokens from a corpus Markdown file.

    Captures citations inside inline text, backticked ``- **Sumber:** `[...]` ``
    lines, and semicolon-separated multi-citation brackets.
    """
    raw = md_path.read_text(encoding="utf-8")
    normalized = raw.replace("\\|", "|")
    found: set[str] = set()
    for bracket_body in re.findall(r"\[([^\[\]]+)\]", normalized):
        for piece in bracket_body.split(";"):
            cleaned = piece.strip()
            if cleaned:
                found.add(f"[{cleaned}]")
    return found


def _iter_string_fields(node: Any, prefix: str = ""):
    if isinstance(node, str):
        yield prefix, node
    elif isinstance(node, dict):
        for key, value in node.items():
            child = f"{prefix}.{key}" if prefix else str(key)
            yield from _iter_string_fields(value, child)
    elif isinstance(node, list):
        for idx, value in enumerate(node):
            yield from _iter_string_fields(value, f"{prefix}[{idx}]")


def _check_exact_keys(
    obj: dict[str, Any],
    expected_keys: tuple[str, ...] | set[str],
    ctx: str,
    file_label: str,
    item_id: str | None,
    result: ValidationResult,
) -> bool:
    expected_set = set(expected_keys)
    actual_set = set(obj.keys())
    missing = sorted(expected_set - actual_set)
    extra = sorted(actual_set - expected_set)
    ok = True
    if missing:
        result.add_error("SCHEMA_MISSING_KEY", file_label, item_id, f"{ctx}: missing required keys {missing}")
        ok = False
    if extra:
        result.add_error("SCHEMA_ADDITIONAL_PROP", file_label, item_id, f"{ctx}: unexpected additional keys {extra}")
        ok = False
    return ok


def validate_item_schema(
    item: Any,
    file_label: str,
    idx: int,
    result: ValidationResult,
) -> str | None:
    """Validate one question dict against TWK or TKP Draft-2020-12 schema.

    Returns the item's domain ("TWK" or "TKP") if structurally identifiable, else None.
    """
    if not isinstance(item, dict):
        result.add_error(
            "SCHEMA_TYPE",
            file_label,
            f"#{idx}",
            f"Item at index {idx} must be a JSON object, got {type(item).__name__}",
        )
        return None

    item_id_raw = item.get("id")
    item_id = item_id_raw if isinstance(item_id_raw, str) and item_id_raw else f"#{idx}"

    _check_exact_keys(item, REQUIRED_TOP_LEVEL_KEYS, "root", file_label, item_id, result)

    domain = item.get("domain")
    if domain not in ("TWK", "TKP"):
        result.add_error(
            "SCHEMA_ENUM",
            file_label,
            item_id,
            f"domain must be 'TWK' or 'TKP', got {domain!r}",
        )
        return None

    is_twk = domain == "TWK"

    # id
    id_re = TWK_ID_RE if is_twk else TKP_ID_RE
    if not isinstance(item_id_raw, str) or not id_re.fullmatch(item_id_raw):
        result.add_error(
            "SCHEMA_PATTERN",
            file_label,
            item_id,
            f"id {item_id_raw!r} does not match {id_re.pattern}",
        )

    # subskill
    allowed_subskills = TWK_SUBSKILLS if is_twk else TKP_SUBSKILLS
    if item.get("subskill") not in allowed_subskills:
        result.add_error(
            "SCHEMA_ENUM",
            file_label,
            item_id,
            f"subskill {item.get('subskill')!r} not in {sorted(allowed_subskills)}",
        )

    # topic_tag
    if not _is_str_min(item.get("topic_tag"), 1):
        result.add_error("SCHEMA_STRING", file_label, item_id, "topic_tag must be a non-empty string")

    # item_type + pair_id + pair_variable (if/then/else iff)
    item_type = item.get("item_type")
    pair_id = item.get("pair_id")
    pair_var = item.get("pair_variable")
    pair_re = TWK_PAIR_ID_RE if is_twk else TKP_PAIR_ID_RE

    if item_type not in ITEM_TYPES:
        result.add_error(
            "SCHEMA_ENUM",
            file_label,
            item_id,
            f"item_type {item_type!r} must be one of {sorted(ITEM_TYPES)}",
        )
    elif item_type == "minimal_pair":
        if not isinstance(pair_id, str) or not pair_re.fullmatch(pair_id):
            result.add_error(
                "SCHEMA_MINIMAL_PAIR",
                file_label,
                item_id,
                f"item_type='minimal_pair' requires pair_id matching {pair_re.pattern}, got {pair_id!r}",
            )
        if not _is_str_min(pair_var, 1):
            result.add_error(
                "SCHEMA_MINIMAL_PAIR",
                file_label,
                item_id,
                f"item_type='minimal_pair' requires non-empty string pair_variable, got {pair_var!r}",
            )
    else:  # cat_5opt
        if pair_id is not None:
            result.add_error(
                "SCHEMA_MINIMAL_PAIR",
                file_label,
                item_id,
                f"item_type='cat_5opt' requires pair_id=null, got {pair_id!r}",
            )
        if pair_var is not None:
            result.add_error(
                "SCHEMA_MINIMAL_PAIR",
                file_label,
                item_id,
                f"item_type='cat_5opt' requires pair_variable=null, got {pair_var!r}",
            )

    # difficulty
    if item.get("difficulty") not in DIFFICULTIES:
        result.add_error(
            "SCHEMA_ENUM",
            file_label,
            item_id,
            f"difficulty {item.get('difficulty')!r} must be 'medium' or 'hard'",
        )

    # stem
    if not _is_str_min(item.get("stem"), 40):
        result.add_error(
            "SCHEMA_STRING",
            file_label,
            item_id,
            "stem must be a string with at least 40 characters",
        )

    # options
    options = item.get("options")
    if not isinstance(options, dict):
        result.add_error("SCHEMA_TYPE", file_label, item_id, "options must be an object")
    else:
        _check_exact_keys(options, OPTION_KEYS, "options", file_label, item_id, result)
        norm_opt_values: set[str] = set()
        valid_opt_strings = True
        is_twk_bin = item.get("subskill") == "TWK-BIN"
        for k in OPTION_KEYS:
            if k in options:
                val = options[k]
                if not _is_str_min(val, 5):
                    result.add_error(
                        "OPTION_INVALID",
                        file_label,
                        item_id,
                        f"options.{k} must be a non-empty string of >= 5 characters",
                    )
                    valid_opt_strings = False
                else:
                    norm_val = " ".join(val.strip().split()) if is_twk_bin else _normalize_text(val)
                    norm_opt_values.add(norm_val)
        if valid_opt_strings and all(k in options for k in OPTION_KEYS) and len(norm_opt_values) != 5:
            case_mode = "case-sensitive stripped" if is_twk_bin else "case-insensitive stripped"
            result.add_error(
                "OPTION_DUPLICATE",
                file_label,
                item_id,
                f"options A..E must have 5 mutually distinct values ({case_mode})",
            )

    # scoring
    scoring = item.get("scoring")
    if not isinstance(scoring, dict):
        result.add_error("SCHEMA_TYPE", file_label, item_id, "scoring must be an object")
    elif is_twk:
        _check_exact_keys(scoring, ("correct_key",), "scoring", file_label, item_id, result)
        ck = scoring.get("correct_key")
        if ck not in OPTION_KEYS:
            result.add_error(
                "SCHEMA_ENUM",
                file_label,
                item_id,
                f"scoring.correct_key must be one of A..E, got {ck!r}",
            )
    else:
        _check_exact_keys(scoring, ("scores", "score_tags"), "scoring", file_label, item_id, result)
        scores = scoring.get("scores")
        if not isinstance(scores, dict):
            result.add_error("SCHEMA_TYPE", file_label, item_id, "scoring.scores must be an object")
        else:
            _check_exact_keys(scores, OPTION_KEYS, "scoring.scores", file_label, item_id, result)
            score_vals: list[int] = []
            for k in OPTION_KEYS:
                if k in scores:
                    v = scores[k]
                    if not _is_strict_int(v) or not (1 <= v <= 5):
                        result.add_error(
                            "TKP_SCORE_INVALID",
                            file_label,
                            item_id,
                            f"scoring.scores.{k} must be an integer in 1..5, got {v!r}",
                        )
                    else:
                        score_vals.append(v)
            if len(score_vals) == 5 and set(score_vals) != {1, 2, 3, 4, 5}:
                result.add_error(
                    "TKP_SCORE_PERMUTATION",
                    file_label,
                    item_id,
                    f"scoring.scores values must be an exact permutation of {{1,2,3,4,5}}, got {scores}",
                )

        score_tags = scoring.get("score_tags")
        if not isinstance(score_tags, dict):
            result.add_error("SCHEMA_TYPE", file_label, item_id, "scoring.score_tags must be an object")
        else:
            _check_exact_keys(score_tags, OPTION_KEYS, "scoring.score_tags", file_label, item_id, result)
            for k in OPTION_KEYS:
                if k in score_tags and not _is_str_min(score_tags[k], 1):
                    result.add_error(
                        "SCHEMA_STRING",
                        file_label,
                        item_id,
                        f"scoring.score_tags.{k} must be a non-empty string",
                    )

    # discriminator_axis, decision_tree_node, trap_tags, rule_confidence
    if not _is_str_min(item.get("discriminator_axis"), 5):
        result.add_error("SCHEMA_STRING", file_label, item_id, "discriminator_axis must be >= 5 chars")
    if not _is_str_min(item.get("decision_tree_node"), 3):
        result.add_error("SCHEMA_STRING", file_label, item_id, "decision_tree_node must be >= 3 chars")

    trap_tags = item.get("trap_tags")
    if not isinstance(trap_tags, list) or len(trap_tags) < 1 or any(not _is_str_min(t, 1) for t in trap_tags):
        result.add_error(
            "SCHEMA_ARRAY",
            file_label,
            item_id,
            "trap_tags must be a non-empty array of non-empty strings",
        )

    if item.get("rule_confidence") not in RULE_CONFIDENCES:
        result.add_error(
            "SCHEMA_ENUM",
            file_label,
            item_id,
            f"rule_confidence {item.get('rule_confidence')!r} must be in {sorted(RULE_CONFIDENCES)}",
        )

    # grounding
    grounding = item.get("grounding")
    if not isinstance(grounding, dict):
        result.add_error("SCHEMA_TYPE", file_label, item_id, "grounding must be an object")
    else:
        _check_exact_keys(
            grounding,
            ("source_files", "citations", "primary_ref"),
            "grounding",
            file_label,
            item_id,
            result,
        )
        source_files = grounding.get("source_files")
        if (
            not isinstance(source_files, list)
            or len(source_files) < 1
            or any(not _is_str_min(sf, 1) for sf in source_files)
        ):
            result.add_error(
                "SCHEMA_ARRAY",
                file_label,
                item_id,
                "grounding.source_files must be a non-empty array of non-empty strings",
            )

        primary_ref = grounding.get("primary_ref")
        if not _is_str_min(primary_ref, 3):
            result.add_error("SCHEMA_STRING", file_label, item_id, "grounding.primary_ref must be >= 3 chars")

        citations = grounding.get("citations")
        is_eyd = is_twk and isinstance(primary_ref, str) and primary_ref.startswith(EYD_PREFIX)
        cit_re = TWK_CITATION_RE if is_twk else TKP_CITATION_RE
        if not isinstance(citations, list):
            result.add_error("SCHEMA_TYPE", file_label, item_id, "grounding.citations must be an array")
        else:
            if not is_eyd and len(citations) < 1:
                result.add_error(
                    "SCHEMA_ARRAY",
                    file_label,
                    item_id,
                    "grounding.citations must contain at least 1 citation",
                )
            for cit in citations:
                if not isinstance(cit, str) or not cit_re.fullmatch(cit):
                    result.add_error(
                        "CITATION_FORMAT",
                        file_label,
                        item_id,
                        f"citation {cit!r} does not match {cit_re.pattern}",
                    )

    # rationale
    rationale = item.get("rationale")
    if not isinstance(rationale, dict):
        result.add_error("SCHEMA_TYPE", file_label, item_id, "rationale must be an object")
    else:
        _check_exact_keys(
            rationale,
            ("key_reason", "option_analysis", "mnemonic", "point_5_vs_4_diff"),
            "rationale",
            file_label,
            item_id,
            result,
        )
        if not _is_str_min(rationale.get("key_reason"), 10):
            result.add_error("SCHEMA_STRING", file_label, item_id, "rationale.key_reason must be >= 10 chars")
        if not _is_str_min(rationale.get("mnemonic"), 5):
            result.add_error("SCHEMA_STRING", file_label, item_id, "rationale.mnemonic must be >= 5 chars")

        opt_analysis = rationale.get("option_analysis")
        if not isinstance(opt_analysis, dict):
            result.add_error("SCHEMA_TYPE", file_label, item_id, "rationale.option_analysis must be an object")
        else:
            _check_exact_keys(opt_analysis, OPTION_KEYS, "rationale.option_analysis", file_label, item_id, result)
            for k in OPTION_KEYS:
                if k in opt_analysis and not _is_str_min(opt_analysis[k], 5):
                    result.add_error(
                        "SCHEMA_STRING",
                        file_label,
                        item_id,
                        f"rationale.option_analysis.{k} must be >= 5 chars",
                    )

        p5v4 = rationale.get("point_5_vs_4_diff")
        if is_twk:
            if p5v4 is not None and not isinstance(p5v4, str):
                result.add_error(
                    "SCHEMA_TYPE",
                    file_label,
                    item_id,
                    "rationale.point_5_vs_4_diff must be string or null for TWK",
                )
        else:
            if not _is_str_min(p5v4, 20):
                result.add_error(
                    "TKP_RATIONALE_DIFF",
                    file_label,
                    item_id,
                    "rationale.point_5_vs_4_diff is mandatory for TKP and must be >= 20 chars",
                )

    # seed_id
    seed_id = item.get("seed_id")
    if seed_id is not None and not _is_str_min(seed_id, 1):
        result.add_error("SCHEMA_TYPE", file_label, item_id, "seed_id must be non-empty string or null")

    return domain


def get_best_key(item: dict[str, Any]) -> str | None:
    """Return correct_key for TWK or Poin-5 letter for TKP, or None if malformed."""
    domain = item.get("domain")
    scoring = item.get("scoring")
    if not isinstance(scoring, dict):
        return None
    if domain == "TWK":
        ck = scoring.get("correct_key")
        return ck if ck in OPTION_KEYS else None
    if domain == "TKP":
        scores = scoring.get("scores")
        if not isinstance(scores, dict):
            return None
        fives = [k for k in OPTION_KEYS if scores.get(k) == 5 and _is_strict_int(scores.get(k))]
        return fives[0] if len(fives) == 1 else None
    return None


def _validate_grounding_on_disk(
    item: dict[str, Any],
    file_label: str,
    item_id: str,
    repo_root: Path,
    md_citation_cache: dict[Path, set[str]],
    result: ValidationResult,
) -> None:
    grounding = item.get("grounding")
    if not isinstance(grounding, dict):
        return
    source_files = grounding.get("source_files")
    if not isinstance(source_files, list):
        return

    valid_source_paths: list[Path] = []
    for rel in source_files:
        if not isinstance(rel, str) or not rel.strip():
            continue
        rel_path = Path(rel)
        if rel_path.is_absolute():
            result.add_error(
                "GROUNDING_FILE_MISSING",
                file_label,
                item_id,
                f"grounding.source_files entry must be relative to repo root: {rel!r}",
            )
            continue
        resolved = (repo_root / rel_path).resolve()
        try:
            resolved.relative_to(repo_root.resolve())
        except ValueError:
            result.add_error(
                "GROUNDING_FILE_MISSING",
                file_label,
                item_id,
                f"grounding.source_files path escapes repo root: {rel!r}",
            )
            continue
        if not resolved.is_file():
            result.add_error(
                "GROUNDING_FILE_MISSING",
                file_label,
                item_id,
                f"grounding.source_files path does not exist: {rel!r}",
            )
            continue
        valid_source_paths.append(resolved)

    citations = grounding.get("citations")
    if not isinstance(citations, list) or not citations or not valid_source_paths:
        return

    available_citations: set[str] = set()
    for p in valid_source_paths:
        if p not in md_citation_cache:
            md_citation_cache[p] = extract_md_citations(p)
        available_citations.update(md_citation_cache[p])

    for cit in citations:
        if isinstance(cit, str) and cit not in available_citations:
            result.add_error(
                "GROUNDING_CITATION_NOT_FOUND",
                file_label,
                item_id,
                f"citation {cit!r} not found verbatim in any listed source_files {source_files}",
            )


def _validate_plain_language(
    item: dict[str, Any],
    file_label: str,
    item_id: str,
    result: ValidationResult,
) -> None:
    rationale = item.get("rationale")
    if not isinstance(rationale, dict):
        return

    text_fields: list[tuple[str, str]] = []
    if isinstance(rationale.get("key_reason"), str):
        text_fields.append(("rationale.key_reason", rationale["key_reason"]))
    opt_analysis = rationale.get("option_analysis")
    if isinstance(opt_analysis, dict):
        for k in OPTION_KEYS:
            val = opt_analysis.get(k)
            if isinstance(val, str):
                text_fields.append((f"rationale.option_analysis.{k}", val))
    if isinstance(rationale.get("mnemonic"), str):
        text_fields.append(("rationale.mnemonic", rationale["mnemonic"]))
    p5v4 = rationale.get("point_5_vs_4_diff")
    if isinstance(p5v4, str):
        text_fields.append(("rationale.point_5_vs_4_diff", p5v4))

    for field_name, text in text_fields:
        for idx, sentence in enumerate(split_protected_sentences(text), start=1):
            wc = count_words(sentence)
            if wc > 25:
                result.add_error(
                    "PLAIN_SENTENCE_LENGTH",
                    file_label,
                    item_id,
                    f"{field_name} sentence #{idx} has {wc} words (> 25): {sentence!r}",
                )
        for token_label, pat in FORBIDDEN_TOKEN_PATTERNS:
            if pat.search(text):
                result.add_error(
                    "PLAIN_FORBIDDEN_TOKEN",
                    file_label,
                    item_id,
                    f"{field_name} contains forbidden token '{token_label}'",
                )
        for placeholder_label, pat in RATIONALE_PLACEHOLDER_PATTERNS:
            if pat.search(text):
                result.add_error(
                    "RATIONALE_PLACEHOLDER",
                    file_label,
                    item_id,
                    f"{field_name} contains transcript/placeholder phrase '{placeholder_label}'",
                )


def _validate_tkp_placeholders(
    item: dict[str, Any],
    file_label: str,
    item_id: str,
    result: ValidationResult,
) -> None:
    if item.get("domain") != "TKP":
        return

    for field_path, text in _iter_string_fields(item):
        for label, pat in TKP_PLACEHOLDER_PATTERNS:
            if pat.search(text):
                result.add_error(
                    "TKP_PLACEHOLDER",
                    file_label,
                    item_id,
                    f"{field_path} contains forbidden TKP placeholder phrase '{label}'",
                )

    scoring = item.get("scoring")
    score_tags = scoring.get("score_tags") if isinstance(scoring, dict) else None
    if isinstance(score_tags, dict):
        for k in OPTION_KEYS:
            val = score_tags.get(k)
            if not isinstance(val, str) or not val.strip():
                result.add_error(
                    "TKP_PLACEHOLDER",
                    file_label,
                    item_id,
                    f"scoring.score_tags.{k} is empty or missing; placeholder score_tags are not allowed",
                )
            elif SCORE_TAG_PLACEHOLDER_RE.fullmatch(val.strip()):
                result.add_error(
                    "TKP_PLACEHOLDER",
                    file_label,
                    item_id,
                    f"scoring.score_tags.{k} contains placeholder value {val!r}",
                )


def _check_item_length_ratio(
    item: dict[str, Any],
    file_label: str,
    item_id: str,
    result: ValidationResult,
) -> bool | None:
    """Check item option length ratio and return whether best_key is longest (or tied longest)."""
    options = item.get("options")
    if not isinstance(options, dict) or not all(isinstance(options.get(k), str) for k in OPTION_KEYS):
        return None
    lengths = {k: len(options[k].strip()) for k in OPTION_KEYS}
    min_len = min(lengths.values())
    max_len = max(lengths.values())
    if min_len > 0:
        ratio = max_len / min_len
        if ratio > 3.0:
            result.add_error(
                "LENGTH_BIAS_ITEM_RATIO",
                file_label,
                item_id,
                f"option max/min length ratio {ratio:.2f} exceeds 3.0 ({max_len}/{min_len})",
            )
        elif ratio > 2.2:
            result.add_warning(
                "LENGTH_BIAS_ITEM_RATIO",
                file_label,
                item_id,
                f"option max/min length ratio {ratio:.2f} exceeds 2.2 ({max_len}/{min_len})",
            )

    best_key = get_best_key(item)
    if best_key is None:
        return None
    return lengths[best_key] == max_len


def _check_distribution_and_length_bias(
    scope_label: str,
    items_info: list[tuple[str, str, str | None, bool | None]],
    min_pct: float,
    max_pct: float,
    check_thresholds: bool,
    result: ValidationResult,
) -> dict[str, Any]:
    """Compute key distribution & longest-correct stats; emit errors if check_thresholds is True."""
    total = len(items_info)
    counts = {k: 0 for k in OPTION_KEYS}
    longest_count = 0
    longest_counted = 0

    for _, _, best_key, is_longest in items_info:
        if best_key in counts:
            counts[best_key] += 1
        if is_longest is not None:
            longest_counted += 1
            if is_longest:
                longest_count += 1

    pcts = {
        k: round((counts[k] / total * 100.0), 2) if total > 0 else 0.0
        for k in OPTION_KEYS
    }
    longest_pct = round((longest_count / longest_counted * 100.0), 2) if longest_counted > 0 else 0.0

    if check_thresholds and total > 0:
        for k in OPTION_KEYS:
            pct = counts[k] / total * 100.0
            if pct < min_pct - 1e-9 or pct > max_pct + 1e-9:
                result.add_error(
                    "KEY_BALANCE",
                    scope_label,
                    None,
                    f"{scope_label}: option {k} key share is {pct:.2f}% ({counts[k]}/{total}), "
                    f"outside allowed {min_pct:.1f}%-{max_pct:.1f}%",
                )
        if longest_counted > 0 and (longest_count / longest_counted) > 0.30 + 1e-9:
            ratio_pct = longest_count / longest_counted * 100.0
            result.add_error(
                "LENGTH_BIAS_AGGREGATE",
                scope_label,
                None,
                f"{scope_label}: best option is longest (or tied) in {ratio_pct:.2f}% "
                f"({longest_count}/{longest_counted}) > 30.0%",
            )

    return {
        "count": total,
        "key_counts": counts,
        "key_percentages": pcts,
        "longest_correct_count": longest_count,
        "longest_correct_pct": longest_pct,
    }


def validate_banks(paths: list[str | Path], repo_root: Path = REPO_ROOT) -> ValidationResult:
    """Validate one or more question bank JSON files and return a ValidationResult."""
    result = ValidationResult()
    md_citation_cache: dict[Path, set[str]] = {}

    seen_ids: dict[str, str] = {}
    all_records: list[dict[str, Any]] = []

    expanded_paths: list[str | Path] = []
    for raw_path in paths:
        s = str(raw_path)
        if any(ch in s for ch in "*?["):
            matches = sorted(glob.glob(s))
            expanded_paths.extend(matches if matches else [raw_path])
        else:
            expanded_paths.append(raw_path)

    for raw_path in expanded_paths:
        p = Path(raw_path)
        file_label = str(raw_path)

        if not p.exists():
            result.add_error("FILE_NOT_FOUND", file_label, None, f"File does not exist: {file_label}")
            continue
        if not p.is_file():
            result.add_error("FILE_NOT_REGULAR", file_label, None, f"Path is not a regular file: {file_label}")
            continue

        try:
            raw_text = p.read_text(encoding="utf-8")
            parsed = json.loads(raw_text)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            result.add_error("JSON_INVALID", file_label, None, f"Failed to parse JSON: {exc}")
            continue

        # Manifest JSON handling (glob safety for bank_soal/*.json)
        is_manifest_name = p.name.startswith("manifest_") and p.suffix == ".json"
        if is_manifest_name:
            if isinstance(parsed, dict):
                result.skipped_files.append({"file": file_label, "reason": "release manifest metadata"})
                continue
            result.add_error(
                "MANIFEST_INVALID",
                file_label,
                None,
                f"Manifest file {file_label} must be a JSON object, got {type(parsed).__name__}",
            )
            continue

        if isinstance(parsed, dict) and {"version", "created_at", "sha256"}.issubset(parsed.keys()):
            result.skipped_files.append({"file": file_label, "reason": "release manifest metadata"})
            continue

        if not isinstance(parsed, list):
            result.add_error(
                "NON_ARRAY_JSON",
                file_label,
                None,
                f"Bank file must be a JSON array of question objects, got {type(parsed).__name__}",
            )
            continue

        result.files_checked += 1
        file_items_info: list[tuple[str, str, str | None, bool | None]] = []
        file_eyd_count = 0
        file_mp_count = 0
        file_domains: Counter[str] = Counter()

        for idx, item in enumerate(parsed):
            result.total_items += 1
            domain = validate_item_schema(item, file_label, idx, result)

            if not isinstance(item, dict):
                continue

            item_id = item.get("id") if isinstance(item.get("id"), str) else f"#{idx}"
            if isinstance(item.get("id"), str):
                if item_id in seen_ids:
                    result.add_error(
                        "DUPLICATE_ID",
                        file_label,
                        item_id,
                        f"Duplicate question id {item_id!r} (first seen in {seen_ids[item_id]})",
                    )
                else:
                    seen_ids[item_id] = file_label

            _validate_grounding_on_disk(item, file_label, item_id, repo_root, md_citation_cache, result)
            _validate_plain_language(item, file_label, item_id, result)
            _validate_tkp_placeholders(item, file_label, item_id, result)
            is_longest = _check_item_length_ratio(item, file_label, item_id, result)

            best_key = get_best_key(item)
            if domain:
                file_domains[domain] += 1
            if item.get("item_type") == "minimal_pair":
                file_mp_count += 1
            grounding = item.get("grounding")
            if (
                domain == "TWK"
                and isinstance(grounding, dict)
                and isinstance(grounding.get("primary_ref"), str)
                and grounding["primary_ref"].startswith(EYD_PREFIX)
            ):
                file_eyd_count += 1

            file_items_info.append((file_label, item_id, best_key, is_longest))
            all_records.append(
                {
                    "file": file_label,
                    "idx": idx,
                    "id": item_id,
                    "domain": domain,
                    "item": item,
                    "best_key": best_key,
                    "is_longest": is_longest,
                }
            )

        file_dist = _check_distribution_and_length_bias(
            scope_label=f"file:{file_label}",
            items_info=file_items_info,
            min_pct=12.0,
            max_pct=28.0,
            check_thresholds=len(file_items_info) >= 10,
            result=result,
        )
        file_dist.update(
            {
                "file": file_label,
                "domains": dict(file_domains),
                "minimal_pair_items": file_mp_count,
                "eyd_v_count": file_eyd_count,
            }
        )
        result.file_metrics.append(file_dist)

    # Cross-item stem near-duplicate check
    normalized_stems: list[tuple[str, str, str | None, str]] = []
    for rec in all_records:
        item = rec["item"]
        stem = item.get("stem")
        if isinstance(stem, str):
            pid = item.get("pair_id") if isinstance(item.get("pair_id"), str) else None
            normalized_stems.append((rec["file"], rec["id"], pid, _normalize_text(stem)))

    for i in range(len(normalized_stems)):
        file_a, id_a, pid_a, stem_a = normalized_stems[i]
        for j in range(i + 1, len(normalized_stems)):
            file_b, id_b, pid_b, stem_b = normalized_stems[j]
            same_pair = pid_a is not None and pid_a == pid_b
            threshold = 0.96 if same_pair else 0.85
            sm = SequenceMatcher(None, stem_a, stem_b)
            if sm.quick_ratio() >= threshold:
                ratio = sm.ratio()
                if ratio >= threshold:
                    pair_note = f" (same pair_id {pid_a})" if same_pair else ""
                    result.add_error(
                        "STEM_NEAR_DUPLICATE",
                        file_b,
                        id_b,
                        f"Stem similarity {ratio:.3f} >= {threshold:.2f} between {id_a} ({file_a}) and {id_b} ({file_b}){pair_note}",
                    )

    # Minimal-pair integrity checks
    pair_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rec in all_records:
        item = rec["item"]
        pid = item.get("pair_id")
        if isinstance(pid, str):
            pair_groups[pid].append(rec)

    for pid, members in sorted(pair_groups.items()):
        if len(members) != 2:
            member_ids = [m["id"] for m in members]
            result.add_error(
                "MINIMAL_PAIR_COUNT",
                members[0]["file"],
                members[0]["id"],
                f"pair_id {pid!r} appears {len(members)} time(s) {member_ids}; expected exactly 2",
            )
            continue

        rec_a, rec_b = members
        item_a, item_b = rec_a["item"], rec_b["item"]

        if item_a.get("item_type") != "minimal_pair" or item_b.get("item_type") != "minimal_pair":
            result.add_error(
                "MINIMAL_PAIR_TYPE",
                rec_b["file"],
                rec_b["id"],
                f"pair_id {pid!r} members must both have item_type='minimal_pair'",
            )
        if item_a.get("domain") != item_b.get("domain"):
            result.add_error(
                "MINIMAL_PAIR_DOMAIN",
                rec_b["file"],
                rec_b["id"],
                f"pair_id {pid!r} members have mismatched domains: {item_a.get('domain')!r} vs {item_b.get('domain')!r}",
            )
        if item_a.get("subskill") != item_b.get("subskill"):
            result.add_error(
                "MINIMAL_PAIR_SUBSKILL",
                rec_b["file"],
                rec_b["id"],
                f"pair_id {pid!r} members have mismatched subskills: {item_a.get('subskill')!r} vs {item_b.get('subskill')!r}",
            )
        if item_a.get("pair_variable") != item_b.get("pair_variable"):
            result.add_error(
                "MINIMAL_PAIR_VARIABLE",
                rec_b["file"],
                rec_b["id"],
                f"pair_id {pid!r} members have mismatched pair_variable: {item_a.get('pair_variable')!r} vs {item_b.get('pair_variable')!r}",
            )

        best_a = rec_a["best_key"]
        best_b = rec_b["best_key"]
        opts_a = item_a.get("options")
        opts_b = item_b.get("options")
        if (
            best_a is not None
            and best_b is not None
            and isinstance(opts_a, dict)
            and isinstance(opts_b, dict)
            and isinstance(opts_a.get(best_a), str)
            and isinstance(opts_b.get(best_b), str)
        ):
            same_key = best_a == best_b
            same_text = _normalize_text(opts_a[best_a]) == _normalize_text(opts_b[best_b])
            if same_key and same_text:
                result.add_error(
                    "MINIMAL_PAIR_NO_CONTRAST",
                    rec_b["file"],
                    rec_b["id"],
                    f"pair_id {pid!r} siblings ({rec_a['id']}, {rec_b['id']}) have identical winning key "
                    f"({best_a}) and identical winning option text",
                )

    # Domain aggregate metrics & checks
    for domain_name in ("TWK", "TKP"):
        dom_records = [r for r in all_records if r["domain"] == domain_name]
        if not dom_records:
            continue
        dom_info = [(r["file"], r["id"], r["best_key"], r["is_longest"]) for r in dom_records]

        # Key balance at domain level applies strictly at 75-item domain aggregate (16%-24%)
        # Length bias at domain level applies whenever domain aggregate >= 10 (>30%)
        dom_metrics = _check_distribution_and_length_bias(
            scope_label=f"domain:{domain_name}",
            items_info=dom_info,
            min_pct=16.0,
            max_pct=24.0,
            check_thresholds=False,
            result=result,
        )
        total_dom = len(dom_info)
        if total_dom >= 75:
            for k in OPTION_KEYS:
                pct = dom_metrics["key_counts"][k] / total_dom * 100.0
                if pct < 16.0 - 1e-9 or pct > 24.0 + 1e-9:
                    result.add_error(
                        "KEY_BALANCE_DOMAIN",
                        f"domain:{domain_name}",
                        None,
                        f"domain:{domain_name}: option {k} key share is {pct:.2f}% "
                        f"({dom_metrics['key_counts'][k]}/{total_dom}), outside 16.0%-24.0%",
                    )
        if total_dom >= 10:
            longest_items = [r for r in dom_records if r["is_longest"] is not None]
            if longest_items:
                lc = sum(1 for r in longest_items if r["is_longest"])
                if lc / len(longest_items) > 0.30 + 1e-9:
                    result.add_error(
                        "LENGTH_BIAS_DOMAIN",
                        f"domain:{domain_name}",
                        None,
                        f"domain:{domain_name}: best option is longest (or tied) in "
                        f"{lc / len(longest_items) * 100.0:.2f}% ({lc}/{len(longest_items)}) > 30.0%",
                    )

        dom_pair_ids = {
            r["item"].get("pair_id")
            for r in dom_records
            if isinstance(r["item"].get("pair_id"), str)
        }
        dom_mp_items = sum(1 for r in dom_records if r["item"].get("item_type") == "minimal_pair")
        dom_eyd = sum(
            1
            for r in dom_records
            if domain_name == "TWK"
            and isinstance(r["item"].get("grounding"), dict)
            and isinstance(r["item"]["grounding"].get("primary_ref"), str)
            and r["item"]["grounding"]["primary_ref"].startswith(EYD_PREFIX)
        )
        dom_metrics["minimal_pair_pairs"] = len(dom_pair_ids)
        dom_metrics["minimal_pair_items"] = dom_mp_items
        dom_metrics["eyd_v_count"] = dom_eyd
        result.domain_metrics[domain_name] = dom_metrics

    return result


def format_text_report(result: ValidationResult, include_metrics: bool) -> str:
    lines: list[str] = []
    for skipped in result.skipped_files:
        lines.append(f"INFO: SKIPPED manifest file {skipped['file']} ({skipped['reason']})")

    if include_metrics:
        lines.append("=== Validation Report ===")
        lines.append(
            f"Files checked: {result.files_checked} | Skipped: {len(result.skipped_files)} | "
            f"Total items: {result.total_items}"
        )
        if result.file_metrics:
            lines.append("\n-- Per-File Metrics --")
            for fm in result.file_metrics:
                dist_str = " ".join(f"{k}:{fm['key_percentages'][k]:.1f}%" for k in OPTION_KEYS)
                lines.append(
                    f"  {fm['file']}: {fm['count']} items | keys=[{dist_str}] | "
                    f"longest_correct={fm['longest_correct_pct']:.1f}% | "
                    f"MP_items={fm['minimal_pair_items']} | EYD_V={fm['eyd_v_count']}"
                )
        if result.domain_metrics:
            lines.append("\n-- Per-Domain Aggregate Metrics --")
            for dom, dm in result.domain_metrics.items():
                dist_str = " ".join(
                    f"{k}:{dm['key_counts'][k]}({dm['key_percentages'][k]:.1f}%)"
                    for k in OPTION_KEYS
                )
                lines.append(
                    f"  {dom}: {dm['count']} items | keys=[{dist_str}] | "
                    f"longest_correct={dm['longest_correct_pct']:.1f}% | "
                    f"MP={dm['minimal_pair_pairs']} pairs ({dm['minimal_pair_items']} items) | "
                    f"EYD_V={dm['eyd_v_count']}"
                )

    if result.warnings:
        lines.append(f"\nWarnings ({len(result.warnings)}):")
        for w in result.warnings:
            loc = f"{w.file} [{w.item_id}]" if w.item_id else w.file
            lines.append(f"  WARNING [{w.code}] {loc}: {w.message}")

    if result.errors:
        lines.append(f"\nErrors ({len(result.errors)}):")
        for e in result.errors:
            loc = f"{e.file} [{e.item_id}]" if e.item_id else e.file
            lines.append(f"  ERROR [{e.code}] {loc}: {e.message}")

    lines.append(
        f"\nSummary: {len(result.errors)} error(s), {len(result.warnings)} warning(s), "
        f"{result.total_items} item(s) across {result.files_checked} file(s)."
    )
    return "\n".join(lines)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate botSKD TWK/TKP question bank JSON files."
    )
    parser.add_argument(
        "paths",
        nargs="+",
        help="One or more question bank JSON file paths.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any validation errors occur (0 errors -> exit 0).",
    )
    parser.add_argument(
        "--strict-warnings",
        action="store_true",
        help="Also exit with code 1 if any warnings occur.",
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="Print per-file and per-domain aggregate metrics.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output machine-readable JSON validation report.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    result = validate_banks(args.paths, repo_root=REPO_ROOT)

    if args.as_json:
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(format_text_report(result, include_metrics=args.report))

    if result.errors:
        return 1
    if args.strict_warnings and result.warnings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
