#!/usr/bin/env node
// drift-checks.mjs: the daily run of the live drift checks (oxjob #3353, .github/workflows/drift-checks.yml).
// Runs check-entity-fields, check-filter-keys and check-connector-tools; a check that fails is retried once a
// minute later, so an API hiccup is not a problem. Each problem (one check + entity + field) is reported ONCE:
// it is not reported again until a run comes back clean. The workflow keeps the state file in the Actions cache.
//
//   node scripts/drift-checks.mjs --state drift-seen.json --new new-problems.txt
//
// Writes the --new file only when there are new problems (one per line). Exit 0 whether or not pages drift.
// A check that exits 2 on both tries couldn't check (the API refused its calls, e.g. a spent budget): this script then
// exits 2 without touching the state file, so the run fails, nothing is posted and the posted list stays as it was. DRIFT_RETRY_SECONDS (default 60) sets the wait before the retry.

import { spawnSync } from 'node:child_process';
import { readFileSync, writeFileSync, existsSync, appendFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const arg = (name) => { const i = process.argv.indexOf(name); return i > -1 ? process.argv[i + 1] : null; };
const STATE = arg('--state') ?? 'drift-seen.json';
const NEW = arg('--new') ?? 'new-problems.txt';
const RETRY_MS = 1000 * Number(process.env.DRIFT_RETRY_SECONDS ?? 60);
const CHECKS = ['check-entity-fields', 'check-filter-keys', 'check-connector-tools'];

// One stable line per problem, so the same drift gives the same lines every day.
function problems(check, out) {
  const found = [];
  let entity = '';
  for (const line of out.split('\n')) {
    let m;
    if (check === 'check-entity-fields') {
      if ((m = line.match(/^✗ (\S+):/))) entity = m[1];
      else if ((m = line.match(/^\s+(MISSING|EXTRA)\s*\([^)]*\):\s*(.+)$/)))
        for (const f of m[2].split(', ')) found.push(`${entity} page: ${m[1]} ${f}`);
      else if ((m = line.match(/^! (\S+):/))) found.push(`${m[1]} page: could not be checked`);
    } else if (check === 'check-filter-keys') {
      if ((m = line.match(/^(MISSING|EXTRA)\s+(\S+)$/))) found.push(`filter list: ${m[1]} ${m[2]}`);
    } else if ((m = line.match(/^(MISSING|EXTRA|COUNT):\s+(.+)$/))) {
      found.push(`connector page: ${m[1]} ${m[2]}`);
    }
  }
  return found.length ? found : [`${check}: failed (see the run log)`];
}

const unchecked = [];

async function run(check) {
  let r;
  for (let attempt = 1; attempt <= 2; attempt++) {
    r = spawnSync('node', [join(ROOT, 'scripts', `${check}.mjs`)], { encoding: 'utf8' });
    console.log(`::group::${check} (try ${attempt})\n${r.stdout}${r.stderr}::endgroup::`);
    if (r.status === 0) return [];
    if (attempt === 1) await new Promise((ok) => setTimeout(ok, RETRY_MS));
  }
  if (r.status === 2) { unchecked.push(check); return []; }
  return problems(check, `${r.stdout}\n${r.stderr}`);
}

const now = [];
for (const c of CHECKS) now.push(...(await run(c)));
if (unchecked.length) {
  const msg = `Could not run ${unchecked.join(', ')}: the API refused its calls or it had nothing to compare (see the log above). Nothing posted; the list of posted problems is unchanged.\n`;
  console.error(msg);
  if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY, msg);
  process.exit(2);
}

const seen = new Set(existsSync(STATE) ? JSON.parse(readFileSync(STATE, 'utf8')) : []);
const fresh = now.filter((p) => !seen.has(p));
writeFileSync(STATE, JSON.stringify(now.length ? [...new Set([...seen, ...now])] : []));
if (fresh.length) writeFileSync(NEW, fresh.join('\n') + '\n');

const summary = now.length
  ? `Pages that don't match (${fresh.length} new):\n\n${now.map((p) => `- ${p}`).join('\n')}\n`
  : 'All help pages checked match the API and the connector.\n';
console.log(summary);
if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY, summary);
