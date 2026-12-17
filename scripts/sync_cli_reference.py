"""Build the command tables from the installed CLI's help output and the public contract."""

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / 'docs/Getting started/scalev-cli-reference.md'
HEADER = '| CLI command | HTTP request | API summary |\n| --- | --- | --- |'
TABLE = re.compile(r'^\| CLI command \| HTTP request \|.*(?:\n\|[^\n]*)+', re.M)
ROW = re.compile(r'^\| `(scalev (?:apps|pages) [^`]+)` \| `([A-Z]+) (/v3/[^`]+)` \| (.*) \|$', re.M)


def section(command):
    if command.startswith(('scalev apps preview open', 'scalev pages runtime cart')):
        return 'Preview access and guest carts'
    if command.startswith('scalev apps '):
        group = command.split()[2]
        if group in ('secrets', 'files'):
            return 'Apps secrets and files'
        if group in ('deploy', 'deployments', 'artifacts', 'preview', 'publish', 'unpublish', 'rollback'):
            return 'Apps builds and deployments'
        if group in ('schedules', 'metrics', 'logs', 'health'):
            return 'Apps schedules and monitoring'
        return 'Apps projects and usage'
    return {
        'phone': 'Page phone verification',
        'runtime': 'Page checkout and public runtime',
        'stores': 'Store lookups for Pages',
        'tracking': 'Tracking setup for Pages',
    }.get(command.split()[2], 'Pages and saved displays')


def generate(text, commands, paths):
    # Prefer the direct action over a workflow that invokes the same endpoint.
    selected = {}
    for command in commands:
        if not command['command'].startswith(('scalev apps ', 'scalev pages ')):
            continue
        for operation in command['operations']:
            route = operation['method'], operation['path']
            api = paths[route[1]][route[0].lower()]
            if any(api[field] != operation[field] for field in ('operationId', 'summary')):
                raise ValueError(f'CLI and API reference disagree on {route}')
            if route not in selected or len(command['operations']) < len(selected[route]['operations']):
                selected[route] = command

    sections = {}
    for (method, path), command in selected.items():
        usage = command['usage'].replace('|', r'\|')
        summary = paths[path][method.lower()]['summary'].replace('|', r'\|')
        rows = sections.setdefault(section(command['command']), [])
        rows.append(f'| `{usage}` | `{method} {path}` | {summary} |')

    def render(match):
        title = text[:match.start()].rsplit('\n## ', 1)[1].splitlines()[0]
        return '\n'.join([HEADER, *sections.pop(title)])

    result = TABLE.sub(render, text)
    if sections or not selected or len(ROW.findall(result)) != len(selected):
        raise ValueError('Missing command table or invalid CLI catalog')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=argparse.FileType('r', encoding='utf-8'),
                        help='Output of scalev help --all --json, or - for stdin')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if not args.catalog and not args.check:
        parser.error('Supply --catalog to regenerate the guide')
    paths = json.loads((ROOT / 'reference/openapi.json').read_text(encoding='utf-8'))['paths']
    current = GUIDE.read_text(encoding='utf-8')
    text = generate(current, json.load(args.catalog)['commands'], paths) if args.catalog else current
    seen = set()
    for _, method, path, summary in ROW.findall(text):
        expected = paths.get(path, {}).get(method.lower(), {}).get('summary')
        if not expected or expected.replace('|', r'\|') != summary or (method, path) in seen:
            raise ValueError(f'Duplicate or stale mapping for {method} {path}')
        seen.add((method, path))
    for path, operations in paths.items():
        if not re.match(r'^/v3/(pages|hosted-apps)(/|$)', path):
            continue
        for verb in operations.keys() & {'post', 'put', 'get', 'patch', 'delete'}:
            if (verb.upper(), path) not in seen:
                raise ValueError(f'Missing mapping for {verb} {path}')
    if args.check:
        if current != text:
            raise ValueError('Regenerate the CLI reference from the latest command catalog')
    else:
        GUIDE.write_text(text, encoding='utf-8')
    print(f'Validated {len(seen)} CLI operation mappings.')


if __name__ == '__main__':
    main()
