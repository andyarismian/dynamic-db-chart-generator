#!/usr/bin/env python3
"""
Test Chart Generator - Pie Chart Label Fix
"""
import sys
sys.path.append('e:/Belajar/vue_python_dynamis_db_to_chart/backend')

from app.services.chart_generator import ChartGenerator

# Initialize chart generator
chart_gen = ChartGenerator()

print("=" * 70)
print("TEST: Pie Chart Label Detection")
print("=" * 70)

# Test Case 1: Normal order (role, count)
print("\n📊 Test Case 1: Normal Order (text first, number second)")
print("-" * 70)
data1 = [
    {"role": "admin", "count": 5},
    {"role": "user", "count": 10},
    {"role": "manager", "count": 3}
]
result1 = chart_gen.format_for_chart(data1, "chart", "pie")
print(f"Input: {data1}")
print(f"Labels: {result1['labels']}")
print(f"Values: {result1['datasets'][0]['data']}")
print(f"Dataset Label: {result1['datasets'][0]['label']}")
assert result1['labels'] == ['admin', 'user', 'manager'], "❌ FAILED: Labels incorrect"
assert result1['datasets'][0]['data'] == [5, 10, 3], "❌ FAILED: Values incorrect"
print("✅ PASSED: Labels correctly use role names")

# Test Case 2: Reversed order (count, role) - should auto-swap
print("\n📊 Test Case 2: Reversed Order (number first, text second)")
print("-" * 70)
data2 = [
    {"count": 5, "role": "admin"},
    {"count": 10, "role": "user"},
    {"count": 3, "role": "manager"}
]
result2 = chart_gen.format_for_chart(data2, "chart", "pie")
print(f"Input: {data2}")
print(f"Labels: {result2['labels']}")
print(f"Values: {result2['datasets'][0]['data']}")
print(f"Dataset Label: {result2['datasets'][0]['label']}")
assert result2['labels'] == ['admin', 'user', 'manager'], "❌ FAILED: Auto-swap didn't work"
assert result2['datasets'][0]['data'] == [5, 10, 3], "❌ FAILED: Values incorrect after swap"
print("✅ PASSED: Auto-swapped to use role as labels")

# Test Case 3: Status field
print("\n📊 Test Case 3: Status Field")
print("-" * 70)
data3 = [
    {"status": "active", "total": 25},
    {"status": "inactive", "total": 8},
    {"status": "pending", "total": 12}
]
result3 = chart_gen.format_for_chart(data3, "chart", "doughnut")
print(f"Input: {data3}")
print(f"Labels: {result3['labels']}")
print(f"Values: {result3['datasets'][0]['data']}")
print(f"Chart Type: {result3['type']}")
assert result3['labels'] == ['active', 'inactive', 'pending'], "❌ FAILED: Status labels incorrect"
assert result3['type'] == 'doughnut', "❌ FAILED: Chart type not respected"
print("✅ PASSED: Status field used correctly as labels")

# Test Case 4: Category with numeric-looking but text data
print("\n📊 Test Case 4: Mixed Data Types")
print("-" * 70)
data4 = [
    {"category": "Type-1", "amount": 100},
    {"category": "Type-2", "amount": 200},
    {"category": "Type-3", "amount": 150}
]
result4 = chart_gen.format_for_chart(data4, "chart", "bar")
print(f"Input: {data4}")
print(f"Labels: {result4['labels']}")
print(f"Values: {result4['datasets'][0]['data']}")
assert result4['labels'] == ['Type-1', 'Type-2', 'Type-3'], "❌ FAILED: Category labels incorrect"
print("✅ PASSED: Category with hyphenated text works correctly")

print("\n" + "=" * 70)
print("🎉 ALL TESTS PASSED!")
print("=" * 70)
print("\n✅ Fix verified: Legend will now show correct field values (role, status, category)")
print("✅ No more ID showing in pie chart legends!")
