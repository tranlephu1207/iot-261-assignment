# Phòng ngủ thông minh dạng module

Bài tập lớn môn Internet of Things, HK261, ĐH Bách Khoa TP.HCM.

Hai node ESP32-S3 (YoloUNO) đo nhiệt độ và độ ẩm, gửi qua ESP-NOW về một mạch Master cắm USB vào máy gateway. Gateway chạy các module Python nối với nhau qua MQTT nội bộ, đưa số đo lên CoreIOT, phát hiện số đo bất thường và điều khiển một quạt Xiaomi Wi-Fi thật. CoreIOT tự bật quạt khi nhiệt độ trên 30 °C, tắt khi dưới 29 °C, và gửi cảnh báo khi quá nóng.

```
Node_1 / Node_2 ─ESP-NOW─> Master ─USB─> serial_bridge ─┐
                                                        ├─ Mosquitto ─> cloud_connector ─> CoreIOT
              xiaomi_fan, web_ui, logger, ai_engine ────┘
```

## Thư mục

| Thư mục | Nội dung |
|---|---|
| `Things/Node_1`, `Things/Node_2` | Firmware hai node (PlatformIO). Node 1 đọc DHT20, Node 2 phát dữ liệu giả có bất thường |
| `Things/Master` | Firmware Master: nhận ESP-NOW, nói chuyện với gateway qua Serial, phục vụ trang web tại `192.168.4.1` |
| `gateway/` | Các module gateway và bộ kiểm thử; xem `gateway/README.md` |
| `CoreIOT-Integrate/` | `cloud_connector.py`, file xuất dashboard và RuleChain; xem `CoreIOT-Integrate/README.md` và `RULECHAIN.md` |
| `docs/report/` | Báo cáo (`BaoCao.md`, file Word dựng từ mẫu của giảng viên) |
| `docs/evidence/` | Minh chứng theo từng mã T06–T13 và số liệu đo |
| `PROJECT.md` | Tài liệu thiết kế và bảng điểm tự đánh giá |

## Chạy hệ thống

Cần Python 3.10 trở lên, Docker (cho Mosquitto) và PlatformIO.

1. Nạp firmware: trong từng thư mục `Things/Node_1`, `Things/Node_2`, `Things/Master`, chạy `pio run -t upload`. Với Master, trước đó chép `include/web_config.example.h` thành `include/web_config.h` và đặt mật khẩu Wi-Fi. Trước khi nạp cả ba mạch, chép `Things/shared/espnow_keys.example.h` thành `Things/shared/espnow_keys.h` và thay hai khóa ESP-NOW; ba mạch phải dùng cùng một file.
2. Cài gateway:

   ```sh
   cd gateway
   python3 -m venv .venv
   .venv/bin/python -m pip install -r requirements-dev.txt
   docker compose up -d
   ```

3. Tạo `gateway/.env` và `CoreIOT-Integrate/.env` theo hướng dẫn trong hai README con (cổng Serial của Master, địa chỉ và token của quạt, token Gateway của CoreIOT). Hai file này không nằm trong git.
4. Chạy mỗi module trong một cửa sổ lệnh, từ thư mục `gateway/`:

   ```sh
   .venv/bin/python -m serial_bridge
   .venv/bin/python -W ignore -m xiaomi_fan
   .venv/bin/python -m web_ui
   .venv/bin/python -m logger
   .venv/bin/python -m ai_engine
   ```

   và connector từ `CoreIOT-Integrate/`:

   ```sh
   set -a; . ../gateway/.env; . ./.env; set +a
   ../gateway/.venv/bin/python cloud_connector.py
   ```

5. Mở `http://127.0.0.1:8770` để xem trang gateway. Dashboard trên CoreIOT tên `BTL Room Monitor`.

## Kiểm thử

```sh
cd gateway && .venv/bin/python -m pytest
cd ../CoreIOT-Integrate && ../gateway/.venv/bin/python -m pytest test_cloud_connector.py
```
