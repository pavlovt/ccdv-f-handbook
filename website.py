#!/usr/bin/env python3
"""Write the books as web pages into a checkout of the website.

Usage:
    python website.py <folder of pavlovt.github.io>

It writes projects/ccdv-f-handbook/<book>/ there: a contents page for each book
and a page for each chapter, in the layout that the documentation of every
project on the site has (docs.css), the Markdown of each page beside it,
llms.txt, and the pages' lines in the site's sitemap.xml. The site's header is
taken from its home page. The landing page, projects/ccdv-f-handbook/index.html,
is written by hand in the site and is not touched.

The text is rendered by pandoc, as it is for the EPUBs. What a model wrote for
a page is in <book>/web.json, keyed by the chapter's file name:

    description   the page's meta description (required, except for answer keys)
    index         false keeps the page out of search engines: for a listening
                  chapter that only retells another chapter
    counterpart   "<book>/<file>" of the chapter that has the subject in full;
                  a page with "index": false links to it

It fails if a link in what it wrote leads nowhere. It publishes nothing.
Requires pandoc on PATH.
"""
import html, json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
ORIGIN = "https://pavlovt.github.io/"
BASE = "projects/ccdv-f-handbook/"
GITHUB = "https://github.com/pavlovt/ccdv-f-handbook"
# Shown in the header of the site for this project.
PROJECT = "CCDV-F Handbook"
TAGLINE = ("Three volumes of study handbook for the Claude Certified Developer – Foundations (CCDV-F) exam, "
           "with 1,016 practice questions, and two listening books, to read online or download as EPUB.")

# folder: the book's folder here. slug: its folder on the site. name: its title on its contents page.
# nav: its title in the navigation. short: its title after a chapter's, in the browser tab and in search
# results. text: what the navigation calls its chapters. cover: its picture in covers/ of the site.
BOOKS = [
    dict(folder="vol1", slug="handbook", name="A Study Handbook for the CCDV-F Exam",
         nav="Volume I: Study Handbook", short="CCDV-F Handbook, Volume I", text="Chapters",
         cover="ccdv-f-vol1.png?v=2"),
    dict(folder="vol2", slug="volume-2", name="Volume II: Depth in the Heavy Domains",
         nav="Volume II: The Heavy Domains", short="CCDV-F Handbook, Volume II", text="Chapters",
         cover="ccdv-f-vol2.png?v=2"),
    dict(folder="vol3", slug="mock-exams", name="Volume III: Twelve Advanced Mock Exams",
         nav="Volume III: Mock Exams", short="CCDV-F Mock Exams, Volume III", text="The book",
         cover="ccdv-f-vol3.png?v=2"),
    dict(folder="audio", slug="listening-edition", name="The Listening Edition",
         nav="The Listening Edition", short="CCDV-F Listening Edition", text="Parts",
         cover="ccdv-f-listening.png"),
    dict(folder="ai-dev-audio", slug="engineering-with-models-and-agents",
         name="Engineering with Models and Agents: A Developer’s Listening Handbook",
         nav="Engineering with Models and Agents", short="Engineering with Models and Agents", text="Parts",
         cover="engineering-with-models-and-agents.png?v=2"),
]

esc = lambda text: html.escape(text, quote=True)
plain = lambda markup: html.unescape(re.sub(r"<[^>]+>", "", markup)).strip()


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read().replace("\r\n", "\n")


def meta(book, key):
    found = re.search(rf"^{key}:\s*(.+)$", read(os.path.join(ROOT, book["folder"], "meta.yaml")), re.M)
    if not found:
        sys.exit(f"{book['folder']}/meta.yaml has no {key}")
    return found.group(1).strip()


def kind(name):
    """Which group of the navigation a chapter file is in."""
    if "answer-key" in name:
        return "Answer keys"
    if re.search(r"(^|-)exam(-|$)", name):
        return "Exams"
    if name in ("glossary", "resources"):
        return "Reference"
    return "text"


_PLAIN_CODE = None


def plain_code():
    """The option that leaves code as plain text: the site has no colours for pandoc's highlighting.

    pandoc 3.8 renamed --no-highlight to --syntax-highlighting=none and warns on the old name.
    """
    global _PLAIN_CODE
    if _PLAIN_CODE is None:
        out = subprocess.run(["pandoc", "--version"], capture_output=True, text=True).stdout
        found = re.search(r"pandoc(?:\.exe)?\s+(\d+)\.(\d+)", out)
        new = found and (int(found.group(1)), int(found.group(2))) >= (3, 8)
        _PLAIN_CODE = "--syntax-highlighting=none" if new else "--no-highlight"
    return _PLAIN_CODE


def pandoc(path):
    done = subprocess.run(["pandoc", "-f", "markdown-smart", "-t", "html5", "--wrap=none", plain_code(), path],
                          capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        sys.exit(f"pandoc failed on {path}\n{done.stderr}")
    return done.stdout


def load():
    """The books with their chapters, each chapter rendered and with what web.json says about it."""
    jobs = []
    for book in BOOKS:
        folder = os.path.join(ROOT, book["folder"])
        book["description"] = meta(book, "description")
        book["epub"] = meta(book, "output")
        web_path = os.path.join(folder, "web.json")
        web = json.loads(read(web_path)) if os.path.exists(web_path) else {}
        files = sorted(f for f in os.listdir(os.path.join(folder, "src")) if f.endswith(".md"))
        unknown = sorted(set(web) - set(files))
        if unknown:
            sys.exit(f"{book['folder']}/web.json names files that are not in src/: {', '.join(unknown)}")
        book["chapters"] = []
        seen_text = False
        for file in files:
            name = re.sub(r"^\d+-", "", file[:-3])
            group = kind(name)
            if group == "text":
                # the chapters after the exams and the keys, such as how to read the results
                group = "Afterwards" if seen_text and book["chapters"][-1]["group"] != book["text"] else book["text"]
                seen_text = True
            chapter = dict(book=book, file=file, name=name, group=group, path=os.path.join(folder, "src", file),
                           **web.get(file, {}))
            if any(other["name"] == name for other in book["chapters"]):
                sys.exit(f"{book['folder']}: two files make the page {name}")
            book["chapters"].append(chapter)
            jobs.append(chapter)
    with ThreadPoolExecutor(8) as pool:
        for chapter, body in zip(jobs, pool.map(lambda c: pandoc(c["path"]), jobs)):
            title = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
            if not title:
                sys.exit(f"{chapter['path']} has no level-1 heading")
            chapter["body"] = body
            chapter["title"] = plain(title.group(1))
            if "description" not in chapter:
                if "answer-key" not in chapter["name"]:
                    sys.exit(f"{chapter['book']['folder']}/web.json has no description for {chapter['file']}")
                chapter["description"] = (f"{chapter['title']} of {chapter['book']['short']}, with the correct "
                                          "option for every question and the reasoning behind it.")
    by_file = {f"{c['book']['folder']}/{c['file']}": c for c in jobs}
    for chapter in jobs:
        target = chapter.get("counterpart")
        if target and target not in by_file:
            sys.exit(f"{chapter['book']['folder']}/web.json: {chapter['file']} has the counterpart {target}, "
                     "which is not a chapter")
        chapter["counterpart"] = by_file.get(target)
        if chapter.get("index", True) is False:
            if not chapter["counterpart"]:
                sys.exit(f"{chapter['book']['folder']}/web.json: {chapter['file']} is kept out of search engines "
                         "and names no counterpart")
            chapter["counterpart"].setdefault("retold", []).append(chapter)
    return jobs


def url(chapter):
    return f"{BASE}{chapter['book']['slug']}/{chapter['name']}/"


def header(home, up):
    """The site's header, seen from a page `up` away from the site's root, with this project current."""
    found = re.search(r'<header class="site-header">.*?</header>', home, re.S)
    if not found:
        sys.exit("no header in the home page of the site")
    markup = found.group(0).replace(' aria-current="page"', "")
    markup = re.sub(r'href="(?![a-z]+:|#)([^"]*)"',
                    lambda m: f'href="{up}{re.sub(r"^[.]/", "", m.group(1))}"', markup)
    current = f'href="{up}{BASE}"'
    if current not in markup:
        sys.exit(f"the home page navigation has no link to {BASE}")
    return markup.replace(current, f'{current} aria-current="page"')


def document(home, depth, title, description, path, body, cover, indexed=True):
    up = "../" * depth
    style = re.search(r'href="(style\.css[^"]*)"', home)
    style = style.group(1) if style else "style.css"
    markdown = f"{ORIGIN}{path.rstrip('/')}.md"
    robots = "" if indexed else '\n<meta name="robots" content="noindex, follow">'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<script>try {{ document.querySelector('meta[name="color-scheme"]').content = localStorage.getItem('color-scheme') ?? 'light dark'; }} catch {{}}</script>
<title>{esc(title)} · pavlovt</title>
<meta name="description" content="{esc(description)}">{robots}
<link rel="canonical" href="{ORIGIN}{path}">
<link rel="alternate" type="text/markdown" href="{markdown}">
<link rel="describedby" type="text/plain" href="{ORIGIN}{BASE}llms.txt" title="llms.txt">
<meta property="og:type" content="article">
<meta property="og:site_name" content="pavlovt">
<meta property="og:title" content="{esc(title)} · pavlovt">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{ORIGIN}{path}">
<meta property="og:image" content="{ORIGIN}covers/{cover.split('?')[0]}">
<meta name="twitter:card" content="summary">
<link rel="stylesheet" href="{up}{style}">
<link rel="stylesheet" href="{up}docs.css">
<script src="{up}theme.js" defer></script>
</head>
<body>
{header(home, up)}

{body}

<footer class="site-footer">
  <div class="wrap"><a href="{up}">← All projects</a></div>
</footer>
</body>
</html>
"""


def groups(book):
    """The chapters of a book as the navigation groups them: [(title, [chapter])]."""
    found = []
    for chapter in book["chapters"]:
        if not found or found[-1][0] != chapter["group"]:
            found.append((chapter["group"], []))
        found[-1][1].append(chapter)
    return found


def sidebar(up, here_book, here=None):
    """Every book, each a group that opens; the book of the page is open. `up` leads to the project's folder."""
    out = []
    for book in BOOKS:
        current = ' aria-current="page"' if book is here_book and here is None else ""
        out.append(f'<details class="docs-group"{" open" if book is here_book else ""}>\n'
                   f"<summary>{esc(book['nav'])}</summary>\n"
                   f'<ul>\n<li><a href="{up}{book["slug"]}/"{current}>Contents and download</a></li>\n</ul>')
        for title, chapters in groups(book):
            items = "\n".join(
                f'<li><a href="{up}{book["slug"]}/{c["name"]}/"{" aria-current=" + chr(34) + "page" + chr(34) if c is here else ""}>'
                f"{esc(c['title'])}</a></li>" for c in chapters)
            out.append(f"<p>{esc(title)}</p>\n<ul>\n{items}\n</ul>")
        out.append("</details>")
    return "\n".join(out)


def layout(up, book, main, chapter=None):
    side = sidebar(up, book, chapter)
    return f"""<div class="wrap docs">
<details class="docs-menu">
<summary>Documentation pages</summary>
{side}
</details>
<nav class="docs-side" aria-label="Books">
{side}
</nav>
<main>
{main}
</main>
</div>"""


def link(chapter, up="../../"):
    return f'<a href="{up}{chapter["book"]["slug"]}/{chapter["name"]}/">{esc(chapter["title"])}</a>'


def chapter_page(home, chapter):
    book = chapter["book"]
    # pandoc gives a table the column widths of its Markdown source, which break a model name in a narrow
    # column; without them the browser sizes the columns by what is in them.
    body = re.sub(r"<colgroup>.*?</colgroup>\n?", "", chapter["body"], flags=re.S)
    body = re.sub(r'<table style="width:\d+%;?">', "<table>", body)
    body = body.replace("<table", '<div class="table-scroll"><table').replace("</table>", "</table></div>")
    indexed = chapter.get("index", True) is not False
    # A part that only retells another chapter says where the subject is in full.
    if not indexed:
        other = chapter["counterpart"]
        where = (f"This part retells {link(other)}, a chapter of the study handbook, for listening. "
                 "The chapter has the tables, the code and the practice questions."
                 if other["book"]["folder"].startswith("vol") else
                 f"The same subject is told in full in {link(other)}, a part of "
                 f'<a href="../../{other["book"]["slug"]}/">{esc(other["book"]["nav"])}</a>.')
        body = body.replace("</h1>", f'</h1>\n<p class="muted">{where}</p>', 1)
    subtitles = re.findall(r'<h2 id="([^"]+)"[^>]*>(.*?)</h2>', body, re.S)
    if len(subtitles) > 1:
        items = "\n".join(f'<li><a href="#{esc(i)}">{text}</a></li>' for i, text in subtitles)
        contents = (f'<nav class="docs-contents" aria-labelledby="on-this-page">\n<p id="on-this-page">On this page</p>\n'
                    f"<ul>\n{items}\n</ul>\n</nav>\n")
        body = body.replace("<h2 ", contents + "<h2 ", 1)
    also = "".join(f'<p class="muted">This chapter is retold for listening in {link(c)}, a part of '
                   f'<a href="../../{c["book"]["slug"]}/">{esc(c["book"]["nav"])}</a>.</p>\n'
                   for c in chapter.get("retold", []) if c["book"]["folder"] == "audio")
    chapters = book["chapters"]
    at = chapters.index(chapter)
    before = f'<a href="../{chapters[at - 1]["name"]}/">← {esc(chapters[at - 1]["title"])}</a>' if at else "<span></span>"
    after = (f'<a href="../{chapters[at + 1]["name"]}/">Next: {esc(chapters[at + 1]["title"])}</a>'
             if at + 1 < len(chapters) else "<span></span>")
    main = (f'<nav class="docs-path" aria-label="Book"><a href="../">{esc(book["name"])}</a> '
            f'<span aria-hidden="true">›</span> {esc(chapter["group"])}</nav>\n'
            f'{body}{also}<nav class="turns">{before}{after}</nav>')
    return document(home, 4, f"{chapter['title']} · {book['short']}", chapter["description"], url(chapter),
                    layout("../../", book, main, chapter), book["cover"], indexed)


def book_page(home, book):
    parts = []
    for title, chapters in groups(book):
        items = "\n".join(f'<li><a href="{c["name"]}/">{esc(c["title"])}</a>: {esc(c["description"])}</li>'
                          for c in chapters)
        parts.append(f'<h2 id="{re.sub(r"[^a-z]+", "-", title.lower())}">{esc(title)}</h2>\n<ul>\n{items}\n</ul>')
    main = f"""<nav class="docs-path" aria-label="Project"><a href="../">{PROJECT}</a></nav>
<h1>{esc(book["name"])}</h1>
<p class="lead">{esc(book["description"])}</p>
<div class="actions">
  <a class="button" href="{book["chapters"][0]["name"]}/">Start reading</a>
  <a class="button secondary" href="{GITHUB}/releases/latest/download/{book["epub"]}">Download the EPUB</a>
  <a class="button secondary" href="{GITHUB}">Source on GitHub</a>
</div>
{chr(10).join(parts)}
<p class="muted small">This is a study compilation built from public documentation. It is not affiliated with or endorsed by Anthropic.</p>"""
    return document(home, 3, f"{book['name']} · {PROJECT}", book["description"], f"{BASE}{book['slug']}/",
                    layout("../", book, main), book["cover"])


def book_markdown(book):
    lines = [f"# {book['name']}", "", book["description"], "",
             f"EPUB: {GITHUB}/releases/latest/download/{book['epub']}", ""]
    for title, chapters in groups(book):
        lines += [f"## {title}", ""]
        lines += [f"- [{c['title']}]({ORIGIN}{url(c).rstrip('/')}.md): {c['description']}" for c in chapters]
        lines.append("")
    return "\n".join(lines)


def llms_txt():
    lines = [f"# {PROJECT}", "", f"> {TAGLINE}", "",
             "Every page is also there as Markdown: the address of the page without its last slash, with `.md`.", ""]
    for book in BOOKS:
        lines += [f"## {book['name']}", "", book["description"], ""]
        lines += [f"- [{c['title']}]({ORIGIN}{url(c).rstrip('/')}.md): {c['description']}" for c in book["chapters"]]
        lines.append("")
    return "\n".join(lines)


def sitemap(site, pages):
    """The pages of this project in the site's sitemap.xml, where the project's line already is."""
    path = os.path.join(site, "sitemap.xml")
    lines = read(path).split("\n")
    mine = [i for i, line in enumerate(lines) if f"<loc>{ORIGIN}{BASE}" in line]
    if not mine:
        sys.exit(f"sitemap.xml of the site has no line for {ORIGIN}{BASE}")
    kept = [line for i, line in enumerate(lines) if i not in mine]
    new = [f"  <url><loc>{ORIGIN}{page}</loc></url>" for page in [BASE] + pages]
    kept[mine[0]:mine[0]] = new
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(kept))
    return len(new)


def check_links(written):
    broken = []
    for file, text in written.items():
        if not file.endswith(".html"):
            continue
        for target in re.findall(r'(?:href|src)="([^"]*)"', re.sub(r"<pre.*?</pre>", "", text, flags=re.S)):
            if re.match(r"([a-z]+:|//)", target):
                continue
            path, _, anchor = target.partition("#")
            found = os.path.normpath(os.path.join(os.path.dirname(file), path.split("?")[0])) if path else file
            if path.endswith("/") or os.path.isdir(found):
                found = os.path.join(found, "index.html")
            if not os.path.exists(found):
                broken.append(f"{file}: {target}")
            elif anchor and f'id="{anchor}"' not in (written.get(found) or read(found)):
                broken.append(f"{file}: no #{anchor} in {target}")
    if broken:
        sys.exit("broken links:\n" + "\n".join(broken))


def main(argv):
    if len(argv) != 1:
        sys.exit("Usage: python website.py <folder of pavlovt.github.io>")
    if not shutil.which("pandoc"):
        sys.exit("pandoc not found on PATH; install it from https://pandoc.org/installing.html")
    site = os.path.abspath(argv[0])
    home = read(os.path.join(site, "index.html"))
    project = os.path.join(site, *BASE.strip("/").split("/"))
    if not os.path.exists(os.path.join(project, "index.html")):
        sys.exit(f"{project} has no index.html: is {site} the website?")
    chapters = load()

    # What an earlier run wrote is removed first, so that a renamed chapter leaves no page behind.
    for book in BOOKS:
        shutil.rmtree(os.path.join(project, book["slug"]), ignore_errors=True)
        if os.path.exists(os.path.join(project, book["slug"] + ".md")):
            os.remove(os.path.join(project, book["slug"] + ".md"))

    written = {}

    def write(file, text):
        path = os.path.join(project, *file.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        written[path] = text

    for book in BOOKS:
        write(f"{book['slug']}/index.html", book_page(home, book))
        write(f"{book['slug']}.md", book_markdown(book))
        for chapter in book["chapters"]:
            write(f"{book['slug']}/{chapter['name']}/index.html", chapter_page(home, chapter))
            write(f"{book['slug']}/{chapter['name']}.md", read(chapter["path"]))
    write("llms.txt", llms_txt())
    check_links(written)

    indexed = [c for c in chapters if c.get("index", True) is not False]
    listed = sitemap(site, [p for book in BOOKS
                            for p in [f"{BASE}{book['slug']}/"] + [url(c) for c in book["chapters"] if c in indexed]])
    print(f"{len(written)} files in {project}: {len(BOOKS)} books, {len(chapters)} chapters, "
          f"{len(chapters) - len(indexed)} of them kept out of search engines; {listed} lines in sitemap.xml; "
          "no broken links")


if __name__ == "__main__":
    main(sys.argv[1:])
