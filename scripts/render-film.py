"""Aftertake's CPU film renderer: cuts, stills, timed typography and voiceover."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import av
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageOps


def title_image(title, width, height, fonts):
    scale = width / 1280
    size = round({'headline': 72, 'caption': 32, 'kicker': 23}[title['style']] * scale)
    font = ImageFont.truetype(str(Path(fonts) / ('manrope.ttf' if title['style'] == 'headline' else 'dm-sans.ttf')), size)
    if title['style'] == 'headline':
        font.set_variation_by_axes([700])
    image = Image.new('RGBA', (width, height))
    draw = ImageDraw.Draw(image)
    lines = []
    for paragraph in title['text'].split('\n'):
        line = ''
        for word in paragraph.split():
            candidate = (line + ' ' + word).strip()
            if draw.textlength(candidate, font=font) > width * .82 and line:
                lines.append(line)
                line = word
            else:
                line = candidate
        lines.append(line)
    text = '\n'.join(lines)
    box = draw.multiline_textbbox((0, 0), text, font=font, spacing=round(size * .22), align='center')
    text_height = box[3] - box[1]
    y = {'top': height * .12, 'center': (height - text_height) / 2, 'bottom': height * .86 - text_height}[title['position']]
    x = (width - (box[2] - box[0])) / 2
    pad = round(16 * scale)
    draw.rounded_rectangle((max(0, x-pad), y-pad, min(width, width-x+pad), y+text_height+pad), radius=round(8*scale), fill=(12, 18, 11, 205))
    draw.multiline_text((x, y-box[1]), text, font=font, spacing=round(size*.22), align='center', fill=title['color'])
    return image


def assemble(settings):
    output = Path(settings['output'])
    width, height = settings['width'], settings['height']
    binary = imageio_ffmpeg.get_ffmpeg_exe()
    def run(arguments):
        try:
            subprocess.run([binary, '-v', 'error', '-y', '-threads', '2', *arguments], check=True, capture_output=True,
                timeout=540, creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        except subprocess.CalledProcessError as error:
            raise RuntimeError(error.stderr.decode('utf-8', errors='replace')[-6000:]) from error
    with tempfile.TemporaryDirectory(prefix='aftertake-film-', dir=output.parent) as temporary:
        folder = Path(temporary)
        total_frames = 0
        segments = []
        for index, shot in enumerate(settings['shots']):
            still = shot.get('kind') == 'image'
            audio = False
            if not still:
                with av.open(shot['source']) as container:
                    audio = bool(container.streams.audio)
                    video = container.streams.video[0]
                    available = float(video.duration * video.time_base) if video.duration else float(container.duration or 0) / av.time_base
                    if shot['end'] > available + 1 / 24:
                        raise ValueError('A film trim ends after its footage.')
            if shot['start'] < 0 or shot['end'] - shot['start'] < .25:
                raise ValueError('A film trim falls outside its footage.')
            count = round((shot['end'] - shot['start']) * 24)
            duration = count / 24
            total_frames += count
            source = shot['source']
            if still:
                source = str(folder / f'still-{index}.png')
                with Image.open(shot['source']) as opened:
                    ImageOps.exif_transpose(opened).convert('RGB').save(source)
            args = ['-loop', '1', '-framerate', '24', '-i', source] if still else ['-ss', str(shot['start']), '-i', source]
            filters = [f'[0:v:0]scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,'
                f'pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=0x141815,setsar=1,fps=24,tpad=stop_mode=clone:stop_duration=1,'
                f'trim=end_frame={count},setpts=N/(24*TB)[v]']
            audio_input = '[0:a:0]aresample=48000,aformat=channel_layouts=stereo,apad' if audio else 'anullsrc=r=48000:cl=stereo'
            filters.append(f'{audio_input},atrim=duration={duration},asetpts=N/SR/TB[a]')
            # Intermediate AAC adds encoder priming and padding at every cut.
            # Concatenating those packets can break the mix clock and truncate
            # narration when loudnorm buffers its opening analysis window. PCM
            # keeps each cut sample-exact; encode AAC only in the final movie.
            segment = folder / f'shot-{index:03d}.mov'
            run([*args, '-filter_complex_threads', '2', '-filter_complex', ';'.join(filters), '-map', '[v]', '-map', '[a]',
                '-c:v', 'libx264', '-threads', '2', '-crf', '18', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-r', '24',
                '-fps_mode', 'cfr', '-c:a', 'pcm_s16le', '-t', str(duration), str(segment)])
            segments.append((segment, duration))
        # Explicit cut durations keep every join on the 24 fps timeline.
        (folder / 'cuts.txt').write_text(''.join(f"file '{segment.name}'\nduration {duration:.9f}\n" for segment, duration in segments), encoding='utf-8')
        base = folder / 'cuts.mov'
        run(['-f', 'concat', '-safe', '0', '-i', str(folder / 'cuts.txt'), '-c', 'copy', str(base)])
        duration = total_frames / 24
        # Disable the unused PCM stream during picture processing. FFmpeg's
        # demux queue can otherwise stall behind timed overlays on long films.
        arguments = ['-an', '-i', str(base)]
        filters = []
        previous = '[0:v:0]'
        for index, title in enumerate(settings.get('titles', [])):
            image = folder / f'title-{index}.png'
            title_image(title, width, height, settings['fonts']).save(image)
            length = title['end'] - title['start']
            arguments += ['-loop', '1', '-framerate', '24', '-t', str(length), '-threads', '1', '-i', str(image)]
            fade = min(.25, (title['end'] - title['start']) / 3)
            chain = f'[{index+1}:v:0]format=rgba'
            if title.get('animation') != 'none':
                chain += f",fade=t=in:st=0:d={fade}:alpha=1,fade=t=out:st={length-fade}:d={fade}:alpha=1"
            filters.append(chain + f",setpts=PTS+{title['start']}/TB[title{index}]")
            y = f"'-18*(1-min(1,max(0,(t-{title['start']})/.35)))'" if title.get('animation') == 'rise' else '0'
            filters.append(f"{previous}[title{index}]overlay=x=0:y={y}:eof_action=pass:repeatlast=0:enable='gte(t,{title['start']})*lt(t,{title['end']})'[v{index}]")
            previous = f'[v{index}]'
        filters.append(f'{previous}null[video]')
        # Master audio independently. Loudness analysis needs several seconds
        # of lookahead; combining it with many timed overlay inputs can stall
        # the video/audio demux queues before the first output frame.
        audio_arguments = ['-i', str(base)]
        audio_filters = [f"[0:a:0]aresample=48000,asetpts=N/SR/TB,volume={settings.get('sourceVolume', 1)}[sourceaudio]"]
        audio_links = ['[sourceaudio]']
        input_index = 1 + len(settings.get('titles', []))
        for index, audio in enumerate(settings.get('audio', [])):
            audio_arguments += ['-i', audio['source']]
            delay = round(audio['start'] * 48000)
            audio_filters.append(f"[{index+1}:a:0]atrim=start={audio['sourceStart']}:end={audio['sourceEnd']},"
                f"asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={audio['volume']},adelay={delay}S:all=1[voice{index}]")
            audio_links.append(f'[voice{index}]')
        mastering = 'loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,' if settings.get('normalizeAudio') else ''
        audio_filters.append(''.join(audio_links) + f'amix=inputs={len(audio_links)}:duration=first:normalize=0,alimiter=limit=0.95:level=0,{mastering}atrim=duration={duration},asetpts=N/SR/TB[audio]')
        master = folder / 'mix.wav'
        run([*audio_arguments, '-filter_complex_threads', '2', '-filter_complex', ';'.join(audio_filters),
            '-map', '[audio]', '-c:a', 'pcm_s16le', '-t', str(duration), str(master)])
        arguments += ['-i', str(master)]
        (folder / 'filters.txt').write_text(';'.join(filters), encoding='utf-8')
        metadata = json.dumps(settings['manifest'], separators=(',', ':'))
        for character in ['\\', '=', ';', '#', '\n']:
            metadata = metadata.replace(character, '\\' + character)
        (folder / 'manifest.txt').write_text(';FFMETADATA1\ncomment=' + metadata + '\n', encoding='utf-8')
        metadata_index = input_index + 1
        target = folder / 'film.mp4'
        run([*arguments, '-f', 'ffmetadata', '-i', str(folder / 'manifest.txt'), '-filter_complex_threads', '2',
            '-filter_complex_script', str(folder / 'filters.txt'), '-map', '[video]', '-map', f'{input_index}:a:0',
            '-c:v', 'libx264', '-threads', '2', '-crf', '20', '-preset', 'fast', '-pix_fmt', 'yuv420p',
            '-r', '24', '-fps_mode', 'cfr', '-c:a', 'aac', '-b:a', '192k', '-t', str(duration),
            '-map_metadata', str(metadata_index), '-movflags', '+faststart', str(target)])
        os.replace(target, output)


if __name__ == '__main__':
    assemble(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')))
