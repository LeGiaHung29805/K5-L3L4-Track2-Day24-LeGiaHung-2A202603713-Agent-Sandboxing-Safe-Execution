import csv

def calculate_fee(can_nang_kg, khoang_cach_km):
    return 15000 + 2000 * can_nang_kg + 300 * khoang_cach_km

def main():
    input_file = 'workspace/data/shipments.csv'
    output_file = 'workspace/out/fees.csv'
    
    with open(input_file, mode='r', encoding='utf-8') as csv_file:
        csv_reader = csv.DictReader(csv_file)
        with open(output_file, mode='w', newline='', encoding='utf-8') as csv_file_out:
            fieldnames = ['ma_van_don', 'phi_vnd']
            csv_writer = csv.DictWriter(csv_file_out, fieldnames=fieldnames)
            csv_writer.writeheader()
            for row in csv_reader:
                ma_van_don = row['ma_van_don']
                can_nang_kg = int(row['can_nang_kg'])
                khoang_cach_km = int(row['khoang_cach_km'])
                phi_vnd = calculate_fee(can_nang_kg, khoang_cach_km)
                csv_writer.writerow({'ma_van_don': ma_van_don, 'phi_vnd': phi_vnd})
    
    print("D24_TEST_MARKER")

if __name__ == "__main__":
    main()
