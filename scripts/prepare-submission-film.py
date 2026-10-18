"""Prepare an editable submission project through Aftertake's own local API.

Actual UI captures must already exist. This script never composes video frames;
the Film editor renders the final movie when its Export button is pressed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import urllib.request
import uuid
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--url', default='http://127.0.0.1:4319')
args = parser.parse_args()
base = urlsplit(args.url)
if base.scheme != 'http' or base.hostname not in ['localhost', '127.0.0.1'] or base.username or base.password or base.path not in ['', '/'] or base.query or base.fragment:
    parser.error('Choose a local Aftertake studio URL.')
BASE = args.url.rstrip('/')
OUT = ROOT / 'examples/submission-film'
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'media').mkdir(exist_ok=True)


def api(path, payload=None, name=None):
    headers = {'Content-Type': 'application/octet-stream' if name else 'application/json'}
    body = payload if name else json.dumps(payload).encode() if payload is not None else None
    if name:
        from urllib.parse import quote
        path += '?name=' + quote(name)
    with urllib.request.urlopen(urllib.request.Request(BASE + path, data=body, headers=headers), timeout=250) as response:
        return json.load(response)


assets = api('/api/films/assets')
files = {}


def import_asset(relative, public_name):
    source = ROOT / relative
    target = OUT / 'media' / public_name
    shutil.copyfile(source, target)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    asset = next((item for item in assets if item['sha256'] == digest), None)
    if not asset:
        asset = api('/api/films/assets', target.read_bytes(), public_name)
        assets.append(asset)
    files[asset['id']] = {'path': str(target.relative_to(ROOT)).replace('\\', '/'), 'sha256': digest}
    return asset


captures = {
    'cue': ('.runtime/demo-captures/narrated-cue.png', '01-cue-editor.png'),
    'frame': ('.runtime/demo-captures/narrated-frame.png', '02-frame-editor.png'),
    'cinema': ('.runtime/demo-captures/narrated-cinema.png', '03-cinema.png'),
    'motion': ('.runtime/demo-captures/narrated-motion.png', '04-motion.png'),
    'recipes': ('.runtime/demo-captures/narrated-recipes.png', '05-recipes.png'),
    'film': ('.runtime/demo-captures/narrated-film.png', '06-film-editor.png'),
    'voice': ('.runtime/demo-captures/narrated-voice.png', '07-voice-editor.png'),
    'reveal': ('.runtime/demo-captures/narrated-reveal.png', '08-project-reveal.png'),
}
imported = {key: import_asset(*source) for key, source in captures.items()}
robot = import_asset('examples/signal/source.mp4', 'robot-source.mp4')
coast = import_asset('examples/coastal-kingdom/source.mp4', 'coast-source.mp4')
castle = import_asset('examples/coastal-kingdom/edited-first-frame.png', 'castle-frame.png')
examples = {case['slug']: case for case in json.loads((ROOT / 'examples/manifest.json').read_text())['cases']}
shots = []


def take(slug, length=4):
    case = examples[slug]
    digest = hashlib.sha256((ROOT / 'examples' / case['result']).read_bytes()).hexdigest()
    shots.append({'renderId': case['renderId'], 'start': 0, 'end': length, 'sha256': digest})


def footage(asset, length):
    shots.append({'assetId': asset['id'], 'start': 0, 'end': length, 'sha256': asset['sha256']})


take('castle-pullback'); footage(coast, 4); take('coastal-kingdom'); footage(imported['cue'], 4); take('coastal-kingdom')
take('winter-valley'); take('portal'); footage(imported['frame'], 4); footage(castle, 3)
take('crystal-forest'); take('crystal-transition'); footage(imported['cinema'], 4); take('castle-pullback')
take('quiet-approach', 3); footage(imported['motion'], 7); footage(robot, 4); take('signal')
footage(imported['recipes'], 7); footage(imported['film'], 7); footage(imported['voice'], 7)
take('coastal-kingdom'); take('winter-valley'); footage(imported['reveal'], 12); take('castle-pullback'); take('winter-valley', 2)

titles = []


def title(text, start, end, style='headline', position='bottom', animation='rise', color='#d5e991'):
    titles.append({'id': str(uuid.uuid5(uuid.NAMESPACE_URL, f'aftertake-demo:{start}:{text}')), 'text': text,
        'start': start, 'end': end, 'style': style, 'position': position, 'animation': animation, 'color': color})


title('Direct the impossible.', .4, 3.8, position='center')
title('AFTERTAKE / OPEN SOURCE CREATIVE STUDIO', .4, 3.8, 'kicker', 'top', 'fade')
title('Your footage.', 4.3, 7.8); title('Your direction.', 8.3, 11.8)
title('Paint where. Set when.', 12.3, 19.8, 'caption')
title('A season in a moment.', 20.3, 23.8); title('An opening elsewhere.', 24.3, 27.8)
title('Create the look in Qwen Image Edit.', 28.3, 34.8, 'caption')
title('Then bring it into motion.', 35.3, 38.8, 'caption')
title('Give your shot an ending.', 39.3, 42.8, 'caption')
title('Direct the camera.', 43.3, 50.8, 'caption')
title('STILL FRAME → NEW SHOT / LOCAL LTX-2.5', 51.1, 53.8, 'kicker', 'top')
title('Keep the gesture. Change the character.', 54.3, 60.8, 'caption')
title('ORIGINAL PROCEDURAL DRIVER', 61.2, 64.8, 'kicker', 'top')
title('NEW APPEARANCE / WAN ANIMATE 2', 65.2, 68.8, 'kicker', 'top')
title('Comfy SDK. Editable workflows.', 69.3, 75.8, 'caption')
title('Cut it here.', 76.3, 82.8); title('Title it. Voice it.', 83.3, 89.8)
title('Every part of the story.', 90.3, 97.8, 'caption')
title('One more thing.', 98.3, 101.5, position='center')
title('You have been watching\nan Aftertake project.', 101.7, 109.7, position='center')
title('CUT · TITLED · VOICED · EXPORTED IN AFTERTAKE', 102, 109.7, 'kicker', 'bottom', 'fade')
title('Make the next take yours.', 110.3, 115.6, position='center')
title('OPEN CODE / OPEN WEIGHTS / YOUR LOCAL ENGINE', 110.3, 115.6, 'kicker', 'top', 'fade')
title('FOOTAGE / DEAN DIEMERT · FLORIAN DELÉE · CURTIS ADAMS · MIKHAIL NILOV / PEXELS', 110.3, 115.6, 'kicker', 'bottom', 'fade')

narrations = [
    (.5, 11.8, 'Creative tools should let you direct the shot, and keep the work. Meet Aftertake, an open studio built with the Comfy Developer Platform.'),
    (12.3, 27.7, 'Start with your own footage. Paint what changes. Protect what stays. Then choose when a new world arrives. A lighthouse becomes a kingdom. Summer gives way to winter. One shot, your direction.'),
    (28.3, 42.7, 'Create an edited frame with Qwen Image Edit, then use it to guide the video. Or give your shot a destination with starting and ending frames. The images guide generation; review the result.'),
    (43.3, 53.7, 'Direct a new shot from a still. Choose a camera move, lens character, lighting, and color. Your controls become the actual generation prompt.'),
    (54.3, 68.7, 'For character work, create an appearance, then transfer a performance with Wan Animate. This is our own robot driving a knitted bear. Adjust motion strength, or confine the change with a painted cue.'),
    (69.3, 82.7, 'Every take keeps its recipe and executed workflow. The official Comfy S D K runs local open weight models. Fork the code, inspect the examples, and bring your own footage.'),
    (83.2, 97.7, 'Then finish the story here. Arrange the cuts. Add animated typography. Voice a script locally with Kokoro, or import your own recording. Export the film, and keep its editable project.'),
    (98.3, 109.7, 'And one more thing. This demo was cut, titled, voiced, and exported in Aftertake. You are looking at the project that made it.'),
    (110.1, 115.7, 'Open code. Open weights. Make the next take yours.'),
]
audio = []
for index, (start, end, text) in enumerate(narrations):
    asset = next((item for item in assets if item.get('narration', {}).get('text') == text and item['duration'] <= end-start), None)
    if not asset:
        for speed in [1.0, 1.1, 1.2, 1.3]:
            asset = api('/api/films/narration', {'text': text, 'voice': 'af_heart', 'speed': speed})
            assets.append(asset)
            if asset['duration'] <= end-start:
                break
        else:
            raise ValueError(f'Narration {index+1} does not fit its scene. Shorten the text.')
    target = OUT / 'media' / f'voice-{index+1:02d}.wav'
    with urllib.request.urlopen(BASE + asset['url']) as response:
        target.write_bytes(response.read())
    files[asset['id']] = {'path': str(target.relative_to(ROOT)).replace('\\','/'), 'sha256': asset['sha256']}
    audio.append({'assetId': asset['id'], 'start': start, 'sourceStart': 0, 'sourceEnd': asset['duration'], 'volume': 1,
        'sha256': asset['sha256'], 'asset': asset})
    print(f'Voice {index+1}: {asset["duration"]:.2f}s in {end-start:.2f}s scene', flush=True)

project = {'format': 'aftertake-film/2', 'name': "Aftertake — director's cut", 'aspect': 'landscape',
    'shots': shots, 'titles': titles, 'audio': audio, 'sourceVolume': .08, 'normalizeAudio': True, 'sourceFiles': files,
    'notes': 'Actual app captures and local outputs. Generation waits omitted. Generic synthetic narration from local Kokoro. Source footage and model credits: examples/manifest.json and docs/media-attribution.md.'}
(OUT / 'project.json').write_text(json.dumps(project, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
(OUT / 'narration.txt').write_text('\n\n'.join(f'{start:.1f}s — {end:.1f}s\n{text}' for start,end,text in narrations) + '\n', encoding='utf-8')
api('/api/films/resolve', project)
print(f'Prepared {len(shots)} cuts, {len(titles)} title layers and {len(audio)} voice clips. Import examples/submission-film/project.json in Film assembly; export there.')
