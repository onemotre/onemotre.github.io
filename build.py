# /// script
# requires-python = ">=3.10"
# dependencies = ["beautifulsoup4==4.15.0", "jinja2==3.1.6"]
# ///
"""Generate the static site. Run `uv run build.py --serve` to preview edits."""

import argparse
from datetime import date
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit

from bs4 import BeautifulSoup
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup


ROOT = Path(__file__).resolve().parent
SITE = ROOT / '_site'
TEMPLATES = ROOT / 'templates'
env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=True,
                  undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)


def content(name):
    path = ROOT / 'content' / f'{name}.html'
    return BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')


def text(element):
    return element.get_text(' ', strip=True) if element else ''


def html(element):
    # Rich text is authored in the site's own HTML files, never provided by visitors.
    return Markup(element.decode_contents().strip()) if element else ''


def relative(url, root):
    if not url or url.startswith(('/', '#', '?')) or urlsplit(url).scheme:
        return url
    return root + url


def read_profile():
    page = content('profile')
    links = page.select('a[id]')
    social = [a['id'] for a in links if a['id'] in ('cv', 'github', 'x', 'xhs', 'bilibili')]
    return dict(name=text(page.h1), avatar=page.img['src'],
                bio=html(page.select_one('#bio')), social=social,
                email=text(page.select_one('#email')),
                labels={a['id']: text(a) for a in links},
                **{a['id']: a.get('href', '').strip() for a in links})


def records(section):
    entries = []
    seen = set()
    for article in content(section).select('article'):
        slug = article.get('id', '')
        where = f'content/{section}.html: article #{slug}'
        if not re.fullmatch(r'[a-z0-9][a-z0-9_-]*', slug) or slug in seen:
            raise ValueError(f'{where}: use a unique lowercase id, e.g. my-paper-2026')
        seen.add(slug)
        title = text(article.h2)
        if not title:
            raise ValueError(f'{where}: missing <h2> title')
        published = text(article.time)
        if published:
            try:
                date.fromisoformat(published)
            except ValueError as error:
                raise ValueError(f'{where}: use YYYY-MM-DD in <time>') from error
        for element in article.select('[href], [src]'):
            for attr in ('href', 'src'):
                if element.has_attr(attr):
                    element[attr] = relative(element[attr].strip(), '../../')
        body = article.select_one('.abstract, .overview')
        image = article.find('img', recursive=False)
        summary = text(article.select_one('.summary'))
        if not summary:
            summary = text(body)
            if len(summary) > 250:
                summary = summary[:250].rsplit(' ', 1)[0] + '…'
        meta = [text(article.select_one('.authors')), text(article.select_one('.venue')), published]
        entries.append(dict(
            id=slug, title=title, date=published, meta=' · '.join(filter(None, meta)),
            summary=summary, body=html(body), citation=html(article.select_one('.citation')),
            image=Markup(str(image)) if image and image.get('src') else '',
            bibtex=article.pre.get_text().strip() if article.pre else '',
            links=[dict(href=a['href'], label=text(a)) for a in article.find_all('a', recursive=False)
                   if a.get('href')],
        ))
    return sorted(entries, key=lambda entry: entry['date'], reverse=True)


def build(preview=False):
    profile = read_profile()
    pages = {}

    def render(path, template, description='', **context):
        root = '../' * path.count('/')
        local = dict(profile, avatar=relative(profile['avatar'], root), blog=relative(profile['blog'], root))
        pages[path] = env.get_template(template).render(profile=local, root=root,
                                                       description=description, **context)

    render('index.html', 'home.html')
    for section, heading in [('papers', 'Papers'), ('data', 'Data')]:
        entries = records(section)
        render(f'{section}/index.html', 'list.html', section=section, heading=heading, entries=entries)
        for entry in entries:
            render(f"{section}/{entry['id']}/index.html", 'detail.html', entry['summary'],
                   section=section, heading=heading, entry=entry)

    # Only generated files and public assets go into the Pages artifact.
    SITE.mkdir(exist_ok=True)
    for section in ('papers', 'data'):
        for old in (SITE / section).glob('*/index.html'):
            if old.relative_to(SITE).as_posix() not in pages:
                old.unlink()
                if not any(old.parent.iterdir()):
                    old.parent.rmdir()
    for path, page in pages.items():
        target = SITE / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page, encoding='utf-8')
    shutil.copyfile(TEMPLATES / 'style.css', SITE / 'style.css')
    shutil.copyfile(ROOT / 'avatar.jpg', SITE / 'avatar.jpg')
    if not preview:
        if (SITE / 'files').exists():
            shutil.rmtree(SITE / 'files')
        if (ROOT / 'files').is_dir():
            shutil.copytree(ROOT / 'files', SITE / 'files')


class Preview(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE), **kwargs)

    def translate_path(self, path):
        # Serve PDFs and datasets directly instead of copying them on every refresh.
        target = Path(super().translate_path(path))
        if target.is_relative_to(SITE / 'files'):
            return str(ROOT / target.relative_to(SITE))
        return str(target)

    def do_GET(self):
        if urlsplit(self.path).path.endswith(('/', '.html')):
            try:
                build(preview=True)
            except Exception as error:
                self.send_error(500, 'Site build failed', explain=str(error))
                return
        super().do_GET()

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serve', action='store_true')
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args()
    build()
    print(f'Generated {SITE / "index.html"}')
    if args.serve:
        with HTTPServer(('127.0.0.1', args.port), Preview) as server:
            print(f'Preview: http://127.0.0.1:{args.port}/', flush=True)
            server.serve_forever()
