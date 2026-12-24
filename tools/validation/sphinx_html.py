# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
"""Verify navigation, searchable public symbols and relative references in a fresh Sphinx site."""
import ast
import importlib
import inspect
import json
from html.parser import HTMLParser
from operator import attrgetter
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    """Collect HTML fragment destinations and browser resource/navigation references."""

    def __init__(self) -> None:
        """Initialize one page's independent link and anchor inventories."""
        super().__init__()
        self.anchors: set[str] = set()
        self.links: list[str] = []
        self.parameters: dict[str, list[str]] = {}
        self.signature = ''
        self.expect_parameter = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Retain actual markup links and IDs, including the search page's scripts."""
        attributes = dict(attrs)
        if tag == 'dt':
            self.signature = attributes.get('id') or ''
            if self.signature:
                self.parameters[self.signature] = []
        if self.signature and tag == 'em' and attributes.get('class') == 'sig-param':
            self.expect_parameter = True
        for name, value in attrs:
            if value and name == 'id':
                self.anchors.add(value)
            if value and name in ('src', 'href'):
                self.links.append(value)


    def handle_data(self, data: str) -> None:
        """Read the first name in each Sphinx signature parameter."""
        if self.expect_parameter and data.strip():
            self.expect_parameter = False
            name = data.strip().lstrip('*')
            if name.isidentifier():
                self.parameters[self.signature].append(name)

    def handle_endtag(self, tag: str) -> None:
        """End parameter and signature collection at their HTML boundaries."""
        if tag == 'em':
            self.expect_parameter = False
        if tag == 'dt':
            self.signature = ''


def validate_site(candidate: Path, public: Path, package: Path) -> None:
    """Resolve links at their final checkout location and verify the installed API in search and HTML."""
    pages = {}
    for file in candidate.rglob('*.html'):
        page = Page()
        page.feed(file.read_text(encoding='utf-8'))
        pages[file.relative_to(candidate)] = page
    for required in ('index.html', 'installation.html', 'integration.html', 'reference.html',
                     'scientific-semantics.html', 'genindex.html', 'search.html'):
        if Path(required) not in pages:
            raise ValueError(f'Missing generated page: {required}')
    navigation: dict[Path, set[Path]] = {name: set() for name in pages}
    root = public.parents[2]
    for name, info in pages.items():
        for target in info.links:
            url = urlsplit(target)
            if url.scheme in ('https', 'http', 'mailto'):
                continue
            if url.scheme or url.netloc or url.path.startswith('/'):
                raise ValueError(f'Nonportable documentation link: {name} -> {target}')
            destination = ((public / name).parent / unquote(url.path)).resolve() if url.path else public / name
            if destination.is_relative_to(public):
                relative = destination.relative_to(public)
                if not (candidate / relative).is_file():
                    raise ValueError(f'Missing site resource: {name} -> {target}')
                if relative in pages:
                    navigation[name].add(relative)
                    if url.fragment and unquote(url.fragment) not in pages[relative].anchors:
                        raise ValueError(f'Broken HTML fragment: {name} -> {target}')
            elif not destination.is_relative_to(root) or not destination.is_file():
                raise ValueError(f'Missing repository reference: {name} -> {target}')
    reached: set[Path] = set()
    pending = [Path('index.html')]
    while pending:
        name = pending.pop()
        if name not in reached:
            reached.add(name)
            pending.extend(navigation[name] - reached)
    if reached != set(pages):
        raise ValueError(f'Unreachable public pages: {set(pages) - reached}')
    search = (candidate / 'searchindex.js').read_text(encoding='utf-8')
    if not search.startswith('Search.setIndex(') or not search.endswith(')'):
        raise ValueError('Invalid Sphinx search index')
    index = json.loads(search[len('Search.setIndex('):-1])
    api = importlib.import_module('raven_pnm')
    importlib.import_module('raven_pnm.sid')
    exports = set(api.__all__)
    indexed = {item[-1] for item in index['objects']['raven_pnm']}
    anchors = set.union(*(page.anchors for page in pages.values()))
    rendered = {anchor.split('.')[1] for anchor in anchors if anchor.startswith('raven_pnm.') and anchor.count('.') == 1}
    if exports != indexed or exports != rendered:
        raise ValueError(f'Public symbol coverage differs: {(exports ^ indexed) | (exports ^ rendered)}')
    for owner, members in index['objects'].items():
        if owner.startswith('raven_pnm.'):
            cls = attrgetter(owner.removeprefix('raven_pnm.'))(api)
            for item in members:
                member = item[-1]
                if not hasattr(cls, member) and member not in getattr(cls, '__annotations__', {}):
                    raise ValueError(f'Unknown documented member: {owner}.{member}')
    signatures = {key: value for page in pages.values() for key, value in page.parameters.items()}
    for method_name in ('PnmFile.from_file', 'PnmFile.from_bytes', 'PnmFile.decode', 'CodecDocument.to_bytes', 'supported_formats', 'sid.analyze'):
        method = attrgetter(method_name)(api)
        expected = [key for key in inspect.signature(method).parameters if key != 'self']
        if signatures.get('raven_pnm.' + method_name) != expected:
            raise ValueError(f'Rendered parameters differ from the installed signature: {method_name}')
    # The PyO3 exception carries per-instance fields rather than class attributes.
    stub = ast.parse((package / '_native.pyi').read_text(encoding='utf-8'))
    error = next(node for node in stub.body if isinstance(node, ast.ClassDef) and node.name == 'ParseFailure')
    fields = {node.target.id: ast.unparse(node.annotation) for node in error.body
              if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)}
    if fields != {'code': 'str', 'field': 'str', 'offset': 'int'}:
        raise ValueError('Update the ParseFailure reference to match the installed stub')
    for member_name in ('PnmFile.from_file', 'PnmFile.decode', 'CodecDocument.to_bytes',
                 'CmtsUsOfdmaRxMer.statistics', 'DsChannelEstimation.samples'):
        if 'raven_pnm.' + member_name not in anchors:
            raise ValueError(f'Missing public member: {member_name}')
    print(f'{len(pages)} HTML pages; {len(exports)} public exports in search and reference.')
