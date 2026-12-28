'use strict';
const test = require('node:test');
const assert = require('node:assert');
const E = require('../engine.js');
const webb = require('../packs/webb.json');
const terms = (text, extra) => E.matchTerms(text, webb, 'sv', extra).map((x) => x.term);

test('everyday wording finds the term, also inflected and with a typo', () => {
  assert.ok(terms('knappen ska studsa lite').includes('spring animation'));
  assert.ok(terms('menyn ska glida in fint').includes('slide-in transition'));
  assert.ok(terms('vill ha rulgardinsmeny').includes('dropdown menu'));
});

test('unrelated text and already-used terms add nothing', () => {
  assert.deepStrictEqual(terms('skriv ett mejl till Anna om leveransen'), []);
  assert.ok(!terms('lägg till en tooltip, liten förklaring när man håller över').includes('tooltip'));
  assert.ok(!terms('knappen ska studsa lite', ['spring animation']).includes('spring animation'));
});

test('a chosen pack adds terms and a watch list to the prompt', () => {
  const r = E.rewrite('bygg en sida där knappen studsar', { packData: webb, lang: 'sv' });
  assert.match(r.prompt, /spring animation/);
  assert.match(r.prompt, /<watch>/);
  assert.doesNotMatch(E.rewrite('bygg en sida där knappen studsar', {}).prompt, /<watch>/);
});

test('own words can be typed as plain text', () => {
  const p = E.validPack(Object.assign({ name: 'Restaurang' }, E.parsePackText('mise en place = förbereda allt, duka upp innan | allt klart före service\n! Allergener märks ut')));
  assert.strictEqual(p.id, 'restaurang');
  assert.deepStrictEqual(p.watch, ['Allergener märks ut']);
  assert.strictEqual(E.matchTerms('vi måste förbereda allt', p, 'sv')[0].term, 'mise en place');
});

test('@messy is followed by the function word', () => {
  assert.strictEqual(E.parseStyle('fixa det @messy bug den kraschar', []).id, 'bugfix');
  assert.strictEqual(E.parseStyle('@messy', []).cmd, 'list');
  assert.strictEqual(E.parseStyle('@messy lista', []).cmd, 'list');
  assert.strictEqual(E.parseStyle('@messy direkt fixa login', []).cmd, 'direct');
  assert.strictEqual(E.parseStyle('@messy ord webb', []).arg, 'webb');
  assert.strictEqual(E.parseStyle('@messy help me fix login', []).cmd, undefined);
});

test('@messy roleplay builds roleplay instructions from the message', () => {
  const r = E.rewrite('@messy roleplay du är en sur kund och jag jobbar i butiken', {});
  assert.strictEqual(r.meta.template, 'roleplay');
  assert.match(r.prompt, /<scenario>\nDu är en sur kund och jag jobbar i butiken\./);
  assert.match(r.prompt, /Håll dig i karaktären/);
  assert.doesNotMatch(r.prompt, /högst 3/);
  assert.strictEqual(E.parseStyle('@messy rollspel jobbintervju', []).id, 'roleplay');
});

test('@messy expert names the field, from the word or the chosen industry', () => {
  assert.match(E.rewrite('@messy expert design gör en logga till mitt bageri', {}).prompt, /expert inom design[\s\S]*<task>\nGör en logga till mitt bageri\./);
  assert.match(E.rewrite('@messy expert gör en sida', { packData: webb }).prompt, /expert inom Webb- och appdesign/);
});

test("the AI's understanding goes into the prompt, and every function says when to use it", () => {
  const r = E.rewrite('fixa den där grejen', { lang: 'sv', understanding: { goal: 'Användaren vill laga inloggningsknappen.', terms: ['event handler'], field: 'webb' } });
  assert.match(r.prompt, /<understanding>[\s\S]*laga inloggningsknappen[\s\S]*event handler/);
  for (const x of E.styleList([]).concat(E.COMMANDS)) assert.notStrictEqual(E.t('sv', 'when.' + x.name), 'when.' + x.name, x.name);
});

test('@messy teacher builds a teacher and student prompt, in both languages', () => {
  for (const word of ['teacher', 'lärare', 'larare']) assert.strictEqual(E.parseStyle(`@messy ${word} bygg en app`, []).id, 'teacher');
  const sv = E.rewrite('@messy lärare bygg en app som bokar tider', {});
  assert.strictEqual(sv.meta.template, 'teacher');
  assert.match(sv.prompt, /lärare[\s\S]*<scoring>/);
  assert.match(E.rewrite('@messy teacher build a booking app for my salon', {}).prompt, /separate agent as the teacher/);
});
