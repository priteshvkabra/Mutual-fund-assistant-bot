// Mutual Fund Assistant: chat page logic

const SUGGESTIONS = [
    { label: 'Flexi Cap expense ratio', q: 'What is the expense ratio of the Flexi Cap Fund?' },
    { label: 'Liquid Fund exit load', q: 'What is the exit load for the Liquid Fund?' },
    { label: 'ELSS lock-in', q: 'Is there a lock-in on the ELSS Tax Saver Fund?' },
    { label: 'Large Cap minimum SIP', q: 'What is the minimum SIP for the Large Cap Fund?' },
    { label: 'Arbitrage risk level', q: 'How risky is the Arbitrage Fund?' },
    { label: 'Conservative Hybrid benchmark', q: 'Which index does the Conservative Hybrid Fund track?' },
    { label: 'Dynamic Asset Allocation lumpsum', q: 'What is the minimum lumpsum for the Dynamic Asset Allocation Fund?' },
];

const chat = document.getElementById('chat');
const welcome = document.getElementById('welcome');
const messages = document.getElementById('messages');
const form = document.getElementById('ask-form');
const input = document.getElementById('ask-input');
const sendBtn = document.getElementById('ask-send');
const newChatBtn = document.getElementById('new-chat');
const suggestList = document.getElementById('suggest-list');

let busy = false;
let chipOffset = 0; // rotates which suggestions are offered after a non-answer

const CHEVRON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>';

// ---------- Welcome list ----------

SUGGESTIONS.slice(0, 5).forEach(({ q }) => {
    const li = document.createElement('li');
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.innerHTML = `<span></span>${CHEVRON}`;
    btn.querySelector('span').textContent = q;
    btn.addEventListener('click', () => ask(q));
    li.appendChild(btn);
    suggestList.appendChild(li);
});

// ---------- Helpers ----------

function scrollToEnd() {
    chat.scrollTop = chat.scrollHeight;
}

function setSendState() {
    sendBtn.disabled = busy || input.value.trim().length === 0;
}

// Adds text to a node, turning plain URLs into safe links
function appendLinkified(node, text) {
    const parts = text.split(/(https?:\/\/[^\s)]+)/g);
    parts.forEach((part, i) => {
        if (i % 2 === 1) {
            const a = document.createElement('a');
            a.href = part;
            a.target = '_blank';
            a.rel = 'noopener noreferrer';
            a.textContent = part.replace(/^https?:\/\//, '');
            node.appendChild(a);
        } else if (part) {
            node.appendChild(document.createTextNode(part));
        }
    });
}

function formatDate(value) {
    if (!value) return '';
    const d = new Date(value);
    if (Number.isNaN(d.getTime())) return '';
    return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
}

function nextSuggestions(count = 3) {
    const picked = [];
    for (let i = 0; i < count; i++) {
        picked.push(SUGGESTIONS[(chipOffset + i) % SUGGESTIONS.length]);
    }
    chipOffset = (chipOffset + count) % SUGGESTIONS.length;
    return picked;
}

function buildChips(title) {
    const wrap = document.createElement('div');
    wrap.className = 'msg-try';
    const p = document.createElement('p');
    p.className = 'msg-try-title';
    p.textContent = title;
    const row = document.createElement('div');
    row.className = 'chips';
    nextSuggestions().forEach(({ label, q }) => {
        const chip = document.createElement('button');
        chip.type = 'button';
        chip.className = 'chip';
        chip.textContent = label;
        chip.setAttribute('aria-label', q);
        chip.addEventListener('click', () => ask(q));
        row.appendChild(chip);
    });
    wrap.append(p, row);
    return wrap;
}

// ---------- Messages ----------

function addUserMessage(text) {
    const div = document.createElement('div');
    div.className = 'msg-user';
    div.textContent = text;
    messages.appendChild(div);
}

function addBotMessage(data) {
    const div = document.createElement('div');
    div.className = 'msg-bot';

    const text = document.createElement('p');
    text.className = 'msg-text';
    appendLinkified(text, data.answer || '');
    div.appendChild(text);

    const isAnswer = data.kind === 'answer' && data.sources && data.sources.length > 0;

    if (isAnswer) {
        const src = document.createElement('p');
        src.className = 'msg-source';
        src.append('Source: ');
        const a = document.createElement('a');
        a.href = data.sources[0];
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
        a.textContent = 'Groww';
        src.appendChild(a);
        const date = formatDate(data.last_updated);
        if (date) src.append(`, updated ${date}`);
        div.appendChild(src);
    } else {
        const title = data.kind === 'help' ? 'Try one of these' : 'You can ask things like';
        div.appendChild(buildChips(title));
    }

    messages.appendChild(div);
}

function addTyping() {
    const div = document.createElement('div');
    div.className = 'msg-bot';
    div.setAttribute('aria-label', 'Finding the answer');
    div.innerHTML = '<span class="typing"><span></span><span></span><span></span></span>';
    messages.appendChild(div);
    return div;
}

// ---------- Ask ----------

async function ask(question) {
    const query = (question || '').trim();
    if (!query || busy) return;

    busy = true;
    welcome.hidden = true;
    newChatBtn.hidden = false;
    input.value = '';
    setSendState();

    addUserMessage(query);
    const typing = addTyping();
    scrollToEnd();

    let data;
    try {
        const res = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query }),
        });
        const body = await res.json().catch(() => ({}));
        data = res.ok
            ? body
            : { answer: body.detail || 'Something went wrong. Please try again.', sources: [], kind: 'busy' };
    } catch (err) {
        data = { answer: "Couldn't reach the assistant. Check your connection and try again.", sources: [], kind: 'busy' };
    }

    typing.remove();
    addBotMessage(data);
    busy = false;
    setSendState();
    scrollToEnd();
}

form.addEventListener('submit', (e) => {
    e.preventDefault();
    ask(input.value);
});

input.addEventListener('input', setSendState);

// ---------- Appearance: each tap moves System > Light > Dark > System ----------
// System (the default) follows the device; a choice is remembered.

const themeBtn = document.getElementById('theme-toggle');
const themeHint = document.getElementById('theme-hint');
const systemDark = window.matchMedia('(prefers-color-scheme: dark)');
const themeMetas = document.querySelectorAll('meta[name="theme-color"]');
const LABELS = { light: 'Light', dark: 'Dark', system: 'System' };
const ORDER = ['system', 'light', 'dark'];
let hintTimer;

function savedChoice() {
    try {
        const v = localStorage.getItem('theme');
        return v === 'light' || v === 'dark' ? v : 'system';
    } catch (e) {
        return document.documentElement.dataset.theme || 'system';
    }
}

function applyChoice(choice) {
    const root = document.documentElement;
    if (choice === 'system') delete root.dataset.theme;
    else root.dataset.theme = choice;

    const dark = choice === 'dark' || (choice === 'system' && systemDark.matches);
    themeMetas.forEach((m) => m.setAttribute('content', dark ? '#121318' : '#ffffff'));

    themeBtn.dataset.choice = choice;
    themeBtn.setAttribute('aria-label', `Appearance: ${LABELS[choice]}. Tap to change`);
    themeBtn.title = `Appearance: ${LABELS[choice]}`;
}

themeBtn.addEventListener('click', () => {
    const current = themeBtn.dataset.choice || 'system';
    const next = ORDER[(ORDER.indexOf(current) + 1) % ORDER.length];
    try {
        if (next === 'system') localStorage.removeItem('theme');
        else localStorage.setItem('theme', next);
    } catch (e) { /* private mode: still switches for this visit */ }
    applyChoice(next);

    themeHint.textContent = LABELS[next];
    themeHint.classList.add('show');
    clearTimeout(hintTimer);
    hintTimer = setTimeout(() => themeHint.classList.remove('show'), 1200);
});

systemDark.addEventListener('change', () => applyChoice(savedChoice()));
applyChoice(savedChoice());

newChatBtn.addEventListener('click', () => {
    if (busy) return;
    messages.replaceChildren();
    welcome.hidden = false;
    newChatBtn.hidden = true;
    input.value = '';
    setSendState();
    chat.scrollTop = 0;
});
