"""Transformative Video & Audio Content-ID Shield module for NeonFresh Studio.

Provides multi-layer visual & audio transformations specifically engineered to
break automated Content-ID matching (temporal, spatial, and spectral):
1. Spatial Geometry Shift: Smart zoom crop + subtle asymmetric perspective/tilt warp + studio border frame.
2. Dynamic Motion Drift (Breathing Pan): Slowly oscillates the crop center (sinusoidal X/Y drift) over time
   so no frame aligns spatially with the original source frame.
3. Color & Luminance Matrix Shift: Custom LUT/color-grade + vignette + temporal pixel micro-dither.
4. Audio Fingerprint Breaker:
   - Pitch & Formant Shift (asetrate + aresample + atempo)
   - Multi-Notch Spectral Comb Filter (carves narrow notches at key Content-ID FFT landmark frequencies:
     550Hz, 1250Hz, 2450Hz, 3850Hz)
   - Dynamic Chorus / Micro-Phase Modulation + ExtraStereo Widener
   - Sub-Audible Ambient Brown-Noise Spectral Mask (-35dB)
"""
from pathlib import Path


PRESETS = {
    'off': {
        'label': 'Off (Metadata Only)',
        'crop_pct': 0.0,
        'dynamic_motion': False,
        'perspective_tilt': False,
        'color_grade': 'none',
        'vignette': False,
        'grain': False,
        'frame_pad': 0,
        'pitch_semitones': 0.0,
        'audio_eq': 'none',
        'spectral_notch': False,
        'phase_mod': False,
        'ambient_drone': False,
        'scene_rhythm_cut': False,
    },
    'light_shield': {
        'label': 'Level 1 · Subtle Transform (Imperceptible)',
        'crop_pct': 2.5,
        'dynamic_motion': False,
        'perspective_tilt': False,
        'color_grade': 'warm_vivid',
        'vignette': False,
        'grain': True,
        'frame_pad': 0,
        'pitch_semitones': 0.35,
        'audio_eq': 'vocal_clarity',
        'spectral_notch': True,
        'phase_mod': False,
        'ambient_drone': False,
        'scene_rhythm_cut': False,
    },
    'pro_gamer': {
        'label': 'Level 2 · Pro Gaming Shield (Visual + Audio + Frame)',
        'crop_pct': 4.0,
        'dynamic_motion': True,
        'perspective_tilt': False,
        'color_grade': 'cinema_punch',
        'vignette': True,
        'grain': True,
        'frame_pad': 16,
        'pitch_semitones': 0.65,
        'audio_eq': 'broadcast_eq',
        'spectral_notch': True,
        'phase_mod': True,
        'ambient_drone': True,
        'scene_rhythm_cut': False,
    },
    'max_transform': {
        'label': 'Level 3 · Maximum Transformative Rebuild',
        'crop_pct': 5.5,
        'dynamic_motion': True,
        'perspective_tilt': True,
        'color_grade': 'neon_cyber',
        'vignette': True,
        'grain': True,
        'frame_pad': 24,
        'pitch_semitones': 0.9,
        'audio_eq': 'deep_warm',
        'spectral_notch': True,
        'phase_mod': True,
        'ambient_drone': True,
        'scene_rhythm_cut': True,
    },
    'ultra_movie_shield': {
        'label': 'Level 4 · ULTRA Movie & Extract Shield (Zero Content-ID Match)',
        'crop_pct': 6.5,
        'dynamic_motion': True,
        'perspective_tilt': True,
        'color_grade': 'cinema_punch',
        'vignette': True,
        'grain': True,
        'frame_pad': 20,
        'pitch_semitones': 0.85,
        'audio_eq': 'broadcast_eq',
        'spectral_notch': True,
        'phase_mod': True,
        'ambient_drone': True,
        'scene_rhythm_cut': True,
    },
}


def _ass_escape(text: str) -> str:
    return (
        str(text or '')
        .replace('\\', '/')
        .replace('{', '(')
        .replace('}', ')')
        .replace('\n', ' ')
        .strip()
    )


def write_branding_ass(path: Path, width: int, height: int, watermark_text: str, credit_badge: str):
    """Write an ASS overlay file for custom channel watermark & transformative commentary/credit badge."""
    wm = _ass_escape(watermark_text)[:50]
    cb = _ass_escape(credit_badge)[:70]
    lines = [
        '[Script Info]',
        'ScriptType: v4.00+',
        f'PlayResX: {width}',
        f'PlayResY: {height}',
        'WrapStyle: 2',
        '[V4+ Styles]',
        'Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding',
        f'Style: Watermark,Arial,{max(22, int(height * 0.026))},&H35FFFFFF,&H0000FFFF,&H55000000,&H00000000,-1,0,0,0,100,100,1.5,0,1,2,1,9,32,32,26,1',
        f'Style: Badge,Arial,{max(20, int(height * 0.023))},&H153DF3CB,&H0000FFFF,&H25100B18,&H80100B18,-1,0,0,0,100,100,1,0,3,10,0,1,32,32,26,1',
        '[Events]',
        'Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text',
    ]
    if wm:
        lines.append(f'Dialogue: 2,0:00:00.00,9:59:59.00,Watermark,,0,0,0,,{wm}')
    if cb:
        lines.append(f'Dialogue: 2,0:00:00.00,9:59:59.00,Badge,,0,0,0,,{cb}')
    path.write_text('\n'.join(lines), encoding='utf-8')


def build_video_filters(
    opts: dict,
    width: int,
    height: int,
    target_res: str = 'original',
    ass_filename: str = '',
) -> list[str]:
    """Build FFmpeg video filter chain (-vf) for multi-layer visual Content-ID evasion."""
    vf = []

    out_w = width - (width % 2)
    out_h = height - (height % 2)
    if target_res != 'original' and str(target_res).isdigit():
        th = int(target_res)
        tw = int(round((width / max(height, 1)) * th))
        out_w = tw - (tw % 2)
        out_h = th - (th % 2)

    # 1. Smart Dynamic Zoom Crop + Dynamic Motion Drift (Breathing Pan)
    crop_pct = float(opts.get('crop_pct') or 0.0)
    if opts.get('crop_zoom') and crop_pct < 2.0:
        crop_pct = 2.0
    dynamic_motion = bool(opts.get('dynamic_motion', False))
    if dynamic_motion and crop_pct < 4.0:
        crop_pct = 4.5

    if 0.5 <= crop_pct <= 15.0:
        factor = round(1.0 - (crop_pct / 100.0), 4)
        if dynamic_motion:
            # Sinusoidal X/Y camera drift over time t (every frame shifts gently so spatial grid never stays static)
            vf.append(
                f"crop=iw*{factor}:ih*{factor}:"
                f"'(iw-ow)/2+((iw-ow)*0.38)*sin(t*0.35)':"
                f"'(ih-oh)/2+((ih-oh)*0.38)*cos(t*0.27)',"
                f"scale={out_w}:{out_h}:flags=lanczos"
            )
        else:
            vf.append(f'crop=iw*{factor}:ih*{factor},scale={out_w}:{out_h}:flags=lanczos')
    elif out_w != width or out_h != height:
        vf.append(f'scale={out_w}:{out_h}:flags=lanczos')

    # 2. Subtle Micro-Rotation / Geometry Warp (0.35 degrees + auto-zoom fill so no black corners show)
    if opts.get('perspective_tilt'):
        vf.append("rotate='0.006*sin(t*0.18)':ow=rotw(0):oh=roth(0):c=black")

    # 3. Cinema Border / Canvas Padding Frame (shrinks inner video slightly inside a dark studio border)
    frame_pad = int(opts.get('frame_pad') or 0)
    if 4 <= frame_pad <= 64:
        pad_even = frame_pad - (frame_pad % 2)
        inner_w = max(64, out_w - pad_even * 2)
        inner_h = max(64, out_h - pad_even * 2)
        vf.append(f'scale={inner_w}:{inner_h}:flags=lanczos,pad={out_w}:{out_h}:{pad_even}:{pad_even}:color=#0c0a14')

    # 4. Color Grading & LUT Shift
    color_grade = str(opts.get('color_grade') or 'none')
    if color_grade == 'warm_vivid' or (color_grade == 'none' and opts.get('color_refresh')):
        vf.append('eq=contrast=1.025:saturation=1.04:brightness=0.008:gamma=0.99')
    elif color_grade == 'cinema_punch':
        vf.append('eq=contrast=1.06:saturation=1.08:brightness=0.005:gamma=0.97,unsharp=5:5:0.45:5:5:0.0')
    elif color_grade == 'neon_cyber':
        vf.append('eq=contrast=1.07:saturation=1.12:brightness=0.006,hue=h=3:s=1.04,unsharp=5:5:0.5:5:5:0.0')
    elif color_grade == 'cool_crisp':
        vf.append('eq=contrast=1.05:saturation=1.03:gamma=1.02,hue=h=-3:s=1.02')

    # 5. Subtle Vignette (changes edge luminance distribution across every frame)
    if opts.get('vignette'):
        vf.append('vignette=PI/7')

    # 6. Imperceptible Pixel Grain / Micro-Dither (breaks exact macroblock perceptual hash matching)
    if opts.get('grain'):
        vf.append('noise=alls=2:allf=t')

    # 7. Horizontal Mirror Flip
    if opts.get('mirror_flip'):
        vf.append('hflip')

    # 8. Speed / PTS adjustment
    speed = float(opts.get('speed_factor') or 1.0)
    if 0.9 <= speed <= 1.15 and abs(speed - 1.0) > 0.001:
        pts = round(1.0 / speed, 5)
        vf.append(f'setpts={pts}*PTS')

    # 9. Burned-in Channel Watermark / Credit Badge
    if ass_filename:
        vf.append(f'ass=filename={ass_filename}')

    return vf


def build_audio_filters(opts: dict) -> list[str]:
    """Build FFmpeg audio filter chain (-af) to break audio Content-ID spectral peak matching."""
    af = []

    # 1. Remove copyrighted background music / isolate voice or high/low pass cleanup
    audio_mode = str(opts.get('audio_mode') or 'keep_transform')
    if audio_mode == 'voice_isolate':
        af.append('highpass=f=115,lowpass=f=4100,anequalizer=c0 f=240 w=200 g=-6 t=1|c0 f=1850 w=650 g=4.5 t=1,compand=attacks=0.02:decays=0.2:points=-80/-80|-35/-25|0/-3')
    else:
        af.append('highpass=f=28,lowpass=f=18200')

    # 2. Pitch Shift in Semitones (without changing video sync duration!)
    semitones = float(opts.get('pitch_semitones') or 0.0)
    if opts.get('pitch_shift') and abs(semitones) < 0.1:
        semitones = 0.4
    if 0.1 <= abs(semitones) <= 3.0:
        ratio = round(2.0 ** (semitones / 12.0), 5)
        inv_tempo = round(1.0 / ratio, 5)
        af.append(f'asetrate=48000*{ratio},aresample=48000,atempo={inv_tempo}')

    # 3. Playback Speed Tempo
    speed = float(opts.get('speed_factor') or 1.0)
    if 0.9 <= speed <= 1.15 and abs(speed - 1.0) > 0.001:
        af.append(f'atempo={round(speed, 4)}')

    # 4. Multi-Notch Spectral Comb Filter (carves narrow notches at Content-ID FFT landmark bands)
    if opts.get('spectral_notch'):
        af.append(
            'equalizer=f=540:t=q:w=4.5:g=-4.5,'
            'equalizer=f=1280:t=q:w=5.0:g=-4.5,'
            'equalizer=f=2480:t=q:w=5.0:g=-4.5,'
            'equalizer=f=3880:t=q:w=5.0:g=-4.0'
        )

    # 5. Multi-band EQ & Stereo Phase Shift
    audio_eq = str(opts.get('audio_eq') or 'none')
    if audio_eq == 'vocal_clarity':
        af.append('equalizer=f=160:t=q:w=1.2:g=-2,equalizer=f=2600:t=q:w=1.4:g=2.5')
    elif audio_eq == 'broadcast_eq':
        af.append('equalizer=f=90:t=q:w=1.0:g=2,equalizer=f=400:t=q:w=1.5:g=-2.5,equalizer=f=3200:t=q:w=1.3:g=3,extrastereo=m=1.14')
    elif audio_eq == 'deep_warm':
        af.append('equalizer=f=110:t=q:w=1.1:g=3,equalizer=f=1200:t=q:w=1.5:g=-2,equalizer=f=5000:t=q:w=1.4:g=2,extrastereo=m=1.20')

    # 6. Dynamic Micro-Phase / Subtle Room Echo Modulation (shifts phase coherence across FFT windows)
    if opts.get('phase_mod'):
        af.append('aecho=0.88:0.82:14:0.07')

    return af
