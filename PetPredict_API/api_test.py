import requests
import json

# Địa chỉ API
URL = "http://127.0.0.1:8000/analyze"

# Dữ liệu giả lập .json 7 ngày
payload = {
    "history": [
        {'date': 'Day 1', 'Weight_kg': 10.0, 'Morning_Eating': 2, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1,
         'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2},
        {'date': 'Day 2', 'Weight_kg': 10.0, 'Morning_Eating': 2, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1,
         'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2},
        {'date': 'Day 3', 'Weight_kg': 10.0, 'Morning_Eating': 2, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1,
         'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2},
        {'date': 'Day 4', 'Weight_kg': 10.0, 'Morning_Eating': 2, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1,
         'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2},
        {'date': 'Day 5', 'Weight_kg': 10.2, 'Morning_Eating': 0, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1,
         'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2},
        {'date': 'Day 6', 'Weight_kg': 10.2, 'Morning_Eating': 0, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1,
         'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2},
        {'date': 'Day 7', 'Weight_kg': 10.3, 'Morning_Eating': 0, 'Noon_Eating': 2, 'Evening_Eating': 2, 'Drinking': 1,
         'Activity': 2, 'Sleep': 1, 'Interaction_Level': 2}
    ]
}

print("Đang gửi dữ liệu tới API...")

try:
    response = requests.post(URL, json=payload)

    if response.status_code == 200:
        print("Kết quả phân tích từ Server:")
        print(json.dumps(response.json(), indent=4))
    else:
        print(f"Lỗi Server: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"Không thể kết nối tới API: {e}")

'''
{
    "overall_status": 2,                  // → RED ALERT – mức cao nhất
    "ai_trend": [],                       // Không có persistent anomaly theo Isolation Forest trong sliding window
    "habit_shift": [
        {
            "level": 1,                   // YELLOW ALERT cho habit shift
            "feature": "Morning_Eating",
            "diff": 2,                    // Từ 2 (Normal) → 0 (Skip) → delta = 2
            "days": 3                     // Đủ ≥3 ngày liên tiếp → kích hoạt level 1
        }
    ],
    "weight_shift": [
        {
            "level": 2,                   // RED ALERT cho weight
            "pct": -10.53                 // Giảm >10% → kích hoạt RED theo ngưỡng clinical
        }
    ]
}


{
    "overall_status": 2,               // RED ALERT – mức cao nhất
    "ai_trend": [
        {
            "level": 2,                // RED từ AI layer
            "type": "ai_instant",      // Vì history = 1 ngày < 3 → dùng instant prediction
            "reasons": [               // Top SHAP values (negative = đẩy mạnh về anomaly)
                {"feature": "Noon_Eating",   "shap_value": -2.6949},  // Tác động mạnh nhất
                {"feature": "Morning_Eating","shap_value": -1.9857},  // Tác động rất mạnh
                {"feature": "Activity",      "shap_value": -1.7789}   // Lethargy rõ rệt
            ]
        }
    ],
    "habit_shift": [],                 // Chỉ 1 ngày → chưa có persistence để tính delta
    "weight_shift": []                 // Chỉ 1 điểm weight → chưa tính được % thay đổi
}

{
    "overall_status": 1,               // YELLOW ALERT – mức cảnh báo trung bình
    "ai_trend": [],                    // Không trigger Isolation Forest (không coi là outlier rõ rệt)
    "habit_shift": [
        {
            "level": 1,                // YELLOW ALERT từ habit layer
            "feature": "Morning_Eating",
            "diff": 2,                 // Từ baseline 2 (Normal) → 0 (Skip) → delta = 2
            "days": 3                  // Đủ ≥3 ngày liên tiếp → kích hoạt level 1 (YELLOW)
        }
    ],
    "weight_shift": []                 // Tăng ~3% chưa chạm ngưỡng +10% (gain) hoặc -5% (loss)
}

{
    "overall_status": 0,          // NORMAL – không có alert nào
    "ai_trend": [],               // Không có anomaly từ Isolation Forest
    "habit_shift": [],            // Không có delta nào (chỉ 1 ngày, không có persistence)
    "weight_shift": []            // Không có thay đổi weight (chỉ 1 điểm dữ liệu)
}
'''