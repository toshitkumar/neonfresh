const $ = (id) => document.getElementById(id);

let currentSource = null;
let selectedMode = 'stealth_fresh';
let uploadedAudioBedId = '';
let lastScannedSegments = null;

const PRESET_MAP = {
  off: {
    canvas: 'none',
    crop: '0',
    periodic_mirror: false,
    dynamic_motion: false,
    perspective: false,
    color: 'none',
    pad: '0',
    speed: '1.0',
    vignette: false,
    grain: false,
    pitch: '0',
    eq: 'none',
    notch: false,
    phase: false,
    ambient: false,
    rhythm: false,
  },
  light_shield: {
    canvas: 'none',
    crop: '2.5',
    periodic_mirror: false,
    dynamic_motion: false,
    perspective: false,
    color: 'warm_vivid',
    pad: '0',
    speed: '1.01',
    vignette: false,
    grain: true,
    pitch: '0.35',
    eq: 'vocal_clarity',
    notch: true,
    phase: false,
    ambient: false,
    rhythm: false,
  },
  pro_gamer: {
    canvas: 'none',
    crop: '4.0',
    periodic_mirror: false,
    dynamic_motion: true,
    perspective: false,
    color: 'cinema_punch',
    pad: '16',
    speed: '1.02',
    vignette: true,
    grain: true,
    pitch: '0.65',
    eq: 'broadcast_eq',
    notch: true,
    phase: true,
    ambient: true,
    rhythm: false,
  },
  max_transform: {
    canvas: 'none',
    crop: '5.5',
    periodic_mirror: false,
    dynamic_motion: true,
    perspective: true,
    color: 'neon_cyber',
    pad: '28',
    speed: '1.04',
    vignette: true,
    grain: true,
    pitch: '0.9',
    eq: 'deep_warm',
    notch: true,
    phase: true,
    ambient: true,
    rhythm: true,
  },
  ultra_movie_shield: {
    canvas: 'pip_blur_82',
    crop: '5.5',
    periodic_mirror: false,
    dynamic_motion: true,
    perspective: true,
    color: 'cinema_punch',
    pad: '0',
    speed: '1.04',
    vignette: true,
    grain: true,
    pitch: '1.15',
    eq: 'broadcast_eq',
    notch: true,
    phase: true,
    ambient: true,
    rhythm: true,
  },
  full_movie_Fortress: {
    canvas: 'pip_cinema_76',
    crop: '7.5',
    periodic_mirror: true,
    dynamic_motion: true,
    perspective: true,
    color: 'cinema_punch',
    pad: '0',
    speed: '1.06',
    vignette: true,
    grain: true,
    pitch: '1.35',
    eq: 'broadcast_eq',
    notch: true,
    phase: true,
    ambient: true,
    rhythm: true,
  },
};

function applyPresetToInputs(presetKey) {
  const cfg = PRESET_MAP[presetKey] || PRESET_MAP.off;
  $('sh-canvas').value = cfg.canvas;
  $('sh-crop').value = cfg.crop;
  $('sh-periodic-mirror').checked = cfg.periodic_mirror;
  $('sh-dynamic-motion').checked = cfg.dynamic_motion;
  $('sh-perspective').checked = cfg.perspective;
  $('sh-color').value = cfg.color;
  $('sh-pad').value = cfg.pad;
  $('opt-speed').value = cfg.speed;
  $('sh-vignette').checked = cfg.vignette;
  $('sh-grain').checked = cfg.grain;
  $('sh-pitch').value = cfg.pitch;
  $('sh-eq').value = cfg.eq;
  $('sh-notch').checked = cfg.notch;
  $('sh-phase').checked = cfg.phase;
  $('sh-ambient').checked = cfg.ambient;
  $('sh-rhythm-cut').checked = cfg.rhythm;
}

$('shield-preset').addEventListener('change', (e) => {
  const val = e.target.value;
  applyPresetToInputs(val);
  if (val !== 'off' && selectedMode === 'fast_remux') {
    document.querySelectorAll('.mode-card').forEach((c) => c.classList.remove('active'));
    document.querySelector('.mode-card[data-mode="stealth_fresh"]').classList.add('active');
    selectedMode = 'stealth_fresh';
  }
});

// Navigation tabs
document.querySelectorAll('.nav').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.nav').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');
    const view = btn.dataset.view;
    $('cleaner-view').hidden = view !== 'cleaner';
    $('history-view').hidden = view !== 'history';
    if (view === 'history') loadHistory();
  });
});

// Mode cards selection
document.querySelectorAll('.mode-card').forEach((card) => {
  card.addEventListener('click', () => {
    document.querySelectorAll('.mode-card').forEach((c) => c.classList.remove('active'));
    card.classList.add('active');
    selectedMode = card.dataset.mode;
    if (selectedMode === 'fast_remux') {
      $('shield-preset').value = 'off';
      applyPresetToInputs('off');
      $('sh-watermark').value = '';
      $('sh-badge').value = '';
    } else if (selectedMode === 'stealth_fresh' && $('shield-preset').value === 'off') {
      $('shield-preset').value = 'pro_gamer';
      applyPresetToInputs('pro_gamer');
    }
  });
});

// Upload optional background audio track
$('audio-bed-input').addEventListener('change', async (ev) => {
  const file = ev.target.files[0];
  if (!file) return;
  $('audio-bed-label').textContent = 'Uploading...';
  const fd = new FormData();
  fd.append('file', file);
  try {
    const r = await fetch('/upload-audio', { method: 'POST', body: fd });
    const d = await r.json();
    if (!r.ok) throw new Error(d.detail || 'Audio upload failed');
    uploadedAudioBedId = d.audio_id;
    $('audio-bed-label').textContent = `✓ ${d.filename}`;
    if ($('sh-audio-mode').value === 'keep_transform') {
      $('sh-audio-mode').value = 'mix_bed';
    }
  } catch (e) {
    $('audio-bed-label').textContent = 'Upload failed';
  }
});

// System health check
async function checkHealth() {
  try {
    const r = await fetch('/healthz');
    const d = await r.json();
    $('health-strip').innerHTML = `
      <span class="health-chip ok">✓ FFmpeg: ${d.ffmpeg ? 'Ready' : 'Missing'}</span>
      <span class="health-chip ok">✓ Hardware Encoder: ${d.encoder_label}</span>
      <span class="health-chip ok">✓ Metadata Wiper: -map_metadata -1 · +bitexact</span>
      <span class="health-chip ok">✓ Copyright Shield: Visual + Audio Content-ID Active</span>
      <span class="health-chip ok">✓ Free Disk: ${d.free_gb} GB</span>
    `;
  } catch (e) {
    $('health-strip').textContent = 'Server status unavailable.';
  }
}

function formatDuration(sec) {
  const s = Math.round(Number(sec) || 0);
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const rem = s % 60;
  return h > 0 ? `${h}h ${m}m ${rem}s` : `${m}m ${rem}s`;
}

function showSource(meta) {
  currentSource = meta;
  lastScannedSegments = null;
  $('scan-results-box').hidden = true;
  $('source-inspector').hidden = false;
  $('source-player').src = `/video/source/${meta.source_id}`;
  $('source-name-label').textContent = meta.original_name || meta.filename;
  $('source-hash').textContent = meta.sha256_prefix;
  $('detected-tags-pill').textContent = `${meta.tag_count} Hidden Tags · ${meta.chapter_count} Chapters`;

  $('source-badges').innerHTML = `
    <span class="meta-badge">${meta.width}×${meta.height}</span>
    <span class="meta-badge">${meta.fps} FPS</span>
    <span class="meta-badge">${formatDuration(meta.duration)}</span>
    <span class="meta-badge">${meta.size_mb} MB</span>
    <span class="meta-badge">Video: ${meta.video_codec}</span>
    <span class="meta-badge">Audio: ${meta.audio_codec}</span>
  `;

  const tbody = $('source-tags-body');
  tbody.innerHTML = '';
  const entries = Object.entries(meta.all_tags || {});
  if (entries.length === 0) {
    tbody.innerHTML = `<tr><td colspan="2" class="muted">No container tags found (file still has original stream headers &amp; hash).</td></tr>`;
  } else {
    for (const [k, v] of entries) {
      const tr = document.createElement('tr');
      tr.innerHTML = `<td><code>${k}</code></td><td>${String(v).slice(0, 120)}</td>`;
      tbody.appendChild(tr);
    }
  }

  $('clean-btn').disabled = false;
  $('ready-label').textContent = `Ready to shield & rebuild "${meta.original_name || meta.filename}" (${meta.size_mb} MB)`;
}

// Upload local video file
$('file-input').addEventListener('change', async (ev) => {
  const file = ev.target.files[0];
  if (!file) return;
  $('import-progress-box').hidden = false;
  $('import-bar').style.width = '40%';
  $('import-status').textContent = `Uploading & inspecting "${file.name}"...`;

  const fd = new FormData();
  fd.append('file', file);
  try {
    const r = await fetch('/upload', { method: 'POST', body: fd });
    const d = await r.json();
    if (!r.ok) throw new Error(d.detail || 'Upload failed');
    $('import-bar').style.width = '100%';
    $('import-status').textContent = 'Video inspected and ready!';
    showSource(d);
  } catch (e) {
    $('import-status').textContent = 'Error: ' + e.message;
  }
});

// Import from URL
$('import-btn').addEventListener('click', async () => {
  const url = $('url-input').value.trim();
  const quality = Number($('url-quality').value || 1080);
  if (!url) {
    alert('Paste a YouTube, Twitch, or Kick video URL first.');
    return;
  }
  $('import-btn').disabled = true;
  $('import-progress-box').hidden = false;
  $('import-bar').style.width = '8%';
  $('import-status').textContent = 'Starting download...';

  try {
    const r = await fetch('/import-url', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url, quality }),
    });
    const d = await r.json();
    if (!r.ok) throw new Error(d.detail || 'Import failed');

    const jobId = d.job_id;
    while (true) {
      await new Promise((res) => setTimeout(res, 1200));
      const jr = await fetch(`/job/${jobId}`);
      const jd = await jr.json();
      $('import-bar').style.width = `${Math.round((jd.progress || 0.1) * 100)}%`;
      $('import-status').textContent = jd.stage || 'Downloading...';
      if (jd.status === 'done') {
        showSource(jd.source);
        break;
      }
      if (jd.status === 'error') {
        throw new Error(jd.error || 'Download failed');
      }
    }
  } catch (e) {
    $('import-status').textContent = 'Error: ' + e.message;
  } finally {
    $('import-btn').disabled = false;
  }
});

// Scan video for Movie Intro, End Credits & Songs
$('scan-segments-btn').addEventListener('click', async () => {
  if (!currentSource) {
    alert('Upload or import a video in Step 01 first to scan for Movie Intros and Songs.');
    return;
  }
  const btn = $('scan-segments-btn');
  btn.disabled = true;
  btn.textContent = '⏳ Scanning Audio & Chapters...';
  $('scan-results-box').hidden = false;
  $('scan-summary-text').textContent = 'Scanning video timeline for Movie Intro, End Credits & Musical Songs...';
  $('scan-segments-list').innerHTML = '';

  try {
    const r = await fetch('/scan-segments', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        source_id: currentSource.source_id,
        sensitivity: $('sh-song-sensitivity').value,
      }),
    });
    const d = await r.json();
    if (!r.ok) throw new Error(d.detail || 'Scan failed');
    lastScannedSegments = d;

    const tags = [];
    if (d.intro) {
      tags.push(`<span class="shield-tag" style="border-color:#ff7b95;color:#ff7b95">🎬 Intro: ${d.intro.time_str} (${d.intro.duration}s)</span>`);
    }
    for (const s of d.songs || []) {
      tags.push(`<span class="shield-tag">🎵 ${s.label}: ${s.time_str} (${s.duration}s)</span>`);
    }
    if (d.outro) {
      tags.push(`<span class="shield-tag" style="border-color:#ffb703;color:#ffb703">🎞️ Credits: ${d.outro.time_str} (${d.outro.duration}s)</span>`);
    }

    if (tags.length === 0) {
      $('scan-summary-text').textContent = '✓ Scan Complete: No long musical songs or studio intros detected in this video.';
      $('scan-segments-list').innerHTML = `<span class="shield-tag">Dialogue / Action Clean</span>`;
    } else {
      $('scan-summary-text').textContent = `✓ Detected ${tags.length} Segment(s) (${d.total_detected_seconds}s total to remove/mute):`;
      $('scan-segments-list').innerHTML = tags.join('');
    }
  } catch (e) {
    $('scan-summary-text').textContent = 'Scan error: ' + e.message;
  } finally {
    btn.disabled = false;
    btn.textContent = '🔍 Scan Video for Intro & Songs Now';
  }
});

// Clean & Rebuild button
$('clean-btn').addEventListener('click', async () => {
  if (!currentSource) return;
  $('clean-btn').disabled = true;
  $('clean-progress-box').hidden = false;
  $('result-panel').hidden = true;
  $('clean-bar').style.width = '10%';
  $('clean-status').textContent = 'Starting Copyright Shield & FFmpeg pipeline...';

  const payload = {
    source_id: currentSource.source_id,
    mode: selectedMode,
    shield_preset: $('shield-preset').value,
    canvas_layout: $('sh-canvas').value,
    crop_pct: Number($('sh-crop').value || 0),
    periodic_mirror: $('sh-periodic-mirror').checked,
    dynamic_motion: $('sh-dynamic-motion').checked,
    perspective_tilt: $('sh-perspective').checked,
    color_grade: $('sh-color').value,
    frame_pad: Number($('sh-pad').value || 0),
    vignette: $('sh-vignette').checked,
    grain: $('sh-grain').checked,
    mirror_flip: $('opt-mirror').checked,
    audio_mode: $('sh-audio-mode').value,
    pitch_semitones: Number($('sh-pitch').value || 0),
    audio_eq: $('sh-eq').value,
    spectral_notch: $('sh-notch').checked,
    phase_mod: $('sh-phase').checked,
    ambient_drone: $('sh-ambient').checked,
    audio_bed_id: uploadedAudioBedId,
    watermark_text: $('sh-watermark').value.trim(),
    credit_badge: $('sh-badge').value.trim(),
    trim_start: Number($('sh-trim-start').value || 0),
    trim_end: Number($('sh-trim-end').value || 0),
    auto_remove_intro: $('sh-auto-intro').checked,
    auto_remove_outro: $('sh-auto-outro').checked,
    scene_rhythm_cut: $('sh-rhythm-cut').checked,
    song_action: $('sh-song-action').value,
    song_sensitivity: $('sh-song-sensitivity').value,
    scanned_segments: lastScannedSegments,
    resolution: $('opt-resolution').value,
    fps: Number($('opt-fps').value || 0),
    speed_factor: Number($('opt-speed').value || 1.0),
    custom_title: $('opt-title').value.trim(),
    custom_author: $('opt-author').value.trim(),
  };

  try {
    const r = await fetch('/clean', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const d = await r.json();
    if (!r.ok) throw new Error(d.detail || 'Clean failed');

    const jobId = d.job_id;
    while (true) {
      await new Promise((res) => setTimeout(res, 800));
      const jr = await fetch(`/job/${jobId}`);
      const jd = await jr.json();
      $('clean-bar').style.width = `${Math.round((jd.progress || 0.1) * 100)}%`;
      $('clean-status').textContent = jd.stage || 'Processing...';
      if (jd.status === 'done') {
        renderResult(jd.result);
        loadHistory();
        break;
      }
      if (jd.status === 'error') {
        throw new Error(jd.error || 'Processing failed');
      }
    }
  } catch (e) {
    $('clean-status').textContent = 'Error: ' + e.message;
  } finally {
    $('clean-btn').disabled = false;
  }
});

function renderResult(res) {
  $('result-panel').hidden = false;
  $('result-time-pill').textContent = `✓ Rebuilt in ${res.elapsed_seconds}s · Encoder: ${res.encoder}`;

  $('before-tag-count').textContent = `${res.before.tag_count} tags`;
  $('before-chap-count').textContent = `${res.before.chapter_count} chapters`;
  $('before-size').textContent = `${res.before.size_mb} MB (${res.before.width}×${res.before.height})`;
  $('before-hash').textContent = res.before.sha256_prefix;

  $('after-tag-count').textContent = `${res.after.tag_count} tags (Original wiped)`;
  $('after-chap-count').textContent = `${res.after.chapter_count} chapters`;
  $('after-size').textContent = `${res.after.size_mb} MB (${res.after.width}×${res.after.height})`;
  $('after-hash').textContent = res.after.sha256_prefix;

  const shields = res.applied_shields || [];
  if (shields.length > 0) {
    $('applied-shields-box').hidden = false;
    $('applied-shields-list').innerHTML = shields.map((s) => `<span class="shield-tag">✓ ${s}</span>`).join('');
  } else {
    $('applied-shields-box').hidden = true;
  }

  $('output-player').src = `/video/output/${res.id}`;
  $('download-fresh-btn').href = `/video/output/${res.id}?download=true`;
  $('download-fresh-btn').download = `${res.id}_clean.mp4`;

  const tbody = $('after-tags-body');
  tbody.innerHTML = '';
  const entries = Object.entries(res.after.all_tags || {});
  if (entries.length === 0) {
    tbody.innerHTML = `
      <tr><td>Container &amp; Stream Tags</td><td><strong class="green">0 Tags (100% Clean)</strong></td></tr>
      <tr><td>Chapters &amp; Markers</td><td><strong class="green">0 Chapters</strong></td></tr>
      <tr><td>Bitexact Stream Flag</td><td><strong class="green">Verified (+bitexact)</strong></td></tr>
      <tr><td>Copyright Shield Layers</td><td><strong class="green">${shields.length} Active Layers Applied</strong></td></tr>
      <tr><td>New SHA-256 Hash</td><td><code class="green-code">${res.after.sha256_prefix}</code></td></tr>
    `;
  } else {
    for (const [k, v] of entries) {
      const tr = document.createElement('tr');
      tr.innerHTML = `<td><code>${k}</code></td><td>${String(v)}</td>`;
      tbody.appendChild(tr);
    }
  }
  $('result-panel').scrollIntoView({ behavior: 'smooth' });
}

async function loadHistory() {
  try {
    const r = await fetch('/history');
    const d = await r.json();
    const items = d.items || [];
    $('history-count').textContent = items.length;
    const grid = $('history-grid');
    if (items.length === 0) {
      grid.innerHTML = `<p class="muted">No cleaned videos yet. Clean a video in the workspace first.</p>`;
      return;
    }
    grid.innerHTML = items
      .map(
        (item) => `
      <div class="history-item">
        <b>${item.original_name || item.id}</b>
        <small class="muted">Mode: ${item.mode} · ${item.after.width}×${item.after.height} · ${item.after.size_mb} MB</small>
        <video src="/video/output/${item.id}" controls preload="metadata"></video>
        <div class="comp-stat"><span>Wiped Tags:</span> <strong class="green">${item.removed_tags_count} → ${item.after.tag_count}</strong></div>
        <div class="comp-stat"><span>Shield Layers:</span> <strong class="green">${(item.applied_shields || []).length} applied</strong></div>
        <div class="comp-stat"><span>New SHA-256:</span> <code class="green-code">${item.after.sha256_prefix}</code></div>
        <div style="display:flex;gap:8px;margin-top:6px">
          <a class="primary" style="flex:1;justify-content:center" href="/video/output/${item.id}?download=true" download>↓ Download MP4</a>
        </div>
      </div>
    `
      )
      .join('');
  } catch (e) {}
}

$('refresh-history-btn').addEventListener('click', loadHistory);

// Select Stealth mode by default when Pro Gaming Shield is active
document.querySelectorAll('.mode-card').forEach((c) => c.classList.remove('active'));
document.querySelector('.mode-card[data-mode="stealth_fresh"]').classList.add('active');

checkHealth();
loadHistory();
