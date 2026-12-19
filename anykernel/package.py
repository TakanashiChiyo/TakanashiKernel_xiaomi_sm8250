#!/usr/bin/env python3
"""Package a built Image with an official AnyKernel3 framework checkout."""
import argparse
import gzip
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
if subprocess.check_output(['git', '-C', str(repo), 'status', '--porcelain'], text=True).strip():
    raise SystemExit('Commit the source changes before packaging')
image = a.image.read_bytes()
match = re.search(rb'Linux version ([^ ]+) ([^\x00\n]+)', image)
expected = f'4.19.325-g{commit}-takanashi-a17-perf'
if not match or match.group(1).decode() != expected:
    raise SystemExit('Image release does not match repository HEAD')
if b'(TakanashiChiyo@TakanashiChiyo-PC)' not in match.group():
    raise SystemExit('Unexpected build identity')
start = image.find(b'IKCFG_ST')
end = image.find(b'IKCFG_ED', start + 8)
if start < 0 or end < 0:
    raise SystemExit('Image has no embedded configuration')
config = gzip.decompress(image[start + 8:end])
required = [b'CONFIG_KSU=y', b'CONFIG_KSU_TAMPER_SYSCALL_TABLE=y',
            b'CONFIG_KSU_LSM_SECURITY_HOOKS=y', b'CONFIG_KSU_ENABLE_FULL_UID_CHECKS=y',
            b'CONFIG_MILLET=y', b'# CONFIG_KSU_SUSFS is not set',
            b'# CONFIG_KSU_SHELL_HAS_SU_ALWAYS is not set']
if any(line not in config.splitlines() for line in required):
    raise SystemExit('Image does not contain the expected KernelSU/Millet configuration')
script = (repo / 'anykernel/anykernel.sh').read_bytes()
entries = {'anykernel.sh': (script, 0o755), 'Image': (image, 0o644),
           'kernel.config': (config, 0o644),
           'KERNELSU-SOURCE.txt': ((repo / 'drivers/kernelsu/UPSTREAM.md').read_bytes(), 0o644),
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
    'Built-in root: MasMasBertelur/KernelSU, official Manager ABI v3.3.2 / 32777.\n'
    'Use the official KernelSU Manager; driver source is a downstream fork.\n'
    'KernelPatch/FolkPatch is not included. Existing ramdisk is left intact.\n'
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
