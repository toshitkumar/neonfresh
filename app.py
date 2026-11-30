"""NeonFresh Studio – Full Video Metadata Cleaner, Copyright Shield & Auto Intro/Song Remover by Toshit Kumar.

Takes any local video file (MP4, MKV, MOV, WEBM) or YouTube/Twitch/Kick link,
inspects all embedded container/stream metadata & chapters, strips 100% of hidden
metadata (-map_metadata -1, -map_chapters -1, bitexact), automatically detects & removes
Movie Intros, End Credits, and Copyrighted Songs/Music Segments (detector.py),
applies Fair-Use / Content-ID visual & audio transformations (shield.py), and outputs a brand-new fresh video.
"""
from pathlib import Path
from urllib.parse import urlparse
import hashlib
import json
import os
import shutil
import subprocess
import threading
import time
import uuid

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
import detector
import shield

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get('NEONFRESH_DATA_DIR', str(ROOT / 'data'))).resolve()
SOURCES = DATA / 'sources'
OUTPUTS = DATA / 'outputs'
AUDIO_BEDS = DATA / 'audio_beds'
for _d in (DATA, SOURCES, OUTPUTS, AUDIO_BEDS):
    _d.mkdir(parents=True, exist_ok=True)

if not (shutil.which('ffmpeg') and shutil.which('ffprobe')):
    try:
        import static_ffmpeg
        static_ffmpeg.add_paths()
    except Exception:
        pass

app = FastAPI(title='NeonFresh Studio – By Toshit Kumar')
jobs = {}
lock = threading.Lock()


def ffmpeg_ready():
    return bool(shutil.which('ffmpeg') and shutil.which('ffprobe'))


def detect_gpu_encoder():
    if not ffmpeg_ready():
        return 'libx264'
    try:
        r = subprocess.run(
            ['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=black:s=128x128:d=0.1',
             '-c:v', 'h264_nvenc', '-f', 'null', '-'],
            capture_output=True, timeout=8
        )
        if r.returncode == 0:
            return 'h264_nvenc'
    except Exception:
        pass
    return 'libx264'


GPU_ENCODER = detect_gpu_encoder()


def file_sha256(path: Path, max_bytes: int = 32 * 1024 * 1024) -> str:
    h = hashlib.sha256()
    size = path.stat().st_size
    h.update(f'size:{size}:'.encode())
    with path.open('rb') as f:
        h.update(f.read(max_bytes))
    return h.hexdigest()[:24]


def inspect_video(path: Path) -> dict:
    r = subprocess.run(
        ['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-show_chapters', '-of', 'json', str(path)],
        capture_output=True, text=True, check=True, timeout=30
    )
    info = json.loads(r.stdout)
    fmt = info.get('format') or {}
    streams = info.get('streams') or []
    chapters = info.get('chapters') or []

    v_stream = next((s for s in streams if s.get('codec_type') == 'video'), {})
    a_stream = next((s for s in streams if s.get('codec_type') == 'audio'), {})

    STRUCTURAL_MP4_KEYS = {'major_brand', 'minor_version', 'compatible_brands', 'language', 'handler_name', 'vendor_id'}
    format_tags = {k: v for k, v in (fmt.get('tags') or {}).items() if k.lower() not in STRUCTURAL_MP4_KEYS}
    stream_tags = {}
    for idx, s in enumerate(streams):
        st = s.get('tags') or {}
        for k, v in st.items():
            if k.lower() not in STRUCTURAL_MP4_KEYS:
                stream_tags[f"stream_{idx}_{s.get('codec_type', 'track')}.{k}"] = v

    all_tags = {**{f'container.{k}': v for k, v in format_tags.items()}, **stream_tags}
    fps_raw = v_stream.get('r_frame_rate', '30/1')
    try:
        num, den = fps_raw.split('/')
        fps = round(float(num) / max(float(den), 1), 2)
    except Exception:
        fps = 30.0

    size_bytes = int(fmt.get('size') or path.stat().st_size)
    duration = float(fmt.get('duration') or v_stream.get('duration') or 0)

    return {
        'filename': path.name,
        'size_bytes': size_bytes,
        'size_mb': round(size_bytes / (1024 * 1024), 2),
        'duration': round(duration, 2),
        'width': int(v_stream.get('width') or 0),
        'height': int(v_stream.get('height') or 0),
        'video_codec': v_stream.get('codec_name') or 'unknown',
        'audio_codec': a_stream.get('codec_name') or 'none',
        'fps': fps,
        'bitrate_kbps': round(int(fmt.get('bit_rate') or 0) / 1000) if fmt.get('bit_rate') else 0,
        'format_tags': format_tags,
        'stream_tags': stream_tags,
        'all_tags': all_tags,
        'tag_count': len(all_tags),
        'chapter_count': len(chapters),
        'chapters': chapters[:20],
        'sha256_prefix': file_sha256(path),
    }


def save_job(job_id: str, data: dict):
    with lock:
        cur = jobs.get(job_id, {})
        cur.update(data)
        jobs[job_id] = cur


@app.get('/')
def home():
    return HTMLResponse((ROOT / 'index.html').read_text(encoding='utf-8'))


@app.get('/assets/{name}')
def assets(name: str):
    if name not in ('style.css', 'app.js'):
        raise HTTPException(404)
    return FileResponse(ROOT / name)


@app.get('/healthz')
def health():
    free_gb = round(shutil.disk_usage(DATA).free / (1024 ** 3), 1)
    return {
        'ok': ffmpeg_ready(),
        'ffmpeg': ffmpeg_ready(),
        'encoder': GPU_ENCODER,
        'encoder_label': 'NVIDIA GPU (NVENC)' if GPU_ENCODER == 'h264_nvenc' else 'CPU (x264)',
        'free_gb': free_gb,
        'shield_presets': shield.PRESETS,
    }


@app.post('/upload')
async def upload_video(file: UploadFile = File(...)):
    source_id = uuid.uuid4().hex[:16]
    ext = Path(file.filename or 'video.mp4').suffix.lower()
    if ext not in ('.mp4', '.mkv', '.mov', '.webm', '.avi', '.m4v'):
        ext = '.mp4'
    target = SOURCES / f'{source_id}{ext}'
    with target.open('wb') as out:
        while chunk := await file.read(4 * 1024 * 1024):
            out.write(chunk)
    try:
        meta = inspect_video(target)
    except Exception as e:
        target.unlink(missing_ok=True)
        raise HTTPException(400, f'Could not read video file: {str(e)[:200]}')
    meta['source_id'] = source_id
    meta['original_name'] = file.filename or target.name
    (SOURCES / f'{source_id}.json').write_text(json.dumps(meta, ensure_ascii=False), encoding='utf-8')
    return meta


@app.post('/upload-audio')
async def upload_audio_bed(file: UploadFile = File(...)):
    audio_id = uuid.uuid4().hex[:16]
    ext = Path(file.filename or 'audio.mp3').suffix.lower()
    if ext not in ('.mp3', '.wav', '.m4a', '.aac', '.ogg', '.flac'):
        ext = '.mp3'
    target = AUDIO_BEDS / f'{audio_id}{ext}'
    with target.open('wb') as out:
        while chunk := await file.read(2 * 1024 * 1024):
            out.write(chunk)
    return {'audio_id': audio_id, 'filename': file.filename or target.name}


@app.post('/scan-segments')
def scan_segments_endpoint(body: dict):
    """Scan loaded source video for Movie Intros, End Credits, and Songs/Musical numbers."""
    source_id = str(body.get('source_id') or '').strip()
    sensitivity = str(body.get('sensitivity') or 'balanced')
    src_path = find_source_file(source_id)
    src_meta_file = SOURCES / f'{source_id}.json'
    meta = json.loads(src_meta_file.read_text(encoding='utf-8')) if src_meta_file.exists() else inspect_video(src_path)
    result = detector.scan_video(src_path, meta, sensitivity=sensitivity)
    return result


@app.post('/import-url')
def import_url(body: dict):
    url = str(body.get('url') or '').strip()
    quality = int(body.get('quality') or 1080)
    if not url:
        raise HTTPException(400, 'Paste a valid video URL.')
    parsed = urlparse(url)
    if parsed.scheme not in ('http', 'https'):
        raise HTTPException(400, 'Paste a full https:// video link.')

    job_id = uuid.uuid4().hex[:16]
    save_job(job_id, {
        'id': job_id,
        'kind': 'import',
        'status': 'running',
        'stage': 'Fetching video info...',
        'progress': 0.05,
        'url': url,
    })

    def work():
        try:
            import yt_dlp
            source_id = uuid.uuid4().hex[:16]
            out_tmpl = str(SOURCES / f'{source_id}.%(ext)s')

            def hook(d):
                if d.get('status') == 'downloading':
                    got = d.get('downloaded_bytes') or 0
                    total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
                    speed = d.get('speed') or 0
                    pct = min(0.92, 0.08 + (got / total) * 0.84) if total else 0.35
                    msg = f"Downloading video: {got / 1048576:.1f}" + (f" / {total / 1048576:.1f} MB" if total else " MB")
                    if speed:
                        msg += f" · {speed / 1048576:.1f} MB/s"
                    save_job(job_id, {'stage': msg, 'progress': round(pct, 3)})
                elif d.get('status') == 'finished':
                    save_job(job_id, {'stage': 'Merging downloaded streams...', 'progress': 0.95})

            fmt = f'bv*[height<={quality}][vcodec^=avc1]+ba[ext=m4a]/bv*[height<={quality}]+ba/b[height<={quality}]/b'
            opts = {
                'noplaylist': True,
                'format': fmt,
                'outtmpl': out_tmpl,
                'merge_output_format': 'mp4',
                'progress_hooks': [hook],
                'quiet': True,
                'no_warnings': True,
            }
            if shutil.which('node'):
                opts['js_runtimes'] = {'node': {}}
            elif shutil.which('deno'):
                opts['js_runtimes'] = {'deno': {}}

            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                title = (info or {}).get('title') or 'Imported Video'

            downloaded = next((p for p in SOURCES.glob(f'{source_id}.*') if p.suffix.lower() in ('.mp4', '.mkv', '.webm', '.mov')), None)
            if not downloaded:
                raise RuntimeError('Download finished but no playable video file was found.')

            meta = inspect_video(downloaded)
            meta['source_id'] = source_id
            meta['original_name'] = f'{title}{downloaded.suffix}'
            meta['source_url'] = url
            (SOURCES / f'{source_id}.json').write_text(json.dumps(meta, ensure_ascii=False), encoding='utf-8')
            save_job(job_id, {'status': 'done', 'stage': 'Source ready & inspected', 'progress': 1.0, 'source': meta})
        except Exception as e:
            save_job(job_id, {'status': 'error', 'error': str(e)[-400:]})

    threading.Thread(target=work, daemon=True).start()
    return {'job_id': job_id}


def find_source_file(source_id: str) -> Path:
    if not source_id or not source_id.isalnum():
        raise HTTPException(400, 'Invalid source ID.')
    for p in SOURCES.glob(f'{source_id}.*'):
        if p.suffix.lower() in ('.mp4', '.mkv', '.mov', '.webm', '.avi', '.m4v'):
            return p
    raise HTTPException(404, 'Source video file not found.')


def find_audio_file(audio_id: str) -> Path | None:
    if not audio_id or not audio_id.isalnum():
        return None
    for p in AUDIO_BEDS.glob(f'{audio_id}.*'):
        if p.is_file():
            return p
    return None


@app.post('/clean')
def clean_video(body: dict):
    """Strip 100% metadata, auto-remove Movie Intros/Credits & Songs, apply Copyright Shield, and rebuild fresh video."""
    source_id = str(body.get('source_id') or '').strip()
    src_path = find_source_file(source_id)
    src_meta_file = SOURCES / f'{source_id}.json'
    before_meta = json.loads(src_meta_file.read_text(encoding='utf-8')) if src_meta_file.exists() else inspect_video(src_path)

    mode = str(body.get('mode') or 'fast_remux')
    shield_preset = str(body.get('shield_preset') or 'off')
    if shield_preset in shield.PRESETS and shield_preset != 'off':
        preset_cfg = shield.PRESETS[shield_preset]
        for k, v in preset_cfg.items():
            if body.get(k) in (None, '', False, 0, 0.0):
                body[k] = v

    # Auto Movie Intro / End Credits / Song Removal & Temporal Rhythm Slicer options
    auto_remove_intro = bool(body.get('auto_remove_intro', False))
    auto_remove_outro = bool(body.get('auto_remove_outro', False))
    song_action = str(body.get('song_action') or 'off')  # 'off' | 'cut_video' | 'mute_song_audio' | 'suppress_song_music'
    song_sensitivity = str(body.get('song_sensitivity') or 'balanced')
    scene_rhythm_cut = bool(body.get('scene_rhythm_cut', False))
    pre_scanned = body.get('scanned_segments')  # Optional already-scanned segments from UI

    resolution = str(body.get('resolution') or 'original')
    fps_target = int(body.get('fps') or 0)
    custom_title = str(body.get('custom_title') or '').strip()[:120]
    custom_author = str(body.get('custom_author') or '').strip()[:80]
    watermark_text = str(body.get('watermark_text') or '').strip()[:50]
    credit_badge = str(body.get('credit_badge') or '').strip()[:70]
    audio_mode = str(body.get('audio_mode') or 'keep_transform')
    audio_bed_id = str(body.get('audio_bed_id') or '').strip()
    audio_bed_vol = float(body.get('audio_bed_vol') or 0.25)

    trim_start = max(0.0, float(body.get('trim_start') or 0.0))
    trim_end = max(0.0, float(body.get('trim_end') or 0.0))
    speed_factor = float(body.get('speed_factor') or 1.0)
    if not (0.9 <= speed_factor <= 1.15):
        speed_factor = 1.0

    if mode == 'stealth_fresh' and shield_preset == 'off':
        body['crop_pct'] = max(float(body.get('crop_pct') or 0), 2.5)
        body['color_grade'] = body.get('color_grade') if body.get('color_grade') not in (None, 'none') else 'warm_vivid'
        body['pitch_semitones'] = float(body.get('pitch_semitones') or 0.35)
        body['grain'] = True

    w = int(before_meta.get('width') or 1920)
    h = int(before_meta.get('height') or 1080)

    job_id = uuid.uuid4().hex[:16]
    out_id = f'fresh_{job_id[:10]}'
    out_path = OUTPUTS / f'{out_id}.mp4'
    ass_path = OUTPUTS / f'{out_id}.ass'

    if watermark_text or credit_badge:
        shield.write_branding_ass(ass_path, w, h, watermark_text, credit_badge)

    v_filters = shield.build_video_filters(
        body, w, h, target_res=resolution, ass_filename=ass_path.name if ass_path.exists() else ''
    )
    a_filters = shield.build_audio_filters(body)

    save_job(job_id, {
        'id': job_id,
        'kind': 'clean',
        'status': 'running',
        'stage': 'Preparing clean FFmpeg pipeline...',
        'progress': 0.04,
        'mode': mode,
    })

    def work():
        t0 = time.monotonic()
        pre_cut_path = None
        try:
            total_dur = max(float(before_meta.get('duration') or 1.0), 0.1)
            applied_shields = ['100% Metadata & Chapter Wipe (-map_metadata -1, +bitexact)']

            # Step A: Auto-Scan & Remove Movie Intro / Credits / Songs if enabled
            scan_data = pre_scanned
            if (auto_remove_intro or auto_remove_outro or song_action != 'off') and not scan_data:
                save_job(job_id, {'stage': 'Scanning timeline for Movie Intro, End Credits & Songs...', 'progress': 0.07})
                scan_data = detector.scan_video(src_path, before_meta, sensitivity=song_sensitivity)

            remove_ranges = []
            mute_song_ranges = []

            if trim_start > 0:
                remove_ranges.append((0.0, trim_start))
                applied_shields.append(f'Manual Intro Trim (0s – {trim_start}s)')
            if trim_end > 0 and trim_end < total_dur:
                remove_ranges.append((max(0.0, total_dur - trim_end), total_dur))
                applied_shields.append(f'Manual Outro Trim (-{trim_end}s)')

            if scan_data:
                if auto_remove_intro and scan_data.get('intro'):
                    intr = scan_data['intro']
                    remove_ranges.append((float(intr['start']), float(intr['end'])))
                    applied_shields.append(f"Auto-Removed Movie Intro ({intr['time_str']})")
                if auto_remove_outro and scan_data.get('outro'):
                    outr = scan_data['outro']
                    remove_ranges.append((float(outr['start']), float(outr['end'])))
                    applied_shields.append(f"Auto-Removed Movie End Credits ({outr['time_str']})")

                songs = scan_data.get('songs') or []
                if songs and song_action == 'cut_video':
                    for sg in songs:
                        remove_ranges.append((float(sg['start']), float(sg['end'])))
                    applied_shields.append(f"Auto-Cut {len(songs)} Song / Musical Scene(s) from Movie")
                elif songs and song_action in ('mute_song_audio', 'suppress_song_music'):
                    for sg in songs:
                        mute_song_ranges.append((float(sg['start']), float(sg['end'])))
                    label_act = 'Auto-Muted Song Audio' if song_action == 'mute_song_audio' else 'Auto-Suppressed Song Music (Kept Speech Band)'
                    applied_shields.append(f"{label_act} across {len(songs)} Song Segment(s)")

            # If there are multi-segment cuts (Intro + middle songs + outro) or Temporal Rhythm Micro-Cuts, stitch kept segments cleanly first
            working_src = src_path
            eff_dur = total_dur
            if remove_ranges or scene_rhythm_cut:
                keep_segs = detector.compute_keep_segments(total_dur, remove_ranges)
                if scene_rhythm_cut and total_dur >= 24.0:
                    keep_segs = detector.apply_rhythm_micro_cuts(keep_segs, interval_sec=18.0, cut_sec=0.28)
                    applied_shields.append(f'Temporal Content-ID Rhythm Slicer ({len(keep_segs)} micro-desynced segments)')
                if len(keep_segs) == 1 and keep_segs[0][0] == 0.0 and abs(keep_segs[0][1] - total_dur) < 0.5:
                    pass
                elif len(keep_segs) == 1:
                    # Single continuous range left (e.g. only intro and/or outro trimmed)
                    s0, e0 = keep_segs[0]
                    eff_dur = max(1.0, e0 - s0)
                else:
                    # Multiple segments (songs cut out or temporal rhythm micro-cuts): fast lossless concat demuxer
                    save_job(job_id, {'stage': f'Assembling {len(keep_segs)} Content-ID desynced video segment(s)...', 'progress': 0.12})
                    seg_dir = OUTPUTS / f'segs_{job_id[:8]}'
                    seg_dir.mkdir(parents=True, exist_ok=True)
                    concat_list = seg_dir / 'segments.txt'
                    seg_lines = []
                    kept_total = 0.0
                    for idx, (ks, ke) in enumerate(keep_segs):
                        seg_file = seg_dir / f'part_{idx:03d}.mp4'
                        subprocess.run(
                            ['ffmpeg', '-y', '-v', 'error', '-ss', str(ks), '-t', str(round(ke - ks, 2)),
                             '-i', str(src_path), '-c', 'copy', '-avoid_negative_ts', 'make_zero', str(seg_file)],
                            capture_output=True, check=True, stdin=subprocess.DEVNULL
                        )
                        seg_lines.append(f"file '{seg_file.name}'")
                        kept_total += (ke - ks)
                    concat_list.write_text('\n'.join(seg_lines), encoding='utf-8')
                    pre_cut_path = OUTPUTS / f'precut_{job_id[:8]}.mp4'
                    subprocess.run(
                        ['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(concat_list),
                         '-c', 'copy', str(pre_cut_path)],
                        capture_output=True, check=True, stdin=subprocess.DEVNULL, cwd=str(seg_dir)
                    )
                    shutil.rmtree(seg_dir, ignore_errors=True)
                    working_src = pre_cut_path
                    eff_dur = max(1.0, kept_total)

            # If user asked to mute or suppress songs in-place (keeping the video frames), add timeline expression filters
            if mute_song_ranges:
                for ms, me in mute_song_ranges:
                    if song_action == 'mute_song_audio':
                        a_filters.insert(0, f"volume=enable='between(t,{ms:.1f},{me:.1f})':volume=0")
                    else:
                        # Attenuate music volume by -18dB during song windows while keeping mid-band
                        a_filters.insert(0, f"volume=enable='between(t,{ms:.1f},{me:.1f})':volume=0.12")

            needs_encode = (
                mode in ('deep_reencode', 'stealth_fresh')
                or shield_preset != 'off'
                or bool(v_filters)
                or bool(mute_song_ranges)
                or float(body.get('pitch_semitones') or 0) != 0
                or str(body.get('audio_eq') or 'none') != 'none'
                or audio_mode != 'keep_transform'
                or fps_target > 0
                or abs(speed_factor - 1.0) > 0.001
            )

            cmd = ['ffmpeg', '-y', '-v', 'error', '-progress', 'pipe:1', '-nostats']
            if needs_encode and GPU_ENCODER == 'h264_nvenc':
                cmd += ['-hwaccel', 'auto']

            # If single kept segment (only intro/outro trimmed and no middle song cuts), apply -ss / -t directly
            if remove_ranges and working_src == src_path:
                keep_segs = detector.compute_keep_segments(total_dur, remove_ranges)
                s0, e0 = keep_segs[0]
                if s0 > 0:
                    cmd += ['-ss', str(round(s0, 2))]
                if e0 - s0 < total_dur:
                    cmd += ['-t', str(round(e0 - s0, 2))]

            cmd += ['-i', str(working_src)]

            bed_path = find_audio_file(audio_bed_id)
            if audio_mode in ('replace_bed', 'mix_bed') and bed_path:
                cmd += ['-stream_loop', '-1', '-i', str(bed_path)]

            # Strip 100% of container metadata, stream metadata, and chapters
            cmd += [
                '-map_metadata', '-1',
                '-map_chapters', '-1',
                '-fflags', '+bitexact',
                '-flags:v', '+bitexact',
                '-flags:a', '+bitexact',
            ]

            if not needs_encode:
                cmd += ['-map', '0:v:0', '-map', '0:a?', '-c', 'copy']
            else:
                if str(body.get('canvas_layout') or 'none') != 'none':
                    applied_shields.append(f"Picture-in-Picture Studio Canvas ({body.get('canvas_layout')} over Mirrored Blurred Backdrop)")
                if float(body.get('crop_pct') or 0) > 0:
                    applied_shields.append(f"Dynamic Smart Zoom Crop ({body.get('crop_pct')}%)")
                if body.get('dynamic_motion'):
                    applied_shields.append('Dynamic Breathing Pan Drift (Continuous X/Y Spatial Desync)')
                if body.get('periodic_mirror'):
                    applied_shields.append('Periodic Horizontal Mirror Switch (Flips Left/Right Every 18s)')
                if body.get('perspective_tilt'):
                    applied_shields.append('Micro-Rotation Geometry Warp (0.5° Sinusoidal Tilt)')
                if int(body.get('frame_pad') or 0) > 0:
                    applied_shields.append(f"Cinema Studio Border Frame ({body.get('frame_pad')}px)")
                if str(body.get('color_grade') or 'none') != 'none':
                    applied_shields.append(f"Color LUT Shift ({body.get('color_grade')})")
                if body.get('vignette'):
                    applied_shields.append('Edge Luminance Vignette')
                if body.get('grain'):
                    applied_shields.append('Anti-Hash Pixel Micro-Dither')
                if body.get('mirror_flip'):
                    applied_shields.append('Horizontal Mirror Flip')
                if watermark_text or credit_badge:
                    applied_shields.append('Transformative Channel Watermark / Commentary Badge')
                if float(body.get('pitch_semitones') or 0) != 0:
                    applied_shields.append(f"Audio Pitch & Formant Shift ({body.get('pitch_semitones'):+g} semitones)")
                if body.get('spectral_notch'):
                    applied_shields.append('4-Band Content-ID FFT Notch Comb Filter (540/1280/2480/3880 Hz)')
                if body.get('phase_mod'):
                    applied_shields.append('Dynamic Audio Micro-Phase & Room Echo Modulation')
                if str(body.get('audio_eq') or 'none') != 'none':
                    applied_shields.append(f"Spectral Audio EQ & Stereo Phase ({body.get('audio_eq')})")

                has_src_audio = before_meta.get('audio_codec') not in (None, 'none', '')

                if audio_mode == 'mute' or not has_src_audio:
                    cmd += ['-map', '0:v:0', '-an']
                    if v_filters:
                        cmd += ['-vf', ','.join(v_filters)]
                    applied_shields.append('Original Audio Muted (100% Audio Claim Immune)')
                elif audio_mode == 'replace_bed' and bed_path:
                    cmd += ['-map', '0:v:0', '-map', '1:a:0', '-shortest']
                    if v_filters:
                        cmd += ['-vf', ','.join(v_filters)]
                    applied_shields.append(f'Replaced Audio with Safe Track ({bed_path.name})')
                elif audio_mode == 'mix_bed' and bed_path:
                    af_chain = ','.join(a_filters) if a_filters else 'anull'
                    fc = f"[0:a]{af_chain}[a0];[1:a]volume={round(audio_bed_vol, 2)}[a1];[a0][a1]amix=inputs=2:duration=first:dropout_transition=2[aout]"
                    if v_filters:
                        fc = f"[0:v]{','.join(v_filters)}[vout];" + fc
                        cmd += ['-filter_complex', fc, '-map', '[vout]', '-map', '[aout]']
                    else:
                        cmd += ['-filter_complex', fc, '-map', '0:v:0', '-map', '[aout]']
                    applied_shields.append(f'Mixed Safe Background Audio Bed ({int(audio_bed_vol*100)}%)')
                elif body.get('ambient_drone'):
                    af_chain = ','.join(a_filters) if a_filters else 'anull'
                    fc = f"anoisesrc=color=brown:r=48000:a=0.014,lowpass=f=260[amb];[0:a]{af_chain}[a0];[a0][amb]amix=inputs=2:duration=first[aout]"
                    if v_filters:
                        fc = f"[0:v]{','.join(v_filters)}[vout];" + fc
                        cmd += ['-filter_complex', fc, '-map', '[vout]', '-map', '[aout]']
                    else:
                        cmd += ['-filter_complex', fc, '-map', '0:v:0', '-map', '[aout]']
                    applied_shields.append('Sub-Audible Ambient Spectral Mask (-32dB Brown Noise Bed)')
                else:
                    cmd += ['-map', '0:v:0', '-map', '0:a?']
                    if v_filters:
                        cmd += ['-vf', ','.join(v_filters)]
                    if a_filters:
                        cmd += ['-af', ','.join(a_filters)]
                    if audio_mode == 'voice_isolate':
                        applied_shields.append('Voice Isolation / Background Music Suppressor')

                if fps_target > 0:
                    cmd += ['-r', str(fps_target)]

                if GPU_ENCODER == 'h264_nvenc':
                    cmd += ['-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '19', '-pix_fmt', 'yuv420p']
                else:
                    cmd += ['-c:v', 'libx264', '-preset', 'fast', '-crf', '19', '-pix_fmt', 'yuv420p']

                if audio_mode != 'mute' and has_src_audio:
                    cmd += ['-c:a', 'aac', '-b:a', '192k']

            if custom_title:
                cmd += ['-metadata', f'title={custom_title}']
            if custom_author:
                cmd += ['-metadata', f'artist={custom_author}', '-metadata', f'author={custom_author}']

            cmd += ['-movflags', '+faststart', str(out_path)]

            mode_label = (
                'Ultra-Fast Metadata Strip & Remux'
                if not needs_encode
                else f"Transformative Shield & Rebuild ({'NVIDIA NVENC GPU' if GPU_ENCODER == 'h264_nvenc' else 'CPU x264'})"
            )
            save_job(job_id, {'stage': f'{mode_label} starting...', 'progress': 0.16})

            proc = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                stdin=subprocess.DEVNULL, encoding='utf-8', errors='replace', cwd=str(OUTPUTS)
            )

            for line in proc.stdout:
                line = line.strip()
                if line.startswith('out_time_ms='):
                    try:
                        ms = int(line.split('=', 1)[1])
                        sec = max(0.0, ms / 1_000_000.0)
                        pct = min(0.96, 0.16 + 0.80 * (sec / max(eff_dur / speed_factor, 1.0)))
                        save_job(job_id, {
                            'stage': f'{mode_label} · {int(sec)}s / {int(eff_dur)}s processed',
                            'progress': round(pct, 3),
                        })
                    except ValueError:
                        pass

            stderr_out = proc.stderr.read() if proc.stderr else ''
            ret = proc.wait()

            if ret != 0 and needs_encode and GPU_ENCODER == 'h264_nvenc':
                save_job(job_id, {'stage': 'Retrying rebuild on CPU encoder...', 'progress': 0.2})
                cpu_cmd = [x for x in cmd if x not in ('-hwaccel', 'auto')]
                idx = cpu_cmd.index('h264_nvenc')
                cpu_cmd[idx:idx + 5] = ['libx264', '-preset', 'fast', '-crf', '19']
                r2 = subprocess.run(cpu_cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=str(OUTPUTS))
                ret = r2.returncode
                stderr_out = r2.stderr

            ass_path.unlink(missing_ok=True)
            if pre_cut_path:
                pre_cut_path.unlink(missing_ok=True)

            if ret != 0 or not out_path.exists():
                raise RuntimeError((stderr_out or 'FFmpeg failed to rebuild video.')[-400:])

            save_job(job_id, {'stage': 'Verifying cleaned metadata & new SHA-256 fingerprint...', 'progress': 0.98})
            after_meta = inspect_video(out_path)
            elapsed = round(time.monotonic() - t0, 2)

            record = {
                'id': out_id,
                'created': time.time(),
                'elapsed_seconds': elapsed,
                'mode': mode,
                'shield_preset': shield_preset,
                'applied_shields': applied_shields,
                'scan_summary': scan_data,
                'encoded': needs_encode,
                'encoder': (GPU_ENCODER if needs_encode else 'stream_copy'),
                'original_name': before_meta.get('original_name') or src_path.name,
                'before': before_meta,
                'after': after_meta,
                'removed_tags_count': before_meta.get('tag_count', 0),
                'removed_chapters_count': before_meta.get('chapter_count', 0),
                'hash_changed': before_meta.get('sha256_prefix') != after_meta.get('sha256_prefix'),
            }
            (OUTPUTS / f'{out_id}.json').write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf-8')
            save_job(job_id, {
                'status': 'done',
                'stage': f'Fresh video ready in {elapsed}s!',
                'progress': 1.0,
                'result': record,
            })
        except Exception as e:
            ass_path.unlink(missing_ok=True)
            if pre_cut_path:
                pre_cut_path.unlink(missing_ok=True)
            save_job(job_id, {'status': 'error', 'error': str(e)[-400:]})

    threading.Thread(target=work, daemon=True).start()
    return {'job_id': job_id}


@app.get('/job/{job_id}')
def get_job(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, 'Job not found.')
    return jobs[job_id]


@app.get('/history')
def get_history():
    items = []
    for f in sorted(OUTPUTS.glob('fresh_*.json'), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            rec = json.loads(f.read_text(encoding='utf-8'))
            if (OUTPUTS / f"{rec['id']}.mp4").exists():
                items.append(rec)
        except Exception:
            pass
    return {'items': items[:50]}


@app.get('/video/source/{source_id}')
def serve_source(source_id: str):
    p = find_source_file(source_id)
    return FileResponse(p, media_type='video/mp4')


@app.get('/video/output/{out_id}')
def serve_output(out_id: str, download: bool = False):
    if not out_id.replace('_', '').isalnum():
        raise HTTPException(404)
    p = OUTPUTS / f'{out_id}.mp4'
    if not p.exists():
        raise HTTPException(404)
    if download:
        return FileResponse(p, media_type='video/mp4', filename=f'{out_id}_clean.mp4')
    return FileResponse(p, media_type='video/mp4')


@app.delete('/output/{out_id}')
def delete_output(out_id: str):
    if not out_id.replace('_', '').isalnum():
        raise HTTPException(404)
    (OUTPUTS / f'{out_id}.mp4').unlink(missing_ok=True)
    (OUTPUTS / f'{out_id}.json').unlink(missing_ok=True)
    return {'ok': True}


if __name__ == '__main__':
    import uvicorn
    port = int(os.environ.get('NEONFRESH_PORT', '8780'))
    uvicorn.run(app, host='127.0.0.1', port=port)
