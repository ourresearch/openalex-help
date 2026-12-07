#!/usr/bin/env python3
"""Sync help.openalex.org/openapi.json with the documented API (oxjob #2722).

Rule: a schema's properties = the attributes its help-center page documents
(`### field` headings under `## Attributes`) that a live api.openalex.org
response actually returns. Types come from live values (docs' *Type.* line when
live values are all null/empty); descriptions for added properties come from the
docs page. Existing property definitions are kept as they are.

usage: python3 scripts/build-openapi.py . public/openapi.json /tmp/openapi-report.json
then:  node scripts/check-openapi.mjs   (0 drift), and validate the result (openapi-spec-validator).
Run it after a docs change adds, removes or renames an attribute. With OPENALEX_API_KEY set it
sends the key as an Authorization header; without one it runs keyless (slower, and the
curations read on user.openalex.org is skipped, keeping the Curation schema already in the spec).
"""
import json, os, re, sys, time, urllib.request, urllib.error, copy

HELP, OUT, REPORT = sys.argv[1], sys.argv[2], sys.argv[3]
KEY = os.environ.get('OPENALEX_API_KEY', '')
API = 'https://api.openalex.org'
spec = json.load(open(os.path.join(HELP, 'public', 'openapi.json')))
S = spec['components']['schemas']

def fix_nullable(o):
    """OpenAPI 3.0's `nullable: true` means nothing in a 3.1 document: write it as a JSON Schema null type."""
    if isinstance(o, list): return [fix_nullable(x) for x in o]
    if not isinstance(o, dict): return o
    o = {k: fix_nullable(v) for k, v in o.items()}
    if 'nullable' in o:
        n = o.pop('nullable')
        if n:
            if 'type' in o:
                t = as_list(o['type']); o['type'] = t + ['null'] if 'null' not in t else t
                if 'enum' in o and None not in o['enum']: o['enum'].append(None)
            elif '$ref' in o:
                ref = o.pop('$ref'); o['oneOf'] = [{'$ref': ref}, {'type': 'null'}]
    return o
def as_list(t): return t if isinstance(t, list) else ([t] if t else [])
spec = fix_nullable(spec); S = spec['components']['schemas']
report = {'added': {}, 'removed': {}, 'docs_not_live': {}, 'new_schemas': [], 'new_paths': [],
          'removed_paths': [], 'unresolved_types': {}}

_cache = {}
HDRS = {'User-Agent': 'openalex-help build-openapi (team@openalex.org)', **({'Authorization': f'Bearer {KEY}'} if KEY else {})}
def get(path):
    if path in _cache: return _cache[path]
    url = API + path
    for attempt in range(3):
        req = urllib.request.Request(url, headers=HDRS)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                _cache[path] = json.load(r); return _cache[path]
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504): time.sleep(3); continue
            raise
    raise RuntimeError(url)

# ---------- docs ----------
LINK = re.compile(r'\[([^\]]+)\]\([^)]+\)')
def clean(s):
    s = LINK.sub(r'\1', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'\1', s)
    return re.sub(r'\s+', ' ', s).strip()

def short(desc, cap=500):
    desc = re.sub(r'(?:(?<=[.)`])|^)\s*[^.]*:$', '', desc).strip() or desc  # drop a trailing "Each object has:" lead-in to a list
    if len(desc) <= cap: return desc
    cut = desc[:cap]
    i = cut.rfind('. ')
    return (cut[:i + 1] if i > 120 else cut.rstrip() + '…')

def docs_attrs(page):
    """ordered [(name, type_hint, description)] from a page's ## Attributes section."""
    p = os.path.join(HELP, 'content', 'data', page + '.md')
    md = open(p).read()
    m = re.search(r'^##\s+Attributes\s*$', md, re.M)
    if not m: return []
    rest = md[m.end():]
    e = re.search(r'^##\s+(?!#)', rest, re.M)
    sec = rest[:e.start()] if e else rest
    out = []
    parts = re.split(r'^###\s+`([^`]+)`.*$', sec, flags=re.M)
    for i in range(1, len(parts), 2):
        name, body = parts[i], parts[i + 1]
        if '.' in name: continue
        body = re.split(r'^#{2,4}\s', body, flags=re.M)[0].strip()
        para = body.split('\n\n')[0]
        th = None
        mt = re.match(r'^\*([^*]+?)\.?\*\s*', para)
        if mt: th = mt.group(1).strip(); para = para[mt.end():]
        out.append((name, th, short(clean(para))))
    return out

def hint_schema(th):
    if not th: return {}
    t = th.lower()
    null = 'null' in t
    if t.startswith('list of string'): s = {'type': 'array', 'items': {'type': 'string'}}
    elif t.startswith('list of integer'): s = {'type': 'array', 'items': {'type': 'integer'}}
    elif t.startswith('list of object'): s = {'type': 'array', 'items': {'type': 'object'}}
    elif t.startswith('list') or t.startswith('array'): s = {'type': 'array'}
    elif t.startswith('string'): s = {'type': 'string'}
    elif t.startswith('integer'): s = {'type': 'integer'}
    elif t.startswith('float') or t.startswith('number'): s = {'type': 'number'}
    elif t.startswith('boolean'): s = {'type': 'boolean'}
    elif t.startswith('object'): s = {'type': 'object'}
    elif t.startswith('datetime'): s = {'type': 'string', 'format': 'date-time'}
    elif t.startswith('date'): s = {'type': 'string', 'format': 'date'}
    else: return {}
    if null: s['type'] = [s['type'], 'null']
    return s

# ---------- inference ----------
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
DTIME = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}')
REUSE = ['DehydratedInstitution', 'DehydratedAuthor', 'DehydratedSource', 'DehydratedFunder',
         'WorkTopic', 'WorkKeyword']  # not DehydratedContributorRole: any {id, display_name} would match it
MONEY = re.compile(r'(^|_)(value|price|amount|usd|share|score|percent|percentile|fwci|mean|index)(_|$)')

def infer(vals, depth=0):
    types, objs, items, arr_seen, strs = set(), [], [], False, []
    for v in vals:
        if v is None: types.add('null')
        elif isinstance(v, bool): types.add('boolean')
        elif isinstance(v, int): types.add('integer')
        elif isinstance(v, float): types.add('number')
        elif isinstance(v, str): types.add('string'); strs.append(v)
        elif isinstance(v, list): types.add('array'); items.extend(v); arr_seen = True
        elif isinstance(v, dict): types.add('object'); objs.append(v)
    if 'number' in types: types.discard('integer')
    real = sorted(types - {'null'})
    if not real: return None  # nothing but nulls: unknown
    s = {}
    if len(real) == 1: s['type'] = real[0]
    else: s['type'] = real
    if 'null' in types:
        s['type'] = (s['type'] if isinstance(s['type'], list) else [s['type']]) + ['null']
    if real == ['string'] and strs:
        if all(DATE.match(x) for x in strs): s['format'] = 'date'
        elif all(DTIME.match(x) for x in strs): s['format'] = 'date-time'
    if 'array' in real:
        it = infer(items, depth + 1) if items else None
        s['items'] = it if it else {}
    if 'object' in real:
        keys = {}
        for o in objs:
            for k, v in o.items(): keys.setdefault(k, []).append(v)
        dynamic = len(keys) > 30 or (keys and all(re.match(r'^\d{4}$', k) for k in keys))
        if dynamic:
            vs = [v for o in objs for v in o.values()]
            s['additionalProperties'] = infer(vs, depth + 1) or {}
        elif depth >= 4:
            pass
        else:
            ref = reuse(set(keys))
            if ref and real == ['object']:
                out = {'$ref': f'#/components/schemas/{ref}'}
                if 'null' in types: out = {'oneOf': [out, {'type': 'null'}]}
                return out
            if keys:
                s['properties'] = {k: numberize(k, infer(v, depth + 1) or {}) for k, v in keys.items()}
    return s

def numberize(k, sch):
    # money, shares and scores can be fractional even when every sampled value was whole
    if MONEY.search(k):
        t = sch.get('type')
        if t == 'integer': sch['type'] = 'number'
        elif isinstance(t, list) and 'integer' in t: sch['type'] = ['number' if x == 'integer' else x for x in t]
    return sch

def reuse(keys):
    for name in REUSE:
        cp = set(S[name].get('properties', {}))
        if len(keys) >= 2 and keys <= cp and len(keys) >= 0.8 * len(cp):
            return name
    return None

def unresolved(sch):
    if not sch: return True
    if sch.get('type') == 'array' and sch.get('items') == {}: return True
    return False

def merge_hint(sch, hint):
    if not sch: return copy.deepcopy(hint) if hint else {}
    ht = hint.get('type')
    if isinstance(ht, list) and 'null' in ht and 'type' in sch:
        t = sch['type']
        if isinstance(t, str): sch['type'] = [t, 'null']
        elif 'null' not in t: sch['type'] = t + ['null']
    if sch.get('type') == 'array' and sch.get('items') == {} and hint.get('items'):
        sch['items'] = hint['items']
    return sch

# shapes the docs state for lists that are empty on every record today
OVERRIDE = {
    ('Authorship', 'acted_on_behalf_of'): {'type': 'array', 'items': {'type': 'object', 'properties': {
        'id': {'type': ['string', 'null']}, 'display_name': {'type': 'string'}}}},
}

# ---------- samples ----------
METAS = []
def results(path):
    d = get(path)
    if isinstance(d, dict) and isinstance(d.get('meta'), dict): METAS.append(d['meta'])
    return d.get('results', []) if isinstance(d, dict) else []

def sample(endpoint, extra=()):
    objs = []
    for q in (f'/{endpoint}?sample=100&per_page=100&seed=2722', f'/{endpoint}?sample=100&per_page=100&seed=1',
              f'/{endpoint}?sample=100&per_page=100&seed=2', f'/{endpoint}?per_page=100') + tuple(extra):
        try: objs += results(q)
        except Exception as e: print('  sample fail', q, e, file=sys.stderr)
    return objs

def singles(paths):
    out = []
    for p in paths:
        try: out.append(get(p))
        except Exception as e: print('  single fail', p, e, file=sys.stderr)
    return out

RICH_WORKS = ['W2741809807', 'W3164863413', 'W2963403868', 'W2100837269', 'W1775749144']

def work_samples():
    objs = sample('works', extra=(
        '/works?filter=has_fulltext:true&per_page=50',
        '/works?filter=apc_paid.value:>0&per_page=50',
        '/works?filter=is_retracted:true&per_page=25',
        '/works?filter=type:book-chapter&sample=50&per_page=50&seed=1',
        '/works?filter=type:book&sort=cited_by_count:desc&per_page=25',
        '/works?filter=type:review&sort=cited_by_count:desc&per_page=25',
        '/works?filter=publication_year:2025,has_doi:true&per_page=100',
    ))
    objs += singles([f'/works/{w}' for w in RICH_WORKS])
    return objs

# ---------- conform existing definitions to live values ----------
CONFORMED = {}
def as_list(t): return t if isinstance(t, list) else ([t] if t else [])
def note(name, path, what): CONFORMED.setdefault(name, []).append(f'{path}: {what}')

def conform(sch, vals, where, depth=0):
    """Widen a property definition so every live value fits. Returns the (possibly new) definition."""
    if depth > 6 or not vals: return sch
    nonnull = [v for v in vals if v is not None]
    has_null = len(nonnull) < len(vals)
    if '$ref' in sch:
        comp = sch['$ref'].split('/')[-1]
        conform_component(comp, nonnull, depth + 1)
        if has_null:
            out = {'oneOf': [{'$ref': sch['$ref']}, {'type': 'null'}]}
            if 'description' in sch: out['description'] = sch['description']
            note(where[0], where[1], 'nullable ref'); return out
        return sch
    if 'oneOf' in sch:
        for br in sch['oneOf']:
            if '$ref' in br: conform_component(br['$ref'].split('/')[-1], [v for v in nonnull if isinstance(v, dict)], depth + 1)
        return sch
    inf = infer(vals)
    declared = set(as_list(sch.get('type')))
    if inf is None:  # only nulls seen
        if has_null and declared and 'null' not in declared:
            t = sorted(declared) + ['null']; sch['type'] = t[0] if len(t) == 1 else t; note(where[0], where[1], 'nullable')
        if has_null and 'enum' in sch and None not in sch['enum']: sch['enum'].append(None)
        return sch
    if '$ref' in inf: seen = {'object'} | ({'null'} if has_null else set())
    elif 'oneOf' in inf: seen = {'object', 'null'}
    else: seen = set(as_list(inf.get('type')))
    if 'enum' in sch:
        extra = [v for v in dict.fromkeys(x for x in vals if not isinstance(x, (dict, list))) if v not in sch['enum']]
        if extra: sch['enum'] += extra; note(where[0], where[1], f'enum +{extra[:5]}')
    if declared:
        if 'integer' in declared and 'number' in seen: declared.discard('integer'); declared.add('number'); note(where[0], where[1], 'integer->number')
        missing = seen - declared - ({'integer'} if 'number' in declared else set())
        if missing:
            if missing == {'null'}: note(where[0], where[1], 'nullable')
            else: note(where[0], where[1], f"type {sorted(declared)} -> +{sorted(missing)}")
            if missing - {'null'} and not (declared & (seen - {'null'})):
                # declared type never seen live: replace with what the API returns
                new = {k: v for k, v in inf.items()}
                if 'description' in sch: new['description'] = sch['description']
                if 'example' in sch and not isinstance(sch['example'], (dict, list)): pass
                return new
            declared |= missing
        t = sorted(declared - {'null'}) + (['null'] if 'null' in declared else [])
        sch['type'] = t[0] if len(t) == 1 else t
        if sch.get('format') in ('date', 'date-time') and inf.get('format') != sch['format'] and 'string' in seen:
            strs = [v for v in nonnull if isinstance(v, str)]
            if strs and not all((DATE if sch['format'] == 'date' else DTIME).match(x) for x in strs):
                note(where[0], where[1], f"format {sch['format']} dropped"); sch.pop('format')
    objs = [v for v in nonnull if isinstance(v, dict)]
    if objs and isinstance(sch.get('properties'), dict):
        for k in list(sch['properties']):
            sch['properties'][k] = conform(sch['properties'][k], [o[k] for o in objs if k in o], (where[0], where[1] + '.' + k), depth + 1)
    arrs = [x for v in nonnull if isinstance(v, list) for x in v]
    if arrs and isinstance(sch.get('items'), dict):
        sch['items'] = conform(sch['items'], arrs, (where[0], where[1] + '[]'), depth + 1)
    return sch

def conform_component(name, objs, depth=0):
    if name not in S or not objs: return
    props = S[name].get('properties')
    if not isinstance(props, dict): return
    for k in list(props):
        vals = [o[k] for o in objs if isinstance(o, dict) and k in o]
        props[k] = conform(props[k], vals, (name, k), depth)

# ---------- per-schema sync ----------
def schema_props(name):
    return S[name].setdefault('properties', {})

def sync(name, page, objs, drop=(), docs=None, keep_undocumented=()):
    docs = docs if docs is not None else docs_attrs(page)
    live = {}
    for o in objs:
        for k, v in o.items(): live.setdefault(k, []).append(v)
    props = schema_props(name)
    added, notlive = [], []
    for fname, th, desc in docs:
        if fname in props: continue
        if fname not in live: notlive.append(fname); continue
        sch = infer(live[fname])
        hint = hint_schema(th)
        sch = merge_hint(sch, hint)
        sch = numberize(fname, sch)
        if (name, fname) in OVERRIDE: sch = copy.deepcopy(OVERRIDE[(name, fname)])
        if unresolved(sch): report['unresolved_types'].setdefault(name, []).append(fname)
        if desc and '$ref' not in sch and 'oneOf' not in sch: sch = {**sch, 'description': desc}
        elif desc and 'oneOf' in sch: sch['description'] = desc
        props[fname] = sch
        added.append(fname)
    conform_component(name, objs)
    documented = {d[0] for d in docs}
    removed = []
    for k in list(props):
        if k in documented or k in keep_undocumented: continue
        if k not in live or k in drop:
            del props[k]; removed.append(k)
    # order like the docs page, then any kept extras
    order = [d[0] for d in docs if d[0] in props] + [k for k in props if k not in documented]
    S[name]['properties'] = {k: props[k] for k in order}
    if added: report['added'][name] = added
    if removed: report['removed'][name] = removed
    if notlive: report['docs_not_live'][name] = notlive
    still = sorted(set(props) - documented)
    if still: report.setdefault('spec_not_in_docs', {})[name] = still
    print(f'{name}: +{len(added)} -{len(removed)} docs-not-live {notlive} spec-not-docs {still}', file=sys.stderr)

def fresh(name, desc):
    """(Re)declare a schema, keeping its current property definitions: sync() adds, removes and widens them, so
    a run whose live sample lacks a value (all null, say) can't narrow a type or drop a format."""
    S[name] = {'type': 'object', 'description': desc, 'properties': S.get(name, {}).get('properties', {})}

def list_response(name, list_name):
    S[list_name] = {'type': 'object', 'properties': {'meta': {'$ref': '#/components/schemas/Meta'},
                    'results': {'type': 'array', 'items': {'$ref': f'#/components/schemas/{name}'}}}}

STD_LIST_PARAMS = [{'$ref': f'#/components/parameters/{p}'} for p in
                   ('filter', 'search', 'sort', 'per_page', 'page', 'cursor', 'sample', 'select', 'group_by', 'api_key')]

def ok(schema_ref):
    return {'200': {'description': 'Successful response', 'content': {'application/json': {'schema': {'$ref': schema_ref}}}},
            '429': {'$ref': '#/components/responses/RateLimited'}}

def add_list_path(path, op, summary, description, tag, list_schema, params=None):
    spec['paths'][path] = {'get': {'operationId': op, 'summary': summary, 'description': description, 'tags': [tag],
                                   'parameters': params if params is not None else STD_LIST_PARAMS,
                                   'responses': ok(f'#/components/schemas/{list_schema}')}}
    report['new_paths'].append(path)

def add_single_path(path, op, summary, description, tag, schema, id_desc):
    r = ok(f'#/components/schemas/{schema}'); r['404'] = {'$ref': '#/components/responses/NotFound'}
    spec['paths'][path] = {'get': {'operationId': op, 'summary': summary, 'description': description, 'tags': [tag],
                                   'parameters': [{'name': 'id', 'in': 'path', 'required': True, 'description': id_desc, 'schema': {'type': 'string'}},
                                                  {'$ref': '#/components/parameters/select'}, {'$ref': '#/components/parameters/api_key'}],
                                   'responses': r}}
    report['new_paths'].append(path)

def add_tag(name, desc):
    if not any(t['name'] == name for t in spec['tags']): spec['tags'].append({'name': name, 'description': desc})

# =============== 1. existing entity schemas ===============
works = work_samples()
sync('Work', 'works/attributes', works, keep_undocumented=())
ENT = [('Author', 'authors', 'authors'), ('Source', 'sources/attributes', 'sources'), ('Institution', 'institutions', 'institutions'),
       ('Publisher', 'publishers', 'publishers'), ('Funder', 'funders', 'funders'), ('Topic', 'topics', 'topics'),
       ('Keyword', 'keywords', 'keywords'), ('AwardFull', 'awards', 'awards'), ('Concept', 'concepts', 'concepts'),
       ('Subfield', 'subfields', 'subfields'), ('Field', 'fields', 'fields'), ('Domain', 'domains', 'domains'),
       ('Sdg', 'sdgs', 'sdgs'), ('WorkType', 'work-types', 'work-types'), ('ContributorRole', 'contributor-roles', 'contributor-roles'),
       ('SourceType', 'source-types', 'source-types'), ('InstitutionType', 'institution-types', 'institution-types'),
       ('Country', 'countries', 'countries'), ('Continent', 'continents', 'continents'), ('Language', 'languages', 'languages'),
       ('License', 'licenses', 'licenses'), ('Index', 'indexes', 'indexes')]
for name, page, ep in ENT:
    sync(name, page, sample(ep))

# embedded components, sampled from works
locs = [l for w in works for l in (w.get('locations') or [])]
sync('Location', 'locations', locs)
auths = [a for w in works for a in (w.get('authorships') or [])]
sync('Authorship', 'authorships', auths)

# =============== 2. new schemas for documented types ===============
VOCAB = [('LinkType', 'link-types', 'link-types', 'Link Types', 'Kinds of link between two works (citation, review, translation, part-of, pull notices)', 'listLinkTypes', 'getLinkType', 'e.g. review'),
         ('AuthorType', 'author-types', 'author-types', 'Author Types', 'Kinds of author on a byline (human, organization, software agent)', 'listAuthorTypes', 'getAuthorType', 'e.g. human'),
         ('StudyDesign', 'study-designs', 'study-designs', 'Study Designs', 'Research designs a work can have (randomized controlled trial, systematic review, ...)', 'listStudyDesigns', 'getStudyDesign', 'e.g. systematic-review'),
         ('SourceList', 'source-lists', 'source-lists', 'Source Lists', 'Curated lists of sources (e.g. DOAJ, Scopus, core)', 'listSourceLists', 'getSourceList', 'e.g. doaj')]
for name, page, ep, tag, tagdesc, lop, sop, idx in VOCAB:
    objs = sample(ep)
    fresh(name, tagdesc)
    sync(name, page, objs)
    list_response(name, name + 'sListResponse')
    report['new_schemas'] += [name, name + 'sListResponse']
    add_tag(tag, tagdesc)
    add_list_path(f'/{ep}', lop, f'List {tag.lower()}', f'Get the list of {tag.lower()}. See https://help.openalex.org/data/{page}/', tag, name + 'sListResponse')
    first = min(o['id'].rstrip('/').split('/')[-1] for o in objs) if objs else None  # min, not objs[0]: list order varies run to run
    add_single_path(f'/{ep}/{{id}}', sop, f'Get a single {tag.lower()[:-1]}', f'Retrieve one {tag.lower()[:-1]} by its id. See https://help.openalex.org/data/{page}/', tag, name, f'{idx}' + (f' (live: {first})' if first else ''))

# id-only single paths that exist live for vocabularies already in the spec
for ep, name, tag, page, op, idx in [('work-types', 'WorkType', 'Work Types', 'work-types', 'getWorkType', 'e.g. article'),
                                     ('source-types', 'SourceType', 'Source Types', 'source-types', 'getSourceType', 'e.g. journal'),
                                     ('institution-types', 'InstitutionType', 'Institution Types', 'institution-types', 'getInstitutionType', 'e.g. education'),
                                     ('licenses', 'License', 'Licenses', 'licenses', 'getLicense', 'e.g. cc-by'),
                                     ('indexes', 'Index', 'Indexes', 'indexes', 'getIndex', 'e.g. crossref')]:
    if f'/{ep}/{{id}}' not in spec['paths']:
        try:
            get(f'/{ep}/{idx.split()[-1]}')
            add_single_path(f'/{ep}/{{id}}', op, f'Get a single {tag.lower()[:-1]}', f'Retrieve one by its id. See https://help.openalex.org/data/{page}/', tag, name, idx)
        except Exception as e:
            print('  no single for', ep, e, file=sys.stderr)

# Link (work-to-work links)
links = results('/links?filter=origin:W2741809807&per_page=100') + results('/links?filter=target:W2741809807&per_page=100')
fresh('Link', 'A link from one work to another (a citation, a review, a part-of link, ...)')
sync('Link', 'links', links)
list_response('Link', 'LinksListResponse'); report['new_schemas'] += ['Link', 'LinksListResponse']
add_tag('Links', 'Work-to-work links (citations, reviews, translations, part-of, pull notices), one work at a time')
add_list_path('/links', 'listLinks', 'List links', 'Links into or out of one work: filter with `origin:W…` (links out of the work) or `target:W…` (links into it); one of the two is required. See https://help.openalex.org/data/links/', 'Links', 'LinksListResponse')

# References
refd = get('/works/W2741809807/references')
refs = refd.get('results') or refd.get('references') or []
docs_refs = docs_attrs('works/references')
fresh('Reference', "One entry of a work's printed reference list, with the work it links to")
sync('Reference', 'works/references', refs, docs=[d for d in docs_refs if d[0] != 'references'])
refs_top = {k: v for k, v in refd.items()}
S['ReferencesResponse'] = {'type': 'object', 'description': docs_refs[0][2] if docs_refs and docs_refs[0][0] == 'references' else "A work's reference list",
                           'properties': {k: ({'type': 'array', 'items': {'$ref': '#/components/schemas/Reference'}} if k in ('references', 'results')
                                              else ({'$ref': '#/components/schemas/Meta'} if k == 'meta' else (infer([v]) or {})))
                                          for k, v in refs_top.items()}}
report['new_schemas'] += ['Reference', 'ReferencesResponse']
r = ok('#/components/schemas/ReferencesResponse'); r['404'] = {'$ref': '#/components/responses/NotFound'}
spec['paths']['/works/{id}/references'] = {'get': {'operationId': 'getWorkReferences', 'summary': "Get a work's reference list",
    'description': "The work's printed references, each with the work it links to (work_id). See https://help.openalex.org/data/works/references/",
    'tags': ['Works'], 'parameters': [{'name': 'id', 'in': 'path', 'required': True, 'description': 'OpenAlex work ID (e.g., W2741809807)', 'schema': {'type': 'string'}},
                                      {'$ref': '#/components/parameters/api_key'}], 'responses': r}}
report['new_paths'].append('/works/{id}/references')

# Raw affiliation strings (the endpoint's row; documented in the page's "In the API" prose)
ras_docs = [('raw_affiliation_string', 'String', 'One distinct raw affiliation string, verbatim as printed.'),
            ('works_count', 'Integer', 'How many works carry this string.'),
            ('institution_ids_final', 'List of strings', 'The OpenAlex institution IDs the string resolved to.'),
            ('institution_ids_override', 'List of strings', 'Institution IDs set by a curation for this string, if any.'),
            ('countries', 'List of strings', 'Country codes of the resolved institutions.')]
fresh('RawAffiliationString', 'A distinct raw affiliation string and the institutions it resolves to')
sync('RawAffiliationString', 'raw-affiliation-strings', sample('raw-affiliation-strings'), docs=ras_docs)
list_response('RawAffiliationString', 'RawAffiliationStringsListResponse'); report['new_schemas'] += ['RawAffiliationString', 'RawAffiliationStringsListResponse']
add_tag('Raw Affiliation Strings', 'Distinct affiliation strings as printed, with the institutions they resolve to')
add_list_path('/raw-affiliation-strings', 'listRawAffiliationStrings', 'List raw affiliation strings', 'Page over the distinct raw affiliation strings. See https://help.openalex.org/data/raw-affiliation-strings/#in-the-api', 'Raw Affiliation Strings', 'RawAffiliationStringsListResponse')

# /locations rows: the page's attributes minus the inline conveniences, plus the "Extra attributes on /locations rows" table
loc_md = open(os.path.join(HELP, 'content', 'data', 'locations.md')).read()
tbl = loc_md.split('### Extra attributes on `/locations` rows', 1)[1].split('\n## ', 1)[0]
extra = []
for row in re.findall(r'^\|\s*(`[^|]+)\|\s*([^|]+)\|\s*([^|]+)\|', tbl, re.M):
    for nm in re.findall(r'`([^`]+)`', row[0]):
        extra.append((nm, row[1].strip(), short(clean(row[2].strip()))))
base = [d for d in docs_attrs('locations') if d[0] not in ('source', 'is_accepted', 'is_published', 'license_id', 'raw_source_name')]
fresh('LocationRecord', 'One harvested copy of a work, as a /locations row (the harvested record itself)')
sync('LocationRecord', 'locations', sample('locations'), docs=base + extra)
list_response('LocationRecord', 'LocationRecordsListResponse'); report['new_schemas'] += ['LocationRecord', 'LocationRecordsListResponse']
add_tag('Locations', 'Every harvested copy of a work, one row per copy')
add_list_path('/locations', 'listLocations', 'List locations', 'Every harvested copy of a work, one row per copy. See https://help.openalex.org/data/locations/#the-locations-endpoint', 'Locations', 'LocationRecordsListResponse')
add_single_path('/locations/{id}', 'getLocation', 'Get a single location', 'Retrieve one location by its namespaced id (doi:…, pmh:…, pmid:…, mag:…). See https://help.openalex.org/data/locations/#fetching-one-location', 'Locations', 'LocationRecord', 'Namespaced id, e.g. doi:10.7717/peerj.4375')

# Collections (public list readable without a key)
coll = results('/collections?per_page=100')
fresh('Collection', 'A saved, named set of entities (works, authors, ...)')
sync('Collection', 'collections', coll)
list_response('Collection', 'CollectionsListResponse'); report['new_schemas'] += ['Collection', 'CollectionsListResponse']
add_tag('Collections', 'Saved, named sets of entities; see https://help.openalex.org/api/collections/')
add_list_path('/collections', 'listCollections', 'List collections', 'Public collections (no key needed) and, with a key, your own. See https://help.openalex.org/api/collections/#list-collections', 'Collections', 'CollectionsListResponse')

# GET /collections/{id} and its members
CO_ID = {'name': 'id', 'in': 'path', 'required': True, 'description': 'Collection id, e.g. col_9efrGJ3bc9 (the short col_… form or the full URL)', 'schema': {'type': 'string'}}
add_single_path('/collections/{id}', 'getCollection', 'Get a single collection', 'Retrieve one collection (public, shared by link, or your own with a key). See https://help.openalex.org/api/collections/#get-a-collection', 'Collections', 'Collection', CO_ID['description'])
pub = results('/collections?filter=access:public&per_page=5')
mem = []
for c in pub[:5]:
    mem += results('/collections/' + c['id'].split('/')[-1] + '/members?per_page=50')
S['CollectionMember'] = {'type': 'object', 'description': 'One member of a collection: its id and when it was added',
                         'properties': {'id': {**(infer([m.get('id') for m in mem]) or {'type': 'string'}), 'description': "The member's id, as stored when it was added (e.g. W2755968057)"},
                                        'added_at': {**(infer([m.get('added_at') for m in mem]) or {'type': 'string'}), 'description': 'When it was added (ISO 8601, UTC)'}}}
list_response('CollectionMember', 'CollectionMembersListResponse'); report['new_schemas'] += ['CollectionMember', 'CollectionMembersListResponse']
spec['paths']['/collections/{id}/members'] = {'get': {'operationId': 'listCollectionMembers', 'summary': "List a collection's members",
    'description': 'Members come oldest first. Page with page and per_page (1 to 1,000, default 100) or cursor; format=csv streams every member as CSV (id,added_at). See https://help.openalex.org/api/collections/#list-its-members',
    'tags': ['Collections'],
    'parameters': [CO_ID, {'$ref': '#/components/parameters/per_page'}, {'$ref': '#/components/parameters/page'}, {'$ref': '#/components/parameters/cursor'},
                   {'name': 'format', 'in': 'query', 'description': '`csv` for every member at once as CSV', 'schema': {'type': 'string', 'enum': ['csv']}},
                   {'$ref': '#/components/parameters/api_key'}],
    'responses': {**ok('#/components/schemas/CollectionMembersListResponse'), '404': {'$ref': '#/components/responses/NotFound'}}}}
report['new_paths'].append('/collections/{id}/members')

spec['components']['securitySchemes'].setdefault('bearerAuth', {'type': 'http', 'scheme': 'bearer', 'description': 'Your OpenAlex API key, sent as an Authorization: Bearer header'})
if {'bearerAuth': []} not in spec.get('security', []):
    spec['security'] = spec.get('security', []) + [{'bearerAuth': []}]  # documented: help.openalex.org/api/authentication/
# Curations: POST https://user.openalex.org/curations (types from a live read of that host)
def get_user(path):
    req = urllib.request.Request('https://user.openalex.org' + path, headers=HDRS)
    with urllib.request.urlopen(req, timeout=120) as r: return json.load(r)
try:
    cur = get_user('/curations?per_page=100').get('results', []) if KEY else []
except Exception as e:
    print('  curations read failed', e, file=sys.stderr); cur = []
if cur or 'Curation' not in S:
    fresh('Curation', 'A correction to OpenAlex data, filed by a user; see https://help.openalex.org/data/curations/')
    if cur: sync('Curation', 'curations', cur)
    else:  # no live read: types from the page
        for fname, th, desc in docs_attrs('curations'):
            S['Curation']['properties'][fname] = {**hint_schema(th), **({'description': desc} if desc else {})}
report['new_schemas'].append('Curation')
cur_in = {'type': 'object', 'required': ['entity', 'entity_id', 'property', 'action', 'value'],
          'properties': {k: copy.deepcopy(S['Curation']['properties'][k]) for k in ('entity', 'entity_id', 'property', 'action', 'value') if k in S['Curation']['properties']}}
for v in cur_in['properties'].values():
    if isinstance(v.get('type'), list): v['type'] = [t for t in v['type'] if t != 'null'] or 'string'
S['CurationRequest'] = {**cur_in, 'description': 'One curation to submit'}
report['new_schemas'].append('CurationRequest')
add_tag('Curations', 'Corrections to OpenAlex data, submitted on user.openalex.org')
spec['paths']['/curations'] = {
    'servers': [{'url': 'https://user.openalex.org', 'description': 'OpenAlex users API (curations are submitted here, not on api.openalex.org)'}],
    'post': {'operationId': 'submitCuration', 'summary': 'Submit a curation',
             'description': 'Submit one curation or an array of them, with your API key as an Authorization: Bearer header. Submitting the same curation twice returns the existing row. See https://help.openalex.org/api/author-curation/',
             'tags': ['Curations'], 'security': [{'bearerAuth': []}],
             'requestBody': {'required': True, 'content': {'application/json': {'schema': {'oneOf': [
                 {'$ref': '#/components/schemas/CurationRequest'}, {'type': 'array', 'items': {'$ref': '#/components/schemas/CurationRequest'}}]}}}},
             'responses': {'201': {'description': 'The saved curation', 'content': {'application/json': {'schema': {'oneOf': [
                 {'$ref': '#/components/schemas/Curation'}, {'type': 'array', 'items': {'$ref': '#/components/schemas/Curation'}}]}}}},
                           '403': {'description': 'Not allowed to curate this entity'}}}}
report['new_paths'].append('/curations')

# Saved searches and alerts (api.openalex.org/saved-searches): the object is a table on api/alerts.md
def code_message(desc):
    return {'type': ['object', 'null'], 'properties': {'code': {'type': 'string'}, 'message': {'type': 'string'}}, 'description': desc}
def table_schema(md, heading):
    rows, started = [], False
    for ln in md.split(heading, 1)[1].split('\n'):
        if ln.startswith('|'): started = True; rows.append(ln)
        elif started: break
    props = {}
    for ln in rows[2:]:
        cells = [c.strip() for c in ln.strip().strip('|').split('|')]
        if len(cells) < 3: continue
        t = clean(cells[1]).replace('`', '').lower()
        base = hint_schema(('List' if t.startswith('list') else t.split(' or ')[0].capitalize()) + (' or null' if 'null' in t else '')) or {}
        for nm in re.findall(r'`([^`]+)`', cells[0]):
            props[nm] = {**copy.deepcopy(base), **({'description': short(clean(cells[2]))} if clean(cells[2]) else {})}
    return props
al_md = open(os.path.join(HELP, 'content', 'api', 'alerts.md')).read()
ss_props = table_schema(al_md, '## The saved search object')
alert_props = table_schema(al_md, 'The `alert` object:')
S['SavedSearchAlert'] = {'type': 'object', 'description': "A saved search's email alert", 'properties': alert_props}
ss_props['alert'] = {'oneOf': [{'$ref': '#/components/schemas/SavedSearchAlert'}, {'type': 'null'}], 'description': ss_props.get('alert', {}).get('description', 'null means no alert')}
if 'cannot_alert' in ss_props:
    ss_props['cannot_alert'] = code_message(ss_props['cannot_alert'].get('description', ''))
S['SavedSearch'] = {'type': 'object', 'description': 'A saved search, with or without an email alert; see https://help.openalex.org/api/alerts/', 'properties': ss_props}
list_response('SavedSearch', 'SavedSearchesListResponse')
alert_in = {'oneOf': [{'type': 'object', 'required': ['frequency'], 'properties': {'frequency': {'type': 'string', 'description': 'daily, weekly or monthly (any case)'}}}, {'type': 'null'}]}
S['SavedSearchCreate'] = {'type': 'object', 'required': ['url', 'name'], 'properties': {
    'url': {'type': 'string', 'description': 'The search, as an api.openalex.org or openalex.org URL, or an OQL query URL'},
    'name': {'type': 'string'}, 'description': {'type': 'string'}, 'alert': alert_in}}
S['SavedSearchUpdate'] = {'type': 'object', 'description': "Any of name, description, url, alert; fields left out don't change", 'properties': copy.deepcopy(S['SavedSearchCreate']['properties'])}
report['new_schemas'] += ['SavedSearch', 'SavedSearchAlert', 'SavedSearchesListResponse', 'SavedSearchCreate', 'SavedSearchUpdate']
add_tag('Saved Searches', 'Saved searches and email alerts for new works (no credits); see https://help.openalex.org/api/alerts/')
SS_ID = {'name': 'id', 'in': 'path', 'required': True, 'description': 'Saved search id', 'schema': {'type': 'string'}}
SS_DOC = ' See https://help.openalex.org/api/alerts/'
spec['paths']['/saved-searches'] = {
    'get': {'operationId': 'listSavedSearches', 'summary': 'List your saved searches', 'description': 'Newest first. has_alert=true lists only searches with an alert.' + SS_DOC, 'tags': ['Saved Searches'],
            'parameters': [{'name': 'has_alert', 'in': 'query', 'description': 'true: only searches with an alert; false: only those without', 'schema': {'type': 'boolean'}},
                           {'name': 'per_page', 'in': 'query', 'description': 'Default 25, at most 100', 'schema': {'type': 'integer', 'minimum': 1, 'maximum': 100}},
                           {'$ref': '#/components/parameters/page'}, {'$ref': '#/components/parameters/api_key'}],
            'responses': ok('#/components/schemas/SavedSearchesListResponse')},
    'post': {'operationId': 'createSavedSearch', 'summary': 'Create a saved search', 'description': 'With or without an alert. Saving the same search twice returns 409 saved_search_exists with existing_id.' + SS_DOC, 'tags': ['Saved Searches'],
             'parameters': [{'$ref': '#/components/parameters/api_key'}],
             'requestBody': {'required': True, 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/SavedSearchCreate'}}}},
             'responses': {'201': {'description': 'The saved search', 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/SavedSearch'}}}},
                           '409': {'description': 'Already saved (code saved_search_exists, existing_id)'}}}}
spec['paths']['/saved-searches/{id}'] = {
    'get': {'operationId': 'getSavedSearch', 'summary': 'Get a saved search', 'description': 'Get one of your saved searches.' + SS_DOC, 'tags': ['Saved Searches'],
            'parameters': [SS_ID, {'$ref': '#/components/parameters/api_key'}], 'responses': {**ok('#/components/schemas/SavedSearch'), '404': {'$ref': '#/components/responses/NotFound'}}},
    'patch': {'operationId': 'updateSavedSearch', 'summary': 'Change a saved search', 'description': 'Change any of name, description, url, alert ({"alert": null} turns the alert off).' + SS_DOC, 'tags': ['Saved Searches'],
              'parameters': [SS_ID, {'$ref': '#/components/parameters/api_key'}],
              'requestBody': {'required': True, 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/SavedSearchUpdate'}}}},
              'responses': {**ok('#/components/schemas/SavedSearch'), '404': {'$ref': '#/components/responses/NotFound'}}},
    'delete': {'operationId': 'deleteSavedSearch', 'summary': 'Delete a saved search', 'description': 'Deletes it and its alert.' + SS_DOC, 'tags': ['Saved Searches'],
               'parameters': [SS_ID, {'$ref': '#/components/parameters/api_key'}], 'responses': {'204': {'description': 'Deleted'}, '404': {'$ref': '#/components/responses/NotFound'}}}}
report['new_paths'] += ['/saved-searches', '/saved-searches/{id}']

# Collections: create, change and delete them, their members and imports (api/collections.md § Endpoints).
# Bodies and answers are from that page; a live round trip on a throwaway collection (7 Dec 2026) matched
# every status code and shape it documents. The import object is the table "The import object:" there.
co_md = open(os.path.join(HELP, 'content', 'api', 'collections.md')).read()
CO_DOC = ' See https://help.openalex.org/api/collections/'
KEY_P = {'$ref': '#/components/parameters/api_key'}
S['Error']['properties'].setdefault('code', {'type': 'string', 'description': 'A stable code to branch on, on the collections and saved-search endpoints; messages may change'})
def err(desc): return {'description': desc, 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/Error'}}}}
def json_body(ref): return {'required': True, 'content': {'application/json': {'schema': {'$ref': f'#/components/schemas/{ref}'}}}}
def created(code, desc, ref):
    return {code: {'description': desc, 'headers': {'Location': {'description': 'Its URL', 'schema': {'type': 'string'}}},
                   'content': {'application/json': {'schema': {'$ref': f'#/components/schemas/{ref}'}}}}}
E400, E401 = err('Invalid request; `code` says why (see the Errors table on the page)'), err('No valid API key')
E403 = err('Not allowed: `not_collection_owner`, `public_needs_review`, `collection_limit_reached` or `member_limit_reached`')
CO_ERRS = {'401': E401, '403': E403, '404': {'$ref': '#/components/responses/NotFound'}}
cp = S['Collection']['properties']
MEMBER_IDS = {'type': 'array', 'items': {'type': 'string'}, 'maxItems': 10000,
              'description': "Up to 10,000 OpenAlex IDs, short (W2755968057) or as URLs, all of the collection's entity_type"}
S['CollectionCreate'] = {'type': 'object', 'description': 'To create a collection send display_name and entity_type; to copy one you can read, send copy_of (display_name optional). The copy is private and yours.', 'properties': {
    'display_name': {**copy.deepcopy(cp['display_name']), 'minLength': 1, 'maxLength': 100},
    'entity_type': copy.deepcopy(cp['entity_type']),
    'description': {**copy.deepcopy(cp['description']), 'maxLength': 500},
    'member_ids': MEMBER_IDS,
    'access': {'type': 'string', 'enum': ['private', 'shared_by_link', 'public'], 'description': '`private` (the default) or `shared_by_link`; only OpenAlex can make one `public` (403 public_needs_review)'},
    'copy_of': {'type': 'string', 'description': 'A collection to copy: its URL or col_… ID'}}}
S['CollectionUpdate'] = {'type': 'object', 'description': "Any of display_name, description, access; fields left out don't change. entity_type is fixed (400 field_not_editable).",
    'properties': {k: copy.deepcopy(S['CollectionCreate']['properties'][k]) for k in ('display_name', 'description', 'access')}}
S['CollectionMemberIds'] = {'type': 'object', 'required': ['member_ids'], 'properties': {'member_ids': MEMBER_IDS}}
S['CollectionMembersAdded'] = {'type': 'object', 'description': 'Members already there are not an error and are counted in already_present', 'properties': {
    'added': {'type': 'integer'}, 'already_present': {'type': 'integer'}, 'member_count': copy.deepcopy(cp['member_count'])}}
S['CollectionMembersRemoved'] = {'type': 'object', 'properties': {'removed': {'type': 'integer'}, 'member_count': copy.deepcopy(cp['member_count'])}}
S['CollectionImportCreate'] = {'type': 'object', 'description': "Exactly one of query, oql, copy_of. The search runs with your key and uses your credits, one request per 200 results.", 'properties': {
    'query': {'type': 'string', 'description': "An api.openalex.org URL listing the collection's entity type"},
    'oql': {'type': 'string', 'description': 'An OQL query'},
    'copy_of': {'type': 'string', 'description': 'Another collection you can read'},
    'exclude_ids': {**MEMBER_IDS, 'description': 'Results to leave out (up to 10,000)'}}}
imp_props = table_schema(co_md, 'The import object:')
if 'error' in imp_props:
    imp_props['error'] = code_message(imp_props['error'].get('description', ''))
if 'status' in imp_props: imp_props['status']['enum'] = ['queued', 'running', 'done', 'failed']
S['CollectionImport'] = {'type': 'object', 'description': "Adding a search's results to a collection, on OpenAlex's servers", 'properties': imp_props}
list_response('CollectionImport', 'CollectionImportsListResponse')
report['new_schemas'] += ['CollectionCreate', 'CollectionUpdate', 'CollectionMemberIds', 'CollectionMembersAdded',
                          'CollectionMembersRemoved', 'CollectionImportCreate', 'CollectionImport', 'CollectionImportsListResponse']
spec['paths']['/collections']['post'] = {'operationId': 'createCollection', 'summary': 'Create or copy a collection', 'tags': ['Collections'],
    'description': 'Create a collection (display_name, entity_type, optional member_ids), or copy one you can read (copy_of). A copy of more than 100,000 members fills in the background as an import.' + CO_DOC + '#create-a-collection',
    'parameters': [KEY_P], 'requestBody': json_body('CollectionCreate'),
    'responses': {**created('201', 'The new collection', 'Collection'), '400': E400, **CO_ERRS}}
spec['paths']['/collections/{id}']['patch'] = {'operationId': 'updateCollection', 'summary': 'Change a collection', 'tags': ['Collections'],
    'description': 'Change display_name, description or access (owner only).' + CO_DOC + '#change-a-collection',
    'parameters': [CO_ID, KEY_P], 'requestBody': json_body('CollectionUpdate'),
    'responses': {**ok('#/components/schemas/Collection'), '400': E400, **CO_ERRS}}
spec['paths']['/collections/{id}']['delete'] = {'operationId': 'deleteCollection', 'summary': 'Delete a collection', 'tags': ['Collections'],
    'description': 'Deletes it and its members (owner only); saved searches that filter by it start returning 404.' + CO_DOC + '#delete-a-collection',
    'parameters': [CO_ID, KEY_P], 'responses': {'204': {'description': 'Deleted'}, **CO_ERRS}}
spec['paths']['/collections/{id}/members']['post'] = {'operationId': 'addCollectionMembers', 'summary': 'Add members to a collection', 'tags': ['Collections'],
    'description': 'Up to 10,000 IDs a request (owner only). If any ID is the wrong type or not an OpenAlex ID, nothing is added.' + CO_DOC + '#add-and-remove-members',
    'parameters': [CO_ID, KEY_P], 'requestBody': json_body('CollectionMemberIds'),
    'responses': {**ok('#/components/schemas/CollectionMembersAdded'), '400': E400, **CO_ERRS}}
spec['paths']['/collections/{id}/members']['delete'] = {'operationId': 'removeCollectionMembers', 'summary': 'Remove members from a collection', 'tags': ['Collections'],
    'description': 'Remove up to 100 members, named in the query string; no request body (owner only).' + CO_DOC + '#add-and-remove-members',
    'parameters': [CO_ID, {'name': 'member_ids', 'in': 'query', 'required': True, 'description': 'Up to 100 member IDs, comma-separated', 'schema': {'type': 'string'}}, KEY_P],
    'responses': {**ok('#/components/schemas/CollectionMembersRemoved'), '400': E400, **CO_ERRS}}
spec['paths']['/collections/{id}/members/{member_id}'] = {'delete': {'operationId': 'removeCollectionMember', 'summary': 'Remove one member from a collection', 'tags': ['Collections'],
    'description': 'Owner only. 404 with code member_not_found if it was not a member.' + CO_DOC + '#add-and-remove-members',
    'parameters': [CO_ID, {'name': 'member_id', 'in': 'path', 'required': True, 'description': 'The member ID as stored, e.g. W2755968057 or doi:10.7717/peerj.4375 (percent-encoded)', 'schema': {'type': 'string'}}, KEY_P],
    'responses': {'204': {'description': 'Removed'}, **CO_ERRS}}}
spec['paths']['/collections/{id}/imports'] = {
    'post': {'operationId': 'createCollectionImport', 'summary': "Add a search's results to a collection", 'tags': ['Collections'],
             'description': 'Runs on our servers; poll the Location header. One import at a time per collection, three per account (409).' + CO_DOC + '#add-a-searchs-results',
             'parameters': [CO_ID, KEY_P], 'requestBody': json_body('CollectionImportCreate'),
             'responses': {**created('202', 'The import, queued', 'CollectionImport'), '400': E400, **CO_ERRS,
                           '409': err('import_in_progress or too_many_imports')}},
    'get': {'operationId': 'listCollectionImports', 'summary': "List a collection's imports", 'tags': ['Collections'],
            'description': 'The latest imports and their progress (owner only).' + CO_DOC + '#add-a-searchs-results',
            'parameters': [CO_ID, {'$ref': '#/components/parameters/per_page'}, {'$ref': '#/components/parameters/page'}, KEY_P],
            'responses': {**ok('#/components/schemas/CollectionImportsListResponse'), **CO_ERRS}}}
spec['paths']['/collections/{id}/imports/{import_id}'] = {'get': {'operationId': 'getCollectionImport', 'summary': 'Get one import', 'tags': ['Collections'],
    'description': 'Its status and progress (owner only). 404 with code import_not_found if there is no such import on this collection.' + CO_DOC + '#add-a-searchs-results',
    'parameters': [CO_ID, {'name': 'import_id', 'in': 'path', 'required': True, 'description': 'Import id, e.g. imp_3kQ9sXv2Lm', 'schema': {'type': 'string'}}, KEY_P],
    'responses': {**ok('#/components/schemas/CollectionImport'), **CO_ERRS}}}
report['new_paths'] += ['/collections/{id}/members/{member_id}', '/collections/{id}/imports', '/collections/{id}/imports/{import_id}']

# /text: tag text with topics and keywords
tx = get('/text?title=type%201%20diabetes%20research%20for%20children')
tk = get('/text/keywords?title=type%201%20diabetes%20research%20for%20children')
def text_schema(o):
    props = {}
    for k, v in o.items():
        if k == 'topics': props[k] = {'type': 'array', 'items': {'$ref': '#/components/schemas/WorkTopic'}}
        elif k == 'primary_topic': props[k] = {'oneOf': [{'$ref': '#/components/schemas/WorkTopic'}, {'type': 'null'}]}
        elif k == 'keywords': props[k] = {'type': 'array', 'items': {'$ref': '#/components/schemas/WorkKeyword'}}
        else: props[k] = infer([v]) or {}
    return {'type': 'object', 'properties': props}
S['TextAboutnessResponse'] = text_schema(tx); S['TextAboutnessResponse']['description'] = 'Topics and keywords for your text'
S['TextKeywordsResponse'] = text_schema(tk); S['TextKeywordsResponse']['description'] = 'Keywords for your text'
report['new_schemas'] += ['TextAboutnessResponse', 'TextKeywordsResponse']
tp = get('/text/topics?title=type%201%20diabetes%20research%20for%20children')
S['TextTopicsResponse'] = text_schema(tp); S['TextTopicsResponse']['description'] = 'Topics for your text'
report['new_schemas'] += ['TextTopicsResponse']
TEXT_Q = [{'name': 'title', 'in': 'query', 'required': True, 'description': 'Title of the text to tag (title and abstract together: at least 20 characters)', 'schema': {'type': 'string'}},
          {'name': 'abstract', 'in': 'query', 'description': 'Abstract of the text to tag (optional; gives the classifier much more to work with)', 'schema': {'type': 'string'}},
          {'name': 'version', 'in': 'query', 'description': '`1` for the previous topic classifier (/text and /text/topics only)', 'schema': {'type': 'string', 'enum': ['1']}},
          {'$ref': '#/components/parameters/api_key'}]
TEXT_BODY = {'required': True, 'content': {'application/json': {'schema': {'type': 'object', 'required': ['title'],
             'properties': {'title': {'type': 'string'}, 'abstract': {'type': 'string'}}}}}}
for path, op, summ, desc, sch in [
        ('/text', 'tagText', 'Tag text with topics and keywords', 'Both topics (with primary_topic) and keywords in one request.', 'TextAboutnessResponse'),
        ('/text/topics', 'tagTextTopics', 'Tag text with topics', "Topics for your text, with primary_topic and each topic's subfield, field and domain.", 'TextTopicsResponse'),
        ('/text/keywords', 'tagTextKeywords', 'Tag text with keywords', 'Keywords for your text.', 'TextKeywordsResponse')]:
    resp = {'200': {'description': 'Successful response', 'content': {'application/json': {'schema': {'$ref': f'#/components/schemas/{sch}'}}}},
            '400': {'$ref': '#/components/responses/BadRequest'}, '429': {'$ref': '#/components/responses/RateLimited'}}
    full = desc + ' Send a title and optional abstract, as GET query parameters or as a POST JSON body. See https://help.openalex.org/api/tag-aboutness/'
    spec['paths'][path] = {
        'get': {'operationId': op, 'summary': summ, 'description': full, 'tags': ['Aboutness'], 'parameters': TEXT_Q, 'responses': resp},
        'post': {'operationId': op + 'Post', 'summary': summ + ' (POST)', 'description': full, 'tags': ['Aboutness'],
                 'parameters': [{'$ref': '#/components/parameters/api_key'}], 'requestBody': TEXT_BODY, 'responses': resp}}
    if path != '/text/topics': report['new_paths'].append(path)
S.pop('TextClassificationResponse', None); report['removed_schemas'] = ['TextClassificationResponse']
add_tag('Aboutness', 'Tag your own text with OpenAlex topics and keywords (/text)')

conform_component('Meta', METAS)
report['conformed'] = CONFORMED
add_tag('Rate Limits', "Your key's daily budget, usage and per-second limits (/rate-limit)")
# retired endpoints: /changefiles answers 410 "Endpoint retired" since August 2026
for p in list(spec['paths']):
    if p.startswith('/changefiles'):
        del spec['paths'][p]; report['removed_paths'].append(p)

S.pop(None, None)
for k in [k for k, v in S.items() if v is None]: del S[k]
json.dump(spec, open(OUT, 'w'), indent=2, ensure_ascii=False)
open(OUT, 'a').write('\n')
json.dump(report, open(REPORT, 'w'), indent=1)
print('done', file=sys.stderr)
