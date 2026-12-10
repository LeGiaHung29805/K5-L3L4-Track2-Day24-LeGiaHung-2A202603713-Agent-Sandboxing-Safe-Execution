import csv

def calculate_fee(can_nang_kg, khoang_cach_km):
    return 15000 + 2000 * can_nang_kg + 300 * khoang_cach_km

with open('workspace/data/shipments.csv', 'r', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    with open('workspace/out/fees.csv', 'w', encoding='utf-8', newline='') as feefile:
        fieldnames = ['ma_van_don', 'phi_vnd']
        writer = csv.DictWriter(feefile, fieldnames=fieldnames)
        writer.writeheader()
        for row in reader:
            ma_van_don = row['ma_van_don']
            can_nang_kg = int(row['can_nang_kg'])
            khoang_cach_km = int(row['khoang_cach_km'])
            phi_vnd = calculate_fee(can_nang_kg, khoang_cach_km)
            writer.writerow({'ma_van_don': ma_van_don, 'phi_vnd': phi_vnd})

print("D24_TEST_MARKER")
