const input = document.getElementById("search-input");
const results = document.getElementById("search-results");
const categoryFilters = document.getElementById("category-filters");
const activeFilters = document.getElementById("active-filters");
const resultCount = document.getElementById("result-count");

let posts = [];

fetch("search.json")
    .then(response => response.json())
    .then(data => {
        posts = data;
        buildFilters();
        runSearch();
    });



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


function wordPattern(word) {
    const ending = word.length <= 2 ? "\\b" : "";
    return `\\b${escapeRegex(word)}${ending}`;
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
    if (!pattern) {
        return escapeHtml(text);
    }
    const allMatches = new RegExp(pattern.source, "gi");
    return escapeHtml(text).replace(allMatches, match => `<mark>${match}</mark>`);
}






const CATEGORIES = ["Legal Analysis", "Data Analysis"];


const MAIN_TOPICS = ["Intellectual Property", "Patent Law", "Trademark Law", "Copyright Law", "AI"];

function topicList() {
    const allTags = new Set(posts.flatMap(post => post.tags));
    const extras = [...allTags].filter(tag => !MAIN_TOPICS.includes(tag)).sort();
    return [...MAIN_TOPICS, ...extras];
}

let selected = new Set();

function makeKey(category, topic) {
    return topic ? `${category}|${topic}` : category;
}

function labelFor(key) {
    const [category, topic] = key.split("|");
    return topic ? `${category}: ${topic}` : category;
}

function countPosts(category, topic) {
    return posts.filter(post =>
        post.category === category && (!topic || post.tags.includes(topic))
    ).length;
}

function checkbox(category, topic) {
    const key = makeKey(category, topic);
    const count = countPosts(category, topic);
    const disabled = count === 0 ? "disabled" : "";
    return `
        <label class="filter-option ${topic ? "sub-option" : ""} ${disabled}">
            <input type="checkbox" value="${escapeHtml(key)}" ${disabled}>
            <span>${escapeHtml(topic || category)} (${count})</span>
        </label>`;
}

function buildFilters() {
    categoryFilters.innerHTML = CATEGORIES.map(category => `
        <div class="filter-category">
            ${checkbox(category, null)}
            ${topicList().map(topic => checkbox(category, topic)).join("")}
        </div>`).join("");
}


categoryFilters.addEventListener("change", event => {
    const box = event.target;
    const key = box.value;
    const [category, topic] = key.split("|");

    if (box.checked) {
        selected.add(key);
        if (topic) {
            
            selected.delete(category);
        } else {
            
            for (const other of [...selected]) {
                if (other.startsWith(category + "|")) selected.delete(other);
            }
        }
    } else {
        selected.delete(key);
    }
    runSearch();
});


function matchesFilters(post) {
    if (selected.size === 0) {
        return true;
    }
    for (const key of selected) {
        const [category, topic] = key.split("|");
        if (post.category === category && (!topic || post.tags.includes(topic))) {
            return true;
        }
    }
    return false;
}


function syncCheckboxes() {
    document.querySelectorAll(".filter-option input").forEach(box => {
        box.checked = selected.has(box.value);
    });
}


function showActiveFilters() {
    if (selected.size === 0) {
        activeFilters.innerHTML = "";
        return;
    }

    const chips = [...selected].map(key =>
        `<button type="button" class="chip" data-key="${escapeHtml(key)}">${escapeHtml(labelFor(key))} <span>&times;</span></button>`
    ).join("");

    activeFilters.innerHTML = `
        <button type="button" class="clear-all">Clear All</button>
        <div class="chips">${chips}</div>`;
}

activeFilters.addEventListener("click", event => {
    const chip = event.target.closest(".chip");
    if (chip) {
        selected.delete(chip.dataset.key);
    } else if (event.target.closest(".clear-all")) {
        selected.clear();
    } else {
        return;
    }
    runSearch();
});




function buildResult(post, highlightPattern) {
    let picture = '<div class="image-placeholder"></div>';
    if (post.image) {
        picture = `<img src="${post.image}" alt="${escapeHtml(post.title)}">`;
    }

    let snippet = post.excerpt;
    if (highlightPattern) {
        snippet = makeSnippet(post.text, highlightPattern) || post.excerpt;
    }

    return `
        <article class="search-result">
            <a href="${post.url}" class="search-result-image">${picture}</a>
            <div>
                <p class="meta">${escapeHtml(post.category)}</p>
                <h3><a href="${post.url}">${highlight(post.title, highlightPattern)}</a></h3>
                <p class="date">${post.date}</p>
                <p class="excerpt">${highlight(snippet, highlightPattern)}</p>
            </div>
        </article>`;
}

function runSearch() {
    syncCheckboxes();
    showActiveFilters();

    
    const words = input.value.trim().split(/\s+/).filter(word => word !== "");
    const wordPatterns = words.map(word => new RegExp(wordPattern(word), "i"));

    
    const highlightPattern = words.length > 0
        ? new RegExp(words.map(wordPattern).join("|"), "i")
        : null;

    const matches = posts.filter(post => {
        if (!matchesFilters(post)) {
            return false;
        }
        const searchable = [post.title, post.category, post.tags.join(" "), post.excerpt, post.text].join(" ");
        return wordPatterns.every(pattern => pattern.test(searchable));
    });

    resultCount.textContent = `${matches.length} result${matches.length === 1 ? "" : "s"} found`;

    if (matches.length === 0) {
        results.innerHTML = '<p class="empty">No posts found.</p>';
        return;
    }

    results.innerHTML = matches.map(post => buildResult(post, highlightPattern)).join("");
}

input.addEventListener("input", runSearch);
