'use strict';
(() => {
  const storageKey = 't410-lab-learned-v1';
  const el = (tag, text, cls) => {
    const n = document.createElement(tag);
    if (text !== undefined) n.textContent = text;
    if (cls) n.className = cls;
    return n;
  };
  const button = (label, action) => {
    const n = el('button', label); n.type = 'button'; n.addEventListener('click', action); return n;
  };
  async function mount(root) {
    if (root.dataset.initialized) return;
    root.dataset.initialized = 'true';
    let learned = {};
    try {
      const saved = JSON.parse(localStorage.getItem(storageKey) || '{}');
      if (saved && typeof saved === 'object' && !Array.isArray(saved)) learned = saved;
    } catch (_) { /* Practice still works if storage is unavailable. */ }
    try {
      const response = await fetch('/api/' + encodeURIComponent(root.dataset.topic), {cache: 'no-store'});
      if (!response.ok) throw new Error('HTTP ' + response.status);
      const deck = await response.json();
      if (deck.id !== root.dataset.topic || !Array.isArray(deck.cards) || !deck.cards.length ||
          deck.cards.some(c => !c.id || typeof c.question !== 'string' || typeof c.answer !== 'string')) {
        throw new Error('Invalid flash-card data');
      }
      let index = 0, revealed = false;
      if (!learned[deck.id] || typeof learned[deck.id] !== 'object') learned[deck.id] = {};
      const marks = learned[deck.id];
      const status = el('p', '', 'flashcards-status'); status.setAttribute('aria-live', 'polite');
      const question = el('h3', '', 'flashcards-question'); question.tabIndex = -1;
      const answer = el('div', '', 'flashcards-answer');
      const controls = el('div', undefined, 'flashcards-controls');
      const persist = () => { try {localStorage.setItem(storageKey, JSON.stringify(learned));} catch (_) {} };
      const render = () => {
        const card = deck.cards[index];
        status.textContent = `Card ${index + 1} / ${deck.cards.length} · ${deck.cards.filter(c => marks[c.id]).length} learned`;
        question.textContent = card.question; answer.textContent = card.answer; answer.hidden = !revealed;
        reveal.textContent = revealed ? 'Hide answer' : 'Reveal answer';
        reveal.setAttribute('aria-expanded', String(revealed));
        mark.hidden = !revealed; mark.textContent = marks[card.id] ? 'Mark for review' : 'Mark learned';
      };
      const move = delta => {index = (index + delta + deck.cards.length) % deck.cards.length; revealed = false; render(); question.focus();};
      const previous = button('Previous', () => move(-1));
      const reveal = button('Reveal answer', () => {revealed = !revealed; render();});
      const mark = button('Mark learned', () => {marks[deck.cards[index].id] = !marks[deck.cards[index].id]; persist(); render();});
      const next = button('Next', () => move(1));
      controls.append(previous, reveal, mark, next);
      root.replaceChildren(status, question, answer, controls); render();
    } catch (_) {
      root.replaceChildren(el('p', 'Flash cards are temporarily unavailable. The lesson remains available.'));
      root.append(button('Retry', () => {delete root.dataset.initialized; mount(root);}));
    }
  }
  const init = () => document.querySelectorAll('.flashcards[data-topic]').forEach(mount);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
  if (window.document$) window.document$.subscribe(init);
})();
