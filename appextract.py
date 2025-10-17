import os
import re
import json
from typing import List
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
HF_API_TOKEN = os.getenv('HF_API_TOKEN')
MODEL_NAME = os.getenv('HF_MODEL_NAME', 'ibm/granite-3.3-2b-instruct')
USE_HF_API = os.getenv('USE_HF_API', 'true').lower() == 'true'

# Simple regex fallback parser
_prescription_line = re.compile(
    r'(?P<drug>[A-Za-z\- ]+)\s*(?P<dose>\d+\s*(?:mg|g|mcg|µg)?)?\s*(?P<freq>once daily|bd|tds|q\d+h|daily|weekly|at night|as required)?',
    re.I
)

# Load model or fallback
nlp_pipe = None
if not USE_HF_API:
    try:
        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
        nlp_pipe = pipeline('text2text-generation', model=model, tokenizer=tokenizer)
    except Exception as e:
        print(f"[Warning] Failed to load local model {MODEL_NAME}: {e}")
        nlp_pipe = None


def _regex_extract(text: str) -> List[dict]:
    """Fallback regex-based extractor for drug names, doses, and frequencies."""
    drugs = []
    for m in _prescription_line.finditer(text):
        name = (m.group('drug') or '').strip()
        if not name:
            continue
        drugs.append({
            'name': name,
            'dose': (m.group('dose') or '').strip(),
            'frequency': (m.group('freq') or '').strip()
        })
    return drugs


def extract_prescription_structured(text: str) -> dict:
    """Extract structured drug data using NLP model or regex fallback."""
    # Prefer model-based structured extraction when available
    if nlp_pipe:
        prompt = (
            "Extract a JSON list of drugs from the following prescription. "
            "For each drug, return name, dose, and frequency.\n\n"
            f"Prescription:\n{text}\n\nOutput JSON:"
        )
        try:
            out = nlp_pipe(prompt, max_length=512)[0]['generated_text']
            parsed = json.loads(out)
            return {'drugs': parsed}
        except Exception as e:
            print(f"[Warning] Model-based extraction failed: {e}")

    # Fallback to regex
    return {'drugs': _regex_extract(text)}
