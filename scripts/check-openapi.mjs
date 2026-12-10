#!/usr/bin/env node
// check-openapi.mjs — keep public/openapi.json in step with the Data pages (oxjob #2722).
//
// The spec is what developers generate clients from, so it must describe what the
// docs describe. Offline: it reads only this repo, so it runs in every build.
// For each configured entity it compares the page's `### \`field\`` headings (the
// same parsing as check-entity-fields.mjs) with the schema's properties:
//   MISSING       a documented attribute the schema lacks
//   UNDOCUMENTED  a schema property no page documents
// and it checks that every endpoint listed on api/endpoints.md has a path in the spec.
// check-entity-fields.mjs keeps the pages true to the live API; this keeps the spec
// true to the pages. After a docs change adds or removes an attribute, regenerate
// the spec with `python3 scripts/build-openapi.py . public/openapi.json /tmp/report.json`.
//
//   node scripts/check-openapi.mjs          # exit 1 on any drift

import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const spec = JSON.parse(readFileSync(join(ROOT, 'public', 'openapi.json'), 'utf8'));
const S = spec.components.schemas;

// page (under content/data) -> schema
const ENTITIES = {
  'works/attributes': 'Work', authors: 'Author', 'sources/attributes': 'Source', institutions: 'Institution',
  publishers: 'Publisher', funders: 'Funder', topics: 'Topic', keywords: 'Keyword', awards: 'AwardFull',
  'clinical-trials': 'ClinicalTrial', 'trial-phases': 'TrialPhase', 'trial-statuses': 'TrialStatus',
  'intervention-types': 'InterventionType',
  concepts: 'Concept', subfields: 'Subfield', fields: 'Field', domains: 'Domain', sdgs: 'Sdg',
  'work-types': 'WorkType', 'contributor-roles': 'ContributorRole', 'source-types': 'SourceType',
  'institution-types': 'InstitutionType', countries: 'Country', continents: 'Continent', languages: 'Language',
  licenses: 'License', indexes: 'Index', 'link-types': 'LinkType', 'author-types': 'AuthorType',
  'study-designs': 'StudyDesign', 'source-lists': 'SourceList', locations: 'Location', authorships: 'Authorship',
  links: 'Link', collections: 'Collection', curations: 'Curation',
};

// Attributes a page documents while saying the API doesn't return them.
const NOT_RETURNED = {
  Source: ['abbreviated_title'], // "Not currently filled: no source has one, so the key is absent"
  Funder: ['is_global_south'], // "Not part of the funder object: it is a filter and group_by only"
  WorkType: ['crossref_types'], // "Not currently returned: no type carries it"
};
// Page attributes that aren't properties of the object itself.
const NOT_PROPERTIES = { Reference: ['references'] }; // the response's list, not a field of one reference

function pageFields(md) {
  const start = md.search(/^##\s+Attributes\s*$/m);
  if (start === -1) return null;
  const rest = md.slice(start + 1);
  const end = rest.search(/^##\s+(?!#)/m);
  const section = end === -1 ? rest : rest.slice(0, end);
  return [...section.matchAll(/^###\s+`([^`]+)`/gm)].map((m) => m[1]).filter((f) => !f.includes('.'));
}

// The body rows of the first table after `heading` (a string or a RegExp), or null without the heading.
function tableRows(md, heading) {
  const after = md.split(heading)[1];
  if (after === undefined) return null;
  const rows = [];
  for (const ln of after.split('\n')) {
    if (ln.startsWith('|')) rows.push(ln); else if (rows.length) break;
  }
  return rows.slice(2);
}

// Backticked names in the first column of the first table after `heading`.
function tableFields(md, heading) {
  return tableRows(md, heading)?.flatMap((r) => [...r.split('|')[1].matchAll(/`([^`]+)`/g)].map((m) => m[1])) ?? null;
}

const read = (p) => readFileSync(join(ROOT, 'content', p), 'utf8');
const props = (name) => new Set(Object.keys(S[name]?.properties ?? {}));
let drift = 0;
let checked = 0;

function compare(label, name, documented) {
  checked++;
  if (!S[name]) { console.log(`✗ ${label}: no schema ${name} in openapi.json`); drift++; return; }
  const have = props(name);
  const skip = new Set([...(NOT_RETURNED[name] ?? []), ...(NOT_PROPERTIES[name] ?? [])]);
  const missing = documented.filter((f) => !have.has(f) && !skip.has(f));
  const docSet = new Set(documented);
  const undocumented = [...have].filter((p) => !docSet.has(p));
  if (!missing.length && !undocumented.length) { console.log(`✓ ${label} → ${name}: ${have.size} properties`); return; }
  drift++;
  console.log(`✗ ${label} → ${name}`);
  if (missing.length) console.log(`    MISSING (on page, not in spec): ${missing.join(', ')}`);
  if (undocumented.length) console.log(`    UNDOCUMENTED (in spec, not on page): ${undocumented.join(', ')}`);
}

for (const [page, name] of Object.entries(ENTITIES)) {
  const fields = pageFields(read(`data/${page}.md`));
  if (fields === null) { console.log(`✗ ${page}: page has no "## Attributes" section`); drift++; continue; }
  compare(page, name, fields);
}

// works/references: the page's fields describe one reference
compare('works/references', 'Reference', pageFields(read('data/works/references.md')));

// /locations rows: the page's attributes minus the inline-only ones, plus its "Extra attributes" table
{
  const md = read('data/locations.md');
  const inlineOnly = ['source', 'is_accepted', 'is_published', 'license_id', 'raw_source_name'];
  const base = pageFields(md).filter((f) => !inlineOnly.includes(f));
  compare('locations (/locations rows)', 'LocationRecord', [...base, ...tableFields(md, '### Extra attributes on `/locations` rows')]);
}

// /raw-affiliation-strings rows are described in the page's "In the API" prose
{
  const md = read('data/raw-affiliation-strings.md');
  const inApi = md.split(/^## In the API\s*$/m)[1] ?? '';
  const named = new Set([...inApi.matchAll(/`([a-z_]+)`/g)].map((m) => m[1]));
  compare('raw-affiliation-strings (rows)', 'RawAffiliationString', [...props('RawAffiliationString')].filter((p) => named.has(p)));
}

// saved searches: the object table on api/alerts.md
compare('api/alerts (saved search)', 'SavedSearch', tableFields(read('api/alerts.md'), '## The saved search object'));
compare('api/alerts (alert)', 'SavedSearchAlert', tableFields(read('api/alerts.md'), 'The `alert` object:'));
// collection imports: the object table on api/collections.md
compare('api/collections (import)', 'CollectionImport', tableFields(read('api/collections.md'), 'The import object:'));

// Every method and path in an API page's "## Endpoints" table is an operation in the spec
// (`/x[/{y}]` lists both paths; a query string is dropped).
for (const file of readdirSync(join(ROOT, 'content', 'api')).filter((f) => f.endsWith('.md')).sort()) {
  const page = `api/${file}`;
  const rows = tableRows(read(page), /^## Endpoints\s*$/m);
  if (rows === null) continue;
  const ops = [];
  for (const ln of rows) {
    const [m, p] = ln.split('|').slice(1, 3).map((c) => c.trim());
    const method = m.match(/^`([A-Z]+)`$/)?.[1];
    const path = p?.match(/^`(\/[^`]+)`$/)?.[1];
    if (!method || !path) continue;
    const bare = path.split('?')[0];
    const opt = bare.match(/^(.*)\[(.*)\]$/);
    for (const variant of opt ? [opt[1], opt[1] + opt[2]] : [bare]) ops.push([method.toLowerCase(), variant]);
  }
  checked++;
  const absent = ops.filter(([m, p]) => !spec.paths[p]?.[m]).map(([m, p]) => `${m.toUpperCase()} ${p}`);
  if (!ops.length) { drift++; console.log(`✗ ${page}: no "## Endpoints" table found`); }
  else if (absent.length) { drift++; console.log(`✗ ${page} endpoints: not in openapi.json: ${absent.join(', ')}`); }
  else console.log(`✓ ${page} endpoints: all ${ops.length} operations are in openapi.json`);
}

// Every endpoint on the index page has a path in the spec.
{
  const norm = (p) => p.split('?')[0].replace(/\{[^}]*\}/g, '{}').replace(/\/(?:[A-Z]…|[a-z]+:…)/g, '/{}').replace(/\/$/, '');
  const paths = new Set(Object.keys(spec.paths).map(norm));
  const md = read('api/endpoints.md');
  const listed = new Set();
  for (const ln of md.split('\n')) {
    if (!ln.startsWith('| `/')) continue;
    // the first column, and the second where it lists paths (`/works` · `/works/W…`), not prose
    const cells = ln.split('|').slice(1, 3).filter((c, i) => i === 0 || c.trim().startsWith('`/'));
    for (const cell of cells) for (const m of cell.matchAll(/`(\/[^`\s]*)`/g)) listed.add(norm(m[1]));
  }
  const absent = [...listed].filter((p) => !paths.has(p)).sort();
  checked++;
  if (absent.length) { drift++; console.log(`✗ api/endpoints: not in openapi.json: ${absent.join(', ')}`); }
  else console.log(`✓ api/endpoints: all ${listed.size} listed paths are in openapi.json`);
}

console.log(`\n${checked} checks; ${drift} with drift.`);
process.exit(drift ? 1 : 0);
