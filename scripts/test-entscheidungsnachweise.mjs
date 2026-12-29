import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { test } from 'node:test';
import { reviewedWorkshop, workshopReviews } from './werkstatt-edition.mjs';

const root = fileURLToPath(new URL('../', import.meta.url));
const records = workshopReviews(root);
const name = 'allgemeines-notariat/allgemeines-notariat-werkstatt.md';
const current = readFileSync(join(root, name));
const { plugin, after_sha256: expected } = records.citations[name];

test('GVG-Nachtrag wahrt die Kette bis vor die frühere Rechtsprechungsprüfung', () => {
  const file = 'prozessrecht/prozessrecht-werkstatt.md';
  const data = readFileSync(join(root, file));
  const row = records.gvg[file];
  const prior = records.caseLaw[file];
  assert.equal(row.before_sha256, prior.after_sha256);
  for (const sha of [row.after_sha256, row.before_sha256, prior.before_sha256]) {
    assert.equal(reviewedWorkshop(records, file, row.plugin, data, sha), true);
    for (const stage of ['gvg', 'caseLaw']) {
      const damaged = { ...records, [stage]: { [file]: { ...records[stage][file], reverse: [] } } };
      assert.equal(reviewedWorkshop(damaged, file, row.plugin, data, sha), false);
    }
  }
});

test('Härtevergleich erhält die Kostenhilfe vor und nach der Ankerkorrektur', () => {
  const file = 'beratungshilfe-prozesskostenhilfe/beratungshilfe-prozesskostenhilfe-werkstatt.md';
  const data = readFileSync(join(root, file));
  const row = records.anker[file];
  const latest = records.haerte[file];
  assert.equal(latest.before_sha256, row.after_sha256);
  for (const sha of [row.before_sha256, row.after_sha256, latest.after_sha256]) {
    assert.equal(reviewedWorkshop(records, file, row.plugin, data, sha), true);
    for (const stage of ['haerte', 'anker']) {
      const broken = { ...records, [stage]: { [file]: { ...records[stage][file], reverse: [] } } };
      assert.equal(reviewedWorkshop(broken, file, row.plugin, data, sha), false);
    }
  }
});

test('Linkkorrektur und frühere Werkstatt bleiben unabhängig nachweisbar', () => {
  for (const hash of [records.followup[name].after_sha256, expected, records.citations[name].before_sha256, records.previous[name].before_sha256]) {
    assert.equal(reviewedWorkshop(records, name, plugin, current, hash), true);
  }
  assert.equal(reviewedWorkshop(records, name, plugin, Buffer.concat([current, Buffer.from(' ')]), expected), false);
  assert.equal(reviewedWorkshop(records, name, 'andere-werkstatt', current, expected), false);
});

test('Selbst ein passender aktueller Hash heilt keinen beschädigten Vorbeleg', () => {
  for (const stage of ['followup', 'citations', 'previous']) {
    const broken = { ...records, [stage]: { [name]: { ...records[stage][name], reverse: [] } } };
    assert.equal(reviewedWorkshop(broken, name, plugin, current, expected), false);
  }
});
