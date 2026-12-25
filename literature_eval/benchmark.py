"""Tiny, reproducible wind-literature extraction benchmark. No live calls by default."""
import argparse
import csv
import hashlib
import json
import math
import os
import re
import time
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UNITS = {"MW": ("power", 1000), "kW": ("power", 1), "m": ("length", 1),
         "km": ("length", 1000), "m/s": ("speed", 1), "km/h": ("speed", 1/3.6),
         "rpm": ("rotation", 1), "%": ("percentage", 1), "MWh/year": ("annual_energy", 1)}
LABELS = {p: p.replace('_', ' ') for p in ["rated_power", "rotor_diameter", "hub_height",
          "rated_wind_speed", "rated_rotor_speed", "maximum_rotor_speed", "rated_electrical_power",
          "rated_aerodynamic_power", "capacity_factor", "annual_energy_production"]}
LABELS.update(cut_in_wind_speed="cut-in wind speed", cut_out_wind_speed="cut-out wind speed")
FIELDS = ('status', 'entity', 'parameter', 'value', 'unit', 'chunk_id', 'evidence')


def load(name):
    return json.loads((ROOT / 'data' / f'{name}.json').read_text())


def input_for(case):
    return {k: case[k] for k in ('id', 'question', 'entity', 'parameter', 'requested_unit')}


def convert(value, source, target):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError('Non-finite or non-numeric quantity')
    if source not in UNITS or target not in UNITS or UNITS[source][0] != UNITS[target][0]:
        raise ValueError('Incompatible units')
    return value * UNITS[source][1] / UNITS[target][1]


def abstain(q):
    return dict(status='not_reported', entity=q['entity'], parameter=q['parameter'],
                value=None, unit=None, chunk_id=None, evidence=None)


def baseline(q, chunks):
    """Domain dictionary + regular expressions; no access to reference labels."""
    label = re.escape(LABELS[q['parameter']])
    units = '|'.join(re.escape(u) for u in sorted(UNITS, key=len, reverse=True))
    pattern = rf'\b{label}\s+(?:is\s+|of\s+)?(\d+(?:\.\d+)?)\s+({units})(?![\w/])'
    for c in chunks:
        if c['entity'] != q['entity']:
            continue
        match = re.search(pattern, c['text'], flags=re.I)
        if match:
            try:
                value = convert(float(match.group(1)), match.group(2), q['requested_unit'])
            except ValueError:
                continue
            return dict(status='reported', entity=q['entity'], parameter=q['parameter'],
                        value=value, unit=q['requested_unit'], chunk_id=c['id'], evidence=match.group(0))
    return abstain(q)


def tokens(text):
    return set(re.findall(r'[a-z0-9.]+', text.lower()))


def retrieve(q, chunks, top_k):
    """Simple lexical retrieval using inverse document frequency and entity match."""
    query = tokens(q['question'] + ' ' + LABELS[q['parameter']])
    documents = [tokens(c['text']) for c in chunks]
    df = Counter(t for doc in documents for t in doc)
    def score(i):
        overlap = sum(math.log(1 + len(chunks) / df[t]) for t in query & documents[i])
        return overlap + (3 if chunks[i]['entity'] == q['entity'] else 0)
    return [chunks[i] for i in sorted(range(len(chunks)), key=lambda i: (-score(i), chunks[i]['id']))[:top_k]]


def mistral(q, chunks, model, key):
    system = ('Extract only facts supported by the supplied context. Do not use prior knowledge. '
              'Return a JSON object with exactly these fields: status (reported or not_reported), '
              'entity, parameter, value (number or null), unit, chunk_id, evidence. '
              'Copy the requested entity and parameter identifiers. Use the requested unit, '
              'converting only compatible units. If not stated for that exact entity and variable, '
              'return not_reported with null value, unit, chunk_id and evidence. For reported values '
              'copy the exact shortest supporting text span from ONE supplied chunk; the text must '
              'include the quantity name, original value and unit. Never fabricate evidence. '
              'Context consists of paraphrased report facts, not direct document quotations.')
    user = json.dumps({'task': q, 'context': [{'id': c['id'], 'text': c['text']} for c in chunks]})
    body = json.dumps({'model': model, 'temperature': 0, 'max_tokens': 350,
                       'response_format': {'type': 'json_object'}, 'messages': [
                           {'role': 'system', 'content': system}, {'role': 'user', 'content': user}]})
    req = urllib.request.Request('https://api.mistral.ai/v1/chat/completions', data=body.encode(),
                                 headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as response:
        payload = json.load(response)
    answer = json.loads(payload['choices'][0]['message']['content'])
    if not isinstance(answer, dict) or set(answer) != set(FIELDS):
        raise ValueError('Unexpected response schema')
    return answer, payload.get('model', model)


def evaluate(case, answer, context):
    """Score explicit evidence and exact physical quantities; do not judge semantic entailment."""
    answer = answer if isinstance(answer, dict) else {}
    entity_ok = answer.get('entity') == case['entity']
    parameter_ok = answer.get('parameter') == case['parameter']
    status_ok = answer.get('status') == case['expected_status']
    contexts = {c['id']: c for c in context}
    reported = case['expected_status'] == 'reported'
    retrieval_hit = case['evidence_chunk'] in contexts if reported else None
    if reported:
        try:
            numeric = math.isclose(convert(answer.get('value'), answer.get('unit'), case['requested_unit']),
                                   case['expected_value'], rel_tol=1e-6, abs_tol=1e-9)
            unit_compatible = True
        except (ValueError, TypeError, OverflowError):
            numeric = False
            unit_compatible = False
        unit_ok = answer.get('unit') == case['requested_unit']
        chunk_id = answer.get('chunk_id')
        chunk = contexts.get(chunk_id) if isinstance(chunk_id, str) else None
        quote = answer.get('evidence')
        evidence_ok = bool(chunk and chunk['id'] == case['evidence_chunk'] and isinstance(quote, str)
                           and quote and quote in chunk['text'] and case['evidence_hint'] in quote)
        checks = dict(entity=entity_ok, parameter=parameter_ok, status=status_ok, numeric=numeric,
                      compatible_unit=unit_compatible, requested_unit=unit_ok, evidence=evidence_ok)
    else:
        null_ok = all(k in answer and answer[k] is None for k in ('value', 'unit', 'chunk_id', 'evidence'))
        checks = dict(entity=entity_ok, parameter=parameter_ok, status=status_ok, clean_abstention=null_ok)
    errors = [k for k, v in checks.items() if not v]
    return {**checks, 'retrieval_hit': retrieval_hit, 'strict_pass': not errors, 'errors': ';'.join(errors)}


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def run(method, model, top_k):
    chunks, cases = load('corpus'), load('benchmark')
    if method == 'retrieval':
        positives = [q for q in cases if q['expected_status'] == 'reported']
        misses = [q['id'] for q in positives if q['evidence_chunk'] not in
                  [c['id'] for c in retrieve(input_for(q), chunks, top_k)]]
        summary = dict(method='lexical retrieval only; no LLM', top_k=top_k,
                       hits=len(positives)-len(misses), n=len(positives), misses=misses,
                       corpus_sha256=digest(ROOT/'data/corpus.json'),
                       benchmark_sha256=digest(ROOT/'data/benchmark.json'),
                       harness_sha256=digest(Path(__file__)), annotation_status='draft_needs_human_review')
        out = ROOT/'results'; out.mkdir(exist_ok=True)
        (out/'retrieval_check.json').write_text(json.dumps(summary, indent=2)+'\n')
        print(json.dumps(summary, indent=2)); return
    key = os.environ.get('MISTRAL_API_KEY')
    if method != 'baseline' and not key:
        raise SystemExit('Set MISTRAL_API_KEY locally before running a live LLM experiment.')
    start = time.perf_counter()
    rows, models = [], set()
    for case in cases:
        q = input_for(case)
        context = retrieve(q, chunks, top_k) if method == 'rag' else chunks
        api_error = ''
        try:
            if method == 'baseline':
                answer = baseline(q, context)
            else:
                answer, actual_model = mistral(q, context, model, key)
                models.add(actual_model)
        except Exception as exc:
            # Never mistake infrastructure errors for abstention; don't print secrets or response bodies.
            answer = {}
            api_error = type(exc).__name__
        score = evaluate(case, answer, context)
        if api_error:
            score['strict_pass'] = False
            score['errors'] = 'execution_error;' + score['errors']
        row = dict(id=case['id'], category=case['category'], review_status=case['review_status'], question=case['question'],
                   expected_status=case['expected_status'], expected_value=case['expected_value'], expected_unit=case['requested_unit'],
                   expected_chunk=case['evidence_chunk'], context_ids=';'.join(c['id'] for c in context), api_error=api_error)
        row.update({'predicted_' + k: answer.get(k) for k in FIELDS})
        pred_id = answer.get('chunk_id')
        source = next((c for c in context if c['id'] == pred_id), {})
        row.update(source_url=source.get('url'), source_locator=source.get('locator'))
        row.update(score)
        rows.append(row)
        if method != 'baseline':
            print(case['id'], 'PASS' if score['strict_pass'] else 'FAIL', flush=True)
    metrics = {}
    for metric in ('entity', 'parameter', 'status', 'numeric', 'compatible_unit', 'requested_unit',
                   'evidence', 'clean_abstention', 'retrieval_hit', 'strict_pass'):
        applicable = [r[metric] for r in rows if r.get(metric) is not None]
        metrics[metric] = {'passed': sum(applicable), 'n': len(applicable), 'rate': sum(applicable)/len(applicable) if applicable else None}
    summary = dict(method=method, model_requested=model if method != 'baseline' else None, models_returned=sorted(models),
                   top_k=top_k if method == 'rag' else None, n=len(rows), runtime_seconds=round(time.perf_counter()-start, 4),
                   corpus_sha256=digest(ROOT/'data/corpus.json'), benchmark_sha256=digest(ROOT/'data/benchmark.json'),
                   harness_sha256=digest(Path(__file__)), metrics=metrics, execution_errors=sum(bool(r['api_error']) for r in rows),
                   annotation_status='draft_needs_human_review', error_counts=dict(Counter(e for r in rows for e in r['errors'].split(';') if e)))
    out = ROOT/'results'
    out.mkdir(exist_ok=True)
    with (out / f'{method}_cases.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader(); writer.writerows(rows)
    (out / f'{method}_summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--method', choices=['baseline','retrieval','direct','rag'], default='baseline')
    parser.add_argument('--model', default='mistral-small-latest')
    parser.add_argument('--top-k', type=int, default=2)
    args = parser.parse_args()
    if args.top_k < 1:
        parser.error('--top-k must be positive')
    run(args.method, args.model, args.top_k)
