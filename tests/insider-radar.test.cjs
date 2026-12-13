const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname, '../assets/insider-radar.js'), 'utf8');

function render(overrides) {
  const nodes = {};
  const root = {
    querySelector(selector) {
      if (selector === '[data-radar-page]') return null;
      return nodes[selector] = { replaceChildren() {}, append() {} };
    },
    querySelectorAll() { return []; }
  };
  const payload = {
    version: 1, window_days: 7, through: new Date().toISOString().slice(0, 10),
    updated_at: new Date().toISOString(), coverage: { complete: true, discovered: 200 },
    clusters: [], large: [], ...overrides
  };
  vm.runInNewContext(source, {
    document: { getElementById: () => root, createElement: () => ({ append() {} }) },
    sessionStorage: { getItem: () => JSON.stringify({ stored: Date.now(), payload }) }
  });
  return nodes['[data-radar-state]'];
}

test('a stale or zero-coverage snapshot cannot claim that there were no buyers', () => {
  const old = new Date(Date.now() - 9 * 86400000).toISOString().slice(0, 10);
  assert.match(render({ through: old }).textContent, /delayed/);
  assert.match(render({ coverage: { complete: true, discovered: 0 } }).textContent, /delayed/);
  assert.match(render({}).textContent, /No qualifying groups/);
});

test('saved cards remain visible with a warning after a missed day of refreshes', () => {
  const updated_at = new Date(Date.now() - 25 * 3600000).toISOString();
  const state = render({ updated_at, large: [{ symbol: 'ABC', amount: 125000 }] });
  assert.equal(state.hidden, false);
  assert.match(state.textContent, /last available data/);
});
