from pathlib import Path
from datetime import date
import math 
import markdown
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
    html_body=markdown.markdown(post["body"],extensions=["tables"])
    page = template.replace("{{title}}",post["title"])
    page = page.replace("{{date}}",set_date(post["date"]))
    page=page.replace("{{content}}",html_body)
    out_file = output_dir/f"{post['slug']}.html"
    out_file.write_text(page,encoding="utf-8")
    print(f"Built {out_file}")
output_dir.mkdir(exist_ok=True)
post_template = (template_dir / "posts.html").read_text(encoding="utf-8")

def page_filename(number):
    if number == 1:
        return "index.html"
    return f"page{number}.html"

def build_card(post):
    tags = ""
    for tag in post["tags"]:
        tags += f'<span class="tag">{tag}</span>'

    return f"""
        <article class="card">
            {tags}
            <h3><a href="posts/{post['slug']}.html">{post['title']}</a></h3>
            <p class="excerpt">{post['excerpt']}</p>
            <p class="date">{set_date(post['date'])}</p>
        </article>"""

def build_pagination(current,total):
    if total == 1:
        return ""
    links = ""
    if current > 1:
        links+= f'<a href="{page_filename(current-1)}">&larr; Previous</a'
    for number in range(1,total+1):
        if number == current:
            links += f'<span class="current">{number}</span>'
        else:
            links += f'<a href="{page_filename(number)}">{number}</a>'

    if current < total:
        links += f'<a href="{page_filename(current + 1)}">Next &rarr;</a>'

    return f'<nav class="pagination">{links}</nav>'

def build_home_pages(posts, template, per_page):
    total_pages = max(1, math.ceil(len(posts) / per_page))

    for number in range(1, total_pages + 1):
        start = (number - 1) * per_page
        page_posts = posts[start:start + per_page]

        cards = ""
        for post in page_posts:
            cards += build_card(post)

        page = template.replace("{{post_cards}}", cards)
        page = page.replace("{{pagination}}", build_pagination(number, total_pages))

        Path(page_filename(number)).write_text(page, encoding="utf-8")
        print(f"Built {page_filename(number)}")

for path in content_dir.glob("*.md"):
    post = read_posts(path)
    build_page(post, post_template)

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

all_posts = [read_posts(path) for path in content_dir.glob("*.md")]
all_posts.sort(key=lambda post: post["date"], reverse=True)
index_template = (template_dir / "index.html").read_text(encoding="utf-8")
build_home(all_posts, index_template)