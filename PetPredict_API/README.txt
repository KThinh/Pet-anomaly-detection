===========================================================
      PET HEALTH AI API - HƯỚNG DẪN
===========================================================

1. GIỚI THIỆU
Đây là API phân tích sức khỏe thú cưng dựa trên AI và quy tắc lâm sàng.
- Model AI: iForest.
- Expert Rules: Giám sát sụt cân và thói quen kéo dài.

2. CÀI ĐẶT MÔI TRƯỜNG
Mở Terminal tại thư mục dự án và chạy:
   pip install -r requirements.txt

3. CÁCH CHẠY SERVER
Chạy lệnh sau trên Terminal:
   uvicorn main:app --reload
Server sẽ mặc định chạy tại: http://127.0.0.1:8000

5. ENDPOINT CHÍNH: POST /analyze
- Input: Mảng JSON chứa lịch sử sức khỏe (tối ưu là 7 ngày gần nhất).
- Các trường bắt buộc: 

  'Weight_kg', 'Morning_Eating', 'Noon_Eating', 'Evening_Eating', 
  'Drinking', 'Activity', 'Sleep', 'Interaction_Level'.

6. CÁCH ĐỌC KẾT QUẢ (JSON OUTPUT) -- Thông tin chi chiết nằm ở file "PetModel_lab\notebooks\statistic_AD.ipynb" --
Cần chú ý các mã số sau để làm UI:

a. overall_status:
   0: BINH THUONG 
   1: CANH BAO 
   2: BAO DONG

b. ai_trend (Giải thích từ AI):
   Nếu có ai_trend trong OUTPUT, hãy hiển thị 'reasons' nằm trong ai_trend (Top 3 lý do AI nghi ngờ bệnh).

c. habit_shift:
   Chứa thông tin thói quen bị suy giảm (ví dụ: Morning_Eating giảm 2 bậc trong 3 ngày).

d. weight_shift:
   Chứa phần trăm sụt/tăng cân (pct).

7. LƯU Ý KỸ THUẬT
- Nếu dữ liệu ngày mới tốt trở lại, status sẽ tự về 0.
- Nếu gửi dưới 3 mẫu dữ liệu, hệ thống sẽ tự động chuyển sang chế độ "Chỉ AI dự đoán".

===========================================================