# Simple script to create a starter CSV if none present
import pandas as pd


data = [
{'drug_name': 'Aspirin', 'rxnorm_id': '12345', 'common_dosage_mg': '75-325', 'age_adjustments': "{'0-1': 10, '1-12': 50, '13-99': 75}", 'interactions': 'Warfarin;Ibuprofen', 'alternatives': 'Paracetamol', 'notes': ''},
{'drug_name': 'Warfarin', 'rxnorm_id': '67890', 'common_dosage_mg': '2-5', 'age_adjustments': "{'13-99': '2-5'}", 'interactions': 'Aspirin', 'alternatives': 'Apixaban', 'notes': ''},
]


pd.DataFrame(data).to_csv('data/drug_database.csv', index=False)
print('wrote data/drug_database.csv')