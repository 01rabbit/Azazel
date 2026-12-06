from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo
import json
import re
import subprocess
import sys
import tarfile
import tempfile


def sha(data):
    return sha256(data).hexdigest()


def require(condition, context):
    if not condition:
        raise ValueError(context)


nomination_dir, evidence, dest = map(Path, sys.argv[1:])
nomination = json.loads((nomination_dir / 'nomination.json').read_bytes())
archive = nomination['files']['nexus']
archive_bytes = (nomination_dir / 'files' / archive['name']).read_bytes()
require(sha(archive_bytes) == archive['sha256'] ==
        '59659ad4666ec9604cc186554d10b84ff655d55f58203f8609fefd65b76a280e', archive)
require(nomination['debian_profile'] == 'debian-wifi-amd64', nomination)
notices = {}
wheels = []
elf = {}
with tarfile.open(fileobj=BytesIO(archive_bytes), mode='r:gz') as bundle:
    manifest_bytes = bundle.extractfile('MANIFEST.json').read()
    artifacts = json.loads(manifest_bytes)['artifacts']
    records = [item for item in artifacts if item['kind'] == 'wheel']
    require(len(records) == 11 and {item['path'] for item in records} ==
            {name for name in bundle.getnames() if name.endswith('.whl')}, 'wheel set')
    project_license = bundle.extractfile('source/LICENSE').read()
    for record in records:
        wheel_bytes = bundle.extractfile(record['path']).read()
        requirement = record['requirement']
        wheel = Path(record['path']).name
        require(len(wheel_bytes) == record['size'] and sha(wheel_bytes) == record['sha256'], wheel)
        nominated = nomination['nexus_wheels'].get(requirement.split('==')[0])
        require(nominated is None or sha(wheel_bytes) == nominated, wheel)
        delivered = []
        with ZipFile(BytesIO(wheel_bytes)) as members:
            require(members.testzip() is None, wheel)
            for member in members.infolist():
                if member.is_dir():
                    continue
                name = member.filename
                data = members.read(member)
                if re.search(r'(?:^|/)(?:licenses?/|license(?:[.-]|$)|notice(?:[.-]|$)|copyright(?:[.-]|$)|authors(?:[.-]|$)|copying(?:[.-]|$))', name, re.I):
                    path = f'wheels/{wheel}/{name}'
                    notices[path] = data
                    delivered.append({'wheel_member': name, 'path': path, 'sha256': sha(data)})
                    if requirement.startswith('azazel-nexus=='):
                        require(data == project_license, 'Nexus LICENSE mismatch')
                if data.startswith(b'\x7fELF'):
                    with tempfile.NamedTemporaryFile(dir=dest.parent) as obj:
                        obj.write(data)
                        obj.flush()
                        dynamic = subprocess.check_output(['readelf', '-d', obj.name], text=True)
                        if requirement == 'pyyaml==6.0.3':
                            symbols = subprocess.check_output(['readelf', '--dyn-syms', '--wide', obj.name], text=True)
                            require('yaml_get_version' in symbols and b'0.2.5\x00' in data
                                    and 'libyaml' not in dynamic, 'LibYAML read-back')
                    elf[requirement] = {'member': name, 'wheel_sha256': sha(wheel_bytes),
                                        'elf_sha256': sha(data), 'needed': re.findall(r'Shared library: \[(.*?)\]', dynamic)}
        if requirement.startswith('azazel-nexus-runtime=='):
            require(not delivered, 'Runtime wheel notice set changed')
            path = f'wheels/{wheel}/LICENSE.from-Nexus-source'
            notices[path] = project_license
            delivered.append({'outer_archive_member': 'source/LICENSE', 'path': path, 'sha256': sha(project_license)})
        require(delivered, wheel)
        wheels.append({'requirement': requirement, 'filename': wheel, 'sha256': sha(wheel_bytes), 'notices': delivered})

historical_native = {
    'pyyaml==6.0.3': ('0f29edc409a6392443abf94b9cf89ce99889a1dd5376d94316ae5145dfedd5d6',
                     '3f91601d7da50f3d1521e807f04820be198ccaedc2a89094d69031cf8928d8af'),
    'pydantic-core==2.46.5': ('6f7b393a8b3da82f5c1fc0751e6d01ac6c55b93c18226a60bdfba4a724efafd1',
                            'c63bccc94fa837683c2bc9f006f3dbe87f0252893135e055e12b7bf8213228ad'),
}
require(set(elf) == set(historical_native) | {'azazel-nexus-runtime==0.0.1.dev0'}, elf)
for requirement, (wheel_sha, elf_sha) in historical_native.items():
    require((elf[requirement]['wheel_sha256'], elf[requirement]['elf_sha256']) == (wheel_sha, elf_sha), requirement)

native_notices = {}
evidence_names = {
    'pydantic-core-native-wheel-amd64.spdx.json', 'pydantic-core-elf-crate-paths.txt',
    'pydantic-core-sdist-cargo.lock', 'pydantic-core-amd64-source-graph.json',
}
copied_evidence = set()
for line in (evidence / 'evidence.sha256').read_text().splitlines():
    expected, original = line.split('  ', 1)
    original = original.removeprefix('./')
    if original.startswith(('license-sidecar/wheels/libyaml-0.2.5/', 'license-sidecar/wheels/pydantic-core-rust/')):
        path = 'native/' + original.removeprefix('license-sidecar/wheels/')
        native_notices[path] = {'original_evidence_path': original, 'sha256': expected}
    elif original in evidence_names:
        path = 'evidence/' + original
        copied_evidence.add(original)
    else:
        continue
    data = (evidence / original).read_bytes()
    require(sha(data) == expected, original)
    notices[path] = data
require(copied_evidence == evidence_names, 'Missing Pydantic evidence')
require('native/libyaml-0.2.5/License' in native_notices and len(native_notices) > 150, 'Missing vetted native notices')
inventory = {
    'schema': 'cf20-wheel-notice-companion/v1', 'status': 'internal-local-candidate',
    'profile': nomination['debian_profile'], 'nexus_revision': nomination['nexus_revision'],
    'nexus_archive': archive, 'nexus_manifest_sha256': sha(manifest_bytes),
    'wheels': wheels, 'native_objects': elf, 'native_notices': native_notices,
}
notices['inventory.json'] = (json.dumps(inventory, indent=2, sort_keys=True) + '\n').encode()
notices['NOTICE.md'] = Path(__file__).with_name('NOTICE.md').read_bytes()
notices['SHA256SUMS'] = ''.join(f'{sha(data)}  {name}\n' for name, data in sorted(notices.items())).encode()
with ZipFile(dest, 'w') as output:
    for name, data in sorted(notices.items()):
        member = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
        member.create_system = 3
        member.external_attr = 0o100644 << 16
        output.writestr(member, data)
with ZipFile(dest) as readback:
    require(readback.testzip() is None and set(readback.namelist()) == set(notices), 'companion read-back')
    require(all(readback.read(name) == data for name, data in notices.items()), 'companion member mismatch')
print(f'{sha(dest.read_bytes())}  {dest}')
print(f'{len(wheels)} wheels, {len(elf)} ELF objects, {len(native_notices)} vetted native notice files, {len(notices)} ZIP members')
