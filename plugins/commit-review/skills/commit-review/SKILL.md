---
name: commit-review
description: Commit review of the current branch for the owner — a numbered list of the branch's commits by hash, each told in plain product language (what changed for people, with a real example where a rule is not obvious), short, without code names, tests, docs or refactors. Use when the user types /commit-review, or asks for "список коммитов", "ревью коммитов", "что сделано в ветке по коммитам", or wants the commits of a branch explained before a merge.
---

# Commit review of a branch

The owner reads this list to review the branch commit by commit, and later reuses the wording as user
documentation (a help text behind a «?»). So every line must be true, short, and understandable by a
person who has not seen the code. The list, the page and the reply are in the language the
person writes to you in; the examples below are in Russian, their fixed words exist in every language.

Arguments, all optional: a base branch (default `origin/develop`), a commit range, extra repository
paths. With no arguments: the current branch against `origin/develop`.

## The one measure of every line

**Would someone who has never worked on this feature understand it at the first reading?** The owner built the feature long
ago or not at all, and does not remember how it works. If he has to stop, the line is wrong, however true it is.

- **The reader is a programmer who does not know this project.** The established terms of the trade, in the language of the
  list, are used and not explained: индекс, миграция, транзакция, очередь, фоновая задача, сокет, пуш, запрос, кэш, версия.
  A home-made word in place of a term («указатель» for an index, «фоновая работа» for a background task, «просьба» for a row
  in a queue) confuses more than the term. Unknown to the reader, and so told in plain words, are the inner parts of this
  project and names from its code.
- Each line is a small scene: who did what, and what that person then got or saw. Short sentences, one event in each, at most
  three. When the scene does not fit, leave out what is secondary, never the person or the action.
- A line stops the reader for one of three reasons; look for each before sending: the one who acts is not named; a word means
  something else to him; the steps of the server are told instead of what happened to a person.
- A question about how the product works means that the line was understood: answer it and do not touch the line. Only «I do not
  understand what this is about» is a complaint about the text.
- A line he has read and not complained about has passed and is not reworded any more. Its record is
  `{"line": "…", "passed_by_owner": "<date>"}`.

## The reference — follow it exactly

`reference-example.md` in this folder is the owner's approved list (2026-11-12, backend of
a feature branch). Every list this skill produces copies its shape exactly:
- items by topic, numbered; right after the number all short hashes of the item, then a colon and the topic;
- under the item one bullet per commit, starting with the hash, « · » and the file to open with the line number
  of the change (`File.cs:42`, several places `File.cs:827,1281`);
- under the commit «Было / Стало / Зачем» when it changed behaviour that existed before the branch, «Добавлено /
  Зачем» when it adds something new, with a real example wherever a rule is not obvious; «Зачем» is never left out;
- only feature and bug-fix commits; tests, docs, comments, refactors, merges are left out and named in one closing line.
Read `reference-example.md` before writing a list. If anything below seems to say otherwise, the reference wins.

## 1. Collect

1. `git fetch` the base, then `git log --reverse --no-merges <base>..HEAD`.
2. A task often spans repositories on a branch of the same name (the client and the backend
   the backend next to the client). Check the sibling repository for the same branch and include it.
3. **Read the diff of every commit**, not only its message. The message says what the author meant;
   the list says what the product now does.
4. Drop: merges, test-only, docs-only, comment-only commits, pure renames and refactors. Join commits
   that make one change (added, then renamed or corrected) into ONE item with both hashes.

## 2. Order and shape

- Sections by where the change lives: «Бэкенд» first, then «Админка», «Приложение». Inside a section,
  by time. One numbering through the whole list.
- **The short hashes stand right after the item's number**, before the title: «4. `e5c046bc`, `d67a9668`:
  отказ на невозможное задание». The owner copies a hash from the numbered line; a hash that appears only
  in a sub-bullet makes him hunt for it.
  - Keep commits of one topic in ONE numbered item. Do not give every commit a number of its own: a list
    of 38 numbers for 12 topics is unreadable.
  - In an item of several commits the hashes are listed after the number AND every line under the title
    starts with the hash of the commit it describes, so the owner sees which line is which commit.
  - A hash never stands on a line that says something another commit did.
  - «Было» belongs to the commit that changed it, as a line under that commit's hash.
  - Lines inside an item go in the order a reader needs to understand them, not strictly by time: the
    line that says what a person now gets comes first, and a commit that only prepares for it (a table,
    a stored field) comes after it, even when it was made earlier. Where no line depends on another,
    keep the order of time.
- **Every commit names the file to open: right after the hash, in backticks, the name of the file (no
  path) where the change of that line lives** — the one the owner should read first, normally the
  production file with the most changed lines. A second file only when the line cannot be understood
  from one (the rule in one file, the stored field in another). Never a test, a generated file, or a
  list of every file touched. Shape: «`e5c046bc` · `CreateGlobalRepeatTaskRequestValidator.cs:32`: …». The
  rule about no code names in the text stays: the file name is an address beside the hash, not part of
  the sentence.
  - **The file belongs to each line, not only to the commit.** When the lines of one commit live in
    different files, the commit is split into sub-bullets «hash · file», one per file, each with the
    lines whose change is in that file. Several «Добавлено» lines under one «hash · file» all claim
    to be in that one file.
  - Before writing, run `git show --stat <hash>` and open the diff of every production file it lists,
    to see which file each line's change is in.
  - **Every file carries the line number of the change**, after a colon inside the same backticks:
    `GlobalRepetitionUnits.cs:42`. The number is the first line of the change in the file as it is at the
    branch HEAD: take the hunk start from `git show -U0 <hash> -- <file>` (the `+N` of `@@`), then confirm at
    HEAD with `grep -n` or `git blame` that the line is still there, since later commits move it. Skip hunks
    that only add `using`/`import` lines. When the change sits in several places of one file, the numbers go
    after one colon, comma-separated, at most two or three: `UserService.cs:827,1281`. A new file gets `:1`.
    Why: 2026-11-25 the owner could not find the change inside the file from the name alone.
  - **Every sentence names its own range of lines.** Each sentence of «Добавлено / Стало» starts with the range of
    the code block it describes, first to last line at HEAD: «Строки 91–102: создаётся чат с учителем и админами.
    Строки 190–193: после отказа чат в архиве.» One sentence describes one block as a whole, not line by line. A
    single line only when the change is one line: «Строка 192: …». The header uses the same ranges
    (`TeacherInvitationService.cs:91-102,190-193`). With several files: «`ChatController.cs:117-123`: …».
    Why: 2026-11-27 the owner said a single «строка 91» does not show what happens; a range «с такой по такую»
    shows the whole piece of the feature in the diff.
  - **Line numbers are those of the commit's own diff, NOT of the branch HEAD.** The owner reviews commit by commit
    and opens the diff of that hash; later commits move the code, so a HEAD number misses. Take the number from
    `git show <hash>:<path>` (the file as that commit left it), the same as the `+N` of the hunk in `git show <hash>`,
    and confirm with `git show <hash>:<path> | sed -n '<N>p'` that the line is the change itself. This overrides
    «as it is at the branch HEAD» above.
    Why: 2026-11-27 the list said «строки 52–53» for the access check of `64eb21bf`; in that commit's diff the check
    stands at 46–47, and the owner could not review.
    Why: 2026-11-27 the owner checked `TeacherInvitationService.cs:91,192,362` against the diff and could not tell
    which sentence belonged to which number; half of the other numbers in the list had moved after the logo commits.
  - **Short text.** Each «Добавлено / Стало» is one to three short sentences with only the rule, its numbers and
    one example; «Зачем» is a few words. No retelling of «Было» inside «Стало», no explanations of the obvious.
    Why: 2026-11-27 the owner asked to cut the wording of the whole list to the essence.
  - Why: 2026-11-25, commit `a524c018` of a feature branch (backend) had four lines in four
    files, while the bullet named only the controller.
- **Which form an item takes depends on what the commit is:**
  - It changes behaviour that existed before the branch (is in the base): `Было` / `Стало` / `Зачем`.
  - **«Зачем» is mandatory under every «Добавлено», every «Было / Стало» and every «hash · file» sub-bullet**,
    even when the reason looks obvious. It names the feature the change serves and the benefit for a person
    (teacher, student, admin): «Зачем: учитель видит в чате результат по каждой суре». A shared «Зачем» for a
    whole item does not replace the line's own.
    Why: 2026-11-25 the owner asked «зачем это сделано» item by item on a feature branch (items 3–7).
  - It adds something new: NO «Было», and the line is labelled «Добавлено:», never «Стало:» — «Стало»
    is the second half of «Было / Стало» and reads wrong without a «Было». One to three lines saying
    what it does. A new feature is never told as a fix.
  - It refines a feature added earlier in the SAME branch: also no «Было» and no «раньше» — nobody
    ever saw the intermediate state. State only the final rule.
  - A small visible change (a field, a tab, a dialog): one line.
- **Mark the items that only change how the screen looks: `[UI]` right after the number**, before the
  hash. The owner has already seen the screen and skips these to spend the review on rules and data.
  - `[UI]` means: colour, size, spacing, animation, wording of a text, where an element sits, which
    part of a row takes the press, a dialog instead of an inline text. Nothing is counted, stored,
    requested, sorted or allowed differently.
  - Not `[UI]`: a new screen or column that shows data it did not show before, a new setting, a
    validation, sorting, anything that changes what the server is asked or what a role may do.
  - Never join a `[UI]` commit with a commit that is not `[UI]` in one item: the mark must be true for
    every hash of the item. Several `[UI]` commits on the same screen go together in one `[UI]` item,
    one line per change at most.
  - When any item is marked, put one line above the list saying what `[UI]` means.
- **Every commit line starts with its mark of risk**, before the hash: `* 🔴 `e5c046bc` · `File.cs:42``. The mark says how
  much a mistake in the commit would harm people:
  - Never mark by the topic of the commit («two people at once», «a migration», «a deletion»). Read the code, imagine the change
    is broken, and answer two questions: what exactly does a person lose or a stranger see, and how often would it happen?
  - 🔴 great damage: work or data lost for good, a stranger gets another person's data again and again, somebody gets past a
    ban, or many people cannot do their main action.
  - 🟡 medium impact: it is noticed and put right (press again, assign again), a message is missing, late or superfluous, or
    the damage is small and needs a rare coincidence of one second.
  - 🟢 small impact: wording, looks, one more call of a rule already read in another line.
  - Example: a father is unlinked in the very second his news about the child is written. One small item of news, one second:
    🟡. The code that chooses which parent gets every item of news: a mistake sends them to a stranger each time: 🔴.
  - The meaning of a mark names the impact of a mistake, never how to read or check («line by line», «skim»): the owner
    decides that himself (2026-12-30).
  - Take the level from the diff, not from the message. In doubt between two levels, read the code further until the two
    questions are answered; never raise a mark just in case. A commit split into
    several «hash · file» lines gets a mark on each line by what that line changes.
  - Mark all lines or none: the page builder refuses a half-marked list. It shows the meaning of the marks at the top of
    the page and draws before the topic's title a ring with the share of each risk, clockwise in the order of the lines, so the title
    in the list carries no mark. One dot for the whole topic misled the owner (2026-12-30): red for one line of eleven.
    A bar of one segment per line had a different length in every topic and looked uneven to him.
  - Mostly red means nothing: when more than about a third of the lines are red, look at each red one again.
    A second look also asks whether a 🟡 is too low, but a mark changes only when the code proves it, never to agree with
    the owner's doubt. Why: 2026-12-30 23 of 70 lines were red by their topic; read by the two questions, 12 stayed.
  Why: 2026-12-30 the owner reviewed 70 lines and could not tell where to concentrate and what to run through.
- No tables. Sub-bullets only for a real enumeration (the five sections, the steps of an example).
- The whole list reads in two or three minutes. If an item needs more than about five lines, it is
  carrying things that do not belong in it.

## 3. What a line says

- **Only the essence — the hard limit, checked before sending.** A line is ONE sentence with the one main thing the
  commit does; «Зачем» is a few words. Everything secondary goes out, even when true and verified: duplicate handling
  («повторная отправка не даёт второго уведомления»), backward compatibility («старое приложение не шлёт — засчитывается
  как раньше»), access edge cases, defaults, field lists longer than four items, formats. Test for every clause: if the
  owner deleted it, would he lose the main point of the commit? No → delete it yourself. The owner does not read long
  items: a list that grows with detail is a list nobody reads.
  Why: 2026-12-01 the owner reviewed a feature branch (backend) and said he skipped almost everything because of
  «вода»; his example: «при первом отказе ученик получает пуш… повторная отправка того же чтения второго уведомления не
  даёт» — the second half is noise.

- **The rule itself, nothing around it.** «Нажатие засчитывается учителю, как только дошло до
  сервера.» Not how the request is cancelled, not what the notification service does next, not what
  happens with the student's internet. Mechanics that the reader does not need to predict the
  product's behaviour are left out.
- **A line says what THIS commit's diff does — the owner opens the diff with the line beside it and must
  find the same thing in the changed code.** Before writing a line, open the diff and name the one thing
  the changed lines do. Then check the line against it:
  - Not a consequence of the change («блок страниц может занимать несколько страниц» for a commit that
    switches one check off for page blocks). Say the change: «для блока страниц проверка из `a7af7abe`
    не действует», and then the consequence as its example.
  - Not what a neighbouring commit does, and not what the whole feature gives. A commit that adds a table
    is «сервер хранит блоки задания: …», not the list of everything that now counts one task.
  - A commit that makes an exception to, or extends, a rule of another commit stands right after that
    commit and names it by hash.
  - Every check gets one concrete input that it refuses or accepts: «блок „сура 112“ прислал аяты суры
    113» — the owner tells checks apart by their examples, not by their names.
- **Only what happens.** Do not write a line about something that does not happen («учитель с
  меньшим числом часов баллы не теряет») unless the owner asked that exact question and wants it kept.
- **Product language.** What a person sees, gets, or is scored for. No class, method, field, table,
  file or endpoint names; no translated code names either. If the line needs a code name to be
  understood, the understanding is missing — reread the code.
- **The product's own words.** Take button, tab, card and column names from the string resources and
  put them in «». Use the word the UI uses for a concept («отметка», «приостановка», «назначить
  повторно»), one word for one thing through the whole list.
- **No everyday word that means something else.** «Сдача» is change in a shop: write «выполненное
  задание». Do not invent a concept the product does not have («оценка учителя» where there are no
  grades).
- **Every word that can be read two ways is completed in place:** not «окно» but «окно „Статистика
  учителя“»; not «счёт», «запись», «подсчёт», «ожидание» alone, but whose and of what. No glossary
  section — the clarification lives in the sentence. No «это», «он», «там», «такой» standing in for a
  thing; repeat the name.
- **An example with real numbers under every counting rule that is not obvious**, directly under the
  rule it shows, never two rules later: «учитель работает с 9:00 до 18:00, ученик выполнил задание в
  17:00, учитель проверил назавтра в 10:00. Засчитано 2 часа, а не 17». Two people compared
  («первый молчит, второй ответил в 01:00») explain a rule better than a definition.
- **Where the change takes effect is said in the sentence itself.** From a line the reader must know what the changed code
  does: writes to the database, tells an open app so that the screen changes by itself, sends a push, or answers a request.
  When the code only leaves a note that another part acts on, the line says both: «Строка 91 только записывает в базу
  данных, что …; … потом создаёт фоновая задача». Said inside the sentence, never as a heading or a tag.
  Why: 2027-01-01 «мама получает чат с новым учителем» left the owner guessing whether the screen or the database changes.
- **Defaults and limits as numbers:** «от 1 до 24, по умолчанию 6».
- **Say precisely what is counted and what is added**, so two true lines do not read as a
  contradiction («каждая проверка идёт в статистику» next to «ночные часы не прибавляются» needs
  «к часам ожидания»).
- **Never write a line from the commit's message alone**: a word like "again" or "moved" there has a case behind it that
  only the code shows. The section "The reading against the code" checks every line for this.

## 4. When the owner questions an item

This is where the list is made or ruined.

1. **Answer the question first**, in one to three plain sentences, with an example if it is a rule.
   If the owner restated the meaning correctly, say so in one word and give the corrected line.
2. **Recompose the item; do not append to it.** The fix for an unclear sentence is a different
   sentence, not the old one plus an explanation. An item must not get longer with each correction.
   Often the right new wording is the owner's own restatement, or the example from the chat answer he
   said was clear — put that wording into the item.
3. **Fix the cause, not the instance.** If the problem was a word («окно», «сдача»), a framing («было»
   on a new feature), or extra mechanics, find and fix every other place in the list with the same
   problem in the same pass.
4. **Resend the WHOLE list after every change**, even a one-line one. Never one item plus «остальное
   без изменений». Do not list what was fixed.
5. When the owner asks advice («может, убрать?»), give a recommendation and the reason in two
   sentences, change nothing until he decides.
6. When a rewrite is large or you are not sure it is what he meant, show the variant in the chat
   first and replace the saved file after he accepts it.

## 4a. Updating a list after new commits

When new commits land on a branch whose list already exists, the old lines are not trusted. For every item a new
commit joins, or whose code a new commit changed, rebuild the whole item from scratch: `git show --stat` and
`git show -U0` for EVERY hash of the item, old ones included, and check each line and each «Было» against those diffs
and against `origin/develop`. Never keep an old line number or an old «Было» because the item «was already checked».
Why: 2026-11-30 the update of a feature branch added `6331bacf` to item 2 but kept the old
lines of `ad06e1ba` (only 325,384): its main hunk 100–114 was lost and given to `6331bacf`, and the old «Было» was
wrong too (on develop automatic assignment did not look at the limit at all). The owner found it in the diff.

## 5. Where it is kept

Save the list to `.claude/plans/<branch-name>-commits.md` in the working copy (git-ignored; never
force-add it) and rewrite the file on every change, so the chat and the file never differ. If some
commits of the branch are not described yet, end the list with one line naming them.

## The review page — always, after the list is saved

The owner reviews on a page, not in the chat: each topic has a checkbox he ticks himself, a ticked topic folds to its
title line (a «Раскрыть» button opens it again), a counter shows how many topics are checked, a click on a hash copies it.
Every commit inside a topic has a small checkbox of its own: ticked, it folds to its address line, so the reader sees at once
where he stopped. Ticking all commits does not tick the topic.
Under each commit stands «Показать код», folded: it opens the named lines of that commit in place, coloured as an IDE shows a
commit, C# in the colours of Rider and the rest in those of Android Studio (removed, added, the changed part of a line, keywords, both line numbers), with three lines around them. The code is taken
from `git show` by the addresses of the list, so a wrong file or line number stops the build. Always pass the folder of the
repository; the page then holds source code and stays private to the owner.
After saving the list, build and publish that page:

```bash
python3 ~/.claude/skills/commit-review/build_review_page.py <list.md> <scratchpad>/commit-review.html \
  ~/.claude/skills/commit-review/review_template.html "<Ревью бэкенда: тема ветки>" \
  "Ветка <code>branch</code> в <code>repo</code>." "review-<repo>-<branch>" <language> <folder of the repository>
```

`<language>` is the language of the list: `ru` and `en` are in `page_words.json` beside the script. For any other language
write a JSON file in the scratchpad with the keys of `en` translated (`dir` is `rtl` for Arabic, Persian, Urdu, Hebrew) and
pass its path. The labels of the list («Было», «Стало», «Добавлено», «Зачем», «Пример») and the start of its closing line
(«Не описаны») are exactly the words of that file.

**No dividers inside a topic.** A topic is one card, and everything in it («Было», its commits, their «Стало» and «Зачем»)
belongs together: no line, no separate box, no coloured stripe and no caption that explains the connection. Only space
stands between the commits; the border of the card separates one topic from another.
Why: 2026-12-30 a line under a shared «Было» made the owner take it for a thing of its own. The first repair drew a green
stripe and a caption over it; he had only wanted the line gone. Repair what was named, add nothing.

Publish the HTML with the Artifact tool (first time with `icon: "checklist"`), and on every later change of the list
rebuild and republish the SAME file path, so the link and the owner's ticks stay (ticks live in his browser's storage
under the key given). One page per repository (backend, app). Give him the link in the reply; the chat answer then
carries only what changed, never the whole list again unless he asks.

## The reading against the code — the script builds no page without it

The author of the list cannot be the one who confirms it: a skipped check looks the same as a done one. So a reader of its
own checks each line, and leaves a record that the script asks for.

1. Launch a fresh agent (one for about 40 lines, in parallel) with the path of the list, the path of the repository, the
   base branch and this order, and not a word of what you believe:
   «For every line «Было», «Стало», «Добавлено» open the commit's diff, the code that calls it, and for «Было» the code
   before the commit. Find one real case: who does what, and when does the code come to this place? Then compare the line
   with the case. Refuse a line that is untrue, that promises what does not happen, whose case cannot occur, or that leaves out who or
   what causes it («a moved test»: moved by whom?) or that the case is a rare coincidence. The commit's message is not
   evidence. Answer for each line with its exact text: `when` (the case in one sentence), `code` (the file and lines that prove
   it), or the refusal with what really happens and the wording you would accept.»
2. A refused line is rewritten from what really happens, at the same length, and goes back to the reader. You never write
   the record of a line yourself.
3. The passed lines go into `<name of the list>-facts.json` beside the list: `[{"line": "Стало: …", "when": "…",
   "code": "File.cs:42"}]`, the text after the bullet, letter for letter. The script finds a record by that text, so a reworded
   line, also one reworded after a question of the owner, is checked again before the page is built.
   A product of several repositories: name them all in the order. «Приходил только пуш» is true or not in the app, not on the
   server. The same reader checks its own refused lines again; two or three rounds are usual.
4. When the owner asks about a line, its record already holds the answer: who, when, where in the code.

Why: 2026-12-31 a line said «о перенесённом тесте сообщается снова». Nobody had looked who moves a test and when; the word came
from the commit's message. The case was a rare coincidence of one second, and nothing was announced twice. The rule "verify
before writing" stood here already; nothing showed that it had been skipped.

## The stranger's reading — no list goes out without it

Whoever wrote the list cannot see its unclear words: the author knows the topic of the branch and completes them in the
head. The owner opens ONE commit and knows only the whole product. So another reader checks, every time, also after a
rewording:

1. Launch a fresh agent (a cheap model is enough) with the path of the list and this order, and nothing about the branch:
   «You are a programmer: you know the common terms of the trade (index, migration, queue, socket), but you have never seen this feature, this project's
   server, nor how anything works inside. Nobody will explain it to you. Read every line («Было», «Стало», «Добавлено», «Зачем»,
   the title of a topic) as if it were the only line you see. Name every noun and every "it" or "this" that could mean
   two things in the product, with both meanings and a wording that leaves one. Name every line after which you would ask
   "what is this about?". The title of the page and the lines above do not count as an explanation. Look words up in the
   product's texts, not in the commits. Name every sentence that, taken
   literally, says something else than it means. Then answer for every «Было», «Стало» and «Добавлено»,
   from the line alone:
   - `who`: who starts it? A person with a role, or the server and what sets it off. No answer in the line: refuse.
   - `does`: what exactly does that one do, as an action one could film? No such action in the line: refuse.
   - `gets`: what does which person get, see or lose?
   - `misreading`: the most natural wrong picture a person could take from the line. When the line does not rule it out, refuse. «none» only after you have looked for one.
   - `retold`: the whole in your own words. Repeating the line's words is not a retelling; what you can only repeat, you have
     not understood: refuse.
   Refuse also a line you had to read twice, and one that tells the order of the server's steps instead of what happened to a person. Do not guess to be helpful: a
   gap you can fill from your own cleverness is a gap for the owner. Give the wording you would accept.»
   The answers go into `<name of the list>-retold.json` beside the list: `[{"line": "Было: …", "who": "…", "does": "…",
   "gets": "…", "misreading": "…", "retold": "…", "reader": "reader-1", "worded_by": "author"}]`, the exact text. The script
   builds no page while a line has none, while a field is empty, while a retelling repeats four words of the line in a row,
   or while `reader` and `worded_by` are the same.
   **Nobody reads their own wording.** A line that takes the wording of a reader goes to a fresh agent, never back to that
   reader. A line reworded for any reason, also by the reader against the code, comes back here.
   **No word that only points elsewhere** («так же», «тогда», «это», «он»; the list per language is `pointer_words` in
   `page_words.json`): the thing is named again, even when the repeat looks clumsy. The script refuses such a line.
2. Take from its answer only the words that really have two readings in the product, and swap word for word, everywhere in the
   list. One or two words are added, never an explanation, a definition or a second sentence:
   - «список» → «список уведомлений», «список заданий», «список учеников», «список чатов»;
   - «задание» → the kind it is: «заучивание», «глобальное повторение», «интервальное повторение», «тест»; bare «задание»
     only when every kind is meant;
   - «проверка» → of the teacher or of the server; «назначение» → of a teacher or of a task; «обновление» → «выложили на сервер» or of
     the app; «отключение», «отметка», «заявка», «решение» → whose and of what.
   The kind is read in the code, not guessed. «It is clear from the context» is not an answer. The list must stay as
   short as it was: when it grew by more than about 5 %, explanations have crept in; cut them.
3. The same reader takes every sentence literally: what does the person do, and what do they see? A figure of speech is
   replaced by that action, at the same length: not «ученик может вернуться к датам отпуска» (as if by a time machine) but
   «ученик и позже увидит, по какое число одобрен отпуск».
4. Then the reading against the code, on the final wording. A line it changes goes through both readings again. Only then
   the page and the link.

Why: 2026-12-30 a list about notifications said «принятое заучивание остаётся в списке» in some twenty lines. The product
also has a list of tasks, and the owner took it for a change of that list. The rule about words with two readings stood in
section 3 already; the author had read it and saw nothing to complete. Each such word costs the owner a question.
2026-12-31 true lines still could not be understood: nobody had read them as a stranger after the reading against the code had
reworded them. Then a reader passed a line by repeating its words, and that wording was the reader's own. Hence the questions
above, the ban on copied phrases and the second reader.

## Before sending — check each item

- Would the owner ask «что это значит?» about any word in it? Then the word is wrong.
- Does it say «было» about something users never had?
- Is there a sentence about how the code does it rather than what the product does?
- Is there a line that could be deleted without the reader losing a rule?
- Is the example under the rule it explains?
- Does every commit line carry its mark of risk, and is it the level the diff deserves?
- Is every look-only item marked `[UI]`, and is every hash of a marked item really look-only?
- Do all hashes of an item stand right after its number, and does every line of a several-commit item
  start with its own hash? Did a topic get split into one number per commit (it must not)?
- Does every hash have the name of the file to open beside it? Does every line under it live in that
  file — checked against `git show --stat`; a commit with lines in several files split into «hash · file»?
- Does every file name carry a line number (`File.cs:42`, `File.cs:827,1281`), and does opening the file at
  that number at the branch HEAD land on exactly this change?
- Does every «Добавлено», «Было / Стало» and «hash · file» line have its own «Зачем», naming the feature and
  the benefit for a person?
- Opening the diff of each hash: is the line's statement what the changed code does — not its
  consequence, not a neighbour's work? Does every check have an example input?

## Shape, for reference

```
**Бэкенд**

1. `20c93ce6`: история выполненных заданий заучивания.
   * Было: повторное выполнение задания стирало запись о первом выполнении и о решении учителя.
   * Стало: бэкенд хранит каждое выполнение отдельно: когда ученик выполнил задание, какой учитель
     проверил, принял учитель задание или назначил повторно.
   * Зачем: по истории выполнений считается скорость проверки.
4. Отказ на невозможное задание.
   * `e5c046bc` · `GlobalRepetitionUnits.cs:1`: номер, которого нет («джуз 99»), получает отказ с объяснением.
     Было: ошибка сервера. Зачем: учитель видит, какой номер неверный, и задание с несуществующим джузом не
     сохраняется.
   * `d67a9668` · `CreateGlobalRepeatTaskRequestValidator.cs:46`: отказ, когда блоков нет или блоков больше 10.
     Зачем: задание без блоков нечего выполнять, а больше 10 блоков макет не предусматривает.
5. `7367dd40`: вопрос ученика в чате без ответа учителя.
   * Каждый подсчёт засчитывает, сколько ученик уже ждёт ответа. Пока ответа нет, число растёт.
   * Пример при подсчёте раз в сутки, в 00:00: оба вопроса пришли в 12:00, первый учитель молчит,
     второй ответил в 01:00 ночи.
      * Подсчёт в 00:00: у обоих 12 часов.
      * Следующий подсчёт: у второго 13 часов, у первого уже 36.
   * Зачем: статистика учителя показывает, сколько ученики ждут ответа, и долгое молчание видно сразу.
6. `3436f30c`: нажатие «Напомнить».
   * Нажатие засчитывается учителю, как только дошло до сервера.
   * Зачем: напоминание учителя попадает в его статистику, даже если ученик ещё не открыл приложение.

**Админка**

13. [UI] `387cff5e93`: «?» открывает пояснение в диалоге, а не раскрывает текст под полем.
```
