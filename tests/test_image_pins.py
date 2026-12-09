"""Credential-free checks that the runtime image inputs are pinned (B05)."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
VERSION = re.compile(r'\d+\.\d+\.\d+(?:-[A-Za-z0-9]+)?')
SHA256 = re.compile(r'[0-9a-f]{64}')


def args(recipe):
    return dict(re.findall(r'^ARG ([A-Z_0-9]+)=(\S+)$', recipe, re.MULTILINE))


def violations(recipe, tested_cli):
    """Return every pin, architecture or transport violation in a recipe."""
    found = []
    values = args(recipe)
    bases = [line.split()[1] for line in recipe.splitlines() if line.startswith('FROM ')]
    if len(bases) != 1 or not re.fullmatch(r'[a-z0-9./:-]+@sha256:[a-f0-9]{64}', bases[0]):
        found.append('base image is not pinned by digest')
    if '/latest/' in recipe or '@latest' in recipe:
        found.append('floating latest input')
    version = values.get('ACLI_VERSION', '')
    if not VERSION.fullmatch(version):
        found.append('ACLI_VERSION is not an exact version: ' + version)
    tested = re.match(r'(\d+\.\d+\.\d+(?:-[A-Za-z0-9]+)?)\b', tested_cli)
    if not tested or tested[1] != version:
        found.append(f'pinned ACLI {version or "(none)"} differs from policy tested.cli {tested_cli!r}')
    for arch in ('AMD64', 'ARM64'):
        digest = values.get('ACLI_SHA256_' + arch, '')
        if not SHA256.fullmatch(digest):
            found.append(f'missing or invalid SHA-256 for {arch}')
    if values.get('ACLI_SHA256_AMD64') == values.get('ACLI_SHA256_ARM64'):
        found.append('the two architectures share one checksum')
    if 'ARG TARGETARCH' not in recipe or 'case "$TARGETARCH"' not in recipe:
        found.append('image does not select by target architecture')
    for arch in ('amd64', 'arm64'):
        if f'{arch}) sha="$ACLI_SHA256_{arch.upper()}" ;;' not in recipe:
            found.append(f'architecture {arch} is not bound to its own checksum')
    if 'acli_${ACLI_VERSION}_linux_${TARGETARCH}.tar.gz' not in recipe:
        found.append('versioned architecture artifact is not used')
    if 'sha256sum --check --status' not in recipe:
        found.append('downloaded artifact is not verified')
    if re.search(r'curl[^\n]*\|\s*(?:ba)?sh', recipe):
        found.append('remote installer script is executed')
    # OpenSpec comes from the operator toolchain library, never from the image.
    for name in ('OPENSPEC_VERSION', '@fission-ai/openspec'):
        if name in recipe:
            found.append('OpenSpec is bundled in the image: ' + name)
    return found


class ImagePinTests(unittest.TestCase):
    def setUp(self):
        self.recipe = (ROOT / 'Containerfile').read_text()
        self.tested_cli = json.loads((ROOT / 'agent/policies/default.json').read_text())['tested']['cli']

    def test_shipped_recipe_is_pinned_and_matches_policy(self):
        self.assertEqual(violations(self.recipe, self.tested_cli), [])
        self.assertEqual(args(self.recipe)['ACLI_VERSION'], self.tested_cli.split()[0])
        self.assertNotIn('npm install', self.recipe)
        self.assertNotIn('openspec', self.recipe.lower())

    def test_floating_and_drifted_inputs_are_rejected(self):
        version = args(self.recipe)['ACLI_VERSION']
        cases = {
            'floating URL': self.recipe.replace(
                'acli.atlassian.com/linux/$ACLI_VERSION', 'acli.atlassian.com/linux/latest'),
            'bundled openspec': self.recipe.replace(
                'WORKDIR /workspace',
                'RUN npm install --global "@fission-ai/openspec@2.3.0"\nWORKDIR /workspace'),
            'openspec version argument': 'ARG OPENSPEC_VERSION=2.3.0\n' + self.recipe,
            'version drift': self.recipe.replace(f'ARG ACLI_VERSION={version}',
                                                 'ARG ACLI_VERSION=9.9.9-stable'),
            'missing checksum': self.recipe.replace('ARG ACLI_SHA256_ARM64=', 'ARG UNUSED_ARM64='),
            'short checksum': self.recipe.replace('ARG ACLI_SHA256_AMD64=' + args(self.recipe)['ACLI_SHA256_AMD64'],
                                                  'ARG ACLI_SHA256_AMD64=abcd'),
            'shared checksum': self.recipe.replace('ARG ACLI_SHA256_ARM64=' + args(self.recipe)['ACLI_SHA256_ARM64'],
                                                   'ARG ACLI_SHA256_ARM64=' + args(self.recipe)['ACLI_SHA256_AMD64']),
            'architecture mismatch': self.recipe.replace('arm64) sha="$ACLI_SHA256_ARM64" ;;',
                                                        'arm64) sha="$ACLI_SHA256_AMD64" ;;'),
            'no checksum verification': self.recipe.replace('sha256sum --check --status', 'true'),
            'remote installer': self.recipe.replace(
                'curl --fail --silent --show-error --location "$url" --output /tmp/acli.tar.gz',
                'curl --fail --silent --show-error --location "$url" | sh'),
            'tag-only base image': re.sub(r'@sha256:[a-f0-9]{64}', '', self.recipe, count=1),
        }
        for name, mutated in cases.items():
            with self.subTest(name=name):
                self.assertNotEqual(mutated, self.recipe)
                self.assertTrue(violations(mutated, self.tested_cli), name)


if __name__ == '__main__':
    unittest.main()
