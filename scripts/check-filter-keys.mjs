#!/usr/bin/env node
// check-filter-keys.mjs: drift check for the "### Works filter keys" list on
// content/api/filtering.md (oxjob #2801, ZD 331). Compares the page's code block
// with the live registry api.openalex.org/properties/works: every key whose
// actions include "filter" or "search", minus semantic.search (a parameter, not a
// filter; the page says so). Reports MISSING (in the registry, not on the page)
// and EXTRA (on the page, gone from the registry). Exit 1 on any drift.
//   node scripts/check-filter-keys.mjs
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const PAGE = join(ROOT, 'content/api/filtering.md');
const MAILTO = 'team@openalex.org';
const NOT_FILTERS = new Set(['semantic.search']);

const md = readFileSync(PAGE, 'utf8');
const m = md.match(/^### Works filter keys\n[\s\S]*?^```[^\n]*\n([\s\S]*?)^```/m);
if (!m) { console.error('no "### Works filter keys" code block in', PAGE); process.exit(2); }
const page = new Set(m[1].split('\n').map(s => s.trim()).filter(Boolean));

const KEY = process.env.OPENALEX_API_KEY ? `&api_key=${process.env.OPENALEX_API_KEY}` : '';
const res = await fetch(`https://api.openalex.org/properties/works?mailto=${MAILTO}${KEY}`,
  { headers: { 'User-Agent': `openalex-help check-filter-keys (${MAILTO})` } });
if (!res.ok) { console.error('properties/works HTTP', res.status); process.exit(2); }
const props = (await res.json()).properties.works;
const live = new Set(Object.values(props)
  .filter(p => (p.actions || []).some(a => a === 'filter' || a === 'search'))
  .map(p => p.name).filter(n => !NOT_FILTERS.has(n)));

const missing = [...live].filter(k => !page.has(k)).sort();
const extra = [...page].filter(k => !live.has(k)).sort();
for (const k of missing) console.log('MISSING', k);
for (const k of extra) console.log('EXTRA  ', k);
console.log(`works filter keys: page ${page.size}, live ${live.size}, missing ${missing.length}, extra ${extra.length}`);
process.exit(missing.length || extra.length ? 1 : 0);
