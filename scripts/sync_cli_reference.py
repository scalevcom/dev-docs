"""Generate CLI syntax and API mapping tables from the public help catalog."""

import argparse
import json
import re
from pathlib import Path

from sync_openapi_reference import slugify

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / 'docs/Scalev CLI'
COMMANDS = GUIDES / 'scalev-cli-commands.md'
MAPPING = GUIDES / 'scalev-cli-reference.md'
COMMAND_HEADER = '| Command and options | What it does |'
API_HEADER = '| CLI command | HTTP request | API summary |'
COMMAND_ROW = re.compile(r'^\| `(scalev [^`]+)` \| (.+) \|$', re.M)
API_ROW = re.compile(
    r'^\| `(scalev [^`]+)` \| \[`([A-Z]+) (/v3/[^`]+)`\]\(/reference/([^)]+)\) \| (.+) \|$', re.M
)


def section(command):
    words = command.split()
    group = words[1]
    if group == 'apps':
        if words[2] in ('secrets', 'files'):
            return 'Apps secrets and files'
        if words[2] in ('deploy', 'deployments', 'artifacts', 'preview', 'publish', 'unpublish', 'rollback'):
            return 'Apps builds and deployments'
        if words[2] in ('schedules', 'metrics', 'logs', 'health'):
            return 'Apps schedules and monitoring'
        return 'App management and usage'
    if group == 'pages':
        return {
            'phone': 'Page phone verification',
            'runtime': 'Page checkout and public runtime',
            'stores': 'Store lookups for Pages',
            'tracking': 'Tracking setup for Pages',
        }.get(words[2], 'Pages and saved displays')
    return {
        'auth': 'Accounts and sessions',
        'email': 'Transactional email',
        'skill': 'Agent skills',
        'help': 'General commands',
        'version': 'General commands',
        'update': 'General commands',
    }[group]


def cell(text):
    return text.replace('|', r'\|')


def tables(text, header, sections):
    """Replace only the generated tables. Keep the surrounding guide prose."""
    pattern = re.compile('^' + re.escape(header) + r'\n(\| --- [^\n]*)(?:\n\|[^\n]*)*', re.M)

    def render(match):
        title = text[:match.start()].rsplit('\n## ', 1)[1].splitlines()[0]
        if title not in sections:
            raise ValueError(f'No matching commands for {title}')
        return '\n'.join([header, match.group(1), *sections.pop(title)])

    result = pattern.sub(render, text)
    if sections:
        raise ValueError(f'Add a reference table for {list(sections)}')
    return result


def generate(commands, paths, syntax, mapping):
    by_group = {}
    selected = {}
    if len({entry['command'] for entry in commands}) != len(commands):
        raise ValueError('Duplicate CLI command in catalog')
    for entry in commands:
        command = entry['command']
        if not entry['usage'].startswith(command) or not entry['summary']:
            raise ValueError(f'Invalid help for {command}')
        row = f"| `{cell(entry['usage'])}` | {cell(entry['summary'])} |"
        by_group.setdefault(section(command), []).append(row)
        for operation in entry['operations']:
            route = operation['method'], operation['path']
            api = paths[route[1]][route[0].lower()]
            if any(api.get(field, '') != operation[field] for field in ('operationId', 'summary', 'description')):
                raise ValueError(f'CLI and API reference disagree on {route}')
            # Prefer a direct action when a workflow also calls the same endpoint.
            previous = selected.get(route)
            if not previous or (len(entry['operations']) == 1 and len(previous['operations']) > 1):
                selected[route] = entry

    by_endpoint = {}
    for (method, path), entry in selected.items():
        command = entry['command']
        title = section(command)
        api = paths[path][method.lower()]
        link = f"[`{method} {path}`](/reference/{slugify(api['operationId'])})"
        by_endpoint.setdefault(title, []).append(f"| `{command}` | {link} | {cell(api['summary'])} |")

    syntax = tables(syntax, COMMAND_HEADER, by_group)
    mapping = tables(mapping, API_HEADER, by_endpoint)
    if len(COMMAND_ROW.findall(syntax)) != len(commands) or len(API_ROW.findall(mapping)) != len(selected):
        raise ValueError('Missing rows or malformed CLI catalog')
    return syntax, mapping


def validate(paths, syntax, mapping):
    # Also run in docs-only CI, where the candidate CLI may not be published yet.
    usages = [usage for usage, _ in COMMAND_ROW.findall(syntax)]
    if not usages or len(set(usages)) != len(usages) or len(usages) != syntax.count("| `scalev "):
        raise ValueError('Missing or duplicate CLI usage')
    seen = set()
    for command, method, path, slug, summary in API_ROW.findall(mapping):
        api = paths.get(path, {}).get(method.lower())
        if not any(u == command or u.startswith(command + ' ') for u in usages):
            raise ValueError(f'Unknown command in API mapping: {command}')
        if not api or slug != slugify(api['operationId']) or cell(api['summary']) != summary or (method, path) in seen:
            raise ValueError(f'Duplicate or stale mapping for {method} {path}')
        seen.add((method, path))
    if not seen or len(seen) != mapping.count('| `scalev '):
        raise ValueError('Malformed CLI mapping row')
    for path, operations in paths.items():
        if not re.match(r'^/v3/(pages|hosted-apps)(/|$)', path):
            continue
        for verb in operations.keys() & {'post', 'put', 'get', 'patch', 'delete'}:
            if (verb.upper(), path) not in seen:
                raise ValueError(f'Missing mapping for {verb} {path}')
    print(f'Validated {len(usages)} commands and {len(seen)} CLI operation mappings.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=argparse.FileType('r', encoding='utf-8'),
                        help='Output of scalev help --all --json, or - for stdin')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if not args.catalog and not args.check:
        parser.error('Supply --catalog to regenerate the guides')
    paths = json.loads((ROOT / 'reference/openapi.json').read_text(encoding='utf-8'))['paths']
    current = (COMMANDS.read_text(encoding='utf-8'), MAPPING.read_text(encoding='utf-8'))
    result = generate(json.load(args.catalog)['commands'], paths, *current) if args.catalog else current
    validate(paths, *result)
    if args.check:
        if result != current:
            raise ValueError('Regenerate the CLI guides from the latest command catalog')
    else:
        for path, text in zip((COMMANDS, MAPPING), result):
            path.write_text(text, encoding='utf-8')


if __name__ == '__main__':
    main()
