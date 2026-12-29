// Hashbindungen der Marketplace-Prüfprofile an die bytegenaue Werkstatt-Vorfassung.
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { gunzipSync } from 'node:zlib';

const pin = JSON.parse(fs.readFileSync(new URL('./data/werkstatt-vorfassungen-20261127.json', import.meta.url)));
const kostenhilfePin = JSON.parse(fs.readFileSync(new URL('./data/kostenhilfe-20261225.json', import.meta.url)));
const caseLawPin = JSON.parse(fs.readFileSync(new URL('./data/rechtsprechung-20261226.json', import.meta.url)));
const decisionsPin = JSON.parse(fs.readFileSync(new URL('./data/urteile-20261228.json', import.meta.url)));
const ankerPin = JSON.parse(fs.readFileSync(new URL('./data/anker-korrektur-20261229.json', import.meta.url)));
const gvgPin = JSON.parse(fs.readFileSync(new URL('./data/gvg-20261229.json', import.meta.url)));
const formatPin = JSON.parse(fs.readFileSync(new URL('./data/formatvorlagen-20261229.json', import.meta.url)));
const beitraegePin = JSON.parse(fs.readFileSync(new URL('./data/beitraege-20261229.json', import.meta.url)));
const schreibweisePin = JSON.parse(fs.readFileSync(new URL('./data/werkstatt-schreibweise-20261229.json', import.meta.url)));
const vorsorgePin = JSON.parse(fs.readFileSync(new URL('./data/kostenhilfe-vorsorge-20261229.json', import.meta.url)));
const haertePin = JSON.parse(fs.readFileSync(new URL('./data/kostenhilfe-haerte-20261229.json', import.meta.url)));
const followupPin = JSON.parse(fs.readFileSync(new URL('./data/nachpruefung-entscheidungen.json', import.meta.url)));
const citationPin = JSON.parse(fs.readFileSync(new URL('./data/entscheidungsnachweise-20261217.json', import.meta.url)));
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
  return {
    templates: loadReviews(root, formatPin),
    beitraege: loadReviews(root, beitraegePin),
    schreibweise: loadReviews(root, schreibweisePin),
    vorsorge: loadReviews(root, vorsorgePin),
    haerte: loadReviews(root, haertePin),
    gvg: loadReviews(root, gvgPin),
    anker: loadReviews(root, ankerPin),
    decisions: loadReviews(root, decisionsPin),
    caseLaw: loadReviews(root, caseLawPin),
    previous: loadReviews(root, pin),
    family: loadReviews(root, familyPin),
    kostenhilfe: loadReviews(root, kostenhilfePin),
    followup: loadReviews(root, followupPin),
    citations: loadReviews(root, citationPin),
  };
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
  // Jede einschlägige Stufe verifizieren, auch bei einer Prüfung der aktuellen Fassung.
  let matched = digest(content) === expected;
  for (const stage of [records.vorsorge, records.schreibweise, records.beitraege, records.haerte, records.templates, records.gvg, records.anker, records.decisions, records.caseLaw, records.kostenhilfe,
                       records.followup, records.citations, records.family, records.previous]) {
    const row = stage?.[relative];
    if (!row) continue;
    const previous = restore(row, plugin, content);
    if (!previous) return false;
    matched ||= digest(previous) === expected;
    content = previous;
  }
  return matched;
}
