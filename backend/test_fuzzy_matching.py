#!/usr/bin/env python3
"""
Test fuzzy matching untuk deteksi typo pada table names
"""
from difflib import get_close_matches

# Simulasi table names dari Redis
table_names = [
    "users",
    "products", 
    "orders",
    "categories",
    "DR_DIVISI",
    "dr_jabatan"
]

test_cases = [
    ("isers", "users"),           # 1 typo di awal
    ("usres", "users"),           # 2 huruf swapped
    ("useers", "users"),          # 1 huruf tambah
    ("prdcts", "products"),       # 2 huruf hilang
    ("catgories", "categories"),  # 1 huruf hilang
    ("divsi", "DR_DIVISI"),       # 1 huruf hilang
    ("dr_divis", "DR_DIVISI"),    # 1 huruf hilang
    ("ordrs", "orders"),          # 1 huruf hilang
]

print("=" * 60)
print("FUZZY MATCHING TEST - Deteksi Typo Table Names")
print("=" * 60)

for typo_input, expected_table in test_cases:
    # Simulate fuzzy matching dengan cutoff 0.6 (60%)
    matches = get_close_matches(typo_input.lower(), [t.lower() for t in table_names], n=1, cutoff=0.6)
    
    if matches:
        # Find original case table name
        matched_table = None
        for table in table_names:
            if table.lower() == matches[0]:
                matched_table = table
                break
        
        status = "✓ COCOK" if matched_table.lower() == expected_table.lower() else "✓ TERDETEKSI (berbeda)"
        print(f"\n📝 Input: '{typo_input}'")
        print(f"   Expected: '{expected_table}'")
        print(f"   Matched:  '{matched_table}' {status}")
    else:
        print(f"\n📝 Input: '{typo_input}'")
        print(f"   Expected: '{expected_table}'")
        print(f"   ✗ TIDAK TERDETEKSI")

print("\n" + "=" * 60)
print("TESTING DENGAN LLM + LANGCHAIN")
print("=" * 60)

print("""
Selain fuzzy matching, ada 2 level deteksi:

1. **Regex Patterns** (Cepat, tidak perlu LLM)
   - Mencocokkan kata kunci yang ditulis user
   - Contoh: "tampilkan data dari users" -> cocok dengan "users"

2. **LLM/LangChain** (Akurat, lebih pintar dengan konteks)
   - Diaktifkan jika LLM_ENABLED=true
   - Memahami konteks dan parafrase
   - Contoh: "tampilkan isers" -> LLM paham maksudnya "users"

3. **Fuzzy Matching** (Fallback terakhir)
   - Jika regex dan LLM gagal
   - Cutoff 0.6 = bisa tangkap typo dengan akurasi ~60%+
""")

# Test similarity score
print("\n" + "=" * 60)
print("DETAIL SIMILARITY SCORE")
print("=" * 60)

def similarity_ratio(a: str, b: str) -> float:
    """Hitung similarity ratio antara 2 string"""
    from difflib import SequenceMatcher
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

for typo_input, expected_table in test_cases:
    score = similarity_ratio(typo_input, expected_table)
    percentage = score * 100
    status = "✓ PASS (> 60%)" if score >= 0.6 else "✗ FAIL (< 60%)"
    print(f"'{typo_input}' vs '{expected_table}': {percentage:.1f}% {status}")
