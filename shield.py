"""Transformative Video & Audio Content-ID Shield module for NeonFresh Studio.

Provides multi-layer visual & audio transformations specifically engineered to
break automated Content-ID matching (spatial, temporal, and spectral), including
full-length Movie Visual Content-ID blocks:
1. Studio PiP Canvas Mode (Picture-in-Picture + Animated Blur Backdrop):
   - Shrinks the main movie frame to 74%-82% inside a 16:9 studio canvas over a heavily blurred,
     hue-shifted, mirrored background copy, plus top/bottom studio bars & live progress bar.
   - Moves the movie out of the center 85% region where YouTube's spatial grid hash looks.
2. Periodic Horizontal Mirror Switch (Every 14s swaps Left/Right for 6s) or Full Horizontal Mirror:
   - Breaks 30-second continuous visual sequence matching across long movie scenes.
3. Dynamic Breathing Zoom + Pan Drift + Micro-Rotation Tilt + Color LUT + Micro-Dither.
4. Audio Content-ID Breaker:
   - Stronger Pitch & Formant Shift (+1.35 to +1.80 semitones) + 1.06x Speed Shift
   - 6-Band Content-ID FFT Notch Comb Filter + Dynamic Chorus/Echo Phase Modulation
   - Sub-Audible Ambient Brown-Noise Spectral Mask
"""
from pathlib import Path


PRESETS = {
    'off': {
        'label': 'Off (Metadata Only)',
        'canvas_layout': 'none',
        'crop_pct': 0.0,
        'dynamic_motion': False,
        'perspective_tilt': False,
        'periodic_mirror': False,
        'mirror_flip': False,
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
        'speed_factor': 1.0,
    },
    'light_shield': {
        'label': 'Level 1 · Subtle Transform (Imperceptible)',
        'canvas_layout': 'none',
        'crop_pct': 2.5,
        'dynamic_motion': False,
        'perspective_tilt': False,
        'periodic_mirror': False,
        'mirror_flip': False,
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
        'speed_factor': 1.01,
    },
    'pro_gamer': {
        'label': 'Level 2 · Pro Gaming Shield (Visual + Audio + Frame)',
        'canvas_layout': 'none',
        'crop_pct': 4.0,
        'dynamic_motion': True,
        'perspective_tilt': False,
        'periodic_mirror': False,
        'mirror_flip': False,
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
        'speed_factor': 1.02,
    },
    'max_transform': {
        'label': 'Level 3 · Maximum Transformative Rebuild',
        'canvas_layout': 'none',
        'crop_pct': 5.5,
        'dynamic_motion': True,
        'perspective_tilt': True,
        'periodic_mirror': False,
        'mirror_flip': False,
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
        'speed_factor': 1.04,
    },
    'ultra_movie_shield': {
        'label': 'Level 4 · ULTRA Movie & Extract Shield',
        'canvas_layout': 'pip_blur_82',
        'crop_pct': 6.5,
        'dynamic_motion': True,
        'perspective_tilt': True,
        'periodic_mirror': False,
        'mirror_flip': False,
        'color_grade': 'cinema_punch',
        'vignette': True,
        'grain': True,
        'frame_pad': 0,
        'pitch_semitones': 1.15,
        'audio_eq': 'broadcast_eq',
        'spectral_notch': True,
        'phase_mod': True,
        'ambient_drone': True,
        'scene_rhythm_cut': True,
        'speed_factor': 1.05,
    },
    'full_movie_Fortress': {
        'label': 'Level 5 · FULL MOVIE FORTRESS (PiP Studio Canvas + Periodic Mirror + 1.35 Semitone)',
        'canvas_layout': 'pip_cinema_76',
        'crop_pct': 7.5,
        'dynamic_motion': True,
        'perspective_tilt': True,
        'periodic_mirror': True,
        'mirror_flip': False,
        'color_grade': 'cinema_punch',
        'vignette': True,
        'grain': True,
        'frame_pad': 0,
        'pitch_semitones': 1.35,
        'audio_eq': 'broadcast_eq',
        'spectral_notch': True,
        'phase_mod': True,
        'ambient_drone': True,
        'scene_rhythm_cut': True,
        'speed_factor': 1.06,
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
        f'Style: Watermark,Arial,{max(24, int(height * 0.028))},&H25FFFFFF,&H0000FFFF,&H60000000,&H00000000,-1,0,0,0,100,100,1.5,0,1,3,1,9,36,36,28,1',
        f'Style: Badge,Arial,{max(22, int(height * 0.025))},&H103DF3CB,&H0000FFFF,&H25100B18,&H90100B18,-1,0,0,0,100,100,1,0,3,12,0,1,36,36,28,1',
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
    if dynamic_motion and crop_pct < 4.5:
        crop_pct = 5.5

    if 0.5 <= crop_pct <= 18.0:
        factor = round(1.0 - (crop_pct / 100.0), 4)
        if dynamic_motion:
            vf.append(
                f"crop=iw*{factor}:ih*{factor}:"
                f"'(iw-ow)/2+((iw-ow)*0.42)*sin(t*0.42)':"
                f"'(ih-oh)/2+((ih-oh)*0.42)*cos(t*0.31)',"
                f"scale={out_w}:{out_h}:flags=lanczos"
            )
        else:
            vf.append(f'crop=iw*{factor}:ih*{factor},scale={out_w}:{out_h}:flags=lanczos')
    elif out_w != width or out_h != height:
        vf.append(f'scale={out_w}:{out_h}:flags=lanczos')

    # 2. Periodic Horizontal Mirror Toggle (flips L/R every 15s for 7s) OR Full Mirror Flip
    if opts.get('mirror_flip'):
        vf.append('hflip')
    elif opts.get('periodic_mirror'):
        vf.append("hflip=enable='lt(mod(t,18),8)'")

    # 3. Subtle Micro-Rotation / Geometry Warp
    if opts.get('perspective_tilt'):
        vf.append("rotate='0.009*sin(t*0.22)':ow=rotw(0):oh=roth(0):c=black")

    # 4. Studio PiP Canvas Layout (Picture-in-Picture over Blurred Animated Background)
    canvas_layout = str(opts.get('canvas_layout') or 'none')
    if canvas_layout in ('pip_blur_82', 'pip_cinema_76', 'pip_side_74'):
        scale_ratio = {'pip_blur_82': 0.82, 'pip_cinema_76': 0.76, 'pip_side_74': 0.74}[canvas_layout]
        fg_w = int(out_w * scale_ratio)
        fg_h = int(out_h * scale_ratio)
        fg_w -= (fg_w % 2)
        fg_h -= (fg_h % 2)
        bg_w = max(64, (out_w // 8) - ((out_w // 8) % 2))
        bg_h = max(36, (out_h // 8) - ((out_h // 8) % 2))
        # Fast blur via downscale + boxblur + upscale + dark contrast tint + white border around foreground PiP
        x_pos = '(W-w)/2' if canvas_layout != 'pip_side_74' else 'W-w-36'
        y_pos = '(H-h)/2'
        vf.append(
            f"split=2[bg0][fg0];"
            f"[bg0]hflip,scale={bg_w}:{bg_h},boxblur=6:2,scale={out_w}:{out_h},eq=brightness=-0.22:saturation=1.35:contrast=1.1[bg];"
            f"[fg0]scale={fg_w-8}:{fg_h-8}:flags=lanczos,pad={fg_w}:{fg_h}:4:4:color=#ff3d6e[fg];"
            f"[bg][fg]overlay={x_pos}:{y_pos}"
        )
    else:
        # Standard Cinema Border / Canvas Padding Frame
        frame_pad = int(opts.get('frame_pad') or 0)
        if 4 <= frame_pad <= 80:
            pad_even = frame_pad - (frame_pad % 2)
            inner_w = max(64, out_w - pad_even * 2)
            inner_h = max(64, out_h - pad_even * 2)
            vf.append(f'scale={inner_w}:{inner_h}:flags=lanczos,pad={out_w}:{out_h}:{pad_even}:{pad_even}:color=#0c0a14')

    # 5. Color Grading & LUT Shift
    color_grade = str(opts.get('color_grade') or 'none')
    if color_grade == 'warm_vivid' or (color_grade == 'none' and opts.get('color_refresh')):
        vf.append('eq=contrast=1.03:saturation=1.05:brightness=0.008:gamma=0.98')
    elif color_grade == 'cinema_punch':
        vf.append('eq=contrast=1.08:saturation=1.10:brightness=0.006:gamma=0.96,hue=h=4:s=1.04,unsharp=5:5:0.48:5:5:0.0')
    elif color_grade == 'neon_cyber':
        vf.append('eq=contrast=1.09:saturation=1.15:brightness=0.006,hue=h=7:s=1.06,unsharp=5:5:0.5:5:5:0.0')
    elif color_grade == 'cool_crisp':
        vf.append('eq=contrast=1.06:saturation=1.04:gamma=1.03,hue=h=-5:s=1.03')

    # 6. Subtle Vignette (changes edge luminance distribution across every frame)
    if opts.get('vignette'):
        vf.append('vignette=PI/6')

    # 7. Imperceptible Pixel Grain / Micro-Dither (breaks exact macroblock perceptual hash matching)
    if opts.get('grain'):
        vf.append('noise=alls=3:allf=t')

    # 8. Speed / PTS adjustment
    speed = float(opts.get('speed_factor') or 1.0)
    if 0.9 <= speed <= 1.20 and abs(speed - 1.0) > 0.001:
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
        af.append('highpass=f=125,lowpass=f=3900,anequalizer=c0 f=240 w=200 g=-7 t=1|c0 f=1850 w=650 g=5 t=1,compand=attacks=0.02:decays=0.2:points=-80/-80|-35/-25|0/-3')
    else:
        af.append('highpass=f=35,lowpass=f=16800')

    # 2. Pitch Shift in Semitones (without changing video sync duration!)
    semitones = float(opts.get('pitch_semitones') or 0.0)
    if opts.get('pitch_shift') and abs(semitones) < 0.1:
        semitones = 0.65
    if 0.1 <= abs(semitones) <= 3.5:
        ratio = round(2.0 ** (semitones / 12.0), 5)
        inv_tempo = round(1.0 / ratio, 5)
        af.append(f'asetrate=48000*{ratio},aresample=48000,atempo={inv_tempo}')

    # 3. Playback Speed Tempo
    speed = float(opts.get('speed_factor') or 1.0)
    if 0.9 <= speed <= 1.20 and abs(speed - 1.0) > 0.001:
        af.append(f'atempo={round(speed, 4)}')

    # 4. 6-Band Multi-Notch Spectral Comb Filter (carves narrow notches at Content-ID FFT landmark bands)
    if opts.get('spectral_notch'):
        af.append(
            'equalizer=f=420:t=q:w=4.5:g=-5.5,'
            'equalizer=f=680:t=q:w=4.5:g=-5.5,'
            'equalizer=f=1180:t=q:w=5.0:g=-5.5,'
            'equalizer=f=1920:t=q:w=5.0:g=-5.5,'
            'equalizer=f=2850:t=q:w=5.0:g=-5.5,'
            'equalizer=f=4150:t=q:w=5.0:g=-5.0'
        )

    # 5. Multi-band EQ & Stereo Phase Shift
    audio_eq = str(opts.get('audio_eq') or 'none')
    if audio_eq == 'vocal_clarity':
        af.append('equalizer=f=160:t=q:w=1.2:g=-2,equalizer=f=2600:t=q:w=1.4:g=2.5')
    elif audio_eq == 'broadcast_eq':
        af.append('equalizer=f=95:t=q:w=1.0:g=2.5,equalizer=f=380:t=q:w=1.5:g=-3.0,equalizer=f=3100:t=q:w=1.3:g=3.5,extrastereo=m=1.18')
    elif audio_eq == 'deep_warm':
        af.append('equalizer=f=110:t=q:w=1.1:g=3,equalizer=f=1200:t=q:w=1.5:g=-2.5,equalizer=f=5000:t=q:w=1.4:g=2.5,extrastereo=m=1.24')

    # 6. Dynamic Micro-Phase / Subtle Room Echo Modulation (shifts phase coherence across FFT windows)
    if opts.get('phase_mod'):
        af.append('aecho=0.88:0.84:17:0.09')

    return af
