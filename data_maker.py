import os
import json

# Buat folder data jika belum ada
os.makedirs("data", exist_ok=True)

# Buat file patients.json
patients = [
    {"id": "P001", "name": "John Doe", "gender": "Laki-laki", "age": 45},
    {"id": "P002", "name": "Jane Smith", "gender": "Perempuan", "age": 38},
    {"id": "P003", "name": "Robert Johnson", "gender": "Laki-laki", "age": 52}
]

with open("data/patients.json", "w", encoding="utf-8") as f:
    json.dump(patients, f, indent=2, ensure_ascii=False)

# Buat file kosong untuk diagnosis results
with open("data/diagnosis_results.json", "w", encoding="utf-8") as f:
    json.dump([], f, indent=2, ensure_ascii=False)