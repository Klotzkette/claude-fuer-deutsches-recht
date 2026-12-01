// Hashbindungen der Marketplace-Prüfprofile an die bytegenaue Werkstatt-Vorfassung.
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { gunzipSync } from 'node:zlib';

const pin = JSON.parse(fs.readFileSync(new URL('./data/werkstatt-vorfassungen-20261127.json', import.meta.url)));
const familyPin = JSON.parse(fs.readFileSync(new URL('./data/familienrecht-kurs-vorfassungen.json', import.meta.url)));
const digest = data => createHash('sha256').update(data).digest('hex');

function loadReviews(root, descriptor) {
  const archive = path.join(root, descriptor.path);
  if (!fs.existsSync(archive)) {
    if (fs.existsSync(path.dirname(archive))) throw new Error('Prüfbeleg der Werkstatttexte fehlt');
    return {};
  }
  const data = gunzipSync(fs.readFileSync(archive));
  if (digest(data) !== descriptor.sha256) throw new Error('Prüfbeleg der Werkstatttexte verändert');
  return JSON.parse(data).files;
}

export function workshopReviews(root) {
  return { previous: loadReviews(root, pin), family: loadReviews(root, familyPin) };
}

function restore(row, plugin, content) {
  if (row.plugin !== plugin || digest(content) !== row.after_sha256) return null;
  const parts = [];
  let cursor = 0;
  for (const [start, end, previous] of row.reverse) {
    if (!Number.isInteger(start) || !Number.isInteger(end)
        || start < cursor || end < start || end > content.length) return null;
    parts.push(content.subarray(cursor, start), Buffer.from(previous, 'utf8'));
    cursor = end;
  }
  parts.push(content.subarray(cursor));
  const before = Buffer.concat(parts);
  return digest(before) === row.before_sha256 ? before : null;
}


export function reviewedWorkshop(records, relative, plugin, content, expected) {
  const course = records.family[relative];
  if (course) {
    const previous = restore(course, plugin, content);
    if (!previous) return false;
    if (expected === digest(content)) return true;
    content = previous;
  }
  const row = records.previous[relative];
  if (!row) return expected === digest(content);
  const previous = restore(row, plugin, content);
  return previous !== null && (expected === digest(content) || expected === digest(previous));
}
