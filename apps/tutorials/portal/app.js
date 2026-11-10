'use strict';

const get = (id) => document.getElementById(id);
const storageKey = 't410-lab-learned-v1';
let learned = {};
try {
  const stored = JSON.parse(localStorage.getItem(storageKey) || '{}');
  if (stored && typeof stored === 'object') learned = stored;
} catch {
  // The lessons work when browser storage is unavailable.
}

let selected;
let index = 0;
let revealed = false;
let mode = 'lesson';
let request;
const topicButtons = new Map();

function node(tag, text, className) {
  const element = document.createElement(tag);
  element.textContent = text;
  if (className) element.className = className;
  return element;
}

async function load(url, signal) {
  const response = await fetch(url, { cache: 'no-store', signal });
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}

function renderLesson() {
  get('lesson').replaceChildren(...selected.sections.map(({ title, body, command }) => {
    const section = node('section', '', 'lesson-section');
    section.append(node('h3', title), node('p', body));
    if (command) {
      const pre = node('pre', '');
      pre.append(node('code', command));
      section.append(pre);
    }
    return section;
  }));
}

function renderCard() {
  const card = selected.cards[index];
  const marks = learned[selected.id] || {};
  const count = selected.cards.filter(({ id }) => marks[id]).length;
  get('position').textContent = `CARD ${index + 1} / ${selected.cards.length}`;
  get('progress').textContent = `${count} LEARNED`;
  get('question').textContent = card.question;
  get('answer').textContent = card.answer;
  get('answer').hidden = !revealed;
  get('reveal').textContent = revealed ? 'Hide answer' : 'Reveal answer';
  get('reveal').setAttribute('aria-expanded', String(revealed));
  get('learned').hidden = !revealed;
  get('learned').textContent = marks[card.id] ? 'Unmark learned' : 'Mark learned';
}

function switchMode(nextMode) {
  mode = nextMode;
  get('lesson').hidden = mode !== 'lesson';
  get('practice').hidden = mode !== 'cards';
  get('lesson-mode').setAttribute('aria-pressed', String(mode === 'lesson'));
  get('cards-mode').setAttribute('aria-pressed', String(mode === 'cards'));
  if (selected && mode === 'cards') renderCard();
}

async function openTopic(topic) {
  request?.abort();
  const current = new AbortController();
  request = current;
  for (const [id, button] of topicButtons) button.setAttribute('aria-current', String(id === topic.id));
  get('course').hidden = true;
  get('status').hidden = false;
  get('status').textContent = `Loading ${topic.title}…`;
  try {
    const tutorial = await load(`/api/${topic.id}`, current.signal);
    if (request !== current) return;
    if (tutorial.id !== topic.id || !tutorial.sections?.length || !tutorial.cards?.length) {
      throw new Error('Invalid tutorial');
    }
    selected = tutorial;
    index = 0;
    revealed = false;
    get('course-title').textContent = selected.title;
    renderLesson();
    switchMode(mode);
    get('course').hidden = false;
    get('status').hidden = true;
  } catch {
    if (request !== current) return;
    get('status').textContent = `${topic.title} is unavailable. Choose another tutorial or select ${topic.title} again to retry.`;
  }
}

function move(offset) {
  index = (index + offset + selected.cards.length) % selected.cards.length;
  revealed = false;
  renderCard();
}

get('lesson-mode').onclick = () => switchMode('lesson');
get('cards-mode').onclick = () => switchMode('cards');
get('previous').onclick = () => move(-1);
get('next').onclick = () => move(1);
get('reveal').onclick = () => { revealed = !revealed; renderCard(); };
get('learned').onclick = () => {
  const marks = learned[selected.id] ||= {};
  const id = selected.cards[index].id;
  marks[id] = !marks[id];
  try { localStorage.setItem(storageKey, JSON.stringify(learned)); } catch {}
  renderCard();
};

(async () => {
  try {
    const topics = await load('/catalog.json');
    if (!Array.isArray(topics) || !topics.length) throw new Error('Empty catalog');
    for (const topic of topics) {
      const button = node('button', '', 'topic');
      button.append(node('span', topic.tag, 'tag'), node('strong', topic.title), node('small', topic.summary));
      button.onclick = () => openTopic(topic);
      topicButtons.set(topic.id, button);
      get('topics').append(button);
    }
    await openTopic(topics[0]);
  } catch {
    get('status').textContent = 'The course catalog could not load. Refresh the page to retry.';
  }
})();
