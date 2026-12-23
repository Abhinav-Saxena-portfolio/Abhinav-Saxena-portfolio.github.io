from pathlib import Path
from datetime import date
import math 
import markdown
import json
import re
import html
content_dir = Path("content/posts")
template_dir = Path("templates")
output_dir = Path("posts")

def read_posts(path):
    text = path.read_text(encoding="utf-8")
    _, front, body = text.split("---",2)
    details={}
    for line in front.strip().splitlines():
        key,value = line.split(":",1)
        details[key.strip()]=value.strip()

    details["tags"]=[t.strip() for t in details["tags"].split(",")]
    details["slug"]=path.stem
    details["body"]=body.strip()
    return details

def set_date(iso_text):
    d = date.fromisoformat(iso_text)
    return f"{d.strftime('%B')} {d.day}, {d.year}"

def build_page(post,template):
    html_body = markdown.markdown(post["body"], extensions=["tables", "footnotes"])
    if '<div class="footnote">' in html_body:
        html_body = html_body.replace(
            '<div class="footnote">\n<hr />',
            '<details class="footnotes" open>\n<summary>Footnotes</summary>'
        )
        before, after = html_body.rsplit("</div>", 1)
        html_body = before + "</details>" + after

    if "image" in post:
        hero_image = f'<img class="post-hero" src="../{post["image"]}" alt="{post["title"]}">'
    else:
        hero_image = ""

    first_tag = post["tags"][0] if post["tags"] else ""

    page = template.replace("{{title}}", post["title"])
    page = page.replace("{{date}}", short_date(post["date"]))
    page = page.replace("{{category}}", post.get("category", ""))
    page = page.replace("{{tag}}", first_tag)
    page = page.replace("{{author}}", post.get("author", ""))
    page = page.replace("{{excerpt}}", post["excerpt"])
    page = page.replace("{{hero_image}}", hero_image)
    page = page.replace("{{content}}", html_body)

    out_file = output_dir / f"{post['slug']}.html"
    out_file.write_text(page, encoding="utf-8")
    print(f"Built {out_file}")


def page_filename(number):
    if number == 1:
        return "index.html"
    return f"page{number}.html"

def build_card(post, prefix=""):
    tags = ""
    for tag in post["tags"]:
        tags += f'<span class="tag">{tag}</span>'

    return f"""
        <article class="card">
            {tags}
            <h3><a href="{prefix}posts/{post['slug']}.html">{post['title']}</a></h3>
            <p class="excerpt">{post['excerpt']}</p>
            <p class="date">{set_date(post['date'])}</p>
        </article>"""

def build_list_card(post, prefix=""):
    link = f"{prefix}posts/{post['slug']}.html"

    if "image" in post:
        picture = f'<img src="{prefix}{post["image"]}" alt="{post["title"]}">'
    else:
        picture = '<div class="image-placeholder"></div>'

    label = post.get("category", "")
    if post["tags"]:
        label += f" | {post['tags'][0]}"

    return f"""
        <article class="list-card">
            <a href="{link}">{picture}</a>
            <div class="list-card-top">
                <span>{label}</span>
                <span>{short_date(post["date"])}</span>
            </div>
            <h3><a href="{link}">{post["title"]}</a></h3>
            <p class="excerpt">{post["excerpt"]}</p>
        </article>"""

def short_date(iso_text):
    d = date.fromisoformat(iso_text)
    return f"{d.strftime('%b')} {d.day}, {d.year}"

def page_numbers(current, total):
    numbers = []
    for number in range(1, total + 1):
        if number == 1 or number == total or abs(number - current) <= 1:
            numbers.append(number)
        elif numbers[-1] != "...":
            numbers.append("...")
    return numbers

def build_pagination(current, total):
    if total == 1:
        return ""

    links = ""
    if current > 1:
        links += f'<a href="{page_filename(current - 1)}" class="page-step">&larr; Back</a>'

    for number in page_numbers(current, total):
        if number == "...":
            links += '<span class="dots">&hellip;</span>'
        elif number == current:
            links += f'<span class="current">{number}</span>'
        else:
            links += f'<a href="{page_filename(number)}">{number}</a>'

    if current < total:
        links += f'<a href="{page_filename(current + 1)}" class="page-step">Next &rarr;</a>'

    return f'<nav class="pagination">{links}</nav>'

def read_time(post):
    words = len(post["body"].split())
    return max(1, math.ceil(words / 200))


def build_featured_card(post):
    link = f"posts/{post['slug']}.html"

    if "image" in post:
        picture = f'<img src="{post["image"]}" alt="{post["title"]}">'
    else:
        picture = '<div class="image-placeholder"></div>'

    return f"""
        <article class="featured-card">
            <a href="{link}">{picture}</a>
            <p class="category">{post.get("category", "")}</p>
            <h3><a href="{link}">{post["title"]}</a></h3>
            <p class="excerpt">{post["excerpt"]}</p>
            <p class="meta">{read_time(post)} min read &middot; {set_date(post["date"])}</p>
        </article>"""


def build_home(posts, template):
    featured = ""
    for post in posts[:2]:
        featured += build_featured_card(post)

    latest_month = ""
    if posts:
        latest_month = date.fromisoformat(posts[0]["date"]).strftime("%B %Y")

    page = template.replace("{{featured}}", featured)
    page = page.replace("{{latest_month}}", latest_month)
    Path("index.html").write_text(page, encoding="utf-8")
    print("Built index.html")

def build_section(posts, category, folder, description, template, per_page):
    section_posts = [post for post in posts if post.get("category") == category]
    total_pages = max(1, math.ceil(len(section_posts) / per_page))
    Path(folder).mkdir(exist_ok=True)

    for number in range(1, total_pages + 1):
        start = (number - 1) * per_page
        page_posts = section_posts[start:start + per_page]

        cards = ""
        for post in page_posts:
            cards += build_list_card(post, prefix="../")
        if cards == "":
            cards = '<p class="empty">No posts yet. Check back soon.</p>'
        else:
            cards = f'<div class="post-grid">{cards}</div>'

        page = template.replace("{{section_title}}", category)
        page = page.replace("{{section_description}}", description)
        page = page.replace("{{post_cards}}", cards)
        page = page.replace("{{pagination}}", build_pagination(number, total_pages))

        out_file = Path(folder) / page_filename(number)
        out_file.write_text(page, encoding="utf-8")
        print(f"Built {out_file}")

def plain_text(markdown_text):
    page_html = markdown.markdown(markdown_text, extensions=["tables", "footnotes"])
    text = re.sub(r"<[^>]+>", " ", page_html)
    text = html.unescape(text)
    return " ".join(text.split())

def build_search_index(posts):
    entries = []
    for post in posts:
        entries.append({
            "title": post["title"],
            "url": f"posts/{post['slug']}.html",
            "category": post.get("category", ""),
            "tags": post["tags"],
            "excerpt": post["excerpt"],
            "date": short_date(post["date"]),
            "image": post.get("image", ""),
            "text": plain_text(post["body"]),
        })

    Path("search.json").write_text(json.dumps(entries, indent=2), encoding="utf-8")
    print("Built search.json")

all_posts = [read_posts(path) for path in content_dir.glob("*.md")]
all_posts.sort(key=lambda post: post["date"], reverse=True)
index_template = (template_dir / "index.html").read_text(encoding="utf-8")
build_home(all_posts, index_template)
section_template = (template_dir / "section.html").read_text(encoding="utf-8")
build_section(all_posts, "Data Analysis", "data", "Statistics, trends and interactive visualizations.", section_template, per_page=10)
build_section(all_posts, "Legal Analysis", "legal", "Case law, patent doctrine and legal developments.", section_template, per_page=10)
build_search_index(all_posts)
output_dir.mkdir(exist_ok=True)
post_template = (template_dir / "posts.html").read_text(encoding="utf-8")
for old_file in output_dir.glob("*.html"):
    old_file.unlink()
for post in all_posts:
    build_page(post, post_template)