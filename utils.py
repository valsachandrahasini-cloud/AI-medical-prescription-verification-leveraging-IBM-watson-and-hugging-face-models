from typing import List
import ast


def analyze_interactions(drugs: List[dict], db):
    """
    Analyze drug-drug interactions using the provided database object.
    Each drug is compared with every other to detect known interactions.
    """
    warnings = []
    names = [d['name'] for d in drugs]

    for i, a in enumerate(names):
        inters = db.get_interactions(a) or []
        for b in names[i + 1:]:
            if b in inters or a in (db.get_interactions(b) or []):
                warnings.append({
                    'pair': (a, b),
                    'message': f'Interaction reported between {a} and {b}'
                })

    return warnings


def dosage_for_age(drug_entry: dict, age: int, info: dict):
    """
    Check whether a given drug's dosage is appropriate for the patient's age.
    Expects `info['age_adjustments']` to be a stringified dict (from CSV).
    """
    if not info:
        return {'drug': drug_entry['name'], 'status': 'unknown drug'}

    # Safely parse age adjustment info
    try:
        age_adj = ast.literal_eval(info.get('age_adjustments') or '{}')
    except Exception:
        age_adj = {}

    if age is None:
        return {'drug': drug_entry['name'], 'status': 'age unknown'}

    # Naive matching for age range (e.g., '0-12', '13-99')
    for k, v in age_adj.items():
        try:
            lo, hi = [int(x) for x in str(k).split('-')]
            if lo <= age <= hi:
                return {
                    'drug': drug_entry['name'],
                    'recommended': v,
                    'provided': drug_entry.get('dose')
                }
        except Exception:
            continue

    # Fallback: return common dosage if no age-specific info found
    return {
        'drug': drug_entry['name'],
        'recommended': info.get('common_dosage_mg'),
        'provided': drug_entry.get('dose')
    }


def recommend_alternatives(drugs: List[dict], db):
    """
    Suggest safer or similar alternatives for each prescribed drug
    using the database lookup.
    """
    out = []
    for d in drugs:
        alts = db.find_alternatives(d['name'])
        if alts:
            out.append({
                'drug': d['name'],
                'alternatives': alts
            })
    return out
