#!/usr/bin/env python3
"""Package a built Image with an official AnyKernel3 framework checkout."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import zipfile

p = argparse.ArgumentParser()
p.add_argument('--framework', type=Path, required=True)
p.add_argument('--image', type=Path, required=True)
p.add_argument('--out', type=Path, required=True)
a = p.parse_args()
repo = Path(__file__).resolve().parent.parent
commit = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', '--short=12', 'HEAD'], text=True).strip()
image = a.image.read_bytes()
match = re.search(rb'Linux version ([^ ]+) ([^\x00\n]+)', image)
expected = f'4.19.325-g{commit}-takanashi-a17-perf'
if not match or match.group(1).decode() != expected:
    raise SystemExit('Image release does not match repository HEAD')
if b'(TakanashiChiyo@TakanashiChiyo-PC)' not in match.group():
    raise SystemExit('Unexpected build identity')
script = (repo / 'anykernel/anykernel.sh').read_bytes()
entries = {'anykernel.sh': (script, 0o755), 'Image': (image, 0o644),
           'VERSION': ((expected + '\n').encode(), 0o644),
           'Image.sha256': ((hashlib.sha256(image).hexdigest() + '  Image\n').encode(), 0o644)}
for name in ['LICENSE', 'META-INF/com/google/android/update-binary',
             'META-INF/com/google/android/updater-script']:
    entries[name] = ((a.framework / name).read_bytes(), 0o755 if name.endswith('update-binary') else 0o644)
for f in (a.framework / 'tools').iterdir():
    if f.is_file():
        entries['tools/' + f.name] = (f.read_bytes(), 0o755)
entries['README.txt'] = ((f'TakanashiKernel by TakanashiChiyo\n{expected}\n'
    'Xiaomi Mi 10S (thyme), HyperOS 4 / Android 17.\n'
    'Flash in an unlocked-device compatible recovery. Updates current boot slot only.\n'
    'Preserves the installed boot ramdisk, parameters and device tree data.\n'
    'No vendor, vbmeta or opposite-slot write. Back up boot before installation.\n'
    'This package does not include KernelPatch/FolkPatch. Kernel-integrated Root patches\n'
    'must be reapplied after replacing the kernel. Existing ramdisk is left intact.\n'
    'Framework: https://github.com/osm0sis/AnyKernel3 (GPL-3.0); LICENSE included.\n').encode(), 0o644)
a.out.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(a.out, 'x', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for name, (data, mode) in sorted(entries.items()):
        info = zipfile.ZipInfo(name)
        info.create_system = 3
        info.external_attr = (0o100000 | mode) << 16
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, data)
with zipfile.ZipFile(a.out) as z:
    assert z.testzip() is None
    assert z.read('Image') == image
print(a.out)
print(hashlib.sha256(a.out.read_bytes()).hexdigest())
