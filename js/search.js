const input = document.getElementById("search-input");
const results = document.getElementById("search-results");
let posts = [];

fetch("search.json")
    .then(response => response.json())
    .then(data => { posts = data; });



function escapeHtml(text) {
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}


function escapeRegex(text) {
    return text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}


function makeSnippet(text, pattern) {
    const match = text.match(pattern);
    if (!match) {
        return null;
    }

    const start = Math.max(0, match.index - 100);
    const end = Math.min(text.length, match.index + match[0].length + 150);

    let snippet = text.slice(start, end);
    if (start > 0) snippet = "... " + snippet;
    if (end < text.length) snippet = snippet + " ...";
    return snippet;
}


function highlight(text, pattern) {
    const allMatches = new RegExp(pattern.source, "gi");
    return escapeHtml(text).replace(allMatches, match => `<mark>${match}</mark>`);
}

function buildResult(post, pattern) {
    let picture = '<div class="image-placeholder"></div>';
    if (post.image) {
        picture = `<img src="${post.image}" alt="${escapeHtml(post.title)}">`;
    }

    const snippet = makeSnippet(post.text, pattern) || post.excerpt;

    return `
        <article class="search-result">
            <a href="${post.url}" class="search-result-image">${picture}</a>
            <div>
                <p class="meta">${post.category} &middot; ${post.date}</p>
                <h3><a href="${post.url}">${highlight(post.title, pattern)}</a></h3>
                <p class="excerpt">${highlight(snippet, pattern)}</p>
            </div>
        </article>`;
}

input.addEventListener("input", () => {
    const query = input.value.trim();

    if (query === "") {
        results.innerHTML = "";
        return;
    }


    const ending = query.length <= 2 ? "\\b" : "";
    const pattern = new RegExp(`\\b${escapeRegex(query)}${ending}`, "i");

    const matches = posts.filter(post => {
        const searchable = post.title + " " + post.excerpt + " " + post.tags.join(" ") + " " + post.text;
        return pattern.test(searchable);
    });

    if (matches.length === 0) {
        results.innerHTML = '<p class="empty">No posts found.</p>';
        return;
    }

    results.innerHTML = matches.map(post => buildResult(post, pattern)).join("");
});
