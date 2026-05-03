from flask import Flask, jsonify
import requests
from collections import OrderedDict

# Phải đặt tên là app để Gunicorn tìm thấy app:app
app = Flask(__name__)

def phat_hien_cau(current_res, total):
    pred = "TAI" if current_res == "XIU" else "XIU"
    conf = 65
    reason = "Cầu đảo phiên hiện tại"
    if total >= 15:
        pred = "XIU"; conf = 75; reason = "Điểm cực cao -> Bẻ Xỉu"
    elif total <= 6:
        pred = "TAI"; conf = 75; reason = "Điểm cực thấp -> Bẻ Tài"
    return {"pred": pred, "conf": conf, "reason": reason}

@app.route('/predict', methods=['GET'])
def predict_api():
    target_url = "https://convinced-campaign-effects-plc.trycloudflare.com/api/tx"
    try:
        resp = requests.get(target_url, timeout=5)
        data = resp.json()
        
        # Lấy dữ liệu theo đúng tên biến của API gốc trong ảnh cũ của Nhân
        session_id = data.get("phien", 0)
        x1 = data.get("xuc_xac_1", 0)
        x2 = data.get("xuc_xac_2", 0)
        x3 = data.get("xuc_xac_3", 0)
        total = data.get("tong", 0)
        current_res = "TAI" if total >= 11 else "XIU"

        analysis = phat_hien_cau(current_res, total)

        result = OrderedDict()
        result["phiên"] = session_id
        result["xúc xắc 1"] = x1
        result["xúc xắc 2"] = x2
        result["xúc xắc 3"] = x3
        result["tổng điểm"] = total
        result[f"phiên dự đoán {int(session_id) + 1}"] = {
            "dự đoán": analysis["pred"],
            "tỉ lệ": f"{analysis['conf']}%",
            "lý do": analysis["reason"]
        }
        return jsonify(result)
    except Exception as e:
        return jsonify({"status": "đang chờ dữ liệu", "error": str(e)}), 200

# Dòng này cực kỳ quan trọng để chạy local hoặc render
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
