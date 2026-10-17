"""Package a prebuilt static editor, reviewed media and complete source for hosting."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--source-ref', default='HEAD')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = Path(args.output).resolve()
    if root not in output.parents or output == root:
        raise ValueError('The showcase output must stay inside this checkout.')
    revision = subprocess.check_output(['git', 'rev-parse', '--verify', '--end-of-options', args.source_ref + '^{commit}'], cwd=root, text=True).strip()
    snapshot = json.loads((output / 'studio/snapshot.json').read_text(encoding='utf-8'))
    if snapshot['mediaRevision'] != revision or not all(url.startswith('../examples/') for url in snapshot['media'].values()):
        raise ValueError('Build the editor for this source revision with --media-base=../examples/ first.')
    raw = subprocess.check_output(['git', 'archive', '--format=tar', revision], cwd=root)
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        blobs = {item.name: archive.extractfile(item).read() for item in archive.getmembers() if item.isfile()}
    expected = {}
    for line in subprocess.check_output(['git', 'ls-tree', '-rz', revision], cwd=root).split(b'\0'):
        if line:
            metadata, name = line.split(b'\t', 1)
            _, kind, digest = metadata.split()
            if kind == b'blob':
                expected[name.decode()] = digest.decode()
    if set(blobs) != set(expected):
        raise ValueError('Source archive does not contain the exact tracked file set.')
    for name, data in blobs.items():
        digest = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        if expected[name] != digest:
            raise ValueError('Source archive blob mismatch: ' + name)
    manifest = json.loads(blobs['examples/manifest.json'])
    for item in manifest['files']:
        data = blobs['examples/' + item['source']]
        if len(data) != item['size'] or hashlib.sha256(data).hexdigest() != item['sha256']:
            raise ValueError('Example checksum mismatch: ' + item['source'])
    for name, data in blobs.items():
        if name.startswith('docs/assets/') or name.startswith('examples/'):
            relative = name.removeprefix('docs/') if name.startswith('docs/') else name
            destination = (output / relative).resolve()
            if output not in destination.parents:
                raise ValueError('Asset path escapes output: ' + name)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
    # Keep each independently extractable ZIP comfortably below the static host's
    # per-file limit. All application code and JSON workflows go into part one.
    cap = 20 * 1024 * 1024
    groups = [[]]
    sizes = [0]
    binary = {'.mp4', '.png', '.jpg', '.jpeg', '.ttf'}
    for name in sorted(blobs, key=lambda name: (Path(name).suffix.lower() in binary, name)):
        data = blobs[name]
        if len(data) > cap:
            raise ValueError('Source file exceeds package part size: ' + name)
        if sizes[-1] + len(data) > cap:
            groups.append([])
            sizes.append(0)
        groups[-1].append(name)
        sizes[-1] += len(data)
    downloads = output / 'downloads'
    downloads.mkdir(exist_ok=True)
    parts = []
    for index, names in enumerate(groups, 1):
        filename = f'aftertake-source-{index}-of-{len(groups)}.zip'
        target = downloads / filename
        with zipfile.ZipFile(target, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for name in names:
                archive.writestr(name, blobs[name])
        with zipfile.ZipFile(target) as archive:
            for name in names:
                if archive.read(name) != blobs[name]:
                    raise ValueError('Source package verification failed: ' + name)
        parts.append({'file': filename, 'bytes': target.stat().st_size, 'sha256': hashlib.sha256(target.read_bytes()).hexdigest(), 'files': len(names)})
    source_index = {'format': 'aftertake-source-parts/1', 'sourceCommit': revision, 'files': len(blobs), 'parts': parts,
                    'instructions': 'Download every ZIP and extract them into the same empty folder. These are independent ZIPs with different files. Model weights are separate. Use a Git checkout for history-dependent development checks.'}
    (downloads / 'source-packages.json').write_text(json.dumps(source_index, indent=2) + '\n', encoding='utf-8')
    links = ' · '.join(f'<a href="downloads/{part["file"]}" download>Part {i}</a>' for i, part in enumerate(parts, 1))
    section = '<section class="details" aria-label="Complete source downloads"><p><strong>Complete source snapshot, workflows and media.</strong><br/>' + links + '<br/>Download every part and extract them into the same empty folder. Model weights are separate.</p><p>App code is MIT; media and models retain their own licenses. <a href="downloads/source-packages.json">Package checksums and instructions</a></p></section>\n'
    page = blobs['docs/index.html'].decode('utf-8')
    if page.count('</main>') != 1:
        raise ValueError('Unexpected landing-page structure.')
    (output / 'index.html').write_text(page.replace('</main>', section + '</main>'), encoding='utf-8')
    proof = {'format': 'aftertake-showcase/1', 'sourceCommit': revision, 'examples': len(manifest['cases']),
             'manifestAssets': len(manifest['files']), 'allSourceBlobsVerified': True, 'sourceParts': parts,
             'demoSHA256': hashlib.sha256(blobs['docs/assets/aftertake-demo.mp4']).hexdigest(),
             'portraitSHA256': hashlib.sha256(blobs['docs/assets/aftertake-portrait-teaser.mp4']).hexdigest()}
    (output / 'showcase.json').write_text(json.dumps(proof, indent=2) + '\n', encoding='utf-8')
    for path in output.rglob('*'):
        if path.is_file() and path.stat().st_size >= 25 * 1024 * 1024:
            raise ValueError('Static asset exceeds host file size limit: ' + str(path))
    print(json.dumps(proof, indent=2))


if __name__ == '__main__':
    main()
