"""Check local references, example syntax and documented public API coverage."""
import json
from pathlib import Path
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from urllib.parse import unquote, urlsplit

import yaml
from custom_components.rackcardstudio import OPERATIONS
from custom_components.rackcardstudio.registry.operations import RegistryOperations
from custom_components.rackcardstudio.registry.storage import RegistryStore

ROOT = Path(__file__).resolve().parents[1]
INTEGRATION = ROOT / 'custom_components/rackcardstudio'
DOCS = [ROOT / name for name in ('README.md', 'CONTRIBUTING.md', 'llms.txt')]
DOCS += sorted((ROOT / 'docs').rglob('*.md')) + sorted((ROOT / 'examples').rglob('*.md'))
FENCE = re.compile(r'^```([^\n]*)\n(.*?)^```[ \t]*$', re.M | re.S)


def text(path):
    return path.read_text(encoding='utf-8')


def anchors(path):
    result = set()
    for heading in re.findall(r'^#{1,6}\s+(.+)$', FENCE.sub('', text(path)), re.M):
        slug = re.sub(r'[^\w\- ]', '', heading.lower()).replace(' ', '-')
        candidate, suffix = slug, 0
        while candidate in result:
            suffix += 1
            candidate = f'{slug}-{suffix}'
        result.add(candidate)
    return result


class DocumentationTests(unittest.TestCase):
    def test_local_links_and_anchors(self):
        for path in DOCS:
            body = FENCE.sub('', text(path))
            links = re.findall(r'\]\(([^\s)]+)(?:\s+"[^"]*")?\)', body)
            links += re.findall(r'\b(?:src|srcset|href)="([^"]+)"', body)
            for link in links:
                with self.subTest(file=str(path.relative_to(ROOT)), link=link):
                    parts = urlsplit(link)
                    if parts.scheme or parts.netloc: continue
                    target = (path.parent / unquote(parts.path)).resolve() if parts.path else path
                    self.assertTrue(target.is_relative_to(ROOT), str(target))
                    self.assertTrue(target.exists(), str(target))
                    if parts.fragment and target.suffix.lower() == '.md':
                        self.assertIn(unquote(parts.fragment), anchors(target))

    def test_yaml_examples_parse(self):
        for path in DOCS:
            for index, (language, example) in enumerate(FENCE.findall(text(path)), 1):
                if language.strip().lower() not in ('yaml', 'yml'): continue
                with self.subTest(file=str(path.relative_to(ROOT)), fence=index):
                    list(yaml.safe_load_all(example))
        for path in [*ROOT.joinpath('examples').rglob('*.yaml'), INTEGRATION / 'services.yaml']:
            with self.subTest(file=str(path.relative_to(ROOT))):
                list(yaml.safe_load_all(text(path)))

    def test_current_version_and_baseline(self):
        manifest = json.loads(text(INTEGRATION / 'manifest.json'))
        version = manifest['version']
        self.assertRegex(version, r'^\d+\.\d+\.\d+$')
        baseline = json.loads(text(ROOT / 'hacs.json'))['homeassistant']
        self.assertEqual(baseline, '2026.12.0')
        for name in ('docs/ai-reference.md', 'docs/technical-reference.md', 'docs/user-guide.md', 'llms.txt'):
            with self.subTest(file=name):
                self.assertRegex(text(ROOT / name), rf'Applicable version: (?:RackCardStudio )?{re.escape(version)}\.')
        self.assertIn(f'/rackcardstudio/{version}/rackcardstudio.js?v={version}', text(INTEGRATION / 'frontend/loader.js'))

    def test_action_and_graphic_specifications_match(self):
        ai = text(ROOT / 'docs/ai-reference.md')
        human = text(ROOT / 'docs/technical/registry-operations.md')
        human_graphics = text(ROOT / 'docs/technical/icons.md')
        actions = set(OPERATIONS)
        self.assertEqual(actions, set(yaml.safe_load(text(INTEGRATION / 'services.yaml'))))
        self.assertEqual(actions, set(re.findall(r'^- Action: `rackcardstudio\.(\w+)`$', ai, re.M)))
        self.assertEqual(actions, set(re.findall(r'^\| `rackcardstudio\.(\w+)` \|', human, re.M)))
        dimensions = json.loads(text(INTEGRATION / 'registry/graphic_dimensions.json'))
        ai_dims = {name: [int(w), int(h)] for name, w, h in re.findall(r'^- Identifier: `([^`]+)`\n  - Width × height \(px\): (\d+) × (\d+)$', ai, re.M)}
        human_dims = {name: [int(w), int(h)] for name,w,h in re.findall(r'^\| `([^`]+)` \| (\d+) × (\d+) \|', human_graphics, re.M)}
        self.assertEqual(dimensions, ai_dims)
        self.assertEqual(dimensions, human_dims)
        self.assertEqual(set(dimensions), {p.stem for p in (ROOT / 'media').rglob('*.svg')})

    def test_packaged_graphics_and_json(self):
        def unique(pairs):
            result = dict(pairs)
            if len(result) != len(pairs):
                raise ValueError('Duplicate JSON key')
            return result
        for path in sorted(INTEGRATION.rglob('*.json')) + [ROOT / 'hacs.json']:
            with self.subTest(file=str(path.relative_to(ROOT))):
                json.loads(text(path), object_pairs_hook=unique)
        frontend = INTEGRATION / 'frontend'
        bundled = json.loads(text(frontend / 'rackcardstudio-icons.js').split('Object.freeze(',1)[1].split('\n});',1)[0] + '\n}')
        native = json.loads(text(INTEGRATION / 'registry/graphic_dimensions.json'))
        js_native = json.loads(text(frontend / 'graphic-dimensions.js').split('Object.freeze(',1)[1].split(');',1)[0])
        self.assertEqual(native, js_native)
        self.assertEqual(set(bundled), {'rackcardstudio:' + key for key in native})
        for path in sorted((ROOT / 'media').rglob('*.svg')):
            with self.subTest(asset=path.stem):
                self.assertEqual(bundled['rackcardstudio:' + path.stem], text(path))
                svg = ET.fromstring(text(path))
                self.assertEqual([int(svg.attrib['width']), int(svg.attrib['height'])], native[path.stem])

    def test_complete_equipment_examples(self):
        for name, heading in [('user-guide.md', '## 2. Build a first equipment representation'), ('ai-reference.md', '## Complete equipment composition example')]:
            with self.subTest(file=name), tempfile.TemporaryDirectory() as directory:
                body = text(ROOT / 'docs' / name).split(heading, 1)[1]
                code = next(example for lang, example in FENCE.findall(body) if lang.strip() == 'yaml')
                action = yaml.safe_load(code)
                self.assertEqual(action['action'], 'rackcardstudio.import')
                ops = RegistryOperations(RegistryStore(Path(directory) / 'registry.json'))
                result = ops.execute('import', **action['data'])
                self.assertGreater(len(result['results']), 0)
                self.assertFalse(result['replayed'])

    def test_marketplace_and_setup_documentation(self):
        for name in ('docs/installation.md', 'docs/ai-reference.md'):
            body = text(ROOT / name)
            self.assertIn('Settings → Marketplace', body)
            self.assertNotIn('Add from link', body)
            self.assertIn('polling', body.lower())
            self.assertIn('Settings → Tools → Actions', body)
