"""The changed code of a commit line as HTML: the named lines of the named files, coloured the way an IDE shows a commit."""
import difflib, functools, html, os, re, subprocess
CONTEXT_LINES = 3
# A changed block that touches the named lines is shown whole, as in an IDE; a longer one is cut here, so a rewritten file does not fill the page.
MAX_LINES_OF_TOUCHED_BLOCK = 40
KEYWORDS = frozenset('''abstract actual as async await base bool break by byte case catch char checked class companion const constructor continue data decimal
default def delegate do dynamic double elif else enum event except expect explicit export extends extern false final finally fixed float for foreach from fun func function get global
goto guard if implements implicit import in inline inout int interface internal is lateinit lazy let lock long nameof namespace new nil nonlocal not null object open operator or and
out override package params pass private protected protocol public readonly record ref required return sbyte sealed self set short sizeof static string struct super suspend
switch this throw throws true try type typealias typeof uint ulong unchecked unsafe use using val var virtual void volatile when where while with yield None True False'''.split())
# Only in capitals: in lower case «group» or «key» are ordinary names.
SQL_KEYWORDS = frozenset('''select insert update delete into values create table index alter drop add column on join left inner order group having unique references primary key from where set and or not null in is as on'''.upper().split())
TOKEN_PATTERN = re.compile(r'''(?P<comment>//.*|/\*.*?(?:\*/|$)|^\s*\*(?:\s.*|/)?$|^\s*\#(?!\[).*)|(?P<string>[$@]*"(?:\\.|[^"\\])*"?|'(?:\\.|[^'\\])*')|(?P<number>\b\d[\w.]*\b)|(?P<word>[A-Za-z_]\w*)''')
def find_csharp_name_kind(code_line, name):
    """The kind of a name that is not a keyword, by its spelling and its neighbours: C# writes types, methods and properties with a capital."""
    text_before, text_after = code_line[:name.start()], code_line[name.end():]
    if re.match(r'_[a-z]', name.group()):
        return 'property'
    if not name.group()[0].isupper():
        return None
    is_created_or_declared = re.search(r'\b(?:new|class|record|struct|interface|enum)\s+(?:[\w.]+\.)?$', text_before)
    if is_created_or_declared:
        return 'type'
    if re.match(r'(?:<[\w<>,.?\[\] ]*>)?\(', text_after):
        return 'method'
    is_member = text_before.endswith('.') or re.match(r'\s*(?:=(?![=>])|\{ get\b)', text_after)
    return 'property' if is_member else 'type'
MULTILINE_QUOTES = '"""'
def find_lines_starting_in_text(diff_lines):
    """The positions of the lines that begin inside a text of several lines, followed apart in the old and in the new file."""
    positions = set()
    is_text_open = {'-': False, '+': False}
    for position, (sign, _, _, code_line) in enumerate(diff_lines):
        sides = '-+' if sign == ' ' else sign
        if is_text_open[sides[-1]]:
            positions.add(position)
        if code_line.count(MULTILINE_QUOTES) % 2:
            for side in sides:
                is_text_open[side] = not is_text_open[side]
    return positions
def read_token_kinds(code_line, is_csharp, starts_in_text):
    """For every character of the line: the kind of the token it belongs to, or None."""
    token_kinds = [None] * len(code_line)
    code_start = 0
    if starts_in_text:
        closing_quotes = code_line.find(MULTILINE_QUOTES)
        code_start = len(code_line) if closing_quotes < 0 else closing_quotes + len(MULTILINE_QUOTES)
        token_kinds[:code_start] = ['string'] * code_start
    for token in TOKEN_PATTERN.finditer(code_line, code_start):
        kind = token.lastgroup
        if kind == 'word':
            if token.group() not in KEYWORDS and token.group() not in SQL_KEYWORDS:
                kind = find_csharp_name_kind(code_line, token) if is_csharp else None
            else:
                kind = 'keyword'
        token_kinds[token.start():token.end()] = [kind] * (token.end() - token.start())
    return token_kinds
def render_code_line(code_line, changed_characters, is_csharp, starts_in_text):
    token_kinds = read_token_kinds(code_line, is_csharp, starts_in_text)
    spans, start = [], 0
    def describe(position):
        return token_kinds[position], position in changed_characters
    for end in range(1, len(code_line) + 1):
        if end < len(code_line) and describe(end) == describe(start):
            continue
        token_kind, is_changed = describe(start)
        css_classes = ' '.join(filter(None, [token_kind and f'tok-{token_kind}', is_changed and 'changed']))
        text = html.escape(code_line[start:end])
        spans.append(f'<span class="{css_classes}">{text}</span>' if css_classes else text)
        start = end
    return ''.join(spans)
def run_git(repository_path, *arguments):
    return subprocess.run(['git', '-C', repository_path, *arguments], capture_output=True, text=True, check=True).stdout
@functools.lru_cache(maxsize=None)
def read_changed_paths(repository_path, commit_hash):
    return run_git(repository_path, 'show', '--format=', '--name-only', '--no-renames', commit_hash).split('\n')
@functools.lru_cache(maxsize=None)
def read_file_diff(repository_path, commit_hash, file_name):
    """All lines of the file as (sign, old number, new number, text), or None when the commit does not change such a file."""
    file_path = next((path for path in read_changed_paths(repository_path, commit_hash) if os.path.basename(path) == file_name), None)
    if file_path is None:
        return None
    diff = run_git(repository_path, 'show', '--format=', '--no-renames', '--unified=1000000', commit_hash, '--', file_path)
    diff_lines, old_number, new_number, is_inside_hunk = [], 0, 0, False
    for raw_line in diff.split('\n')[:-1]:
        hunk_header = re.match(r'@@ -(\d+)(?:,\d+)? \+(\d+)', raw_line)
        if hunk_header:
            old_number, new_number, is_inside_hunk = int(hunk_header.group(1)), int(hunk_header.group(2)), True
            continue
        if not is_inside_hunk or raw_line.startswith('\\'):
            continue
        sign, code_line = raw_line[:1] or ' ', raw_line[1:].rstrip('\r').replace('\t', '    ')
        diff_lines.append((sign, None if sign == '+' else old_number, None if sign == '-' else new_number, code_line))
        old_number += sign != '+'
        new_number += sign != '-'
    return diff_lines
def find_shown_positions(diff_lines, line_ranges):
    """The positions of the named lines, of the changed blocks they touch and of a few lines around them."""
    is_new_file = all(sign == '+' for sign, *_ in diff_lines)
    shown_positions = set()
    for first_line, last_line in line_ranges:
        named_positions = [position for position, (_, _, new_number, _) in enumerate(diff_lines)
                           if new_number is not None and first_line <= new_number <= last_line]
        if not named_positions:
            continue
        first_position, last_position = named_positions[0], named_positions[-1]
        if not is_new_file:
            top_limit, bottom_limit = first_position - MAX_LINES_OF_TOUCHED_BLOCK, last_position + MAX_LINES_OF_TOUCHED_BLOCK
            while first_position > max(0, top_limit) and diff_lines[first_position - 1][0] != ' ':
                first_position -= 1
            while last_position < min(len(diff_lines) - 1, bottom_limit) and diff_lines[last_position + 1][0] != ' ':
                last_position += 1
        shown_positions.update(range(max(0, first_position - CONTEXT_LINES), min(len(diff_lines), last_position + CONTEXT_LINES + 1)))
    return sorted(shown_positions)
def find_changed_characters(diff_lines):
    """Where a removed line is followed by the line that replaces it: the characters that differ, by the position of the line."""
    changed_characters_by_position = {}
    position = 0
    while position < len(diff_lines):
        removed_end = position
        while removed_end < len(diff_lines) and diff_lines[removed_end][0] == '-':
            removed_end += 1
        added_end = removed_end
        while added_end < len(diff_lines) and diff_lines[added_end][0] == '+':
            added_end += 1
        if removed_end - position == added_end - removed_end > 0:
            for removed_position, added_position in zip(range(position, removed_end), range(removed_end, added_end)):
                removed_text, added_text = diff_lines[removed_position][3], diff_lines[added_position][3]
                comparison = difflib.SequenceMatcher(None, removed_text, added_text, autojunk=False)
                if comparison.ratio() < 0.5:
                    continue
                removed_characters, added_characters = set(), set()
                for operation, removed_from, removed_to, added_from, added_to in comparison.get_opcodes():
                    if operation != 'equal':
                        removed_characters.update(range(removed_from, removed_to))
                        added_characters.update(range(added_from, added_to))
                changed_characters_by_position[removed_position] = removed_characters
                changed_characters_by_position[added_position] = added_characters
        position = max(added_end, position + 1)
    return changed_characters_by_position
def render_file_code(repository_path, commit_hash, file_name, line_ranges):
    """The table of the shown lines, or None when the commit has no such file or no such lines."""
    diff_lines = read_file_diff(repository_path, commit_hash, file_name)
    shown_positions = find_shown_positions(diff_lines, line_ranges) if diff_lines else []
    if not shown_positions:
        return None
    changed_characters_by_position = find_changed_characters(diff_lines)
    shown_texts = [diff_lines[position][3] for position in shown_positions if diff_lines[position][3].strip()]
    shared_indent = min((len(text) - len(text.lstrip(' ')) for text in shown_texts), default=0)
    is_csharp = file_name.endswith('.cs')
    lines_starting_in_text = find_lines_starting_in_text(diff_lines)
    rows, previous_position = [], None
    for position in shown_positions:
        sign, old_number, new_number, code_line = diff_lines[position]
        if previous_position is not None and position != previous_position + 1:
            rows.append('<tr class="gap"><td colspan="4">⋯</td></tr>')
        previous_position = position
        changed_characters = {character - shared_indent for character in changed_characters_by_position.get(position, ())}
        code_line = code_line[shared_indent:]
        own_indent = len(code_line) - len(code_line.lstrip(' '))
        row_class = {'+': 'added', '-': 'removed'}.get(sign, 'same')
        rows.append(f'<tr class="{row_class}"><td class="line-number">{old_number or ""}</td><td class="line-number">{new_number or ""}</td>'
                    f'<td class="sign">{sign.strip()}</td><td class="code-line" style="--indent:{own_indent}">{render_code_line(code_line, changed_characters, is_csharp, position in lines_starting_in_text)}</td></tr>')
    colour_scheme = 'code-box rider' if is_csharp else 'code-box'
    return f'<div class="{colour_scheme}" dir="ltr"><table>{"".join(rows)}</table></div>'
def render_commit_code(repository_path, commit_heading):
    """The code of every «hash · files with lines» of a commit line, and the addresses at which the commit has nothing to show."""
    commit_hash = re.search(r'`([0-9a-f]{7,12})`', commit_heading).group(1)
    files_html, addresses_without_code = [], []
    for file_name, lines_text in re.findall(r'`([^`:]+):([0-9,-]+)`', commit_heading):
        bounds = [[int(number) for number in line_range.split('-')] for line_range in lines_text.split(',')]
        file_html = render_file_code(repository_path, commit_hash, file_name, [(bound[0], bound[-1]) for bound in bounds])
        if file_html is None:
            addresses_without_code.append(f'{commit_hash} {file_name}:{lines_text}')
        else:
            files_html.append(f'<p class="code-file">{html.escape(file_name)}</p>{file_html}')
    return ''.join(files_html), addresses_without_code
