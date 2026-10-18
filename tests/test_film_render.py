"""Decode an actual export to verify title timing, cuts, sound and provenance."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import wave
import av
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('film_renderer', ROOT / 'scripts/render-film.py')
renderer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)


class FilmRenderTest(unittest.TestCase):
    def test_real_frames_audio_timing_and_embedded_project(self):
        with tempfile.TemporaryDirectory(prefix='aftertake-film-render-') as temporary:
            folder = Path(temporary)
            Image.new('RGB', (640, 360), '#123456').save(folder / 'blue.png')
            Image.new('RGB', (640, 360), '#652314').save(folder / 'red.png')
            signal = (np.sin(np.arange(24000) * 2 * np.pi * 440 / 24000) * 8000).astype('<i2')
            with wave.open(str(folder / 'voice.wav'), 'wb') as audio:
                audio.setparams((1, 2, 24000, 0, 'NONE', 'not compressed'))
                audio.writeframes(signal.tobytes())
            title = {'text': 'Made here.\nVoice + type #1', 'start': .25, 'end': .875, 'style': 'headline',
                'position': 'center', 'animation': 'fade', 'color': '#d5e991'}
            manifest = {'format': 'aftertake-film/2', 'name': 'Type = picture; sound #1', 'titles': [title]}
            target = folder / 'result.mp4'
            renderer.assemble({'output': str(target), 'width': 640, 'height': 360,
                'shots': [{'source': str(folder / name), 'kind': 'image', 'start': 0, 'end': 1} for name in ['blue.png', 'red.png']],
                'titles': [title], 'fonts': str(ROOT / 'public/fonts'), 'sourceVolume': 0,
                'audio': [{'source': str(folder / 'voice.wav'), 'start': 1, 'sourceStart': 0, 'sourceEnd': 1, 'volume': .7}],
                'manifest': manifest})
            with av.open(str(target)) as container:
                self.assertEqual(json.loads(container.metadata['comment']), manifest)
                frames = [frame.to_ndarray(format='rgb24') for frame in container.decode(video=0)]
            self.assertEqual(len(frames), 48)
            # The title appears only within its interval; the second shot is red.
            self.assertGreater(np.abs(frames[13].astype(float)-frames[0]).mean(), 4)
            self.assertLess(np.abs(frames[23].astype(float)-frames[0]).mean(), 2)
            self.assertGreater(frames[30][:,:,0].mean(), frames[30][:,:,2].mean()+40)
            with av.open(str(target)) as container:
                sound = np.concatenate([frame.to_ndarray() for frame in container.decode(audio=0)], axis=1)
            self.assertLess(np.abs(sound[:,:40000]).max(), .001)
            self.assertGreater(np.abs(sound[:,60000:80000]).mean(), .03)
            # Mastering is an actual render option, and must retain the movie
            # length and audio layout while increasing this quiet test signal.
            normalized = folder / 'normalized.mp4'
            renderer.assemble({'output': str(normalized), 'width': 640, 'height': 360,
                'shots': [{'source': str(folder / 'blue.png'), 'kind': 'image', 'start': 0, 'end': 2}],
                'titles': [], 'fonts': str(ROOT / 'public/fonts'), 'sourceVolume': 0, 'normalizeAudio': True,
                'audio': [{'source': str(folder / 'voice.wav'), 'start': 1, 'sourceStart': 0, 'sourceEnd': 1, 'volume': .15}],
                'manifest': {**manifest, 'normalizeAudio': True}})
            with av.open(str(normalized)) as container:
                self.assertEqual(container.streams.audio[0].rate, 48000)
                mastered = np.concatenate([frame.to_ndarray() for frame in container.decode(audio=0)], axis=1)
            self.assertGreater(np.abs(mastered[:,60000:80000]).mean(), .04)
            self.assertLess(np.abs(mastered).max(), .9)
            with av.open(str(normalized)) as container:
                self.assertEqual(sum(1 for _ in container.decode(video=0)), 48)


if __name__ == '__main__':
    unittest.main()
