"""Builds the review page: build_review_page.py <list.md> <out.html> <template.html> <title> <subtitle> <localStorage key> [language or words file] [repository].

With the repository every commit line gets its changed code under it, folded."""
import html, json, os, re, sys
from commit_code import render_commit_code
def read_page_words(language_or_file):
    """The page's fixed words: a language of page_words.json, or a JSON file with the same keys for any other language."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'page_words.json'), encoding='utf-8') as words_file:
        words_by_language = json.load(words_file)
    if language_or_file in words_by_language:
        return words_by_language[language_or_file]
    if not os.path.isfile(language_or_file):
        sys.exit(f'No words for «{language_or_file}»: write a JSON file with the keys of "en" in page_words.json and pass its path')
    with open(language_or_file, encoding='utf-8') as words_file:
        page_words = json.load(words_file)
    missing_keys = words_by_language['en'].keys() - page_words.keys()
    if missing_keys:
        sys.exit(f'{language_or_file} has no words for: {", ".join(sorted(missing_keys))}')
    return page_words
source_path, output_path = sys.argv[1], sys.argv[2]
page_words = read_page_words(sys.argv[7] if len(sys.argv) > 7 else 'ru')
repository_path = sys.argv[8] if len(sys.argv) > 8 else None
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
def refuse_lines_without_facts():
    """No page while a line of the list has no record of the reader who checked it against the code.

    The record is found by the exact text of the line, so a reworded line has to be checked again.
    """
    facts_path = os.path.splitext(source_path)[0] + '-facts.json'
    records_by_line = {}
    if os.path.isfile(facts_path):
        with open(facts_path, encoding='utf-8') as facts_file:
            records_by_line = {record['line']: record for record in json.load(facts_file)}
    labels = tuple(f"{page_words[key]}:" for key in ('before', 'after', 'added'))
    claims = [line.strip()[2:].strip() for line in joined_lines if line.strip().startswith('* ')]
    unchecked_claims = [
        claim for claim in claims if claim.startswith(labels)
        and not all(str(records_by_line.get(claim, {}).get(field, '')).strip() for field in ('when', 'code'))
    ]
    if unchecked_claims:
        sys.exit(f'NO PAGE: {len(unchecked_claims)} lines were not checked against the code (section '
                 f'"The reading against the code"), records expected in {facts_path}:\n' + '\n'.join(unchecked_claims))
refuse_lines_without_facts()
RETELLING_FIELDS = ('who', 'does', 'gets', 'misreading', 'retold', 'reader', 'worded_by')
# Four words in a row are a copied phrase; three are often just the name of a thing («список уведомлений учителя»).
COPIED_WORDS_IN_A_ROW = 4
def find_copied_phrase(line, retelling):
    """The first phrase the retelling takes over from the line. Names in quotes are the product's own and may repeat."""
    line_words, retelling_words = (
        re.findall(r'\w+', re.sub(r'«[^»]*»', ' ', text).lower()) for text in (line, retelling))
    def list_phrases(words):
        return [tuple(words[start:start + COPIED_WORDS_IN_A_ROW]) for start in range(len(words) - COPIED_WORDS_IN_A_ROW + 1)]
    phrases_of_line = set(list_phrases(line_words))
    return next((' '.join(phrase) for phrase in list_phrases(retelling_words) if phrase in phrases_of_line), None)
def find_pointer_word(claim):
    """The first word that only points at something said elsewhere: the reader has to go and look for what it means."""
    text = re.sub(r'«[^»]*»', ' ', claim).lower()
    return next((word for word in page_words.get('pointer_words', []) if re.search(rf'\b{re.escape(word)}\b', text)), None)
def explain_refused_retelling(claim, record):
    if record is None:
        return 'nobody retold it'
    if record.get('passed_by_owner'):
        return None
    empty_fields = [field for field in RETELLING_FIELDS if not str(record.get(field) or '').strip()]
    if empty_fields:
        return 'no answer to: ' + ', '.join(empty_fields)
    if record['reader'] == record['worded_by']:
        return 'read by the one who worded it'
    pointer_word = find_pointer_word(claim)
    if pointer_word:
        return f'"{pointer_word}" points at something said elsewhere: name the thing'
    copied_phrase = find_copied_phrase(claim, record['retold'])
    return f'the retelling repeats the line: "{copied_phrase}"' if copied_phrase else None
def refuse_lines_nobody_retold():
    """No page while a line was not understood by a reader who does not know the branch.

    True and understandable are two things: the reader against the code passes a true line that nobody can follow. A retelling
    in the words of the line, or by the one who worded it, hides the gap instead of finding it.
    """
    retellings_path = os.path.splitext(source_path)[0] + '-retold.json'
    record_by_line = {}
    if os.path.isfile(retellings_path):
        with open(retellings_path, encoding='utf-8') as retellings_file:
            record_by_line = {record['line']: record for record in json.load(retellings_file)}
    labels = tuple(f"{page_words[key]}:" for key in ('before', 'after', 'added'))
    claims = [line.strip()[2:].strip() for line in joined_lines if line.strip().startswith('* ')]
    refusals = [
        f'{refusal} | {claim}' for claim in claims if claim.startswith(labels)
        and (refusal := explain_refused_retelling(claim, record_by_line.get(claim)))
    ]
    if refusals:
        sys.exit(f'NO PAGE: {len(refusals)} lines did not pass the stranger (section "The stranger\'s reading"), '
                 f'answers expected in {retellings_path}:\n' + '\n'.join(refusals))
refuse_lines_nobody_retold()
# The marks of risk, the highest first, each with its meaning.
RISKS = page_words['risks']
RISK_PATTERN = '(' + '|'.join(map(re.escape, RISKS)) + r')\s+'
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
    if line.startswith(page_words['not_described']):
        tail_lines.append(line); current_item = None; continue
    indent = len(line) - len(line.lstrip()); bullet_text = line.strip()[2:]
    if indent == 3:
        risk_match = re.match(RISK_PATTERN, bullet_text)
        commit_text = bullet_text[risk_match.end():] if risk_match else bullet_text
        if commit_text.startswith('`'):
            commit_heading, _, rest = commit_text.partition(' — ')
            current_commit = {'risk': risk_match.group(1) if risk_match else None, 'heading': commit_heading, 'lines': [rest] if rest else []}
            current_item['commits'].append(current_commit)
        else:
            current_item['notes'].append(bullet_text); current_commit = None
    elif current_commit is not None:
        current_commit['lines'].append(bullet_text)
all_commits = [commit for review_item in review_items for commit in review_item['commits']]
unmarked_commits = [commit['heading'] for commit in all_commits if not commit['risk']]
has_risk_marks = len(unmarked_commits) < len(all_commits)
if has_risk_marks and unmarked_commits:
    sys.exit('Some commits have a mark of risk and these have none:\n' + '\n'.join(unmarked_commits))
def render_risk_mark(risk):
    meaning = html.escape(RISKS[risk])
    return f'<span class="risk" role="img" aria-label="{meaning}" title="{meaning}">{risk}</span>'
def render_risk_ring(commits):
    # The share of each risk in the topic, clockwise from the top in the order of the commit lines; one size for every topic.
    risks_of_topic = [commit['risk'] for commit in commits]
    counts = ', '.join(f'{risk} {risks_of_topic.count(risk)}' for risk in RISKS if risk in risks_of_topic)
    degrees_per_line = 360 / len(risks_of_topic)
    arcs = ', '.join(f'var(--risk-{list(RISKS).index(risk) + 1}) {position * degrees_per_line:.1f}deg {(position + 1) * degrees_per_line:.1f}deg'
                     for position, risk in enumerate(risks_of_topic))
    return f'<span class="risk-ring" role="img" aria-label="{counts}" title="{counts}" style="background: conic-gradient({arcs})"></span>'
LABELS = [page_words[key] for key in ('before', 'after', 'added', 'why', 'example')] + page_words['other_labels']
COPY_TITLE = html.escape(page_words['copy'])
def format_inline_markup(text):
    text = html.escape(text)
    text = re.sub(r'`([0-9a-f]{7,12})`', lambda match: f'<button class="hash" type="button" data-hash="{match.group(1)}" title="{COPY_TITLE}">{match.group(1)}</button>', text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    return text
def render_labelled_paragraphs(text):
    # split a line into labelled segments
    label_pattern = r'(?:(?<=^)|(?<=\. )|(?<=\? ))(' + '|'.join(map(re.escape, LABELS)) + r'):'
    parts = re.split(label_pattern, text)
    paragraphs = []
    if parts[0].strip():
        paragraphs.append('<p>' + format_inline_markup(parts[0].strip()) + '</p>')
    for index in range(1, len(parts), 2):
        label, body_text = parts[index], parts[index+1].strip()
        css_class = {page_words['before']: 'was', page_words['after']: 'now', page_words['added']: 'add'}.get(label, 'why')
        paragraphs.append(f'<p class="row"><span class="lab {css_class}">{label}</span><span class="txt">{format_inline_markup(body_text)}</span></p>')
    return '\n'.join(paragraphs)
commit_keys = set()
def create_commit_key(commit_heading):
    """The place where the tick of a commit is kept: its hashes and files without the line numbers, which move when the list is corrected."""
    address = re.sub(r':[0-9,-]+`', '`', commit_heading)
    commit_key, occurrence = f'commit {address}', 1
    while commit_key in commit_keys:
        occurrence += 1
        commit_key = f'commit {address} {occurrence}'
    commit_keys.add(commit_key)
    return commit_key
addresses_without_code = []
def render_folded_code(commit_heading):
    if not repository_path:
        return ''
    code_html, missing_addresses = render_commit_code(repository_path, commit_heading)
    addresses_without_code.extend(missing_addresses)
    if not code_html:
        return ''
    show_label, hide_label = html.escape(page_words['show_code']), html.escape(page_words['hide_code'])
    return (f'<details class="commit-code"><summary><span class="when-closed">{show_label}</span><span class="when-open">{hide_label}</span></summary>'
            f'{code_html}</details>')
READ_LABEL = html.escape(page_words['read'])
page_parts = []
for review_item in review_items:
    hash_buttons_html = ' '.join(f'<button class="hash" type="button" data-hash="{hash_text}" title="{COPY_TITLE}">{hash_text}</button>' for hash_text in review_item['hashes'])
    title_html = format_inline_markup(review_item['title'][0].upper() + review_item['title'][1:])
    hash_buttons_html += ''.join(f' <span class="chead"><code>{html.escape(file_name)}</code></span>' for file_name in review_item['files'])
    if has_risk_marks and review_item['commits']:
        title_html = render_risk_ring(review_item['commits']) + title_html
    page_parts.append(f'''<section class="item" id="item-{review_item['number']}" data-key="{review_item['number']}">
<header>
<label class="tick"><input type="checkbox" id="check-{review_item['number']}"><span class="num">{review_item['number']}</span></label>
<div class="head"><h2>{title_html}</h2><div class="hashes">{hash_buttons_html}</div></div>
<button class="toggle" type="button" id="toggle-{review_item['number']}" hidden></button>
</header>
<div class="body">''')
    for note in review_item['notes']:
        page_parts.append('<div class="note">' + render_labelled_paragraphs(note) + '</div>')
    for commit in review_item['commits']:
        page_parts.append(f'<article class="commit" data-key="{html.escape(create_commit_key(commit["heading"]))}"><div class="chead"><input class="commit-read" type="checkbox" aria-label="{READ_LABEL}" title="{READ_LABEL}">' + (render_risk_mark(commit['risk']) if commit['risk'] else '') + format_inline_markup(commit['heading']) + '<button class="linkbtn commit-toggle" type="button" hidden></button></div>' + '\n'.join(render_labelled_paragraphs(commit_line) for commit_line in commit['lines']) + render_folded_code(commit['heading']) + '</article>')
    page_parts.append('</div></section>')
if addresses_without_code:
    sys.exit('NO PAGE: the commit does not have these lines, so the address in the list is wrong:\n' + '\n'.join(addresses_without_code))
tail_html = ''.join('<p class="tail">' + format_inline_markup(tail_line) + '</p>' for tail_line in tail_lines)
checked_progress_html = html.escape(page_words['checked_progress']).replace('{checked}', '<b id="done-count">0</b>').replace('{total}', str(len(review_items)))
risk_legend_html = '<ul class="risks">' + ''.join(f'<li><span aria-hidden="true">{risk}</span> {html.escape(meaning)}</li>' for risk, meaning in RISKS.items()) + '</ul>' if has_risk_marks else ''
button_words = json.dumps({key: page_words[key] for key in ('expand', 'collapse', 'done')}, ensure_ascii=False).replace('</', '<\\/')
page = open(sys.argv[3], encoding='utf-8').read()
for placeholder, replacement_html in {'LANG': page_words['lang'], 'DIR': page_words['dir'], 'COPYHINT': html.escape(page_words['copy_hint']),
                          'CHECKEDPROGRESS': checked_progress_html, 'EXPANDALL': html.escape(page_words['expand_all']), 'RISKLEGEND': risk_legend_html, 'BUTTONWORDS': button_words}.items():
    page = page.replace(f'<!--{placeholder}-->', replacement_html)
page = page.replace('<!--TITLE-->', sys.argv[4]).replace('<!--SUBTITLE-->', sys.argv[5]).replace('<!--STORAGEKEY-->', sys.argv[6]).replace('<!--ITEMS-->', '\n'.join(page_parts)).replace('<!--TAIL-->', tail_html)
open(output_path, 'w', encoding='utf-8').write(page)
print(len(review_items), sum(len(review_item['commits']) for review_item in review_items))
