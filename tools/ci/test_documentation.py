#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Keep documentation navigable without moving scientific evidence or ARC."""
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.development import arc
from tools.validation.documentation import check

TEMPLATES = {
    'docs/release/release-notes.md', 'docs/release/partial-notes.md',
    'docs/release/ubuntu-deb-notes.md',
}
MOVED = {
    'docs/development/spectrum-power.md': 'docs/reference/spectrum-power.md',
    'docs/development/rebranding.md': 'docs/history/raven-rebranding.md',
}


def prose(path):
    """Read UTF-8 prose/HTML links while excluding fenced command examples."""
    fence = None
    rows = []
    for row in path.read_text(encoding='utf-8').splitlines():
        marker = row.lstrip()[:3]
        if marker in ('```', '~~~'):
            if fence is None:
                fence = marker
            elif marker == fence:
                fence = None
            continue
        if fence is None:
            rows.append(row)
    return '\n'.join(rows)


def destination(source, target):
    """Resolve ordinary links or known publisher tokens through the ARC owner.

    Source-template URLs refer to real checkout paths after substitution.
    The runs URL is a remote placeholder. Unknown local tokens remain errors.
    This does not render, execute or change the publication templates.
    """
    if source in TEMPLATES:
        if target == '{{RUNS_URL}}':
            return None
        if target.startswith('{{SOURCE_URL}}/'):
            target = target.removeprefix('{{SOURCE_URL}}/')
            target = os.path.relpath(ROOT / target, (ROOT / source).parent)
    return arc.resolve(ROOT, source, target)


def links(source):
    """Return validated local Markdown destinations for one repository page."""
    return [target for _, url in arc.LINK.findall(prose(ROOT / source))
            if (target := destination(source, url)) is not None]


class DocumentationTests(unittest.TestCase):
    """Verify actual paths/anchors and navigation instead of matching prose."""

    def test_github_display_delimiters_and_literal_examples(self) -> None:
        """Catch TeX-only display delimiters in prose while preserving literal examples."""
        with TemporaryDirectory() as directory:
            root = Path(directory)
            page = root / 'guide.md'
            page.write_text('Inline $x_i$.\n\n$$\nx_i\n$$\n\n```math\nx_i\n```\n\n'
                            '```latex\n\\[\nx_i\n\\]\n```\n\n    \\[\n    \\]\n', encoding='utf-8')
            check(root, [page.name])
            for delimiter in (r'\[', r'\]', r'  \[', r'   \]'):
                with self.subTest(delimiter=delimiter):
                    page.write_text(delimiter + '\n', encoding='utf-8')
                    with self.assertRaisesRegex(ValueError, 'GitHub display math'):
                        check(root, [page.name])

    def test_all_local_links_and_html_images_resolve(self):
        """Check the whole docs tree and changed entry/skill pages, offline."""
        pages = list((ROOT / 'docs').rglob('*.md'))
        pages.extend(ROOT / name for name in
                     ('README.md', 'AGENTS.md', 'skills/raven-development/SKILL.md'))
        for page in pages:
            source = page.relative_to(ROOT).as_posix()
            with self.subTest(source=source):
                links(source)
                for target in re.findall(r'(?:src|srcset)="([^"]+)"', prose(page)):
                    destination(source, target)

    def test_every_guide_is_reachable_through_topic_indexes(self):
        """An audit's inventory table cannot substitute for audience navigation."""
        guides = {path.relative_to(ROOT).as_posix()
                  for path in (ROOT / 'docs').rglob('*.md')}
        indexes = {name for name in guides if Path(name).name == 'README.md'}
        indexes.update(('docs/ui/measurements.md', 'docs/cli/usage.md'))
        reached = {'docs/README.md'}
        pending = ['docs/README.md']
        while pending:
            source = pending.pop()
            if source not in indexes:
                continue
            for target in links(source):
                if target in guides and target not in reached:
                    reached.add(target)
                    pending.append(target)
        self.assertEqual(guides - reached, set(), 'Add missing guides to their topic index')

    def test_original_arc_stays_canonical_and_discoverable(self):
        """Both public entry points lead to the same three original records."""
        expected = {'development/architecture.md', 'development/requirements.md',
                    'development/checklist.md'}
        self.assertEqual(set(arc.DOCUMENTS.values()), expected)
        for source in ('docs/README.md', 'docs/development/README.md'):
            self.assertTrue(expected.issubset(links(source)), source)
        for source in expected:
            self.assertTrue((ROOT / source).is_file())
            self.assertFalse((ROOT / source).is_symlink())

    def test_old_section_urls_forward_to_the_single_destination(self):
        """Both compatibility pages retain usable historical section links."""
        for old, new in MOVED.items():
            with self.subTest(old=old):
                old_text = (ROOT / old).read_text(encoding='utf-8')
                new_text = (ROOT / new).read_text(encoding='utf-8')
                self.assertTrue(arc.anchors(old_text).issubset(arc.anchors(new_text)))
                expected = {new}
                if 'rebranding' in old:
                    expected.add('docs/install/README.md')
                self.assertEqual(set(links(old)), expected)

    def test_merlin_receipts_retain_distinct_task_identity_and_paths(self):
        """Similar receipts are separate governed evidence, not duplicates."""
        for source, task in (
                ('docs/development/merlin-downstream-review/validation.json', 'MERLIN-DS-REVIEW'),
                ('docs/development/merlin-v0.6.0/integration-validation.json', 'MERLIN-DS-ADAPT'),
                ('docs/development/merlin-v0.6.0/validation.json', 'MERLIN-DS-VERIFY')):
            data = json.loads((ROOT / source).read_text(encoding='utf-8'))
            self.assertEqual(data['task'], task)
            self.assertTrue(data['source_sha256'])


if __name__ == '__main__':
    unittest.main()
