from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.drug_db import DrugDatabase
from app.nlp_extract import extract_prescription_structured
from app.utils import analyze_interactions, recommend_alternatives, dosage_for_age
import os

app = FastAPI(title="AI Prescription Verifier")

# Load the drug database
DB = DrugDatabase('data/drug_database.csv')


class PrescriptionIn(BaseModel):
    text: str
    patient_age: int | None = None


class PrescriptionOut(BaseModel):
    drugs: list
    interactions: list
    dosage_checks: list
    alternatives: list


@app.post('/analyze', response_model=PrescriptionOut)
async def analyze(prescription: PrescriptionIn):
    # Extract structured data from the prescription text
    structured = extract_prescription_structured(prescription.text)
    
    # If no drugs were extracted, raise an error
    if not structured['drugs']:
        raise HTTPException(status_code=400, detail='No drugs extracted')

    # Analyze drug interactions
    drugs = structured['drugs']
    interactions = analyze_interactions(drugs, DB)

    # Check dosages for each drug based on age
    dosage = []
    for d in drugs:
        info = DB.lookup(d['name'])
        dosage.append(dosage_for_age(d, prescription.patient_age, info))

    # Recommend safer or alternative medications
    alternatives = recommend_alternatives(drugs, DB)

    return {
        'drugs': drugs,
        'interactions': interactions,
        'dosage_checks': dosage,
        'alternatives': alternatives
    }
