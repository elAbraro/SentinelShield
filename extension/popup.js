const DEFAULT_BACKEND_URL = "http://127.0.0.1:5000";

function loadSettings() {
	chrome.storage.local.get(["blockKeywords", "backendUrl"], (res) => {
		document.getElementById("backendUrl").value = res.backendUrl || DEFAULT_BACKEND_URL;
		const arr = Array.isArray(res.blockKeywords) ? res.blockKeywords : [];
		document.getElementById("keywords").value = arr.join(", ");
	});
}

function saveSettings() {
	const backendUrl = document.getElementById("backendUrl").value.trim().replace(/\/$/, "");
	const raw = document.getElementById("keywords").value;
	const blockKeywords = raw.split(",").map((s) => s.trim()).filter(Boolean);
	chrome.storage.local.set({ backendUrl, blockKeywords }, () => {
		setStatus("Saved.");
	});
}

async function testBackend() {
	const backendUrl = document.getElementById("backendUrl").value.trim().replace(/\/$/, "");
	setStatus("Testing...");
	try {
		const resp = await fetch(backendUrl + "/health");
		if (!resp.ok) throw new Error("bad status");
		const data = await resp.json();
		setStatus("OK: " + JSON.stringify(data));
	} catch (e) {
		setStatus("Failed to reach backend.");
	}
}

function setStatus(msg) {
	document.getElementById("status").textContent = msg;
}

document.getElementById("saveBtn").addEventListener("click", saveSettings);

document.getElementById("testBtn").addEventListener("click", testBackend);

loadSettings();
