from pathlib import Path
from datetime import date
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
for path in content_dir.glob("*.md"):
    post = read_posts(path)
    build_page(post, post_template)