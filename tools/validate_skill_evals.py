#!/usr/bin/env python3
"""Read-only static screening for Agent Skills and their eval fixtures.

Requires Python 3.10+.
Usage: python validate_skill_evals.py [--json] [--allow-missing-evals] [--strict-name] PATH ...
Official evals format: https://agentskills.io/skill-creation/evaluating-skills
The stdlib frontmatter reader supports common plain/quoted/folded/literal YAML
scalars; it deliberately does not claim to be a complete YAML parser. This script
never executes skill code, reads fixture contents, invokes a model or follows
remote links. Passing means only that the static checks passed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath
from urllib.parse import unquote, urlsplit

MAX_TEXT_BYTES = 2 * 1024 * 1024
NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
KEY_RE = re.compile(r"^([a-zA-Z][a-zA-Z0-9_-]*):(?:[ \t]+(.*)|$)")
BLOCK_RE = re.compile(r"^[|>](?:[+-]?[1-9]?|[1-9][+-])(?:\s+#.*)?$")
LINK_RE = re.compile(r"\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)]+))")
REF_DEFINITION_RE = re.compile(r"^\s*\[[^\]\n]+\]:\s*(?:<([^>\n]+)>|([^\s]+))", re.MULTILINE)
INLINE_REF_RE = re.compile(r"(?<!`)`((?:scripts|references|assets|evals)/[A-Za-z0-9_./+-]+)`(?!`)")
SKIP_DIRS = {'.git', '__pycache__', 'node_modules', '.venv', 'venv'}


@dataclass(frozen=True)
class Finding:
    severity: str
    skill: str
    location: str
    message: str


class DuplicateJSONKey(ValueError):
    pass


def invalid_json_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise DuplicateJSONKey(f"duplicate JSON key: {key!r}")
        obj[key] = value
    return obj


def safe_read(path: Path, root: Path) -> str:
    """Read a trusted local file only if it resolves inside root and is bounded."""
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError("file resolves outside skill root")
    if not resolved.is_file():
        raise ValueError("not a regular file")
    with resolved.open('rb') as stream:
        payload = stream.read(MAX_TEXT_BYTES + 1)
    if len(payload) > MAX_TEXT_BYTES:
        raise ValueError(f"file exceeds {MAX_TEXT_BYTES} byte static scan limit")
    return payload.decode('utf-8-sig')


def yaml_string(value: str, continuation: list[str]) -> str:
    """Parse common YAML string scalars from the minimal flat skill frontmatter."""
    value = value.strip()
    if BLOCK_RE.fullmatch(value):
        if not continuation or not any(line.strip() for line in continuation):
            return ''
        content = '\n'.join(line.strip() for line in continuation)
        return ' '.join(content.split()) if value.startswith('>') else content.strip()
    if any(line.strip() and not line.lstrip().startswith('#') for line in continuation):
        value = ' '.join([value] + [line.strip() for line in continuation if line.strip() and not line.lstrip().startswith('#')]).strip()
    if not value or value.startswith('#'):
        return ''
    # For quoted values, permit a trailing YAML comment. JSON is sufficient for
    # common YAML double quotes. Single quotes use doubled quote escaping.
    if value.startswith('"'):
        try:
            decoded, end = json.JSONDecoder().raw_decode(value)
        except ValueError as exc:
            raise ValueError('unsupported/invalid double-quoted YAML scalar') from exc
        tail = value[end:].strip()
        if not isinstance(decoded, str) or (tail and not tail.startswith('#')):
            raise ValueError('invalid quoted YAML string scalar')
        return decoded
    if value.startswith("'"):
        match = re.fullmatch(r"'((?:[^']|'')*)'\s*(?:#.*)?", value)
        if not match:
            raise ValueError('invalid single-quoted YAML string scalar')
        return match.group(1).replace("''", "'")
    value = re.split(r'\s+#', value, maxsplit=1)[0].strip()
    if value.startswith(('[', '{', '&', '*', '!', '@', '`')) or re.fullmatch(r'(?i:null|~|true|false|[-+]?\d+(?:\.\d+)?)', value):
        raise ValueError('expected a plain or quoted string scalar, not a YAML object/tag/non-string')
    if re.search(r':\s', value):
        raise ValueError('quote YAML scalar containing colon followed by whitespace')
    return value


def frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != '---':
        raise ValueError('SKILL.md must begin with YAML frontmatter delimited by ---')
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == '---' and lines[i] == lines[i].lstrip()), None)
    if end is None:
        raise ValueError('YAML frontmatter has no closing ---')
    fields: dict[str, tuple[str, list[str]]] = {}
    current = None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith('#'):
            if current is not None:
                fields[current][1].append(line)
            continue
        match = KEY_RE.fullmatch(line)
        if match:
            current = match.group(1)
            if current in fields:
                raise ValueError(f'duplicate top-level YAML field: {current}')
            fields[current] = (match.group(2) or '', [])
        elif current is not None and line[:1].isspace():
            fields[current][1].append(line)
        else:
            raise ValueError('unsupported or malformed top-level YAML frontmatter')
    result = {}
    for field in ('name', 'description'):
        if field not in fields:
            raise ValueError(f'missing YAML field: {field}')
        result[field] = yaml_string(*fields[field])
    return result, '\n'.join(lines[end + 1:])


def check_path(root: Path, value: str, *, require_file: bool) -> str | None:
    """Return an error for unsafe/nonexistent local paths, without opening them."""
    if not value or not value.strip() or '\x00' in value or '\\' in value:
        return 'path must be a non-empty portable relative path'
    posix = PurePosixPath(value)
    windows = PureWindowsPath(value)
    try:
        url = urlsplit(value)
    except ValueError:
        return 'invalid path'
    if posix.is_absolute() or windows.is_absolute() or windows.drive or url.scheme or url.netloc or value.startswith('~'):
        return 'absolute, URI, drive or home-relative path is not allowed'
    if '..' in posix.parts:
        return 'parent traversal (..) is not allowed'
    try:
        base = root.resolve()
        resolved = (base / value).resolve()
        if not resolved.is_relative_to(base):
            return 'path resolves outside skill root (possibly a symlink)'
        if not resolved.exists():
            return 'referenced path does not exist'
        if require_file and not resolved.is_file():
            return 'fixture is not a regular file'
    except (OSError, RuntimeError, ValueError) as exc:
        return f'path cannot be safely resolved: {exc}'
    return None


def markdown_local_refs(body: str):
    """Yield direct local links and obvious inline resource file references.

    Skip fenced code, heading anchors and HTTP(S)/other external URLs. Inline
    resource paths may use placeholders in code examples, so only inspect exact
    resource path tokens with a filename extension. Markdown is not fully parsed.
    """
    # Mask fenced blocks, which may include examples of paths for other projects.
    visible = []
    fence = None
    for line in body.splitlines():
        match = re.match(r'^\s{0,3}(`{3,}|~{3,})', line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = (marker[0], len(marker))
                continue
            if marker[0] == fence[0] and len(marker) >= fence[1]:
                fence = None
                continue
        if fence is None:
            visible.append(line)
    body = '\n'.join(visible)
    values = [next(x for x in match.groups() if x is not None) for pattern in (LINK_RE, REF_DEFINITION_RE) for match in pattern.finditer(body)]
    values.extend(m.group(1) for m in INLINE_REF_RE.finditer(body) if PurePosixPath(m.group(1)).suffix)
    seen = set()
    for destination in values:
        # External links and pure heading links are not local resources.
        if destination.startswith('#'):
            continue
        decoded = unquote(destination.split('#', 1)[0].split('?', 1)[0])
        # Windows drive / file URLs are invalid local links, not remote URLs.
        if re.match(r'^[a-zA-Z]:', decoded) or decoded.lower().startswith('file:'):
            path = decoded
        else:
            try:
                url = urlsplit(decoded)
            except ValueError:
                path = decoded
            else:
                if url.scheme or url.netloc:
                    continue
                path = decoded
        if path and path not in seen:
            seen.add(path)
            yield path


def validate_skill(skill_md: Path, *, allow_missing_evals=False, strict_name=False) -> tuple[list[Finding], int]:
    root = skill_md.parent
    findings: list[Finding] = []
    count = 0

    def report(location, message, severity='error'):
        findings.append(Finding(severity, str(root), location, message))

    name = None
    try:
        values, body = frontmatter(safe_read(skill_md, root))
        name = values['name']
        if len(name) > 64 or not NAME_RE.fullmatch(name):
            report('SKILL.md', 'name must contain 1–64 lowercase letters, digits and single separating hyphens')
        if root.name != name and not re.fullmatch(r'skill-[0-9a-f]{32}', root.name):
            report('SKILL.md', f'frontmatter name {name!r} differs from skill directory {root.name!r}', 'error' if strict_name else 'warning')
        if not 1 <= len(values['description'].strip()) <= 1024:
            report('SKILL.md', 'description must contain 1–1024 characters')
        for ref in markdown_local_refs(body):
            issue = check_path(root, ref, require_file=False)
            if issue:
                report('SKILL.md', f'local reference {ref!r}: {issue}')
    except (OSError, UnicodeError, ValueError, RuntimeError) as exc:
        report('SKILL.md', str(exc))

    eval_path = root / 'evals' / 'evals.json'
    if not eval_path.exists() and not eval_path.is_symlink():
        report('evals/evals.json', 'missing eval suite', 'warning' if allow_missing_evals else 'error')
        return findings, count
    try:
        suite = json.loads(safe_read(eval_path, root), object_pairs_hook=unique_object, parse_constant=invalid_json_constant)
    except (OSError, UnicodeError, ValueError, RuntimeError) as exc:
        report('evals/evals.json', f'cannot read valid eval JSON: {exc}')
        return findings, count
    if not isinstance(suite, dict):
        report('evals/evals.json', 'root must be a JSON object')
        return findings, count
    skill_name = suite.get('skill_name')
    if not isinstance(skill_name, str) or not skill_name.strip():
        report('evals/evals.json', 'skill_name must be a non-empty string')
    elif name is not None and name != skill_name:
        report('evals/evals.json', f'skill_name {skill_name!r} does not match SKILL.md name {name!r}')
    cases = suite.get('evals')
    if not isinstance(cases, list) or not cases:
        report('evals/evals.json', 'evals must be a non-empty array')
        return findings, count
    ids = set()
    for i, case in enumerate(cases):
        loc = f'evals/evals.json:evals[{i}]'
        count += 1
        if not isinstance(case, dict):
            report(loc, 'each eval case must be an object')
            continue
        case_id = case.get('id')
        if type(case_id) is not int:
            report(loc, 'id must be an integer (not a boolean)')
        elif case_id in ids:
            report(loc, f'duplicate case id: {case_id}')
        else:
            ids.add(case_id)
        for key in ('prompt', 'expected_output'):
            if not isinstance(case.get(key), str) or not case[key].strip():
                report(loc, f'{key} must be a non-empty string')
        files = case.get('files', [])
        if not isinstance(files, list):
            report(loc, 'files must be an array when present')
            continue
        for j, fixture in enumerate(files):
            if not isinstance(fixture, str):
                report(loc + f'.files[{j}]', 'fixture must be a relative path string')
                continue
            issue = check_path(root, fixture, require_file=True)
            if issue:
                report(loc + f'.files[{j}]', f'fixture {fixture!r}: {issue}')
    return findings, count


def discover(paths: list[str]) -> tuple[list[Path], list[Finding]]:
    skills: dict[str, Path] = {}
    findings = []
    for value in paths:
        root = Path(os.path.abspath(value))
        if root.is_symlink():
            findings.append(Finding('error', str(root), str(root), 'do not scan a symlink root'))
            continue
        if root.name == 'SKILL.md' and root.is_file():
            skills[str(root.resolve())] = root
            continue
        if not root.is_dir():
            findings.append(Finding('error', str(root), str(root), 'expected a directory or SKILL.md path'))
            continue
        discovered = 0
        for directory, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not (Path(directory) / d).is_symlink())
            if 'SKILL.md' in files:
                path = Path(directory) / 'SKILL.md'
                # Do not follow an out-of-root skill manifest symlink during discovery.
                skills[str(path.absolute())] = path
                discovered += 1
        if not discovered:
            findings.append(Finding('error', str(root), str(root), 'no SKILL.md found'))
    return sorted(skills.values()), findings


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', nargs='+', help='Skill directories, repository roots or SKILL.md files')
    parser.add_argument('--json', action='store_true', help='emit machine-readable report')
    parser.add_argument('--allow-missing-evals', action='store_true', help='warn, rather than fail, for existing legacy skills without an eval suite')
    parser.add_argument('--strict-name', action='store_true', help='make directory/name mismatch a failure (excludes reconciled personal-skill IDs)')
    args = parser.parse_args(argv)
    skills, findings = discover(args.paths)
    case_count = 0
    for skill in skills:
        issues, count = validate_skill(skill, allow_missing_evals=args.allow_missing_evals, strict_name=args.strict_name)
        findings.extend(issues)
        case_count += count
    errors = sum(f.severity == 'error' for f in findings)
    warnings = sum(f.severity == 'warning' for f in findings)
    report = {
        'static_validation': 'FAIL' if errors else 'PASS',
        'model_eval_status': 'NOT_RUN',
        'skills_checked': len(skills),
        'eval_cases_checked': case_count,
        'errors': errors,
        'warnings': warnings,
        'findings': [asdict(f) for f in findings],
    }
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for finding in findings:
            print(f'{finding.severity.upper()} {finding.skill} :: {finding.location} :: {finding.message}')
        print(f"Static {report['static_validation']}: {len(skills)} skills, {case_count} cases, {errors} errors, {warnings} warnings. Model eval: NOT_RUN.")
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
