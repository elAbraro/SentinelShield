// Config
const DEFAULT_BACKEND_URL = "http://127.0.0.1:5000"; // Replace with your ngrok URL when running remotely
const CLASSIFY_PATH = "/classify";
const SCORE_THRESHOLD = 0.5;

// State
const processedPosts = new WeakSet();

function getTextFromTweetNode(articleNode) {
	const textNodes = articleNode.querySelectorAll("div[lang]");
	let combined = "";
	textNodes.forEach((n) => {
		combined += (n.innerText || n.textContent || "").trim() + "\n";
	});
	return combined.trim();
}

function createMask() {
	const mask = document.createElement("div");
	mask.className = "ss-mask";
	const content = document.createElement("div");
	content.className = "ss-mask-content";
	content.innerText = "Potentially harmful content hidden";
	const btn = document.createElement("button");
	btn.className = "ss-mask-show";
	btn.innerText = "Show";
	btn.addEventListener("click", (e) => {
		e.stopPropagation();
		mask.remove();
	});
	content.appendChild(btn);
	mask.appendChild(content);
	return mask;
}

async function getSettings() {
	return new Promise((resolve) => {
		chrome.storage.local.get(["blockKeywords", "backendUrl"], (res) => {
			const keywords = Array.isArray(res.blockKeywords) ? res.blockKeywords : [];
			const backendUrl = (res.backendUrl || DEFAULT_BACKEND_URL).replace(/\/$/, "");
			resolve({ keywords, backendUrl });
		});
	});
}

function containsKeyword(text, keywords) {
	const lower = text.toLowerCase();
	return keywords.some((kw) => kw && lower.includes(String(kw).toLowerCase()));
}

async function classifyText(backendUrl, text) {
	try {
		const resp = await fetch(backendUrl + CLASSIFY_PATH, {
			method: "POST",
			headers: { "Content-Type": "application/json" },
			body: JSON.stringify({ text })
		});
		if (!resp.ok) return null;
		return await resp.json();
	} catch (e) {
		return null;
	}
}

async function handleArticle(article) {
	if (processedPosts.has(article)) return;
	processedPosts.add(article);

	const text = getTextFromTweetNode(article);
	if (!text) return;

	const { keywords, backendUrl } = await getSettings();

	let shouldMask = false;
	if (containsKeyword(text, keywords)) {
		shouldMask = true;
	} else {
		const result = await classifyText(backendUrl, text);
		if (result && result.label === "toxic" && (result.score || 0) >= SCORE_THRESHOLD) {
			shouldMask = true;
		}
	}

	if (shouldMask) {
		const container = article;
		container.style.position = container.style.position || "relative";
		const mask = createMask();
		container.appendChild(mask);
	}
}

function scanExisting() {
	const articles = document.querySelectorAll('article[role="article"]');
	articles.forEach((a) => handleArticle(a));
}

function setupObserver() {
	const observer = new MutationObserver((mutations) => {
		for (const m of mutations) {
			m.addedNodes && m.addedNodes.forEach((node) => {
				if (!(node instanceof HTMLElement)) return;
				if (node.matches && node.matches('article[role="article"]')) {
					handleArticle(node);
				} else {
					const nested = node.querySelectorAll && node.querySelectorAll('article[role="article"]');
					nested && nested.forEach((a) => handleArticle(a));
				}
			});
		}
	});
	observer.observe(document.body, { childList: true, subtree: true });
}

(function init() {
	scanExisting();
	setupObserver();
})();
