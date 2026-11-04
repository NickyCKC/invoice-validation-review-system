"""Record installed dependency versions/licences/checksums; no runtime bytes are copied."""
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
M2 = Path.home() / '.m2/repository'
NS = {'m': 'http://maven.apache.org/POM/4.0.0'}


def licenses(pom, visited=None):
    visited = set() if visited is None else visited
    if not pom.exists() or pom in visited:
        return []
    visited.add(pom)
    node = ET.parse(pom).getroot()
    own = [{'name': item.findtext('m:name', namespaces=NS), 'url': item.findtext('m:url', namespaces=NS)} for item in node.findall('m:licenses/m:license', NS)]
    if own:
        return own
    parent = node.find('m:parent', NS)
    if parent is None:
        return []
    group, artifact, version = [parent.findtext(f'm:{key}', namespaces=NS) for key in ['groupId', 'artifactId', 'version']]
    return licenses(M2 / group.replace('.', '/') / artifact / version / f'{artifact}-{version}.pom', visited)


def inventory():
    npm = []
    lock = json.loads((ROOT / 'package-lock.json').read_text())
    for path, info in lock['packages'].items():
        if 'node_modules/' not in path or info.get('link'):
            continue
        manifest = ROOT / path / 'package.json'
        if not manifest.exists():
            continue  # Other-platform optional binaries are not installed/audited here.
        metadata = json.loads(manifest.read_text(encoding='utf-8'))
        npm.append({'name': metadata['name'], 'version': metadata['version'], 'license': metadata.get('license'), 'integrity': info.get('integrity')})
    maven = []
    raw = (ROOT / '.local/dependency-tree.log').read_bytes()
    text = raw.decode('utf-16' if raw.startswith(b'\xff\xfe') else 'utf-8-sig')
    for group, artifact, version, scope in re.findall(r'([\w.-]+):([\w.-]+):jar:([^:\s]+):(compile|runtime|test)', text):
        base = M2 / group.replace('.', '/') / artifact / version
        jar = base / f'{artifact}-{version}.jar'
        maven.append({'coordinate': f'{group}:{artifact}:{version}', 'scope': scope, 'sha256': hashlib.sha256(jar.read_bytes()).hexdigest(), 'licenses': licenses(base / f'{artifact}-{version}.pom')})
    assert maven and npm
    assert all(item['license'] and item['integrity'] for item in npm)
    missing = [item['coordinate'] for item in maven if not item['licenses']]
    output = {'date': '2026-11-04', 'scope': 'Installed Windows npm packages and resolved application/test JARs; Maven plugins, browser binaries and other-platform optional packages are outside this inventory. Source POM licence metadata can be inherited and is not legal certification.', 'npm': sorted(npm, key=lambda x: x['name']), 'maven': sorted(maven, key=lambda x: x['coordinate']), 'missing_maven_licenses': missing}
    (ROOT / 'docs/dependency-inventory.json').write_text(json.dumps(output, indent=2) + '\n', encoding='utf-8')
    print(f'Inventoried {len(npm)} npm packages, {len(maven)} Maven JARs; missing Maven licences: {missing}')


if __name__ == '__main__':
    inventory()
