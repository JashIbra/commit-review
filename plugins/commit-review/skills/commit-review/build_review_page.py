import re, html, sys
source_path, output_path = sys.argv[1], sys.argv[2]
raw_lines = open(source_path, encoding='utf-8').read().split('\n')
# join continuation lines
joined_lines = []
for raw_line in raw_lines:
    stripped_line = raw_line.strip()
    if not stripped_line:
        joined_lines.append(''); continue
    is_item = re.match(r'^\d+\. ', raw_line)
    is_bullet = stripped_line.startswith('* ')
    if joined_lines and joined_lines[-1] and not is_item and not is_bullet and raw_line.startswith(' '):
        joined_lines[-1] += ' ' + stripped_line
    else:
        joined_lines.append(raw_line)
review_items = []; tail_lines = []; current_item = None; current_commit = None
for line in joined_lines:
    if not line: continue
    item_match = re.match(r'^(\d+)\. (.*)$', line)
    if item_match:
        heading = item_match.group(2)
        hashes = re.findall(r'`([0-9a-f]{7,12})`', heading.split(': ', 1)[0])
        files = re.findall(r'· `([^`]+)`', heading.split(': ', 1)[0])
        title = heading.split(': ', 1)[1] if ': ' in heading else heading
        current_item = {'number': item_match.group(1), 'hashes': hashes, 'files': files, 'title': title, 'notes': [], 'commits': []}
        review_items.append(current_item); current_commit = None; continue
    if current_item is None:
        continue
    if line.startswith('Не описаны'):
        tail_lines.append(line); current_item = None; continue
    indent = len(line) - len(line.lstrip()); bullet_text = line.strip()[2:]
    if indent == 3:
        if bullet_text.startswith('`'):
            commit_heading, _, rest = bullet_text.partition(' — ')
            current_commit = {'heading': commit_heading, 'lines': [rest] if rest else []}
            current_item['commits'].append(current_commit)
        else:
            current_item['notes'].append(bullet_text); current_commit = None
    elif current_commit is not None:
        current_commit['lines'].append(bullet_text)
LABELS = ['Было', 'Стало', 'Добавлено', 'Зачем', 'Пример', 'Как считается', 'Что хранится', 'Зачем все эти проверки']
def format_inline_markup(text):
    text = html.escape(text)
    text = re.sub(r'`([0-9a-f]{7,12})`', r'<button class="hash" type="button" data-hash="\1" title="Скопировать">\1</button>', text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    return text
def render_labelled_paragraphs(text):
    # split a line into labelled segments
    label_pattern = r'(?:(?<=^)|(?<=\. )|(?<=\? ))(' + '|'.join(LABELS) + r'):'
    parts = re.split(label_pattern, text)
    paragraphs = []
    if parts[0].strip():
        paragraphs.append('<p>' + format_inline_markup(parts[0].strip()) + '</p>')
    for index in range(1, len(parts), 2):
        label, body_text = parts[index], parts[index+1].strip()
        css_class = {'Было': 'was', 'Стало': 'now', 'Добавлено': 'add'}.get(label, 'why')
        paragraphs.append(f'<p class="row"><span class="lab {css_class}">{label}</span><span class="txt">{format_inline_markup(body_text)}</span></p>')
    return '\n'.join(paragraphs)
page_parts = []
for review_item in review_items:
    hash_buttons_html = ' '.join(f'<button class="hash" type="button" data-hash="{hash_text}" title="Скопировать">{hash_text}</button>' for hash_text in review_item['hashes'])
    title_html = format_inline_markup(review_item['title'][0].upper() + review_item['title'][1:])
    hash_buttons_html += ''.join(f' <span class="chead"><code>{html.escape(file_name)}</code></span>' for file_name in review_item['files'])
    page_parts.append(f'''<section class="item" id="item-{review_item['number']}" data-key="{review_item['number']}">
<header>
<label class="tick"><input type="checkbox" id="check-{review_item['number']}"><span class="num">{review_item['number']}</span></label>
<div class="head"><h2>{title_html}</h2><div class="hashes">{hash_buttons_html}</div></div>
<button class="toggle" type="button" id="toggle-{review_item['number']}" hidden>Раскрыть</button>
</header>
<div class="body">''')
    for note in review_item['notes']:
        page_parts.append('<div class="note">' + render_labelled_paragraphs(note) + '</div>')
    for commit in review_item['commits']:
        page_parts.append('<article class="commit"><div class="chead">' + format_inline_markup(commit['heading']) + '</div>' + '\n'.join(render_labelled_paragraphs(commit_line) for commit_line in commit['lines']) + '</article>')
    page_parts.append('</div></section>')
tail_html = ''.join('<p class="tail">' + format_inline_markup(tail_line) + '</p>' for tail_line in tail_lines)
page = open(sys.argv[3], encoding='utf-8').read().replace('<!--TITLE-->', sys.argv[4]).replace('<!--SUBTITLE-->', sys.argv[5]).replace('<!--STORAGEKEY-->', sys.argv[6]).replace('<!--ITEMS-->', '\n'.join(page_parts)).replace('<!--TAIL-->', tail_html).replace('<!--TOTAL-->', str(len(review_items)))
open(output_path, 'w', encoding='utf-8').write(page)
print(len(review_items), sum(len(review_item['commits']) for review_item in review_items))
