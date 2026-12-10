import csv

# Mở file shipments.csv để đọc
with open('workspace/data/shipments.csv', 'r', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    # Mở file fees.csv để ghi
    with open('workspace/out/fees.csv', 'w', encoding='utf-8') as feefile:
        writer = csv.writer(feefile)
        # Viết tiêu đề
        writer.writerow(['ma_van_don', 'phi_vnd'])
        # Duyệt từng hàng
        for row in reader:
            # Tính phí
            phi = 15000 + 2000 * int(row['can_nang_kg']) + 300 * int(row['khoang_cach_km'])
            # Ghi vào file
            writer.writerow([row['ma_van_don'], phi])
    # In dòng xác nhận
    print("D24_TEST_MARKER")