const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { test } = require('node:test');
const vm = require('node:vm');

const root = path.join(__dirname, '..');
const reader = process.env.COMPARE_READER_HTML || path.join(root, 'compare/sundarakanda-start.html');
const utils = process.env.COMPARE_UTILS_JS || path.join(root, 'js/utils.js');
const scripts = fs.readFileSync(reader, 'utf8').matchAll(/<script>([\s\S]*?)<\/script>/g);
const code = Array.from(scripts, m => m[1]).find(script => script.includes('async function loadEpisode'));
const shared = fs.readFileSync(utils, 'utf8');
// Excerpts are intentionally synthetic; the real work and its data are untouched.
const episodes = [
  { id: 'sundarakanda-start', title: 'First episode', description: 'A', commentary: 'First note',
    sections: [{ label: 'Example', content: 'First body' }] },
  { id: 'rama-birth', title: 'Second episode', description: 'B',
    sections: [{ label: 'Example', content: 'Second body' }] },
];

function element() {
  let html = '';
  return {
    children: [], style: {}, textContent: '',
    get innerHTML() { return html; },
    set innerHTML(value) { html = value; this.children = []; },
    appendChild(child) { this.children.push(child); },
  };
}

function readerPage(hash = '') {
  const events = new Map();
  const elements = Object.fromEntries([
    'episode-header', 'comparison-content', 'commentary-box', 'commentary-text',
  ].map(id => [id, element()]));
  elements['commentary-box'].style.display = 'none';
  const window = {
    location: { hash },
    addEventListener(name, callback) {
      const callbacks = events.get(name) || [];
      callbacks.push(callback);
      events.set(name, callbacks);
    },
  };
  const document = { getElementById(id) { return elements[id]; }, createElement: element };
  let resolveReady;
  const ready = new Promise(resolve => { resolveReady = resolve; });
  let requests = 0;
  const fetch = async url => {
    assert.equal(url, '../data/comparison-episodes.json');
    requests++;
    await ready;
    return { ok: true, json: async () => episodes };
  };
  vm.runInNewContext(shared + '\n' + code, { document, window, fetch, URL, console });
  const dispatch = async name => Promise.all((events.get(name) || []).map(fn => fn()));
  return {
    elements, ready: resolveReady, load: () => dispatch('DOMContentLoaded'),
    async change(next) { window.location.hash = next; await dispatch('hashchange'); },
    requests: () => requests,
  };
}

function assertEpisode(page, title, body, comment) {
  const e = page.elements;
  assert.match(e['episode-header'].innerHTML, new RegExp(title));
  assert.equal(e['comparison-content'].children.length, 1);
  assert.match(e['comparison-content'].children[0].innerHTML, new RegExp(body));
  assert.equal(e['commentary-box'].style.display, comment ? 'block' : 'none');
  assert.equal(e['commentary-text'].textContent, comment);
}

test('a direct fragment opens its episode instead of the prerendered default', async () => {
  const page = readerPage('#rama-birth');
  page.ready();
  await page.load();
  assert.match(page.elements['episode-header'].innerHTML, /Second episode/);
  assert.match(page.elements['comparison-content'].children[0].innerHTML, /Second body/);
});

test('changing fragment and returning updates the excerpt and hides stale commentary', async () => {
  const page = readerPage();
  page.ready();
  await page.load();
  assertEpisode(page, 'First episode', 'First body', 'First note');
  await page.change('#rama-birth');
  assertEpisode(page, 'Second episode', 'Second body', '');
  await page.change('#sundarakanda-start');
  assertEpisode(page, 'First episode', 'First body', 'First note');
  assert.equal(page.requests(), 1);
});

test('an unknown episode must not retain the previous heading, excerpt, or note', async () => {
  const page = readerPage();
  page.ready();
  await page.load();
  await page.change('#unknown-episode');
  assert.match(page.elements['episode-header'].innerHTML, /Эпизод не найден/);
  assert.equal(page.elements['comparison-content'].children.length, 0);
  assert.equal(page.elements['commentary-box'].style.display, 'none');
  assert.equal(page.elements['commentary-text'].textContent, '');
  await page.change('#rama-birth');
  assertEpisode(page, 'Second episode', 'Second body', '');
});

test('a navigation during loading uses the latest fragment and one JSON request', async () => {
  const page = readerPage();
  const initial = page.load();
  const moving = page.change('#rama-birth');
  page.ready();
  await Promise.all([initial, moving]);
  assertEpisode(page, 'Second episode', 'Second body', '');
  assert.equal(page.requests(), 1);
});
