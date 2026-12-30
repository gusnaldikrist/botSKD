from __future__ import annotations

import copy
import json
from pathlib import Path
import re
import subprocess
import sys

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import validate_bank as vb  # noqa: E402


def _extract_doc_examples() -> tuple[dict, dict]:
    doc_text = (REPO_ROOT / "docs" / "SCHEMA_AND_RUBRIC.md").read_text(encoding="utf-8")
    blocks = re.findall(r"```json\s*(\{.*?\})\s*```", doc_text, re.DOTALL)
    assert len(blocks) >= 2, "Expected at least 2 JSON examples in docs/SCHEMA_AND_RUBRIC.md"
    twk_ex = json.loads(blocks[0])
    tkp_ex = json.loads(blocks[1])
    assert twk_ex["domain"] == "TWK"
    assert tkp_ex["domain"] == "TKP"
    return twk_ex, tkp_ex


TWK_TEMPLATE, TKP_TEMPLATE = _extract_doc_examples()


def make_twk(idx: int = 1, **overrides) -> dict:
    item = copy.deepcopy(TWK_TEMPLATE)
    item["id"] = f"TWK-NAS-{idx:03d}"
    # Make stems mutually distinct across generated items to avoid stem-dedup collision
    topics = [
        "peradilan umum",
        "pelayanan desa",
        "arsip daerah",
        "kurikulum sekolah",
        "tata kelola kearsipan",
        "komunikasi publik",
        "dokumen pengadaan",
        "peraturan gubernur",
        "rapat koordinasi",
        "siaran pers resmi",
        "naskah akademik",
        "laporan pengawasan",
        "surat keputusan",
        "pedoman layanan",
        "nota kesepahaman",
    ]
    label = topics[(idx - 1) % len(topics)]
    item["stem"] = (
        f"Pada konteks unit {label} nomor {idx}, sejumlah naskah resmi masih memakai istilah asing "
        f"sehingga publik kesulitan memahami maknanya. Pendekatan nasionalisme bahasa manakah yang paling tepat?"
    )
    for k, v in overrides.items():
        item[k] = v
    return item


def make_tkp(idx: int = 1, **overrides) -> dict:
    item = copy.deepcopy(TKP_TEMPLATE)
    item["id"] = f"TKP-PP-{idx:03d}"
    settings = [
        "loket kependudukan",
        "pos layanan pajak",
        "meja perizinan usaha",
        "unit pengaduan rumah sakit",
        "loket pencatatan sipil",
        "pusat informasi beasiswa",
        "klinik bantuan hukum",
        "kantor layanan ketenagakerjaan",
        "loket administrasi pertanahan",
        "pos pelayanan terpadu kecamatan",
        "meja konsultasi UMKM",
        "unit registrasi paspor",
        "loket sertifikasi halal",
        "pusat layanan disabilitas",
        "posko bantuan sosial",
    ]
    setting = settings[(idx - 1) % len(settings)]
    item["stem"] = (
        f"Anda bertugas di {setting} nomor {idx} saat antrean pemohon sedang padat. "
        "Seorang warga datang mengeluhkan kesalahan ketik pada surat keterangannya dan meminta perbaikan segera. "
        "Tindakan manakah yang paling tepat Anda lakukan?"
    )
    for k, v in overrides.items():
        item[k] = v
    return item


def _write_json(tmp_path: Path, name: str, payload) -> Path:
    path = tmp_path / name
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def _set_best_key(item: dict, target_key: str) -> dict:
    if item["domain"] == "TWK":
        item["scoring"]["correct_key"] = target_key
    else:
        scores = item["scoring"]["scores"]
        current_5 = next(k for k, v in scores.items() if v == 5)
        if current_5 != target_key:
            scores[current_5], scores[target_key] = scores[target_key], scores[current_5]
    return item


def _make_distinct_stem(base_num: int) -> str:
    # Use coprime tuple sizes (11, 13, 17) + distinct per-item Indonesian vocabulary
    subjects = [
        "kantor imigrasi kelas satu",
        "balai pelatihan vokasi nasional",
        "dinas perhubungan laut",
        "inspektorat jenderal kementerian",
        "puskesmas rawat inap kecamatan",
        "kantor pelayanan pajak pratama",
        "pengadilan tata usaha negara",
        "dinas sosial pemberdayaan daerah",
        "badan kepegawaian regional",
        "sekretariat dewan perwakilan",
        "kantor pertanahan kabupaten",
    ]
    actions = [
        "meninjau arsip surat keputusan tahun berjalan akibat perubahan nomenklatur",
        "menyusun panduan verifikasi berkas pemohon layanan daring lintas instansi",
        "mengevaluasi standar waktu respons keluhan warga di loket antrean utama",
        "memperbaiki alur disposisi dokumen rahasia antarunit kerja teknis daerah",
        "mengaudit kepatuhan pegawai terhadap kode etik netralitas aparatur negara",
        "merancang sosialisasi peraturan daerah baru kepada tokoh masyarakat adat",
        "menyelesaikan perselisihan jadwal piket jaga malam di ruang pelayanan",
        "memantau keamanan basis data kependudukan dari akses pihak luar ilegal",
        "menertibkan penggunaan perangkat lunak resmi pada seluruh komputer kantor",
        "menangani penolakan warga atas kebijakan pembatasan jam buka loket sore",
        "menyelaraskan prosedur operasional baku dengan undang-undang terbaru",
        "memeriksa validitas tanda tangan elektronik pada dokumen ekspor resmi",
        "mengawal aduan kelompok disabilitas mengenai akses gedung layanan publik",
    ]
    contexts = [
        "saat terjadi pemadaman listrik mendadak di gedung utama",
        "ketika laporan audit eksternal menemukan selisih anggaran",
        "menjelang tenggat pengumpulan berkas seleksi nasional",
        "di tengah meningkatnya pengaduan publik melalui kanal media sosial",
        "setelah pimpinan meminta percepatan digitalisasi layanan",
        "ketika dua bidang teknis berbeda menafsirkan pasal peraturan",
        "selama masa transisi pergantian sistem aplikasi perkantoran",
        "saat menerima tamu delegasi disabilitas tanpa pendamping",
        "sewaktu server jaringan lokal mengalami gangguan sinkronisasi",
        "menghadapi lonjakan pemohon menjelang libur panjang nasional",
        "ketika ditemukan perbedaan data kependudukan lintas kabupaten",
        "setelah menerima instruksi tertulis dari pejabat pembina kepegawaian",
        "saat evaluasi triwulan menunjukkan penurunan kepuasan masyarakat",
        "di tengah rapat koordinasi lintas sektor tingkat provinsi",
        "ketika warga mempertanyakan dasar hukum tarif retribusi daerah",
        "sewaktu dokumen perizinan usaha mengalami keterlambatan verifikasi",
        "setelah muncul usulan revisi tata tertib pelayanan terpadu",
    ]
    subj = subjects[base_num % len(subjects)]
    act = actions[base_num % len(actions)]
    ctx = contexts[base_num % len(contexts)]
    return f"Pada {subj}, tim sedang {act} {ctx} (kode kasus {base_num:03d}). Tindakan tepat?"


def _error_codes(result: vb.ValidationResult) -> set[str]:
    return {e.code for e in result.errors}


def _warning_codes(result: vb.ValidationResult) -> set[str]:
    return {w.code for w in result.warnings}


# ---------------------------------------------------------------------------
# 1. Examples from docs/SCHEMA_AND_RUBRIC.md
# ---------------------------------------------------------------------------

def test_schema_and_rubric_examples_pass(tmp_path: Path) -> None:
    twk_file = _write_json(tmp_path, "twk_ex.json", [TWK_TEMPLATE])
    tkp_file = _write_json(tmp_path, "tkp_ex.json", [TKP_TEMPLATE])
    result = vb.validate_banks([twk_file, tkp_file])
    assert result.errors == [], f"Unexpected errors: {result.errors}"
    assert result.warnings == [], f"Unexpected warnings: {result.warnings}"
    assert result.total_items == 2


# ---------------------------------------------------------------------------
# 2. CLI, Manifest Skipping, Malformed JSON, --report, --json, --strict
# ---------------------------------------------------------------------------

def test_cli_skips_manifest_and_supports_report_and_json(tmp_path: Path) -> None:
    twk_file = _write_json(tmp_path, "twk_01.json", [TWK_TEMPLATE])
    manifest = _write_json(
        tmp_path,
        "manifest_v1.json",
        {"version": "1.0", "created_at": "2026-12-29T00:00:00Z", "sha256": {}},
    )

    proc_report = subprocess.run(
        [sys.executable, str(SRC_DIR / "validate_bank.py"), str(twk_file), str(manifest), "--strict", "--report"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_report.returncode == 0, proc_report.stdout + proc_report.stderr
    assert "SKIPPED manifest file" in proc_report.stdout
    assert "Per-File Metrics" in proc_report.stdout
    assert "Per-Domain Aggregate Metrics" in proc_report.stdout

    proc_json = subprocess.run(
        [sys.executable, str(SRC_DIR / "validate_bank.py"), str(twk_file), str(manifest), "--strict", "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_json.returncode == 0
    payload = json.loads(proc_json.stdout)
    assert payload["summary"]["passed"] is True
    assert payload["summary"]["files_checked"] == 1
    assert payload["summary"]["files_skipped"] == 1
    assert payload["skipped_files"][0]["file"] == str(manifest)


def test_cli_rejects_malformed_and_non_array_json_cleanly(tmp_path: Path) -> None:
    non_array = _write_json(tmp_path, "bad_obj.json", {"id": "TWK-NAS-001"})
    malformed = tmp_path / "broken.json"
    malformed.write_text("[{bad json", encoding="utf-8")
    missing = tmp_path / "does_not_exist.json"

    for bad_path in (non_array, malformed, missing):
        proc = subprocess.run(
            [sys.executable, str(SRC_DIR / "validate_bank.py"), str(bad_path), "--strict"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 1
        assert "Traceback" not in proc.stderr

    res_obj = vb.validate_banks([non_array])
    assert "NON_ARRAY_JSON" in _error_codes(res_obj)


def test_glob_pattern_expansion(tmp_path: Path) -> None:
    _write_json(tmp_path, "twk_a.json", [TWK_TEMPLATE])
    _write_json(tmp_path, "tkp_b.json", [TKP_TEMPLATE])
    _write_json(tmp_path, "manifest_v1.json", {"version": "1.0"})

    res = vb.validate_banks([str(tmp_path / "*.json")])
    assert res.errors == []
    assert res.files_checked == 2
    assert len(res.skipped_files) == 1


# ---------------------------------------------------------------------------
# 3. Schema Structure Rules
# ---------------------------------------------------------------------------

def test_schema_missing_seed_id_and_additional_properties(tmp_path: Path) -> None:
    no_seed = make_twk(1)
    del no_seed["seed_id"]
    extra_top = make_twk(2, extra_field="unexpected")
    extra_scoring = make_twk(3)
    extra_scoring["scoring"]["bonus"] = 1
    null_seed = make_twk(4, seed_id=None)

    # Distinct stems for all 4
    for i, item in enumerate((no_seed, extra_top, extra_scoring, null_seed), start=1):
        item["stem"] = _make_distinct_stem(i)

    f1 = _write_json(tmp_path, "no_seed.json", [no_seed])
    assert "SCHEMA_MISSING_KEY" in _error_codes(vb.validate_banks([f1]))

    f2 = _write_json(tmp_path, "extra_top.json", [extra_top])
    assert "SCHEMA_ADDITIONAL_PROP" in _error_codes(vb.validate_banks([f2]))

    f3 = _write_json(tmp_path, "extra_scoring.json", [extra_scoring])
    assert "SCHEMA_ADDITIONAL_PROP" in _error_codes(vb.validate_banks([f3]))

    f4 = _write_json(tmp_path, "null_seed.json", [null_seed])
    assert vb.validate_banks([f4]).errors == []


def test_schema_patterns_enums_and_minimal_pair_iff(tmp_path: Path) -> None:
    bad_id = make_twk(1, id="TWK-XYZ-001")
    bad_sub = make_twk(2, subskill="TKP-PP")
    bad_cat_with_pair = make_twk(3, item_type="cat_5opt", pair_id="MP-TWK-NAS-01", pair_variable=None)
    bad_mp_null = make_twk(4, item_type="minimal_pair", pair_id=None, pair_variable=None)
    short_stem = make_twk(5, stem="Terlalu pendek.")
    empty_traps = make_twk(6, trap_tags=[])

    for i, (item, expected_code) in enumerate(
        [
            (bad_id, "SCHEMA_PATTERN"),
            (bad_sub, "SCHEMA_ENUM"),
            (bad_cat_with_pair, "SCHEMA_MINIMAL_PAIR"),
            (bad_mp_null, "SCHEMA_MINIMAL_PAIR"),
            (short_stem, "SCHEMA_STRING"),
            (empty_traps, "SCHEMA_ARRAY"),
        ],
        start=1,
    ):
        p = _write_json(tmp_path, f"bad_{i}.json", [item])
        res = vb.validate_banks([p])
        assert expected_code in _error_codes(res), f"Expected {expected_code}, got {res.errors}"


# ---------------------------------------------------------------------------
# 4. ID Uniqueness & Stem Near-Duplicate Detection
# ---------------------------------------------------------------------------

def test_duplicate_id_across_files_fails(tmp_path: Path) -> None:
    item1 = make_twk(1)
    item1["stem"] = _make_distinct_stem(10)
    item2 = make_twk(1)
    item2["stem"] = _make_distinct_stem(25)

    f1 = _write_json(tmp_path, "f1.json", [item1])
    f2 = _write_json(tmp_path, "f2.json", [item2])
    res = vb.validate_banks([f1, f2])
    assert "DUPLICATE_ID" in _error_codes(res)


def test_stem_near_duplicate_thresholds(tmp_path: Path) -> None:
    # Non-siblings with >= 0.85 similarity must fail
    a = make_twk(1)
    b = make_twk(2)
    a["stem"] = (
        "Seorang pejabat pengadaan barang menerima tawaran hadiah perjalanan wisata dari penyedia jasa "
        "setelah proses evaluasi teknis selesai dilaksanakan oleh panitia kantor."
    )
    b["stem"] = (
        "Seorang pejabat pengadaan barang menerima tawaran hadiah perjalanan wisata dari penyedia jasa "
        "sesudah proses evaluasi teknis selesai dilaksanakan oleh panitia kantor."
    )
    f_non_sib = _write_json(tmp_path, "non_sib.json", [a, b])
    assert "STEM_NEAR_DUPLICATE" in _error_codes(vb.validate_banks([f_non_sib]))

    # Minimal-pair siblings with ~0.90 similarity (< 0.96) must pass
    mp1 = make_twk(
        3,
        item_type="minimal_pair",
        pair_id="MP-TWK-NAS-01",
        pair_variable="kondisi krisis vs damai",
    )
    mp2 = make_twk(
        4,
        item_type="minimal_pair",
        pair_id="MP-TWK-NAS-01",
        pair_variable="kondisi krisis vs damai",
    )
    mp1["stem"] = (
        "Dalam situasi krisis bencana alam nasional di wilayah perbatasan yang mengancam keselamatan warga, "
        "prioritas kebijakan nasionalisme pemerintah pusat manakah yang paling tepat?"
    )
    mp2["stem"] = (
        "Dalam situasi pembangunan daerah tertinggal pada masa damai yang aman dan tertib, "
        "prioritas kebijakan nasionalisme pemerintah pusat manakah yang paling tepat?"
    )
    _set_best_key(mp2, "C")
    f_mp_ok = _write_json(tmp_path, "mp_ok.json", [mp1, mp2])
    assert vb.validate_banks([f_mp_ok]).errors == []

    # Minimal-pair siblings with >= 0.96 similarity must fail
    mp2_almost_same = copy.deepcopy(mp2)
    mp2_almost_same["stem"] = mp1["stem"][:-1] + "!"
    f_mp_same = _write_json(tmp_path, "mp_same.json", [mp1, mp2_almost_same])
    assert "STEM_NEAR_DUPLICATE" in _error_codes(vb.validate_banks([f_mp_same]))


# ---------------------------------------------------------------------------
# 5. Options & TKP Scoring / Rationale Rules
# ---------------------------------------------------------------------------

def test_options_uniqueness_and_length(tmp_path: Path) -> None:
    short_opt = make_twk(1)
    short_opt["options"]["E"] = "Ya."
    dup_opt = make_twk(2)
    dup_opt["options"]["D"] = "  " + dup_opt["options"]["A"].upper() + "  "

    f1 = _write_json(tmp_path, "short_opt.json", [short_opt])
    assert "OPTION_INVALID" in _error_codes(vb.validate_banks([f1]))

    f2 = _write_json(tmp_path, "dup_opt.json", [dup_opt])
    assert "OPTION_DUPLICATE" in _error_codes(vb.validate_banks([f2]))


def test_tkp_score_permutation_and_point_5_vs_4_diff(tmp_path: Path) -> None:
    bad_perm = make_tkp(1)
    bad_perm["scoring"]["scores"] = {"A": 4, "B": 2, "C": 4, "D": 1, "E": 3}

    bool_score = make_tkp(2)
    bool_score["scoring"]["scores"]["A"] = True

    short_diff = make_tkp(3)
    short_diff["rationale"]["point_5_vs_4_diff"] = "Terlalu singkat."

    f1 = _write_json(tmp_path, "bad_perm.json", [bad_perm])
    assert "TKP_SCORE_PERMUTATION" in _error_codes(vb.validate_banks([f1]))

    f2 = _write_json(tmp_path, "bool_score.json", [bool_score])
    assert "TKP_SCORE_INVALID" in _error_codes(vb.validate_banks([f2]))

    f3 = _write_json(tmp_path, "short_diff.json", [short_diff])
    assert "TKP_RATIONALE_DIFF" in _error_codes(vb.validate_banks([f3]))


# ---------------------------------------------------------------------------
# 6. Key Distribution & Length-Bias Rules
# ---------------------------------------------------------------------------

def _build_balanced_twk_batch(start_idx: int, count: int, keys: list[str]) -> list[dict]:
    items = []
    for i in range(count):
        it = make_twk(start_idx + i)
        it["stem"] = _make_distinct_stem(start_idx + i)
        _set_best_key(it, keys[i])
        # Ensure best_key option is never the longest
        best = keys[i]
        for k in ("A", "B", "C", "D", "E"):
            if k == best:
                it["options"][k] = f"Langkah konstitusional inti nomor {start_idx + i}."
            else:
                it["options"][k] = (
                    f"Alternatif pengecoh nomor {start_idx + i} huruf {k} dengan uraian tambahan agak panjang."
                )
        items.append(it)
    return items


def test_key_distribution_batch_and_domain_75(tmp_path: Path) -> None:
    # 10-item batch balanced: 2 each = 20% -> pass
    keys_ok = ["A", "A", "B", "B", "C", "C", "D", "D", "E", "E"]
    f_ok = _write_json(tmp_path, "batch_ok.json", _build_balanced_twk_batch(1, 10, keys_ok))
    assert vb.validate_banks([f_ok]).errors == []

    # 10-item batch skewed: A has 3 (30% > 28%) and E has 1 (10% < 12%) -> fail
    keys_bad = ["A", "A", "A", "B", "B", "C", "C", "D", "D", "E"]
    f_bad = _write_json(tmp_path, "batch_bad.json", _build_balanced_twk_batch(1, 10, keys_bad))
    assert "KEY_BALANCE" in _error_codes(vb.validate_banks([f_bad]))

    # 75-item domain aggregate: 5 batches of 15 items each
    # Valid aggregate: 15 each (20.0%)
    files_75_ok = []
    for b in range(5):
        keys_15 = ["A"] * 3 + ["B"] * 3 + ["C"] * 3 + ["D"] * 3 + ["E"] * 3
        files_75_ok.append(_write_json(tmp_path, f"ok75_{b}.json", _build_balanced_twk_batch(b * 15 + 1, 15, keys_15)))
    assert vb.validate_banks(files_75_ok).errors == []

    # Skewed 75-item aggregate: each 15-item batch has 4 A's (26.67% <= 28% batch ok!),
    # total A = 20/75 = 26.67% > 24.0% domain limit -> MUST fail KEY_BALANCE_DOMAIN
    files_75_bad = []
    for b in range(5):
        keys_15_skew = ["A"] * 4 + ["B"] * 3 + ["C"] * 3 + ["D"] * 3 + ["E"] * 2
        files_75_bad.append(
            _write_json(tmp_path, f"bad75_{b}.json", _build_balanced_twk_batch(b * 15 + 1, 15, keys_15_skew))
        )
    res_75_bad = vb.validate_banks(files_75_bad)
    assert "KEY_BALANCE_DOMAIN" in _error_codes(res_75_bad)


def test_length_bias_batch_domain_and_item_ratios(tmp_path: Path) -> None:
    keys_10 = ["A", "A", "B", "B", "C", "C", "D", "D", "E", "E"]
    items = _build_balanced_twk_batch(1, 10, keys_10)

    # Make 3/10 (30.0%) longest -> allowed (<= 30%) and keep item ratio <= 2.2
    for i in range(3):
        best = keys_10[i]
        items[i]["options"][best] = f"Opsi terbaik kasus {i} dengan uraian yang lebih panjang dari seluruh pengecoh lain."
        for k in ("A", "B", "C", "D", "E"):
            if k != best:
                items[i]["options"][k] = f"Opsi pengecoh {k} kasus {i} dengan panjang berimbang."

    f_30 = _write_json(tmp_path, "len_30.json", items)
    assert vb.validate_banks([f_30]).errors == []

    # Make 4th item tied for longest -> 4/10 (40% > 30%) -> ERROR
    best_4 = keys_10[3]
    tied_text = "Opsi A4 dengan panjang persis sama panjangnya dengan pengecoh terpanjang."
    other_k = "E" if best_4 != "E" else "A"
    items[3]["options"][best_4] = tied_text
    for k in ("A", "B", "C", "D", "E"):
        if k == other_k:
            items[3]["options"][k] = "Opsi E4 dengan panjang persis sama panjangnya dengan pengecoh terpanjang."
        elif k != best_4:
            items[3]["options"][k] = f"Opsi pengecoh {k} yang sedikit lebih ringkas."

    f_40 = _write_json(tmp_path, "len_40.json", items)
    res_40 = vb.validate_banks([f_40])
    assert {"LENGTH_BIAS_AGGREGATE", "LENGTH_BIAS_DOMAIN"}.issubset(_error_codes(res_40))

    # Item ratio > 2.2 and <= 3.0 -> WARNING only (passes --strict)
    warn_item = make_twk(50)
    warn_item["options"]["A"] = "Pendek"  # 6 chars
    warn_item["options"]["C"] = "Teks opsi sepanjang lima belas."  # 31
    warn_item["options"]["D"] = "Teks opsi sepanjang lima belas2"  # 31
    warn_item["options"]["E"] = "Teks opsi sepanjang lima belas3"  # 31
    warn_item["options"]["B"] = "Opsi B singkat"  # 14 chars -> max=31, min=6? wait 31/6=5.16!
    # Set min=20, max=50 -> ratio=2.5 (warning, not error)
    warn_item["options"] = {
        "A": "Opsi A dua puluh kr.",  # 20 chars
        "B": "Opsi B dua puluh kr!",  # 20 chars (best)
        "C": "Opsi C sepanjang lima puluh karakter penuh tepat!.",  # 50 chars
        "D": "Opsi D dua puluh lima kr.",
        "E": "Opsi E dua puluh lima kr.",
    }
    f_warn = _write_json(tmp_path, "warn_ratio.json", [warn_item])
    res_warn = vb.validate_banks([f_warn])
    assert res_warn.errors == []
    assert "LENGTH_BIAS_ITEM_RATIO" in _warning_codes(res_warn)

    proc_strict = subprocess.run(
        [sys.executable, str(SRC_DIR / "validate_bank.py"), str(f_warn), "--strict"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_strict.returncode == 0

    # Item ratio > 3.0 -> ERROR
    err_item = make_twk(51)
    err_item["options"] = {
        "A": "12345",  # 5 chars
        "B": "Opsi B cukupan",
        "C": "Opsi C cukupan panjangnya.",
        "D": "Opsi D agak panjang sedikit.",
        "E": "Opsi E ini jauh lebih panjang daripada opsi A sangat jauh sekali.",
    }
    f_err_ratio = _write_json(tmp_path, "err_ratio.json", [err_item])
    assert "LENGTH_BIAS_ITEM_RATIO" in _error_codes(vb.validate_banks([f_err_ratio]))


# ---------------------------------------------------------------------------
# 7. Minimal-Pair Integrity
# ---------------------------------------------------------------------------

def test_minimal_pair_integrity_rules(tmp_path: Path) -> None:
    def _pair_tkp(same_key: bool, same_winner_text: bool) -> tuple[dict, dict]:
        p1 = make_tkp(1, item_type="minimal_pair", pair_id="MP-TKP-PP-01", pair_variable="status verifikasi")
        p2 = make_tkp(2, item_type="minimal_pair", pair_id="MP-TKP-PP-01", pair_variable="status verifikasi")
        p1["stem"] = (
            "Warga datang membawa bukti pembayaran asli dan meminta koreksi data segera di loket layanan. "
            "Tindakan paling tepat Anda adalah?"
        )
        p2["stem"] = (
            "Warga datang tanpa membawa dokumen pendukung apa pun dan meminta koreksi data secara lisan. "
            "Tindakan paling tepat Anda adalah?"
        )
        if not same_key:
            _set_best_key(p2, "A")
        if not same_winner_text:
            p2["options"]["C"] = "Menjelaskan prosedur resmi secara empatik sambil membantu warga melengkapi berkas bukti."
        return p1, p2

    # Valid TKP minimal-pair with same Poin-5 letter "C" but DIFFERENT winning option text
    ok_a, ok_b = _pair_tkp(same_key=True, same_winner_text=False)
    assert vb.validate_banks([_write_json(tmp_path, "mp_tkp_ok.json", [ok_a, ok_b])]).errors == []

    # Invalid: same key AND same winning text
    bad_a, bad_b = _pair_tkp(same_key=True, same_winner_text=True)
    assert "MINIMAL_PAIR_NO_CONTRAST" in _error_codes(
        vb.validate_banks([_write_json(tmp_path, "mp_tkp_same.json", [bad_a, bad_b])])
    )

    # Invalid: count == 1 and count == 3
    assert "MINIMAL_PAIR_COUNT" in _error_codes(
        vb.validate_banks([_write_json(tmp_path, "mp_count_1.json", [ok_a])])
    )
    ok_c = copy.deepcopy(ok_b)
    ok_c["id"] = "TKP-PP-003"
    ok_c["stem"] = _make_distinct_stem(99)
    assert "MINIMAL_PAIR_COUNT" in _error_codes(
        vb.validate_banks([_write_json(tmp_path, "mp_count_3.json", [ok_a, ok_b, ok_c])])
    )

    # Invalid: mismatched subskill & pair_variable
    mis_a, mis_b = _pair_tkp(same_key=False, same_winner_text=False)
    mis_b["subskill"] = "TKP-JK"
    mis_b["pair_variable"] = "variabel berbeda"
    codes = _error_codes(vb.validate_banks([_write_json(tmp_path, "mp_mis.json", [mis_a, mis_b])]))
    assert {"MINIMAL_PAIR_SUBSKILL", "MINIMAL_PAIR_VARIABLE"}.issubset(codes)


# ---------------------------------------------------------------------------
# 8. Grounding Files & Citations
# ---------------------------------------------------------------------------

def test_grounding_files_citations_and_eyd_v_exception(tmp_path: Path) -> None:
    # Missing source_file
    missing_sf = make_twk(1)
    missing_sf["grounding"]["source_files"] = ["twk_skd_cpns_berasn/99_TIDAK_ADA.md"]
    assert "GROUNDING_FILE_MISSING" in _error_codes(
        vb.validate_banks([_write_json(tmp_path, "missing_sf.json", [missing_sf])])
    )

    # Escaped pipe in citation JSON fails format
    bad_fmt = make_twk(2)
    bad_fmt["grounding"]["citations"] = ["[Part #1 \\| 03:18]"]
    assert "CITATION_FORMAT" in _error_codes(
        vb.validate_banks([_write_json(tmp_path, "bad_fmt.json", [bad_fmt])])
    )

    # Well-formatted citation absent from source_files
    missing_cit = make_twk(3)
    missing_cit["grounding"]["citations"] = ["[Part #99 | 59:59]"]
    assert "GROUNDING_CITATION_NOT_FOUND" in _error_codes(
        vb.validate_banks([_write_json(tmp_path, "missing_cit.json", [missing_cit])])
    )

    # Non-EYD item with empty citations fails
    empty_cit = make_twk(4)
    empty_cit["grounding"]["citations"] = []
    assert "SCHEMA_ARRAY" in _error_codes(
        vb.validate_banks([_write_json(tmp_path, "empty_cit.json", [empty_cit])])
    )

    # EYD-V/KBBI-VI item with empty citations passes
    eyd_item = make_twk(
        5,
        id="TWK-BIN-008",
        subskill="TWK-BIN",
        topic_tag="EYD-V",
        seed_id="EYD-V-NEW-01",
    )
    eyd_item["grounding"] = {
        "source_files": ["twk_skd_cpns_berasn/06_BAHASA_INDONESIA.md"],
        "citations": [],
        "primary_ref": "EYD-V/KBBI-VI: Tanda Koma Sebelum Konjungsi Pertentangan",
    }
    assert vb.validate_banks([_write_json(tmp_path, "eyd_ok.json", [eyd_item])]).errors == []


# ---------------------------------------------------------------------------
# 9. Bahasa Indonesia Plain Language Rules
# ---------------------------------------------------------------------------

def test_plain_language_sentence_length_and_abbreviations(tmp_path: Path) -> None:
    # Protected abbreviations (No., UU, PP, Dr., Ir., Moh., H., jo., s.d., a.n., ayat, Pasal, 2.5)
    # should NOT split and should count cleanly <= 25 words
    abbr_ok = make_twk(1)
    abbr_ok["rationale"]["key_reason"] = (
        "Sesuai UU No. 20 jo. PP No. 66, Dr. Ir. Moh. H. Salim a.n. tim merujuk "
        "Pasal 33 ayat 2.5 s.d. selesai."
    )
    assert vb.validate_banks([_write_json(tmp_path, "abbr_ok.json", [abbr_ok])]).errors == []

    # Exactly 25 words -> PASS
    w25 = " ".join(["kata"] * 24) + " akhir."
    item_25 = make_twk(2)
    item_25["rationale"]["key_reason"] = w25
    assert vb.validate_banks([_write_json(tmp_path, "w25.json", [item_25])]).errors == []

    # 26 words -> ERROR in key_reason, option_analysis, mnemonic, and point_5_vs_4_diff
    w26 = " ".join(["kata"] * 25) + " lebih."
    for field_setter in (
        lambda it: it["rationale"].__setitem__("key_reason", w26),
        lambda it: it["rationale"]["option_analysis"].__setitem__("D", w26),
        lambda it: it["rationale"].__setitem__("mnemonic", w26),
        lambda it: it["rationale"].__setitem__("point_5_vs_4_diff", w26),
    ):
        bad_it = make_tkp(10)
        field_setter(bad_it)
        res = vb.validate_banks([_write_json(tmp_path, "w26.json", [bad_it])])
        assert "PLAIN_SENTENCE_LENGTH" in _error_codes(res)


@pytest.mark.parametrize(
    "bad_phrase",
    [
        "Ini soal A vs B.",
        "Petugas memberi info cepat.",
        "Aturan terkait hal ini jelas.",
        "Contohnya mis. surat tugas.",
        "Hal yang mana wajib dijaga.",
        "Prinsipnya yaitu adalah kejujuran.",
        "Langkah yg diambil sudah tepat.",
        "Petugas bekerja dgn cermat.",
        "Upaya utk menolong warga.",
        "Menyiapkan berkas, foto, dll.",
        "Melayani surat, izin, dsb",
    ],
)
def test_plain_language_forbidden_tokens_rejected(tmp_path: Path, bad_phrase: str) -> None:
    item = make_twk(1)
    item["rationale"]["option_analysis"]["A"] = f"Opsi ini gagal. {bad_phrase}"
    res = vb.validate_banks([_write_json(tmp_path, "forbid.json", [item])])
    assert "PLAIN_FORBIDDEN_TOKEN" in _error_codes(res), f"Failed to reject {bad_phrase!r}"


def test_plain_language_allows_clean_words_with_similar_substrings(tmp_path: Path) -> None:
    item = make_twk(1)
    item["rationale"]["key_reason"] = (
        "Petugas menyampaikan informasi secara terbuka misalnya melalui papan pengumuman dengan bahasa lugas untuk warga."
    )
    assert vb.validate_banks([_write_json(tmp_path, "clean_words.json", [item])]).errors == []


# ---------------------------------------------------------------------------
# 10. Multi-Source Dhedi Citations, Placeholder Rejection, & TWK-BIN Case Contrast
# ---------------------------------------------------------------------------

def test_dhedi_citations_format_and_markdown_extraction(tmp_path: Path) -> None:
    # Real repo Dhedi source citation
    real_dhedi = make_twk(101, seed_id="DG-TWK-NAS-001")
    real_dhedi["grounding"] = {
        "source_files": ["bank_soal_twk_dhedi_ghazali/02_BANK_SOAL_NASIONALISME.md"],
        "citations": ["[FOKUS TWK #50 | 28:33–32:06]"],
        "primary_ref": "Tap MPR No. I/MPR/2003",
    }
    assert vb.validate_banks([_write_json(tmp_path, "real_dhedi.json", [real_dhedi])]).errors == []

    # Backticked & semicolon-separated multi-citations + 3-digit minutes + ASCII hyphen
    fake_repo = tmp_path / "repo"
    md_dir = fake_repo / "bank_soal_twk_dhedi_ghazali"
    md_dir.mkdir(parents=True)
    md_file = md_dir / "04_BANK_SOAL_BELA_NEGARA.md"
    md_file.write_text(
        "### TWK-BN-001 — Bela Negara\n"
        "- **Sumber:** `[Ep Satu | 01:12–03:40]`; `[Ep Dua Panjang | 104:08-173:28]`\n",
        encoding="utf-8",
    )

    extracted = vb.extract_md_citations(md_file)
    assert "[Ep Satu | 01:12–03:40]" in extracted
    assert "[Ep Dua Panjang | 104:08-173:28]" in extracted

    multi_item = make_twk(102, subskill="TWK-BEL", id="TWK-BEL-102", seed_id="DG-TWK-BN-001")
    multi_item["grounding"] = {
        "source_files": ["bank_soal_twk_dhedi_ghazali/04_BANK_SOAL_BELA_NEGARA.md"],
        "citations": [
            "[Ep Satu | 01:12–03:40]",
            "[Ep Dua Panjang | 104:08-173:28]",
        ],
        "primary_ref": "UU No. 23 Tahun 2019",
    }
    json_path = _write_json(tmp_path, "multi_dhedi.json", [multi_item])
    assert vb.validate_banks([json_path], repo_root=fake_repo).errors == []

    # Invalid Dhedi citation formats
    schema = json.loads((REPO_ROOT / "schema" / "question_twk.schema.json").read_text(encoding="utf-8"))
    schema_pat = re.compile(schema["properties"]["grounding"]["properties"]["citations"]["items"]["pattern"])
    invalid_cits = [
        "[FOKUS TWK #50 | 28:33]",
        "[FOKUS TWK #50 | 28:33–32:06",
        "[FOKUS TWK #50 \\| 28:33–32:06]",
        "[FOKUS | TWK | 28:33–32:06]",
        "[FOKUS TWK #50 | 1234:00–1235:00]",
    ]
    for bad_cit in invalid_cits:
        assert schema_pat.fullmatch(bad_cit) is None, f"Schema pattern unexpectedly matched {bad_cit!r}"
        bad_item = make_twk(103)
        bad_item["grounding"]["citations"] = [bad_cit]
        res = vb.validate_banks([_write_json(tmp_path, "bad_dhedi_cit.json", [bad_item])])
        assert "CITATION_FORMAT" in _error_codes(res), f"Expected CITATION_FORMAT for {bad_cit!r}"

    # Valid berASN and Dhedi citations match schema pattern too
    for ok_cit in (
        "[Part #1 | 03:18]",
        "[FOKUS TWK #50 | 28:33–32:06]",
        "[Ep Dua Panjang | 104:08-173:28]",
    ):
        assert schema_pat.fullmatch(ok_cit) is not None, f"Schema pattern failed on valid {ok_cit!r}"


@pytest.mark.parametrize(
    "bad_placeholder",
    [
        "Opsi ini tidak dibahas eksplisit oleh siapa pun.",
        "Silakan direenshot untuk bahan belajar mandiri.",
        "Simpan screenshot layar sebagai catatan pribadi.",
        "Pembahasan soal nomor tiga merujuk pada sila kedua.",
        "Pilihan paling tepat adalah huruf D, Bos.",
        "Penjelasan lengkap tersimpan dalam transkrip video.",
        "Hal tersebut dijelaskan langsung oleh pemateri.",
        "Opsi keliru terhadap kata kunci pembahasan di atas.",
        "Mari kita lanjut menuju contoh kasus berikutnya.",
        "Silakan simak next soal pada bagian akhir.",
    ],
)
def test_rationale_placeholder_rejected(tmp_path: Path, bad_placeholder: str) -> None:
    item = make_twk(101)
    item["rationale"]["option_analysis"]["A"] = bad_placeholder
    res = vb.validate_banks([_write_json(tmp_path, "placeholder.json", [item])])
    assert "RATIONALE_PLACEHOLDER" in _error_codes(res), f"Failed to reject placeholder: {bad_placeholder!r}"


def test_rationale_placeholder_checked_all_fields_and_no_substring_false_positive(tmp_path: Path) -> None:
    phrase = "Kalimat ini tidak dibahas eksplisit di modul."
    for field_setter in (
        lambda it: it["rationale"].__setitem__("key_reason", phrase),
        lambda it: it["rationale"]["option_analysis"].__setitem__("E", phrase),
        lambda it: it["rationale"].__setitem__("mnemonic", phrase),
        lambda it: it["rationale"].__setitem__("point_5_vs_4_diff", phrase),
    ):
        bad_tkp = make_tkp(10)
        field_setter(bad_tkp)
        res = vb.validate_banks([_write_json(tmp_path, "ph_field.json", [bad_tkp])])
        assert "RATIONALE_PLACEHOLDER" in _error_codes(res)

    clean_item = make_twk(105)
    clean_item["rationale"]["key_reason"] = (
        "Pegawai membuat terobosan layanan agar masyarakat tidak bosan menunggu antrean berkas."
    )
    assert vb.validate_banks([_write_json(tmp_path, "ph_clean.json", [clean_item])]).errors == []


def test_twk_bin_case_sensitive_option_uniqueness(tmp_path: Path) -> None:
    # TWK-BIN with capitalization contrast (prof. vs Prof.) MUST pass
    bin_ok = make_twk(101, id="TWK-BIN-101", subskill="TWK-BIN", seed_id="DG-TWK-BIN-029")
    bin_ok["options"] = {
        "A": "prof. Dr. Suryono, S.H., menghadiri rapat koordinasi nasional.",
        "B": "Prof. dr. Suryono, SH., menghadiri rapat koordinasi nasional.",
        "C": "Prof Dr. Suryono, S.H., menghadiri rapat koordinasi nasional.",
        "D": "Prof. Dr. Suryono, S.H., menghadiri rapat koordinasi nasional.",
        "E": "Prof. Dr. Suryono, s.h., menghadiri rapat koordinasi nasional.",
    }
    assert vb.validate_banks([_write_json(tmp_path, "bin_ok.json", [bin_ok])]).errors == []

    # TWK-BIN with exact case-sensitive duplicate (differing only in whitespace) MUST fail
    bin_dup = copy.deepcopy(bin_ok)
    bin_dup["options"]["E"] = "  Prof.  Dr. Suryono, S.H., menghadiri rapat koordinasi nasional. "
    res_bin_dup = vb.validate_banks([_write_json(tmp_path, "bin_dup.json", [bin_dup])])
    assert "OPTION_DUPLICATE" in _error_codes(res_bin_dup)

    # Non-TWK-BIN (e.g., TWK-NAS) with case-only difference MUST fail OPTION_DUPLICATE
    nas_dup = make_twk(102, id="TWK-NAS-102", subskill="TWK-NAS")
    nas_dup["options"]["D"] = nas_dup["options"]["A"].lower()
    res_nas_dup = vb.validate_banks([_write_json(tmp_path, "nas_dup.json", [nas_dup])])
    assert "OPTION_DUPLICATE" in _error_codes(res_nas_dup)


# ---------------------------------------------------------------------------
# 11. TKP berASN Multi-Source Citations & Placeholder Rejection
# ---------------------------------------------------------------------------

def test_tkp_berasn_citations_format_and_markdown_extraction(tmp_path: Path) -> None:
    schema = json.loads((REPO_ROOT / "schema" / "question_tkp.schema.json").read_text(encoding="utf-8"))
    schema_pat = re.compile(
        schema["properties"]["grounding"]["properties"]["citations"]["items"]["pattern"]
    )

    valid_cits = [
        "[V003 | 2026 | 21:03]",
        "[PART #9 | 04:53–07:10]",
        "[PART #2021-CV | 17:30–21:03]",
        "[PART #2021-AR1 | 01:24–03:35]",
        "[PART #9 | 04:53-07:10]",
    ]
    for ok_cit in valid_cits:
        assert schema_pat.fullmatch(ok_cit) is not None, f"TKP schema pattern failed on {ok_cit!r}"
        assert vb.TKP_CITATION_RE.fullmatch(ok_cit) is not None, f"TKP_CITATION_RE failed on {ok_cit!r}"

    # Backticked "- **Sumber:**" lines and inline citations in berASN Markdown
    fake_repo = tmp_path / "repo"
    md_dir = fake_repo / "bank_soal_dan_materi_tkp_berasn"
    md_dir.mkdir(parents=True)
    md_file = md_dir / "04_SOSIAL_BUDAYA.md"
    md_file.write_text(
        "## Pedoman Aspek\n"
        "Tanggap terhadap keberagaman warga. [PART #9 | 00:45–02:00]\n"
        "Prinsip win-win solution. [PART #9 | 02:20–02:55] [PART #2021-SB | 04:13–04:55]\n"
        "\n"
        "### [TKP-SB-001] — Usulan kegiatan warga\n"
        "- **Sumber:** `[PART #2021-CV | 17:30-21:03]`\n",
        encoding="utf-8",
    )

    extracted = vb.extract_md_citations(md_file)
    assert "[PART #9 | 00:45–02:00]" in extracted
    assert "[PART #9 | 02:20–02:55]" in extracted
    assert "[PART #2021-SB | 04:13–04:55]" in extracted
    assert "[PART #2021-CV | 17:30-21:03]" in extracted

    berasn_item = make_tkp(101, id="TKP-SB-101", subskill="TKP-SB", seed_id="BA-TKP-SB-001")
    berasn_item["grounding"] = {
        "source_files": ["bank_soal_dan_materi_tkp_berasn/04_SOSIAL_BUDAYA.md"],
        "citations": [
            "[PART #9 | 00:45–02:00]",
            "[PART #9 | 02:20–02:55]",
            "[PART #2021-SB | 04:13–04:55]",
            "[PART #2021-CV | 17:30-21:03]",
        ],
        "primary_ref": "UU ASN No. 20 Tahun 2023; BerAKHLAK (Harmonis)",
    }
    json_path = _write_json(tmp_path, "berasn_tkp.json", [berasn_item])
    assert vb.validate_banks([json_path], repo_root=fake_repo).errors == []

    # Real berASN corpus files expose both backticked and inline citations
    real_md = REPO_ROOT / "bank_soal_dan_materi_tkp_berasn" / "04_SOSIAL_BUDAYA.md"
    real_extracted = vb.extract_md_citations(real_md)
    assert "[PART #9 | 04:53–07:10]" in real_extracted
    assert "[PART #2021-SB | 04:13–04:55]" in real_extracted

    real_item = make_tkp(102, id="TKP-SB-102", subskill="TKP-SB", seed_id="BA-TKP-SB-002")
    real_item["grounding"] = {
        "source_files": ["bank_soal_dan_materi_tkp_berasn/04_SOSIAL_BUDAYA.md"],
        "citations": ["[PART #9 | 04:53–07:10]", "[PART #2021-SB | 04:13–04:55]"],
        "primary_ref": "UU ASN No. 20 Tahun 2023; BerAKHLAK (Harmonis)",
    }
    real_json = _write_json(tmp_path, "real_berasn_tkp.json", [real_item])
    assert vb.validate_banks([real_json], repo_root=REPO_ROOT).errors == []

    # Invalid TKP citation formats
    invalid_cits = [
        "[PART # | 04:53–07:10]",
        "[PART #9 | 04:53]",
        "[PART #9 | 4:53–07:10]",
        "[PART #9 | 04:53–07:10",
        "[PART #9 \\| 04:53–07:10]",
        "[part #9 | 04:53–07:10]",
        "[PART #9 | 04:53—07:10]",
        "[PART #9 | 04:53–07:10:00]",
    ]
    for bad_cit in invalid_cits:
        assert schema_pat.fullmatch(bad_cit) is None, f"Schema unexpectedly matched {bad_cit!r}"
        assert vb.TKP_CITATION_RE.fullmatch(bad_cit) is None, f"TKP_CITATION_RE matched {bad_cit!r}"
        bad_item = make_tkp(103)
        bad_item["grounding"]["citations"] = [bad_cit]
        res = vb.validate_banks([_write_json(tmp_path, "bad_berasn_cit.json", [bad_item])])
        assert "CITATION_FORMAT" in _error_codes(res), f"Expected CITATION_FORMAT for {bad_cit!r}"


@pytest.mark.parametrize(
    "bad_phrase",
    [
        "Status opsi ini Tidak terverifikasi pada video.",
        "Pemateri tidak menyebutkan skor 4 secara eksplisit.",
        "PEMATERI TIDAK MENYEBUTKAN SKOR untuk opsi ini.",
    ],
)
def test_tkp_placeholder_phrase_rejected(tmp_path: Path, bad_phrase: str) -> None:
    for field_setter in (
        lambda it: it.__setitem__("stem", it["stem"] + " " + bad_phrase),
        lambda it: it["options"].__setitem__("A", bad_phrase + " Option teks."),
        lambda it: it["rationale"]["option_analysis"].__setitem__("D", bad_phrase),
        lambda it: it["rationale"].__setitem__("key_reason", bad_phrase),
    ):
        item = make_tkp(101, id="TKP-SB-101", subskill="TKP-SB", seed_id="BA-TKP-SB-001")
        field_setter(item)
        res = vb.validate_banks([_write_json(tmp_path, "tkp_placeholder.json", [item])])
        assert "TKP_PLACEHOLDER" in _error_codes(res), f"Failed to reject placeholder {bad_phrase!r}"


@pytest.mark.parametrize(
    "placeholder_tag",
    ["", "   ", "placeholder", "TODO", "tbd", "n/a", "-", "kosong"],
)
def test_tkp_score_tags_empty_or_placeholder_rejected(tmp_path: Path, placeholder_tag: str) -> None:
    item = make_tkp(101, id="TKP-SB-101", subskill="TKP-SB", seed_id="BA-TKP-SB-001")
    item["scoring"]["score_tags"]["A"] = placeholder_tag
    res = vb.validate_banks([_write_json(tmp_path, "bad_score_tag.json", [item])])
    assert "TKP_PLACEHOLDER" in _error_codes(res), f"Failed to reject score_tags value {placeholder_tag!r}"


def test_tkp_score_tags_missing_key_rejected(tmp_path: Path) -> None:
    item = make_tkp(101, id="TKP-SB-101", subskill="TKP-SB", seed_id="BA-TKP-SB-001")
    del item["scoring"]["score_tags"]["E"]
    res = vb.validate_banks([_write_json(tmp_path, "missing_score_tag.json", [item])])
    assert "TKP_PLACEHOLDER" in _error_codes(res)
