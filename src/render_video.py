#!/usr/bin/env python3
"""Render a botSKD v3.3 episode_spec.json to a Portrait 9:16 (1080x1920, 30fps) MP4.

Pipeline:
1. Edge-TTS Indonesian neural voice-over per scene with real WordBoundary timestamps.
2. Soft countdown tick synthesis during S2 think_pause_sec (no busy SFX, no BGM).
3. Deterministic HTML/CSS/SVG Study-Board controlled by window.setTime(t) in Playwright Chromium.
4. Exact 30fps frame piping to FFmpeg (H.264 + AAC, yuv420p, faststart) — re-sending PNG bytes
   during static intervals for crisp 30fps output with minimal RAM and render time.
"""

from __future__ import annotations

import argparse
import asyncio
import html
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import wave
from pathlib import Path
from typing import Any

import edge_tts
from playwright.sync_api import sync_playwright

SAMPLE_RATE = 48000


def norm_word(text: str) -> str:
    """Normalize word for robust trigger matching."""
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def find_trigger_offset(
    words: list[dict[str, Any]],
    trigger: str | None,
    fallback_ratio: float,
    speech_start: float,
    speech_end: float,
) -> float:
    """Find absolute timestamp when trigger word/phrase starts in a scene."""
    if not trigger or not words:
        return speech_start + (speech_end - speech_start) * fallback_ratio

    tokens = [norm_word(tok) for tok in trigger.split() if norm_word(tok)]
    if not tokens:
        return speech_start + (speech_end - speech_start) * fallback_ratio

    normed = [norm_word(w["text"]) for w in words]
    # Exact phrase match first
    for i in range(len(normed) - len(tokens) + 1):
        if normed[i : i + len(tokens)] == tokens:
            return float(words[i]["start"])

    # Prefix/substring match ONLY for single-word stems (e.g. "politik", "penyelesaian")
    if len(tokens) == 1:
        first = tokens[0]
        for i, nw in enumerate(normed):
            if nw.startswith(first) or (len(first) >= 5 and first in nw):
                return float(words[i]["start"])

    return speech_start + (speech_end - speech_start) * fallback_ratio


def generate_soft_tick_wav(out_path: Path, duration_sec: float, tick_count: int) -> None:
    """Generate quiet countdown WAV with one soft tick per second."""
    n_samples = int(round(duration_sec * SAMPLE_RATE))
    buf = [0.0] * n_samples
    freq = 880.0
    tick_len = int(0.045 * SAMPLE_RATE)
    amp = 0.08  # Very gentle (~ -22 dBFS peak)
    for k in range(tick_count):
        start_idx = int(k * SAMPLE_RATE)
        # Slightly warmer pitch on the final tick
        f = 1046.5 if k == tick_count - 1 else freq
        for i in range(tick_len):
            idx = start_idx + i
            if idx >= n_samples:
                break
            t = i / SAMPLE_RATE
            env = math.sin(math.pi * i / tick_len) * math.exp(-i / (0.018 * SAMPLE_RATE))
            buf[idx] += amp * env * math.sin(2.0 * math.pi * f * t)

    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        pcm = [max(-32767, min(32767, int(v * 32767))) for v in buf]
        wf.writeframes(struct.pack("<" + "h" * len(pcm), *pcm))


def write_silence_wav(out_path: Path, duration_sec: float) -> None:
    n_samples = max(1, int(round(duration_sec * SAMPLE_RATE)))
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(b"\x00\x00" * n_samples)


def mp3_to_wav(mp3_path: Path, wav_path: Path) -> float:
    """Convert MP3 to 48kHz mono PCM WAV and return exact duration in seconds."""
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(mp3_path),
            "-ac",
            "1",
            "-ar",
            str(SAMPLE_RATE),
            "-c:a",
            "pcm_s16le",
            str(wav_path),
        ],
        check=True,
    )
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(wav_path),
        ],
        text=True,
    ).strip()
    return float(out)


async def synth_scene_tts(
    text: str,
    voice: str,
    rate: str,
    pitch: str,
    mp3_path: Path,
    max_attempts: int = 4,
) -> list[dict[str, Any]]:
    """Synthesize a single scene with Edge-TTS WordBoundary events and retry/backoff."""
    last_err: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            comm = edge_tts.Communicate(
                text=text,
                voice=voice,
                rate=rate,
                pitch=pitch,
                boundary="WordBoundary",
            )
            words: list[dict[str, Any]] = []
            audio_chunks = bytearray()
            async for chunk in comm.stream():
                ctype = chunk.get("type")
                if ctype == "audio":
                    audio_chunks.extend(chunk["data"])
                elif ctype == "WordBoundary":
                    start = chunk["offset"] / 10_000_000.0
                    dur = chunk["duration"] / 10_000_000.0
                    words.append(
                        {
                            "text": chunk["text"],
                            "start": round(start, 4),
                            "end": round(start + dur, 4),
                            "duration": round(dur, 4),
                        }
                    )
            if not audio_chunks:
                raise RuntimeError(f"Edge-TTS returned empty audio for: {text[:50]}")
            mp3_path.write_bytes(audio_chunks)
            return words
        except Exception as exc:
            last_err = exc
            if attempt < max_attempts:
                wait_s = 2.0 * attempt
                print(
                    f"[audio] Retry {attempt}/{max_attempts} for {mp3_path.name} "
                    f"after error: {exc} (wait {wait_s:.1f}s)",
                    flush=True,
                )
                await asyncio.sleep(wait_s)
    raise RuntimeError(f"Failed TTS for {mp3_path.name} after {max_attempts} attempts: {last_err}")


def generate_vo_and_timeline(
    spec: dict[str, Any],
    out_dir: Path,
    voice: str,
    rate: str,
    pitch: str,
    include_tick: bool,
    force_regen: bool,
) -> dict[str, Any]:
    """Generate per-scene VO, merge normalized WAV, and build synced timeline JSON."""
    audio_dir = out_dir / "audio"
    segs_dir = audio_dir / "segments"
    segs_dir.mkdir(parents=True, exist_ok=True)

    ep_id = spec["episode_id"]
    final_wav = audio_dir / f"{ep_id}_portrait_vo.wav"
    words_json_path = audio_dir / f"{ep_id}_words.json"

    if not force_regen and final_wav.exists() and words_json_path.exists():
        meta = json.loads(words_json_path.read_text(encoding="utf-8"))
        if meta.get("voice") == voice and meta.get("rate") == rate:
            print(f"[audio] Reusing cached VO & timestamps: {final_wav}")
            return meta

    stage_gap = float(spec.get("pacing", {}).get("stage_gap_sec", 0.4))
    think_pause = float(spec.get("pacing", {}).get("think_pause_sec", 4.0))
    lead_in_sec = 0.25
    tail_out_sec = 1.25

    concat_parts: list[Path] = []
    lead_wav = segs_dir / "lead_in.wav"
    write_silence_wav(lead_wav, lead_in_sec)
    concat_parts.append(lead_wav)

    cursor = lead_in_sec
    scene_timelines: list[dict[str, Any]] = []
    all_words: list[dict[str, Any]] = []
    total_word_count = 0
    total_speech_sec = 0.0

    for idx, scene in enumerate(spec["scenes"]):
        sid = scene["id"]
        vo_text = scene["vo_text"].strip()
        mp3_path = segs_dir / f"{sid}.mp3"
        wav_path = segs_dir / f"{sid}.wav"
        seg_words_path = segs_dir / f"{sid}_words.json"

        if not force_regen and mp3_path.exists() and seg_words_path.exists():
            seg_meta = json.loads(seg_words_path.read_text(encoding="utf-8"))
            if seg_meta.get("voice") == voice and seg_meta.get("rate") == rate and seg_meta.get("text") == vo_text:
                print(f"[audio] Reusing cached {sid} ({len(seg_meta['words'])} word marks)", flush=True)
                rel_words = seg_meta["words"]
            else:
                rel_words = None
        else:
            rel_words = None

        if rel_words is None:
            print(f"[audio] Synthesizing {sid} ({len(vo_text.split())} words) with {voice} @ {rate}...", flush=True)
            rel_words = asyncio.run(synth_scene_tts(vo_text, voice, rate, pitch, mp3_path))
            seg_words_path.write_text(
                json.dumps({"voice": voice, "rate": rate, "text": vo_text, "words": rel_words}, ensure_ascii=False),
                encoding="utf-8",
            )
            time.sleep(1.0)

        wav_dur = mp3_to_wav(mp3_path, wav_path)

        # Tighten trailing silence slightly if Edge-TTS adds extra padding at end of utterance
        speech_start = cursor
        speech_end = cursor + wav_dur
        total_word_count += len(vo_text.split())
        if rel_words:
            utter_span = rel_words[-1]["end"] - rel_words[0]["start"]
            total_speech_sec += max(0.01, utter_span)
        else:
            total_speech_sec += wav_dur

        abs_words = []
        for w in rel_words:
            item = {
                "scene_id": sid,
                "text": w["text"],
                "start": round(cursor + w["start"], 4),
                "end": round(cursor + w["end"], 4),
                "duration": w["duration"],
            }
            abs_words.append(item)
            all_words.append(item)

        concat_parts.append(wav_path)
        scene_start = 0.0 if idx == 0 else cursor - (stage_gap * 0.5)
        cursor += wav_dur

        countdown_start = None
        countdown_end = None
        countdown_sec = scene.get("analysis_panel", {}).get("countdown_sec")
        if countdown_sec:
            cd_dur = float(countdown_sec) if countdown_sec else think_pause
            cd_gap = segs_dir / f"{sid}_pre_cd.wav"
            write_silence_wav(cd_gap, 0.25)
            concat_parts.append(cd_gap)
            cursor += 0.25

            countdown_start = cursor
            cd_wav = segs_dir / f"{sid}_countdown.wav"
            if include_tick:
                generate_soft_tick_wav(cd_wav, cd_dur, int(round(cd_dur)))
            else:
                write_silence_wav(cd_wav, cd_dur)
            concat_parts.append(cd_wav)
            cursor += cd_dur
            countdown_end = cursor

        is_last = idx == len(spec["scenes"]) - 1
        if not is_last:
            gap_wav = segs_dir / f"{sid}_gap.wav"
            write_silence_wav(gap_wav, stage_gap)
            concat_parts.append(gap_wav)
            scene_end = cursor + (stage_gap * 0.5)
            cursor += stage_gap
        else:
            tail_wav = segs_dir / "tail_out.wav"
            write_silence_wav(tail_wav, tail_out_sec)
            concat_parts.append(tail_wav)
            cursor += tail_out_sec
            scene_end = cursor

        # Compute exact trigger timestamps for visual events
        triggers: dict[str, Any] = {"highlights": {}, "options": {}, "s5_events": {}}
        bstate = scene.get("board_state", {})
        hls = bstate.get("stem_highlights", [])
        for h_idx, h in enumerate(hls):
            tw = h.get("trigger_word")
            if tw:
                ratio = 0.22 + 0.38 * (h_idx / max(1, len(hls)))
                triggers["highlights"][h["phrase"]] = round(
                    find_trigger_offset(abs_words, tw, ratio, speech_start, speech_end), 4
                )
            else:
                triggers["highlights"][h["phrase"]] = round(scene_start, 4)

        opt_states = bstate.get("option_states", {})
        scan_order = bstate.get("scan_order", ["A", "B", "C", "D", "E"])
        for o_idx, key in enumerate(scan_order):
            st = opt_states.get(key)
            if not st:
                continue
            tw = st.get("trigger_word")
            if tw:
                ratio = 0.22 + 0.72 * (o_idx / max(1, len(scan_order)))
                t_val = find_trigger_offset(abs_words, tw, ratio, speech_start, speech_end)
                triggers["options"][key] = round(t_val, 4)

        if scene["type"] == "stage3_duel_finalists":
            win_opt_k = next((k for k, v in opt_states.items() if v.get("status") == "focus_win"), "A")
            lose_opt_k = next(
                (k for k, v in opt_states.items() if v.get("status") in ("focus_runner_up", "focus_near_miss")),
                "B",
            )
            win_tw = opt_states.get(win_opt_k, {}).get("trigger_word") or f"Opsi {win_opt_k}"
            lose_tw = opt_states.get(lose_opt_k, {}).get("trigger_word") or "Lihat"
            def first_alias_offset(aliases: list[str], fb: float) -> float:
                fallback_val = speech_start + (speech_end - speech_start) * fb
                for al in aliases:
                    cand = find_trigger_offset(abs_words, al, fb, speech_start, speech_end)
                    if abs(cand - fallback_val) > 1e-4:
                        return cand
                return fallback_val

            triggers["s5_events"]["node"] = round(
                first_alias_offset(["Bedanya", "Beda", "Perbedaan"], 0.14), 4
            )
            triggers["s5_events"]["branch"] = round(
                first_alias_offset(["kata kunci", "bukti di soal", "frasa kunci"], 0.36), 4
            )
            triggers["s5_events"]["trap"] = round(
                find_trigger_offset(abs_words, lose_tw, 0.56, speech_start, speech_end), 4
            )
            triggers["s5_events"]["winner"] = round(
                find_trigger_offset(abs_words, win_tw, 0.78, speech_start, speech_end), 4
            )

        scene_timelines.append(
            {
                "id": sid,
                "type": scene["type"],
                "start_sec": round(scene_start, 4),
                "end_sec": round(scene_end, 4),
                "speech_start_sec": round(speech_start, 4),
                "speech_end_sec": round(speech_end, 4),
                "countdown_start_sec": round(countdown_start, 4) if countdown_start is not None else None,
                "countdown_end_sec": round(countdown_end, 4) if countdown_end is not None else None,
                "triggers": triggers,
                "word_count": len(vo_text.split()),
            }
        )

    # Ensure last scene spans exact total duration
    total_duration = round(cursor, 4)
    scene_timelines[-1]["end_sec"] = total_duration

    concat_list = segs_dir / "concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{p.resolve()}'" for p in concat_parts) + "\n",
        encoding="utf-8",
    )

    raw_wav = segs_dir / "raw_merged.wav"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(raw_wav),
        ],
        check=True,
    )

    # Normalize loudness to -16 LUFS (optimal for TikTok / Shorts / Reels)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(raw_wav),
            "-af",
            "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-ac",
            "2",
            "-ar",
            str(SAMPLE_RATE),
            "-c:a",
            "pcm_s16le",
            str(final_wav),
        ],
        check=True,
    )

    effective_wpm = round((total_word_count / max(0.1, total_speech_sec)) * 60.0, 1)
    timeline = {
        "episode_id": ep_id,
        "voice": voice,
        "rate": rate,
        "pitch": pitch,
        "include_tick": include_tick,
        "total_duration_sec": total_duration,
        "total_words": total_word_count,
        "effective_wpm": effective_wpm,
        "audio_file": str(final_wav),
        "scenes": scene_timelines,
        "words": all_words,
    }
    words_json_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"[audio] Done: {final_wav.name} | duration={total_duration:.2f}s | "
        f"words={total_word_count} | effective_wpm={effective_wpm}"
    )
    return timeline


def annotate_stem_html(stem: str, phrases: list[str]) -> str:
    """Wrap exact highlight phrases in spans with unique IDs."""
    # Sort longest first to avoid nested collisions
    tokens: list[tuple[int, int, str]] = []
    for p in phrases:
        if not p:
            continue
        start = stem.find(p)
        if start >= 0:
            end = start + len(p)
            overlaps = any(not (end <= s or start >= e) for s, e, _ in tokens)
            if not overlaps:
                tokens.append((start, end, p))
    tokens.sort(key=lambda x: x[0])

    parts: list[str] = []
    pos = 0
    for s, e, p in tokens:
        if s > pos:
            parts.append(html.escape(stem[pos:s]))
        parts.append(
            f'<span class="hl-phrase" data-phrase="{html.escape(p, quote=True)}">'
            f"{html.escape(stem[s:e])}</span>"
        )
        pos = e
    if pos < len(stem):
        parts.append(html.escape(stem[pos:]))
    return "".join(parts)


def build_font_faces(fonts_dir: Path) -> str:
    css_parts = []
    for weight in (400, 500, 600, 700, 800):
        fpath = fonts_dir / f"PlusJakartaSans-{weight}.ttf"
        if fpath.exists():
            uri = fpath.resolve().as_uri()
            css_parts.append(
                f"""@font-face {{
  font-family: 'Plus Jakarta Sans';
  font-style: normal;
  font-weight: {weight};
  src: url('{uri}') format('truetype');
}}"""
            )
    return "\n".join(css_parts)


def build_html(spec: dict[str, Any], timeline: dict[str, Any], fonts_dir: Path) -> str:
    """Generate self-contained deterministic HTML Study-Board controlled by window.setTime(t)."""
    theme = spec["theme"]
    branding = spec.get("branding", {})
    wm_text = branding.get("watermark_text", "")
    wm_opacity = branding.get("watermark_opacity", 0.78)
    brand_sky = theme.get("brand_sky", theme["accent_context"])
    brand_sun = theme.get("brand_sun", theme["highlight_soft"])
    typo = spec["typography_portrait_px"]
    fmt = spec["format"]
    safe = fmt["safe_zones_px"]
    zones_pct = fmt.get("zones_pct", {"persistent_board_top": [8.0, 50.5], "analysis_panel_bottom": [52.0, 84.5]})
    board_top_px = int(round(fmt["height"] * zones_pct["persistent_board_top"][0] / 100))
    board_bot_px = int(round(fmt["height"] * zones_pct["persistent_board_top"][1] / 100))
    board_h_px = board_bot_px - board_top_px
    analysis_top_px = int(round(fmt["height"] * zones_pct["analysis_panel_bottom"][0] / 100))
    analysis_bot_px = int(round(fmt["height"] * zones_pct["analysis_panel_bottom"][1] / 100))
    analysis_h_px = analysis_bot_px - analysis_top_px
    board_w_px = fmt["width"] - safe["left_padding"] - safe["right_padding_board"]
    inner_right_safe = int(safe.get("inner_right_safe_px", 56))
    analysis_w_px = board_w_px if fmt.get("equal_card_width") else (fmt["width"] - safe["left_padding"] - safe["right_padding_lower_panel"])
    board = spec["persistent_board"]
    scenes = spec["scenes"]

    # Collect all unique stem highlight phrases across scenes
    all_phrases: list[str] = []
    for sc in scenes:
        for h in sc.get("board_state", {}).get("stem_highlights", []):
            p = h.get("phrase", "")
            if p and p not in all_phrases:
                all_phrases.append(p)

    stem_html = annotate_stem_html(board["stem"], all_phrases)

    options_html_parts = []
    for opt in board["options"]:
        k = html.escape(opt["key"])
        txt = html.escape(opt["text"])
        options_html_parts.append(
            f"""<div class="option-card" id="opt-{k}" data-status="neutral">
  <div class="opt-key" id="opt-key-{k}">{k}</div>
  <div class="opt-body">
    <div class="opt-text" id="opt-text-{k}">{txt}</div>
  </div>
  <div class="opt-tag" id="opt-tag-{k}"></div>
</div>"""
        )
    options_html = "\n".join(options_html_parts)

    # Build lower analysis panels per scene
    panel_parts = []
    scene_by_id = {s["id"]: s for s in scenes}

    # S1 Panel
    s1 = scene_by_id["S1"]["analysis_panel"]
    panel_parts.append(
        f"""<div class="analysis-panel" id="panel-S1">
  <div class="panel-header-row">
    <div class="stage-pill">Persiapan</div>
    <div class="panel-heading">{html.escape(s1['heading'])}</div>
  </div>
  <div class="panel-lead">{html.escape(s1['body'])}</div>
  <div class="roadmap-grid">
    <div class="roadmap-step"><span class="rm-num">1</span><span class="rm-lbl">Kompas</span></div>
    <div class="rm-arrow">→</div>
    <div class="roadmap-step"><span class="rm-num">2</span><span class="rm-lbl">Sapu A–E</span></div>
    <div class="rm-arrow">→</div>
    <div class="roadmap-step"><span class="rm-num">3</span><span class="rm-lbl">Adu Finalis</span></div>
    <div class="rm-arrow">→</div>
    <div class="roadmap-step"><span class="rm-num">4</span><span class="rm-lbl">Pola</span></div>
  </div>
</div>"""
    )

    # S2 Panel
    s2 = scene_by_id["S2"]["analysis_panel"]
    cd_total = int(s2.get("countdown_sec", 4))
    panel_parts.append(
        f"""<div class="analysis-panel" id="panel-S2">
  <div class="panel-header-row">
    <div class="stage-pill">Pilih</div>
    <div class="panel-heading">{html.escape(s2['heading'])}</div>
  </div>
  <div class="panel-lead">{html.escape(s2['body'])}</div>
  <div class="countdown-card" id="cd-card">
    <div class="cd-top-row">
      <span class="cd-label">Kunci pilihanmu di kepala</span>
      <span class="cd-num" id="cd-num">{cd_total}</span>
    </div>
    <div class="cd-track">
      <div class="cd-fill" id="cd-fill"></div>
    </div>
    <div class="cd-ticks">
      <span>{cd_total}s</span><span>{max(1, cd_total-1)}s</span><span>{max(1, cd_total-2)}s</span><span>1s</span><span>Mulai</span>
    </div>
  </div>
</div>"""
    )

    # S3 Panel
    s3 = scene_by_id["S3"]["analysis_panel"]
    sig_rows = []
    for sig in s3.get("question_signals", []):
        sig_rows.append(
            f"""<div class="signal-item">
  <span class="sig-label">{html.escape(sig['label'])}</span>
  <span class="sig-value">{html.escape(sig['value'])}</span>
</div>"""
        )
    panel_parts.append(
        f"""<div class="analysis-panel" id="panel-S3">
  <div class="panel-heading">{html.escape(s3['heading'])}</div>
  <div class="compass-box">
    <div class="box-kicker">Lapis 1 • Kompas tetap sub tema</div>
    <div class="compass-text">{html.escape(s3['theme_compass'])}</div>
  </div>
  <div class="signals-box">
    <div class="box-kicker">Lapis 2 • Sinyal soal ini</div>
    {''.join(sig_rows)}
  </div>
  <div class="target-strip">{html.escape(s3['action_target'])}</div>
</div>"""
    )

    # S4 Panel
    s4 = scene_by_id["S4"]["analysis_panel"]
    triage_rows = []
    for row in s4.get("triage_log", []):
        k = html.escape(row["key"])
        dec = html.escape(row["decision"])
        cls = "dec-keep" if row["decision"] == "SIMPAN" else "dec-cut"
        triage_rows.append(
            f"""<div class="triage-row" id="triage-{k}">
  <span class="tr-key">{k}</span>
  <span class="tr-badge {cls}">{dec}</span>
  <span class="tr-note">{html.escape(row['note'])}</span>
</div>"""
        )
    panel_parts.append(
        f"""<div class="analysis-panel" id="panel-S4">
  <div class="panel-heading">{html.escape(s4['heading'])}</div>
  <div class="lens-bar">{html.escape(s4['lens'])}</div>
  <div class="triage-list">
    {''.join(triage_rows)}
  </div>
</div>"""
    )

    # S5 Panel (v3.5 keyword-anchored contrast, with fallback for v3.4 specs)
    s5 = scene_by_id["S5"]["analysis_panel"]
    s5_opts = scene_by_id["S5"]["board_state"]["option_states"]
    win_key = next((k for k, v in s5_opts.items() if v["status"] == "focus_win"), "A")
    lose_key = next(
        (k for k, v in s5_opts.items() if v["status"] in ("focus_runner_up", "focus_near_miss")),
        "B",
    )
    s5_badge = s5.get("focus_badge") or s5.get("node_code", "")
    s5_contrast = s5.get("option_contrast") or s5.get("question", "")
    s5_anchor = s5.get("stem_keyword_anchor") or s5.get("selected_branch", "")
    panel_parts.append(
        f"""<div class="analysis-panel" id="panel-S5">
  <div class="panel-heading">{html.escape(s5['heading'])}</div>
  <div class="node-card" id="s5-node">
    <div class="node-kicker">{html.escape(s5_badge)}</div>
    <div class="node-question">{html.escape(s5_contrast)}</div>
    <div class="branch-row" id="s5-branch">
      <div class="branch-chip branch-win">{html.escape(s5_anchor)}</div>
    </div>
  </div>
  <div class="duel-grid">
    <div class="duel-card duel-trap" id="s5-trap">
      <div class="duel-kicker">Validasi pengecoh • Opsi {html.escape(lose_key)}</div>
      <div class="duel-text">{html.escape(s5['trap_validation'])}</div>
    </div>
    <div class="duel-card duel-win" id="s5-win">
      <div class="duel-kicker">Pembeda pemenang • Opsi {html.escape(win_key)}</div>
      <div class="duel-text">{html.escape(s5['winner_diff'])}</div>
    </div>
  </div>
</div>"""
    )

    # S6 Panel
    s6 = scene_by_id["S6"]["analysis_panel"]
    panel_parts.append(
        f"""<div class="analysis-panel" id="panel-S6">
  <div class="panel-heading">{html.escape(s6['heading'])}</div>
  <div class="winner-banner">
    <div class="winner-label">{html.escape(s6['winner'])}</div>
    <div class="confidence-pill">{html.escape(s6['confidence_badge'])}</div>
  </div>
  <div class="mnemonic-box">
    <div class="box-kicker">Pola yang bisa diingat</div>
    <div class="mnemonic-text">“{html.escape(s6['mnemonic'])}”</div>
  </div>
  <div class="ref-line">{html.escape(s6['primary_ref'])}</div>
</div>"""
    )

    panels_html = "\n".join(panel_parts)
    font_faces = build_font_faces(fonts_dir)

    # Embed combined spec + timeline JSON for window.setTime(t)
    app_data = {
        "spec": spec,
        "timeline": timeline,
    }
    app_json = json.dumps(app_data, ensure_ascii=False).replace("</", "<\\/")

    dots_html = "".join(f'<span class="step-dot" id="dot-{i}"></span>' for i in range(len(scenes)))

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8" />
<style>
{font_faces}

* {{
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}}

html, body {{
  width: {fmt['width']}px;
  height: {fmt['height']}px;
  overflow: hidden;
  background: {theme['canvas_bg']};
  color: {theme['ink_primary']};
  font-family: 'Plus Jakarta Sans', 'Liberation Sans', sans-serif;
  -webkit-font-smoothing: antialiased;
  text-rendering: geometricPrecision;
}}

.canvas {{
  position: relative;
  width: {fmt['width']}px;
  height: {fmt['height']}px;
  background: {theme['canvas_bg']};
}}

/* Subtle progress line inside top safe zone boundary */
.progress-track {{
  position: absolute;
  top: {safe['top_margin'] - 16}px;
  left: {safe['left_padding']}px;
  width: {fmt['width'] - safe['left_padding'] - safe['right_padding_board']}px;
  height: 5px;
  background: {theme['border_subtle']};
  border-radius: 99px;
  overflow: hidden;
}}
.progress-fill {{
  height: 100%;
  width: 0%;
  background: {brand_sky};
  opacity: 0.92;
  border-radius: 99px;
}}

/* ZONA ATAS: Persistent Study-Board */
.board-zone {{
  position: absolute;
  top: {board_top_px}px;
  left: {safe['left_padding']}px;
  width: {board_w_px}px;
  height: {board_h_px}px;
}}

.board-card {{
  --stem-fs: {typo['stem_text']}px;
  --opt-fs: {typo['option_text']}px;
  --stem-pad-top: 18px;
  --stem-pad-bot: 16px;
  --opt-gap: 11px;
  --opt-pad-y: 12px;
  --opt-min-h: 76px;
  --tag-fs: 16.5px;
  --key-sz: 36px;
  width: 100%;
  height: 100%;
  background: {theme['surface_card']};
  border: 1.5px solid {theme['border_subtle']};
  border-radius: 22px;
  padding: 22px 26px 18px 26px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 2px 10px rgba(31, 41, 55, 0.035);
}}

.board-topbar {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-bottom: 14px;
  border-bottom: 1.5px solid {theme['border_subtle']};
  flex-shrink: 0;
}}

.sub-badge {{
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-size: {typo['badge_sub_theme']}px;
  font-weight: 700;
  color: {theme['accent_context']};
  letter-spacing: 0.01em;
}}

.sub-dot {{
  width: 11px;
  height: 11px;
  border-radius: 50%;
  background: {brand_sky};
  box-shadow: 0 0 0 3px {brand_sun};
}}

.topbar-right {{
  display: flex;
  align-items: center;
  gap: 14px;
}}

.watermark-pill {{
  font-size: 19px;
  font-weight: 700;
  color: {theme['accent_context']};
  opacity: {wm_opacity};
  letter-spacing: 0.01em;
}}

.step-dots {{
  display: flex;
  align-items: center;
  gap: 7px;
}}

.step-dot {{
  width: 9px;
  height: 9px;
  border-radius: 99px;
  background: #D8D4CB;
}}

.stem-block {{
  padding: var(--stem-pad-top) 2px var(--stem-pad-bot) 2px;
  font-size: var(--stem-fs);
  font-weight: 600;
  line-height: 1.32;
  color: {theme['ink_primary']};
  letter-spacing: -0.01em;
  flex-shrink: 0;
}}

.hl-phrase {{
  background-image: linear-gradient({theme['highlight_soft']}, {theme['highlight_soft']});
  background-repeat: no-repeat;
  background-size: 0% 88%;
  background-position: 0 78%;
  border-radius: 5px;
  padding: 0 3px;
  margin: 0 -3px;
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;
}}

.options-container {{
  display: flex;
  flex-direction: column;
  gap: var(--opt-gap);
  margin-top: 4px;
  flex: 1;
  justify-content: flex-start;
  opacity: 0;
}}

.option-card {{
  position: relative;
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: var(--opt-pad-y) 14px;
  border-radius: 14px;
  border: 1.5px solid {theme['border_subtle']};
  background: #FCFBF8;
  min-height: var(--opt-min-h);
}}

.opt-key {{
  flex-shrink: 0;
  width: var(--key-sz);
  height: var(--key-sz);
  margin-top: 1px;
  border-radius: 10px;
  background: #EDEAE2;
  color: {theme['ink_primary']};
  font-size: 20px;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
}}

.opt-body {{
  flex: 1;
  min-width: 0;
}}

.opt-text {{
  font-size: var(--opt-fs);
  font-weight: 500;
  line-height: 1.26;
  color: {theme['ink_primary']};
  letter-spacing: -0.005em;
}}

.opt-tag {{
  flex-shrink: 0;
  align-self: center;
  display: none;
  font-size: var(--tag-fs);
  font-weight: 700;
  line-height: 1.15;
  padding: 5px 10px;
  border-radius: 8px;
  white-space: nowrap;
  letter-spacing: 0.01em;
}}

/* Option states controlled by JS opacity/color interpolation */
.option-card.has-tag .opt-tag {{
  display: block;
}}

.option-card.st-keep {{
  border: 2px solid {theme['accent_context']};
  background: #F2F6FA;
}}
.option-card.st-keep .opt-key {{
  background: {theme['accent_context']};
  color: #FFFFFF;
}}
.option-card.st-keep .opt-tag {{
  background: #E2EAF2;
  color: {theme['accent_context']};
}}

.option-card.st-dimmed {{
  border: 1.5px solid #E5E2DA;
  background: #F6F4EF;
}}
.option-card.st-dimmed .opt-key,
.option-card.st-dimmed .opt-text {{
  opacity: 0.38;
}}
.option-card.st-dimmed .opt-text {{
  text-decoration: line-through;
  text-decoration-thickness: 2px;
  text-decoration-color: rgba(153, 27, 27, 0.7);
}}
.option-card.st-dimmed .opt-tag {{
  background: #FEECEC;
  color: {theme['accent_dim_tag']};
  border: 1px solid rgba(153, 27, 27, 0.22);
}}

.option-card.st-runner {{
  border: 2px solid {theme['accent_near_miss']};
  background: #FFFBEB;
}}
.option-card.st-runner .opt-key {{
  background: {theme['accent_near_miss']};
  color: #FFFFFF;
}}
.option-card.st-runner .opt-tag {{
  background: #FEF3C7;
  color: #92400E;
  border: 1px solid rgba(217, 119, 6, 0.28);
}}

.option-card.st-win {{
  border: 2.5px solid {theme['accent_win']};
  background: #ECFDF5;
}}
.option-card.st-win .opt-key {{
  background: {theme['accent_win']};
  color: #FFFFFF;
}}
.option-card.st-win .opt-tag {{
  background: #D1FAE5;
  color: #065F46;
  border: 1px solid rgba(5, 150, 105, 0.3);
}}

/* ZONA BAWAH: Analysis Panel (equal width with top board when equal_card_width=true) */
.analysis-zone {{
  position: absolute;
  top: {analysis_top_px}px;
  left: {safe['left_padding']}px;
  width: {analysis_w_px}px;
  height: {analysis_h_px}px;
}}

.analysis-panel {{
  position: absolute;
  inset: 0;
  background: {theme['surface_card']};
  border: 1.5px solid {theme['border_subtle']};
  border-radius: 22px;
  padding: 22px {inner_right_safe}px 22px 26px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  opacity: 0;
  box-shadow: 0 2px 10px rgba(31, 41, 55, 0.035);
}}

.panel-header-row {{
  display: flex;
  align-items: center;
  gap: 12px;
}}

.stage-pill {{
  font-size: 16px;
  font-weight: 800;
  letter-spacing: 0.06em;
  color: {theme['accent_context']};
  background: #E8EEF5;
  padding: 5px 11px;
  border-radius: 8px;
}}

.panel-heading {{
  font-size: {typo['panel_heading']}px;
  font-weight: 800;
  color: {theme['accent_context']};
  letter-spacing: -0.015em;
  line-height: 1.2;
}}

.panel-lead {{
  font-size: {typo['panel_body']}px;
  font-weight: 500;
  color: {theme['ink_primary']};
  line-height: 1.38;
}}

/* S1 roadmap */
.roadmap-grid {{
  margin-top: auto;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #F8F7F4;
  border: 1.5px solid {theme['border_subtle']};
  border-radius: 14px;
  padding: 18px 20px;
}}
.roadmap-step {{
  display: flex;
  align-items: center;
  gap: 9px;
}}
.rm-num {{
  width: 30px;
  height: 30px;
  border-radius: 8px;
  background: {theme['accent_context']};
  color: #FFFFFF;
  font-size: 17px;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
}}
.rm-lbl {{
  font-size: 20px;
  font-weight: 700;
  color: {theme['ink_primary']};
}}
.rm-arrow {{
  font-size: 20px;
  font-weight: 700;
  color: {theme['ink_muted']};
}}

/* S2 countdown */
.countdown-card {{
  margin-top: auto;
  margin-bottom: 10px;
  background: #F8F7F4;
  border: 1.5px solid {theme['border_subtle']};
  border-radius: 16px;
  padding: 20px 22px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}}
.cd-top-row {{
  display: flex;
  align-items: baseline;
  justify-content: space-between;
}}
.cd-label {{
  font-size: 22px;
  font-weight: 600;
  color: {theme['ink_muted']};
}}
.cd-num {{
  font-size: 46px;
  font-weight: 800;
  color: {theme['accent_context']};
  font-variant-numeric: tabular-nums;
  line-height: 1;
}}
.cd-track {{
  width: 100%;
  height: 14px;
  border-radius: 99px;
  background: #E5E2DA;
  overflow: hidden;
}}
.cd-fill {{
  height: 100%;
  width: 100%;
  background: {theme['accent_context']};
  border-radius: 99px;
}}
.cd-ticks {{
  display: flex;
  justify-content: space-between;
  font-size: 16px;
  font-weight: 600;
  color: {theme['ink_muted']};
}}

/* S3 compass */
.box-kicker {{
  font-size: 15px;
  font-weight: 800;
  letter-spacing: 0.06em;
  color: {theme['ink_muted']};
  margin-bottom: 5px;
}}
.compass-box {{
  background: #F2F6FA;
  border-left: 5px solid {theme['accent_context']};
  border-radius: 12px;
  padding: 13px 16px;
}}
.compass-text {{
  font-size: 23px;
  font-weight: 600;
  line-height: 1.32;
  color: {theme['ink_primary']};
}}
.signals-box {{
  background: #F8F7F4;
  border: 1.5px solid {theme['border_subtle']};
  border-radius: 12px;
  padding: 12px 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}}
.signal-item {{
  display: flex;
  align-items: baseline;
  gap: 12px;
  font-size: 22px;
  line-height: 1.3;
}}
.sig-label {{
  flex-shrink: 0;
  width: 132px;
  font-weight: 700;
  color: {theme['accent_context']};
}}
.sig-value {{
  font-weight: 600;
  color: {theme['ink_primary']};
}}
.target-strip {{
  margin-top: auto;
  background: {theme['highlight_soft']};
  border: 1.5px solid #EED991;
  border-radius: 12px;
  padding: 12px 16px;
  font-size: 22px;
  font-weight: 700;
  line-height: 1.3;
  color: {theme['ink_primary']};
}}

/* S4 triage */
.lens-bar {{
  font-size: 19px;
  font-weight: 700;
  color: {theme['accent_context']};
  background: #F2F6FA;
  border-radius: 10px;
  padding: 8px 14px;
}}
.triage-list {{
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 2px;
}}
.triage-row {{
  display: flex;
  align-items: center;
  gap: 12px;
  background: #F8F7F4;
  border: 1px solid {theme['border_subtle']};
  border-radius: 11px;
  padding: 9px 14px;
  opacity: 0.25;
}}
.tr-key {{
  flex-shrink: 0;
  width: 30px;
  height: 30px;
  border-radius: 8px;
  background: #E5E2DA;
  color: {theme['ink_primary']};
  font-size: 18px;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
}}
.tr-badge {{
  flex-shrink: 0;
  width: 92px;
  text-align: center;
  font-size: 16px;
  font-weight: 800;
  padding: 4px 8px;
  border-radius: 7px;
  letter-spacing: 0.03em;
}}
.dec-keep {{
  background: #E2EAF2;
  color: {theme['accent_context']};
}}
.dec-cut {{
  background: #FEECEC;
  color: {theme['accent_dim_tag']};
}}
.tr-note {{
  font-size: 21px;
  font-weight: 600;
  color: {theme['ink_primary']};
  line-height: 1.25;
}}

/* S5 duel */
.node-card {{
  background: #F2F6FA;
  border: 1.5px solid #CED9E6;
  border-radius: 14px;
  padding: 13px 16px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}}
.node-kicker {{
  font-size: 16px;
  font-weight: 800;
  letter-spacing: 0.04em;
  color: {theme['accent_context']};
}}
.node-question {{
  font-size: 24px;
  font-weight: 700;
  color: {theme['ink_primary']};
  line-height: 1.28;
}}
.branch-row {{
  margin-top: 4px;
  opacity: 0;
}}
.branch-chip {{
  display: inline-block;
  font-size: 18.5px;
  font-weight: 800;
  padding: 6px 12px;
  border-radius: 9px;
  line-height: 1.25;
}}
.branch-win {{
  background: #D1FAE5;
  color: #065F46;
  border: 1px solid rgba(5, 150, 105, 0.3);
}}
.duel-grid {{
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-top: auto;
}}
.duel-card {{
  border-radius: 13px;
  padding: 12px 16px;
  opacity: 0.25;
}}
.duel-trap {{
  background: #FFFBEB;
  border-left: 5px solid {theme['accent_near_miss']};
}}
.duel-win {{
  background: #ECFDF5;
  border-left: 5px solid {theme['accent_win']};
}}
.duel-kicker {{
  font-size: 15px;
  font-weight: 800;
  letter-spacing: 0.05em;
  margin-bottom: 3px;
}}
.duel-trap .duel-kicker {{ color: #92400E; }}
.duel-win .duel-kicker {{ color: #065F46; }}
.duel-text {{
  font-size: 21px;
  font-weight: 600;
  line-height: 1.3;
  color: {theme['ink_primary']};
}}

/* S6 summary */
.winner-banner {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #ECFDF5;
  border: 2px solid {theme['accent_win']};
  border-radius: 14px;
  padding: 16px 20px;
}}
.winner-label {{
  font-size: 32px;
  font-weight: 800;
  color: #065F46;
  letter-spacing: -0.01em;
}}
.confidence-pill {{
  font-size: 19px;
  font-weight: 800;
  color: #065F46;
  background: #D1FAE5;
  padding: 7px 14px;
  border-radius: 99px;
  border: 1px solid rgba(5, 150, 105, 0.3);
}}
.mnemonic-box {{
  background: {theme['highlight_soft']};
  border-left: 5px solid {theme['accent_near_miss']};
  border-radius: 14px;
  padding: 18px 20px;
  margin-top: 6px;
}}
.mnemonic-text {{
  font-size: 26px;
  font-weight: 700;
  line-height: 1.34;
  color: {theme['ink_primary']};
}}
.ref-line {{
  margin-top: auto;
  font-size: 19px;
  font-weight: 600;
  color: {theme['ink_muted']};
  padding-top: 10px;
  border-top: 1.5px solid {theme['border_subtle']};
}}
</style>
</head>
<body>
<div class="canvas">
  <div class="progress-track"><div class="progress-fill" id="progress-fill"></div></div>

  <!-- ZONA ATAS (9% - 57%) -->
  <div class="board-zone">
    <div class="board-card">
      <div class="board-topbar">
        <div class="sub-badge">
          <span class="sub-dot"></span>
          <span>{html.escape(board['sub_theme_badge'])}</span>
        </div>
        <div class="topbar-right">
          {f'<div class="watermark-pill">{html.escape(wm_text)}</div>' if wm_text else ''}
          <div class="step-dots">{dots_html}</div>
        </div>
      </div>
      <div class="stem-block">{stem_html}</div>
      <div class="options-container" id="options-container">
        {options_html}
      </div>
    </div>
  </div>

  <!-- ZONA BAWAH (58% - 83%) -->
  <div class="analysis-zone">
    {panels_html}
  </div>
</div>

<script>
const APP = {app_json};
const SPEC = APP.spec;
const TL = APP.timeline;
const TRANS = SPEC.motion_policy.transition_duration_sec || 0.3;
const TOTAL_DUR = TL.total_duration_sec;

const SCENES = SPEC.scenes.map((sc, i) => ({{
  spec: sc,
  tl: TL.scenes[i],
  idx: i,
}}));

function clamp(v, lo = 0, hi = 1) {{
  return Math.max(lo, Math.min(hi, v));
}}

function easeOut(u) {{
  const x = clamp(u);
  return 1 - Math.pow(1 - x, 3);
}}

function activeSceneAt(t) {{
  for (let i = SCENES.length - 1; i >= 0; i--) {{
    if (t >= SCENES[i].tl.start_sec) return SCENES[i];
  }}
  return SCENES[0];
}}

function setOptionVisual(key, stObj) {{
  const card = document.getElementById('opt-' + key);
  const tagEl = document.getElementById('opt-tag-' + key);
  if (!card || !tagEl) return;

  card.classList.remove('st-keep', 'st-dimmed', 'st-runner', 'st-win', 'has-tag');
  const status = (stObj && stObj.status) || 'neutral';
  const tag = (stObj && stObj.tag) || '';

  if (status === 'keep_candidate') card.classList.add('st-keep');
  else if (status === 'dimmed') card.classList.add('st-dimmed');
  else if (status === 'focus_runner_up' || status === 'focus_near_miss') card.classList.add('st-runner');
  else if (status === 'focus_win') card.classList.add('st-win');

  if (tag) {{
    tagEl.textContent = tag;
    card.classList.add('has-tag');
  }} else {{
    tagEl.textContent = '';
  }}
}}

function setTime(t) {{
  t = clamp(t, 0, TOTAL_DUR);

  // Progress bar
  const pfill = document.getElementById('progress-fill');
  pfill.style.width = ((t / TOTAL_DUR) * 100).toFixed(3) + '%';

  const cur = activeSceneAt(t);
  const prev = cur.idx > 0 ? SCENES[cur.idx - 1] : null;
  const elapsed = t - cur.tl.start_sec;
  const fadeIn = cur.idx === 0 ? 1 : easeOut(elapsed / TRANS);

  // Step dots
  SCENES.forEach((s, i) => {{
    const d = document.getElementById('dot-' + i);
    if (!d) return;
    if (i === cur.idx) {{
      d.style.background = SPEC.theme.accent_context;
      d.style.width = '24px';
    }} else if (i < cur.idx) {{
      d.style.background = '#94A3B8';
      d.style.width = '9px';
    }} else {{
      d.style.background = '#D8D4CB';
      d.style.width = '9px';
    }}
  }});

  // Options container visibility (appears at S2 and stays visible through S6)
  const optsWrap = document.getElementById('options-container');
  const s2Start = SCENES[1].tl.start_sec;
  if (t < s2Start) {{
    optsWrap.style.opacity = '0';
  }} else {{
    optsWrap.style.opacity = easeOut((t - s2Start) / TRANS).toFixed(3);
  }}

  // Stem soft highlights
  const hlMap = cur.tl.triggers.highlights || {{}};
  const curPhrases = new Set((cur.spec.board_state.stem_highlights || []).map(h => h.phrase));
  document.querySelectorAll('.hl-phrase').forEach(el => {{
    const phrase = el.getAttribute('data-phrase');
    if (!curPhrases.has(phrase)) {{
      // Smoothly clear highlight when moving out of S5 to S6
      if (prev && (prev.spec.board_state.stem_highlights || []).some(h => h.phrase === phrase)) {{
        const out = 1 - easeOut(elapsed / TRANS);
        el.style.backgroundSize = (out * 100).toFixed(2) + '% 88%';
      }} else {{
        el.style.backgroundSize = '0% 88%';
      }}
      return;
    }}
    const trig = hlMap[phrase];
    const alreadyOn = prev && (prev.spec.board_state.stem_highlights || []).some(h => h.phrase === phrase);
    if (alreadyOn) {{
      el.style.backgroundSize = '100% 88%';
    }} else if (typeof trig === 'number') {{
      const p = easeOut((t - trig) / TRANS);
      el.style.backgroundSize = (p * 100).toFixed(2) + '% 88%';
    }} else {{
      el.style.backgroundSize = '100% 88%';
    }}
  }});

  // Option states per scene
  const curStates = cur.spec.board_state.option_states || {{}};
  const prevStates = prev ? (prev.spec.board_state.option_states || {{}}) : {{}};
  const optTriggers = cur.tl.triggers.options || {{}};

  ['A', 'B', 'C', 'D', 'E'].forEach(k => {{
    const sid = cur.spec.id;
    let st = curStates[k] || {{ status: 'neutral' }};
    if (sid === 'S4') {{
      const trig = optTriggers[k];
      if (typeof trig === 'number' && t < trig) {{
        st = {{ status: 'neutral' }};
      }}
      // Update triage log row opacity inside S4 panel
      const row = document.getElementById('triage-' + k);
      if (row) {{
        if (typeof trig === 'number') {{
          const rFade = easeOut((t - trig) / TRANS);
          row.style.opacity = (0.24 + 0.76 * rFade).toFixed(3);
          row.style.borderColor = t >= trig ? SPEC.theme.border_subtle : '#EAE7E0';
        }} else {{
          row.style.opacity = '1';
        }}
      }}
    }} else if (sid === 'S5') {{
      const ev = cur.tl.triggers.s5_events || {{}};
      if (st.status === 'focus_runner_up' || st.status === 'focus_near_miss') {{
        const trig = optTriggers[k] ?? ev.trap;
        if (typeof trig === 'number' && t < trig) {{
          st = prevStates[k] || {{ status: 'keep_candidate' }};
        }}
      }} else if (st.status === 'focus_win') {{
        const trig = optTriggers[k] ?? ev.winner;
        if (typeof trig === 'number' && t < trig) {{
          st = prevStates[k] || {{ status: 'keep_candidate' }};
        }}
      }}
    }}
    setOptionVisual(k, st);
  }});

  // S5 inner progressive reveal
  if (cur.spec.id === 'S5') {{
    const ev = cur.tl.triggers.s5_events || {{}};
    const branch = document.getElementById('s5-branch');
    const trap = document.getElementById('s5-trap');
    const win = document.getElementById('s5-win');
    if (branch) branch.style.opacity = easeOut((t - (ev.branch ?? cur.tl.start_sec)) / TRANS).toFixed(3);
    if (trap) trap.style.opacity = (0.22 + 0.78 * easeOut((t - (ev.trap ?? cur.tl.start_sec)) / TRANS)).toFixed(3);
    if (win) win.style.opacity = (0.22 + 0.78 * easeOut((t - (ev.winner ?? cur.tl.start_sec)) / TRANS)).toFixed(3);
  }}

  // S2 countdown bar
  const cdStart = SCENES[1].tl.countdown_start_sec;
  const cdEnd = SCENES[1].tl.countdown_end_sec;
  const cdFill = document.getElementById('cd-fill');
  const cdNum = document.getElementById('cd-num');
  if (cdFill && cdNum && cdStart != null && cdEnd != null) {{
    const cdTotal = cdEnd - cdStart;
    if (t < cdStart) {{
      cdFill.style.width = '100%';
      cdNum.textContent = Math.round(cdTotal) + 's';
    }} else if (t >= cdEnd) {{
      cdFill.style.width = '0%';
      cdNum.textContent = '0s';
    }} else {{
      const rem = cdEnd - t;
      cdFill.style.width = ((rem / cdTotal) * 100).toFixed(2) + '%';
      cdNum.textContent = Math.ceil(rem) + 's';
    }}
  }}

  // Crossfade lower panels
  SCENES.forEach(s => {{
    const el = document.getElementById('panel-' + s.spec.id);
    if (!el) return;
    if (s.idx === cur.idx) {{
      el.style.opacity = fadeIn.toFixed(3);
      el.style.zIndex = '2';
    }} else if (prev && s.idx === prev.idx && fadeIn < 1) {{
      el.style.opacity = (1 - fadeIn).toFixed(3);
      el.style.zIndex = '1';
    }} else {{
      el.style.opacity = '0';
      el.style.zIndex = '0';
    }}
  }});
}}

function autoFitBoard() {{
  const board = document.querySelector('.board-card');
  if (!board) return;
  const s4 = SCENES.find(s => s.spec.id === 'S4') || SCENES[SCENES.length - 1];
  const probeTime = Math.max(s4.tl.start_sec, s4.tl.end_sec - 0.1);
  setTime(probeTime);
  const presets = [
    {{ stem: {typo['stem_text']}, opt: {typo['option_text']}, gap: 11, padY: 12, minH: 76, spT: 18, spB: 16, tag: 16.5, key: 36 }},
    {{ stem: 26, opt: 22, gap: 9, padY: 10, minH: 64, spT: 14, spB: 12, tag: 15.5, key: 34 }},
    {{ stem: 25, opt: 21, gap: 8, padY: 9, minH: 58, spT: 12, spB: 10, tag: 15, key: 32 }},
    {{ stem: 24, opt: 20, gap: 7, padY: 8, minH: 52, spT: 10, spB: 9, tag: 14.5, key: 30 }},
    {{ stem: 23, opt: 19, gap: 6, padY: 7, minH: 48, spT: 9, spB: 8, tag: 14, key: 28 }},
    {{ stem: 22, opt: 18, gap: 5, padY: 6, minH: 44, spT: 8, spB: 7, tag: 13.5, key: 28 }},
  ];
  for (const p of presets) {{
    board.style.setProperty('--stem-fs', p.stem + 'px');
    board.style.setProperty('--opt-fs', p.opt + 'px');
    board.style.setProperty('--opt-gap', p.gap + 'px');
    board.style.setProperty('--opt-pad-y', p.padY + 'px');
    board.style.setProperty('--opt-min-h', p.minH + 'px');
    board.style.setProperty('--stem-pad-top', p.spT + 'px');
    board.style.setProperty('--stem-pad-bot', p.spB + 'px');
    board.style.setProperty('--tag-fs', p.tag + 'px');
    board.style.setProperty('--key-sz', p.key + 'px');
    if (board.scrollHeight <= board.clientHeight + 1) break;
  }}
  setTime(0);
}}

window.setTime = setTime;
window.autoFitBoard = autoFitBoard;
setTime(0);
</script>
</body>
</html>
"""


def collect_active_windows(timeline: dict[str, Any], trans_sec: float) -> list[tuple[float, float]]:
    """Return sorted merged time intervals where visuals are changing."""
    pad = trans_sec + 0.08
    wins: list[tuple[float, float]] = []
    for i, sc in enumerate(timeline["scenes"]):
        # Scene crossfade window
        if i > 0:
            wins.append((sc["start_sec"], sc["start_sec"] + pad))
        # Countdown continuous animation window
        if sc.get("countdown_start_sec") is not None and sc.get("countdown_end_sec") is not None:
            wins.append((sc["countdown_start_sec"] - 0.05, sc["countdown_end_sec"] + 0.1))
        # Highlight & option trigger windows
        tr = sc.get("triggers", {})
        for t in tr.get("highlights", {}).values():
            wins.append((float(t), float(t) + pad))
        for t in tr.get("options", {}).values():
            wins.append((float(t), float(t) + pad))
        for t in tr.get("s5_events", {}).values():
            wins.append((float(t), float(t) + pad))
        # Progress bar updates gracefully — sample once every ~0.5s during long static stretches
        step = 0.5
        t_cur = sc["start_sec"]
        while t_cur < sc["end_sec"]:
            wins.append((t_cur, t_cur + 0.001))
            t_cur += step

    wins.sort()
    merged: list[tuple[float, float]] = []
    for s, e in wins:
        if not merged or s > merged[-1][1]:
            merged.append((s, e))
        else:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
    return merged


def is_active_time(t: float, windows: list[tuple[float, float]]) -> bool:
    for s, e in windows:
        if s <= t <= e:
            return True
        if s > t:
            return False
    return False


def render_mp4_and_qa(
    spec: dict[str, Any],
    timeline: dict[str, Any],
    out_dir: Path,
) -> Path:
    """Render HTML Study-Board frames into H.264 MP4 + extract QA keyframe PNGs."""
    fmt = spec["format"]
    width = int(fmt["width"])
    height = int(fmt["height"])
    fps = int(fmt["fps"])
    total_dur = float(timeline["total_duration_sec"])
    total_frames = int(round(total_dur * fps))
    trans_sec = float(spec.get("motion_policy", {}).get("transition_duration_sec", 0.3))

    fonts_dir = out_dir / "fonts"
    html_path = out_dir / "study_board.html"
    html_path.write_text(build_html(spec, timeline, fonts_dir), encoding="utf-8")

    qa_dir = out_dir / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)

    mp4_path = out_dir / f"{spec['episode_id']}_portrait_9x16.mp4"
    wav_path = Path(timeline["audio_file"])
    windows = collect_active_windows(timeline, trans_sec)

    # Check Playwright Chromium binary in existing cache
    chrome_candidates = [
        Path.home() / ".cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell",
        Path.home() / ".cache/ms-playwright/chromium-1255/chrome-linux64/chrome",
    ]
    executable_path = next((str(p) for p in chrome_candidates if p.exists()), None)

    ffmpeg_cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-f",
        "image2pipe",
        "-vcodec",
        "png",
        "-framerate",
        str(fps),
        "-i",
        "-",
        "-i",
        str(wav_path),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-profile:v",
        "high",
        "-level",
        "4.1",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        str(SAMPLE_RATE),
        "-movflags",
        "+faststart",
        "-shortest",
        str(mp4_path),
    ]

    print(f"[render] Opening Chromium (exec={executable_path or 'default'})...")
    print(f"[render] Total frames={total_frames} ({total_dur:.2f}s @ {fps}fps)")

    captured = 0
    reused = 0
    qa_targets: dict[str, float] = {}
    for sc in timeline["scenes"]:
        sid = sc["id"]
        if sid == "S2" and sc.get("countdown_start_sec") is not None:
            qa_targets[f"{sid}_countdown"] = sc["countdown_start_sec"] + 1.5
        elif sid == "S4":
            opt_trigs = sorted(sc["triggers"].get("options", {}).values())
            if len(opt_trigs) >= 3:
                qa_targets["S4_mid"] = opt_trigs[2] + 0.5
            qa_targets["S4_end"] = sc["end_sec"] - 0.6
        else:
            qa_targets[sid] = (sc["start_sec"] + sc["end_sec"]) * 0.5
    qa_targets["S5_end"] = timeline["scenes"][4]["end_sec"] - 0.6

    with sync_playwright() as p:
        launch_kw: dict[str, Any] = {
            "headless": True,
            "args": [
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu-sandbox",
                "--font-render-hinting=none",
            ],
        }
        if executable_path:
            launch_kw["executable_path"] = executable_path
        browser = p.chromium.launch(**launch_kw)
        context = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
        page = context.new_page()
        page.goto(html_path.resolve().as_uri(), wait_until="load")
        page.evaluate("() => document.fonts.ready")
        page.evaluate("() => window.autoFitBoard && window.autoFitBoard()")

        # Verify no text overflow across ALL scenes (S1..S6, including S4/S5 with .opt-tag visible)
        scene_probes = [
            {"id": sc["id"], "t": max(float(sc["start_sec"]), float(sc["end_sec"]) - 0.15)}
            for sc in timeline["scenes"]
        ]
        overflow_report = page.evaluate(
            """(probes) => {
              const out = [];
              for (const pr of probes) {
                window.setTime(pr.t);
                const board = document.querySelector('.board-card');
                if (board && board.scrollHeight > board.clientHeight + 2) {
                  out.push({ scene: pr.id, el: 'board-card', scrollH: board.scrollHeight, clientH: board.clientHeight });
                }
                const panel = document.getElementById('panel-' + pr.id);
                if (panel && panel.scrollHeight > panel.clientHeight + 2) {
                  out.push({ scene: pr.id, el: panel.id, scrollH: panel.scrollHeight, clientH: panel.clientHeight });
                }
              }
              window.setTime(0);
              return out;
            }""",
            scene_probes,
        )
        if overflow_report:
            print(f"[render] WARNING overflow detected: {overflow_report}", file=sys.stderr)
        else:
            print("[render] Layout check: 0 overflows across board & all 6 panels (S1..S6 verified).")

        # Save QA keyframes first (super fast inspection)
        for name, qt in sorted(qa_targets.items(), key=lambda x: x[1]):
            page.evaluate(f"window.setTime({qt:.4f})")
            page.screenshot(path=str(qa_dir / f"{name}.png"), type="png")
        print(f"[render] Saved {len(qa_targets)} QA keyframes to {qa_dir}")

        proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        last_png: bytes | None = None
        try:
            for f in range(total_frames):
                t = f / fps
                if last_png is None or f == total_frames - 1 or is_active_time(t, windows):
                    page.evaluate(f"window.setTime({t:.4f})")
                    last_png = page.screenshot(type="png")
                    captured += 1
                else:
                    reused += 1
                proc.stdin.write(last_png)
                if f > 0 and f % 450 == 0:
                    print(f"[render] Progress {f}/{total_frames} frames ({t:.1f}s) | captured={captured} reused={reused}")
        finally:
            proc.stdin.close()
            rc = proc.wait()
            browser.close()
        if rc != 0:
            raise RuntimeError(f"FFmpeg exited with code {rc}")

    print(f"[render] Complete: {mp4_path} | captured={captured} reused={reused}")
    return mp4_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Render botSKD v3.6 episode spec to MP4.")
    parser.add_argument("spec_path", type=Path, help="Path to episode_spec.json")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory (default: artifacts/videos/<episode_id>)",
    )
    parser.add_argument("--voice", default=None, help="Edge-TTS voice name (default: spec audio.voice_profile)")
    parser.add_argument("--rate", default=None, help="Edge-TTS speaking rate (default: spec audio.voice_profile or +17%)")
    parser.add_argument("--pitch", default=None, help="Edge-TTS pitch (default: spec audio.voice_profile or +0Hz)")
    parser.add_argument("--no-tick", action="store_true", help="Disable soft countdown tick")
    parser.add_argument("--regen-audio", action="store_true", help="Force regenerate TTS audio")
    args = parser.parse_args()

    spec = json.loads(args.spec_path.read_text(encoding="utf-8"))
    vp = spec.get("audio", {}).get("voice_profile", {})
    voice = args.voice or vp.get("edge_tts_voice") or "id-ID-ArdiNeural"
    rate = args.rate or vp.get("edge_tts_rate") or "+17%"
    pitch = args.pitch or vp.get("edge_tts_pitch") or "+0Hz"
    out_dir = args.out_dir or (Path("artifacts/videos") / spec["episode_id"])
    out_dir.mkdir(parents=True, exist_ok=True)

    timeline = generate_vo_and_timeline(
        spec=spec,
        out_dir=out_dir,
        voice=voice,
        rate=rate,
        pitch=pitch,
        include_tick=not args.no_tick,
        force_regen=args.regen_audio,
    )
    mp4 = render_mp4_and_qa(spec, timeline, out_dir)
    print(f"[done] MP4 ready: {mp4}")


if __name__ == "__main__":
    main()
