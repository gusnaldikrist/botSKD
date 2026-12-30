"""Tests for src/import_dhedi_twk.py (DG-02)."""

from __future__ import annotations

import ast
from collections import Counter
import json
import math
from pathlib import Path
import random
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import import_dhedi_twk  # noqa: E402
import validate_bank  # noqa: E402


EXPECTED_CANONICAL_KEYS = set(validate_bank.REQUIRED_TOP_LEVEL_KEYS)
EXPECTED_TEMP_KEYS = {
    "_needs_ocr_check",
    "_ocr_flags",
    "_catatan_verifikasi",
    "_raw_pembahasan",
    "_similar_to",
}
EXPECTED_QUARANTINE_KEYS = {
    "seed_id",
    "source_file",
    "citations",
    "topic_raw",
    "status_teks_soal",
    "quarantine_reason",
    "stem",
    "options",
    "correct_key",
    "catatan_verifikasi",
    "raw_pembahasan",
}

EXPECTED_DRAFT_SPECS = [
    ("dhedi_draft_01_nasionalisme.json", "TWK-NAS", 70, "TWK-NAS-101", "TWK-NAS-170"),
    ("dhedi_draft_02_integritas.json", "TWK-INT", 36, "TWK-INT-101", "TWK-INT-136"),
    ("dhedi_draft_03_bela_negara.json", "TWK-BEL", 51, "TWK-BEL-101", "TWK-BEL-151"),
    ("dhedi_draft_04_bahasa_indonesia.json", "TWK-BIN", 31, "TWK-BIN-101", "TWK-BIN-131"),
    ("dhedi_draft_05a_pancasila.json", "TWK-PIL", 101, "TWK-PIL-101", "TWK-PIL-201"),
    ("dhedi_draft_05b_uud_1945.json", "TWK-PIL", 94, "TWK-PIL-202", "TWK-PIL-295"),
    ("dhedi_draft_05c_nkri_bti.json", "TWK-PIL", 26, "TWK-PIL-296", "TWK-PIL-321"),
]


def test_stdlib_only_imports() -> None:
    source = (SRC_DIR / "import_dhedi_twk.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])

    non_stdlib = imported - sys.stdlib_module_names
    assert not non_stdlib, f"Non-stdlib imports found: {sorted(non_stdlib)}"


def test_full_corpus_import_counts_ids_and_balance(tmp_path: Path) -> None:
    exit_code = import_dhedi_twk.main(
        [
            "--input-dir",
            str(REPO_ROOT / "bank_soal_twk_dhedi_ghazali"),
            "--out-dir",
            str(tmp_path),
            "--v1-bank",
            str(REPO_ROOT / "bank_soal" / "bank_twk_v1.json"),
            "--seed",
            "20261230",
        ]
    )
    assert exit_code == 0

    # Quarantine check: exact 20 Rekonstruksi Parsial Transkrip
    quarantine_path = tmp_path / "dhedi_quarantine_20.json"
    assert quarantine_path.is_file()
    quarantine_items = json.loads(quarantine_path.read_text(encoding="utf-8"))
    assert len(quarantine_items) == 20
    for q in quarantine_items:
        assert set(q.keys()) == EXPECTED_QUARANTINE_KEYS
        assert q["seed_id"].startswith("DG-")
        assert q["status_teks_soal"] == "Rekonstruksi Parsial Transkrip"
        assert q["quarantine_reason"]
        assert q["citations"]
        for cit in q["citations"]:
            assert validate_bank.TWK_CITATION_RE.fullmatch(cit)

    # Draft files check: 7 files, 409 total, exact ID ranges, key balance 16%-24%
    all_items: list[dict] = []
    all_ids: list[str] = []
    for fname, subskill, count, first_id, last_id in EXPECTED_DRAFT_SPECS:
        fpath = tmp_path / fname
        assert fpath.is_file(), f"Missing {fname}"
        items = json.loads(fpath.read_text(encoding="utf-8"))
        assert len(items) == count
        assert items[0]["id"] == first_id
        assert items[-1]["id"] == last_id

        key_counts = Counter(it["scoring"]["correct_key"] for it in items)
        lo, hi = count // 5, math.ceil(count / 5)
        for k in ("A", "B", "C", "D", "E"):
            cnt = key_counts[k]
            assert lo <= cnt <= hi, f"{fname} key {k}={cnt} outside [{lo}, {hi}]"
            pct = cnt / count * 100.0
            assert 16.0 <= pct <= 24.0, f"{fname} key {k}={pct:.2f}% outside 16%-24%"

        for it in items:
            assert set(it.keys()) == (EXPECTED_CANONICAL_KEYS | EXPECTED_TEMP_KEYS)
            assert it["domain"] == "TWK"
            assert it["subskill"] == subskill
            assert it["seed_id"].startswith("DG-")
            assert it["grounding"]["source_files"]
            for sf in it["grounding"]["source_files"]:
                assert sf.startswith("bank_soal_twk_dhedi_ghazali/")
                assert (REPO_ROOT / sf).is_file()
            assert it["grounding"]["citations"]
            for cit in it["grounding"]["citations"]:
                assert validate_bank.TWK_CITATION_RE.fullmatch(cit), f"Invalid cit {cit!r} in {it['id']}"
            all_ids.append(it["id"])
        all_items.extend(items)

    assert len(all_items) == 409
    assert len(set(all_ids)) == 409

    agg_counts = Counter(it["scoring"]["correct_key"] for it in all_items)
    for k in ("A", "B", "C", "D", "E"):
        pct = agg_counts[k] / 409 * 100.0
        assert 16.0 <= pct <= 24.0, f"Aggregate key {k}={pct:.2f}% outside 16%-24%"


def test_ocr_cleanup_and_twk_bin_preservation(tmp_path: Path) -> None:
    report = import_dhedi_twk.run_import(
        input_dir=REPO_ROOT / "bank_soal_twk_dhedi_ghazali",
        out_dir=tmp_path,
        v1_bank_path=REPO_ROOT / "bank_soal" / "bank_twk_v1.json",
        seed=20261230,
        repo_root=REPO_ROOT,
    )
    assert report["total_draft"] == 409
    assert report["total_quarantine"] == 20

    by_seed: dict[str, dict] = {}
    for fname, *_ in EXPECTED_DRAFT_SPECS:
        for it in json.loads((tmp_path / fname).read_text(encoding="utf-8")):
            by_seed[it["seed_id"]] = it

    # Frame headers stripped cleanly
    assert not by_seed["DG-TWK-BIN-003"]["stem"].startswith("ao22")
    assert by_seed["DG-TWK-BIN-003"]["stem"].startswith('"Sudah tiga minggu')
    assert not by_seed["DG-TWK-BIN-004"]["stem"].startswith("soaLnos")
    assert by_seed["DG-TWK-BIN-004"]["stem"].startswith("Ibu membeli buah")
    assert by_seed["DG-TWK-NKRI-002"]["stem"].startswith("Pelestarian kebudayaan daerah")
    assert by_seed["DG-TWK-NAS-025"]["stem"].startswith("Ki Hajar Dewantara")
    assert by_seed["DG-TWK-UUD-078"]["stem"].startswith("Dalam Otonomi Daerah")
    assert by_seed["DG-TWK-UUD-039"]["stem"].startswith("UUD NRI 1945 Pasal 1 Ayat 3")

    # Safe typo fixes applied on non-TWK-BIN
    assert "sesama warga negara" in " ".join(by_seed["DG-TWK-NAS-001"]["options"].values())
    assert "Bhinneka Tunggal Ika" in by_seed["DG-TWK-NAS-003"]["stem"]
    assert "mengganggu peribadahan" in " ".join(by_seed["DG-TWK-NAS-003"]["options"].values())
    assert "Pasal 24B UUD NRI Tahun 1945" in by_seed["DG-TWK-UUD-019"]["stem"]
    assert by_seed["DG-TWK-INT-019"]["stem"].startswith("Jenderal Soedirman")
    assert "UUD 1945" in by_seed["DG-TWK-INT-028"]["stem"]
    assert not any(v.endswith(". He") for v in by_seed["DG-TWK-NAS-003"]["options"].values())

    # TWK-BIN tested spelling & capitalization preserved, only . 1 / . 5 markers stripped
    assert "tekhnik" in by_seed["DG-TWK-BIN-034"]["options"].values()
    bin_002_opts = " ".join(by_seed["DG-TWK-BIN-002"]["options"].values())
    assert "komsumtif" in bin_002_opts
    assert "memperat" in bin_002_opts
    assert "Kebanggan" in bin_002_opts
    bin_029_opts = set(by_seed["DG-TWK-BIN-029"]["options"].values())
    assert any(v.startswith("prof. Dr.") for v in bin_029_opts)
    assert any(v.startswith("Prof. Dr.") for v in bin_029_opts)
    assert not any(v.endswith((". 1", ". 5")) for v in by_seed["DG-TWK-BIN-003"]["options"].values())

    # Broad _needs_ocr_check flagging
    catatan_items = [it for it in by_seed.values() if it["_catatan_verifikasi"]]
    assert len(catatan_items) == 31
    assert all(it["_needs_ocr_check"] for it in catatan_items)

    for sid in (
        "DG-TWK-NAS-072",
        "DG-TWK-PAN-055",
        "DG-TWK-PAN-077",
        "DG-TWK-PAN-085",
        "DG-TWK-PAN-106",
        "DG-TWK-UUD-098",
        "DG-TWK-BIN-034",
        "DG-TWK-BIN-036",
    ):
        assert by_seed[sid]["_needs_ocr_check"], f"Expected _needs_ocr_check=True on {sid}"
        assert by_seed[sid]["_ocr_flags"]


def test_immutable_order_guard_and_key_remapping() -> None:
    assert import_dhedi_twk.is_immutable_order(
        "Alinea ke?", {"A": "1", "B": "2", "C": "3", "D": "4", "E": "5"}
    )
    assert import_dhedi_twk.is_immutable_order(
        "Kalimat fakta?", {"A": "(1)", "B": "(2)", "C": "(3)", "D": "(4)", "E": "(5)"}
    )
    assert import_dhedi_twk.is_immutable_order(
        "Pilih opsi A atau B berikut.",
        {"A": "Pilihan satu", "B": "Pilihan dua", "C": "Pilihan tiga", "D": "Pilihan empat", "E": "Pilihan lima"},
    )
    # TWK-INT-007 mentions "desa A dan desa B", NOT option letters
    assert not import_dhedi_twk.is_immutable_order(
        "Suatu daerah telah terjadi konflik sosial antara desa A dan desa B di daerah A dan B.",
        {"A": "Mediasi", "B": "Dialog", "C": "Tangkap", "D": "Paksa", "E": "Pembangunan"},
    )

    # Synthetic rebalancing checks consistent remapping of options, correct_key, & eliminasi
    items = []
    for i in range(10):
        items.append(
            {
                "id": f"TWK-TST-{101 + i:03d}",
                "stem": f"Pertanyaan uji nomor {i} tanpa rujukan huruf.",
                "options": {
                    "A": f"Benar {i}",
                    "B": f"Salah B {i}",
                    "C": f"Salah C {i}",
                    "D": f"Salah D {i}",
                    "E": f"Salah E {i}",
                },
                "scoring": {"correct_key": "A"},
                "_raw_pembahasan": {
                    "konsep_kunci": "Kunci",
                    "alasan_benar": f"Alasan benar {i}",
                    "eliminasi": {
                        "B": f"Elim B {i}",
                        "C": f"Elim C {i}",
                        "D": f"Elim D {i}",
                        "E": f"Elim E {i}",
                    },
                },
            }
        )
    # Mark one item immutable at key A
    items[0]["options"] = {"A": "1", "B": "2", "C": "3", "D": "4", "E": "5"}

    counts = import_dhedi_twk.rebalance_batch_keys(items, rng=random.Random(123))
    assert counts == {"A": 2, "B": 2, "C": 2, "D": 2, "E": 2}
    # Immutable item preserved
    assert items[0]["scoring"]["correct_key"] == "A"
    assert items[0]["options"] == {"A": "1", "B": "2", "C": "3", "D": "4", "E": "5"}

    # Mutable items remapped consistently
    for i in range(1, 10):
        it = items[i]
        ck = it["scoring"]["correct_key"]
        assert it["options"][ck] == f"Benar {i}"
        elim = it["_raw_pembahasan"]["eliminasi"]
        assert ck not in elim
        assert set(elim.keys()) == ({"A", "B", "C", "D", "E"} - {ck})
        for k, reason in elim.items():
            # e.g. option "Salah B 3" must match "Elim B 3"
            letter_tag = it["options"][k].split()[1]
            assert reason == f"Elim {letter_tag} {i}"


def test_determinism_across_runs(tmp_path: Path) -> None:
    out1 = tmp_path / "run1"
    out2 = tmp_path / "run2"
    out3 = tmp_path / "run3"

    assert import_dhedi_twk.main(["--out-dir", str(out1), "--seed", "20261230"]) == 0
    assert import_dhedi_twk.main(["--out-dir", str(out2), "--seed", "20261230"]) == 0
    assert import_dhedi_twk.main(["--out-dir", str(out3), "--seed", "999"]) == 0

    all_files = [spec[0] for spec in EXPECTED_DRAFT_SPECS] + ["dhedi_quarantine_20.json"]
    for fname in all_files:
        assert (out1 / fname).read_bytes() == (out2 / fname).read_bytes(), f"Non-deterministic: {fname}"

    # Different seed produces different key assignment on draft 01
    assert (out1 / "dhedi_draft_01_nasionalisme.json").read_bytes() != (
        out3 / "dhedi_draft_01_nasionalisme.json"
    ).read_bytes()


def test_similarity_detection_real_and_synthetic(tmp_path: Path) -> None:
    # v1.0 loader excludes DG-* items even after DG-09 merged v2.0 into bank_twk_v1.json
    v1_items = import_dhedi_twk.load_v1_items(REPO_ROOT / "bank_soal" / "bank_twk_v1.json")
    assert len(v1_items) == 75
    assert all(not str(it.get("seed_id") or "").startswith("DG-") for it in v1_items)

    # Real corpus intra-409 hits >= 0.78
    import_dhedi_twk.run_import(
        input_dir=REPO_ROOT / "bank_soal_twk_dhedi_ghazali",
        out_dir=tmp_path,
        v1_bank_path=REPO_ROOT / "bank_soal" / "bank_twk_v1.json",
        seed=20261230,
        repo_root=REPO_ROOT,
    )
    bin_items = json.loads((tmp_path / "dhedi_draft_04_bahasa_indonesia.json").read_text(encoding="utf-8"))
    by_seed = {it["seed_id"]: it for it in bin_items}
    sim_targets_001 = {m["target_seed_id"]: m["similarity"] for m in by_seed["DG-TWK-BIN-001"]["_similar_to"]}
    assert sim_targets_001.get("DG-TWK-NKRI-002", 0.0) >= 0.78
    assert sim_targets_001.get("DG-TWK-BIN-002", 0.0) >= 0.78

    # Synthetic v1.0 similarity check
    synth_drafts = [
        {
            "id": "TWK-NAS-101",
            "seed_id": "DG-TWK-NAS-001",
            "stem": "Dalam upaya mempertahankan kemerdekaan melalui jalur diplomasi pada November 1946 delegasi Indonesia dan Belanda menyepakati pengakuan de facto.",
        }
    ]
    synth_v1 = [
        {
            "id": "TWK-NAS-003",
            "stem": "Dalam upaya mempertahankan kemerdekaan melalui jalur diplomasi pada November 1946, delegasi Indonesia dan Belanda menyepakati pengakuan kekuasaan de facto.",
        }
    ]
    hits = import_dhedi_twk.detect_similarities(synth_drafts, synth_v1, threshold=0.78)
    assert len(hits) == 1
    assert hits[0]["corpus_b"] == "v1.0"
    assert synth_drafts[0]["_similar_to"][0]["target_id"] == "TWK-NAS-003"
    assert synth_drafts[0]["_similar_to"][0]["corpus"] == "v1.0"
    assert synth_drafts[0]["_similar_to"][0]["similarity"] >= 0.78
