# Phòng ngủ thông minh dạng module (Bài tập lớn IoT, HK261)

> Tài liệu ngữ cảnh cho việc phát triển. Đọc file này trước khi viết mã.
> Các mục ghi **[CẦN XÁC NHẬN]** là chỗ chưa có thông tin thật; không tự đoán, hãy hỏi lại chủ dự án.
> Các mục ghi **[CHƯA LÀM]** là phần có trong kế hoạch nhưng chưa có mã trong repo.

## 1. Tóm tắt

Hai node ESP32-S3 (YoloUNO) đo nhiệt độ và độ ẩm, gửi qua ESP-NOW về một mạch Master cắm USB vào máy gateway (Mac mini). Hệ thống tự bật/tắt quạt theo nhiệt độ. Quạt là quạt Xiaomi Wi-Fi thật (module `xiaomi_fan`); khi không có quạt thì dùng LED đơn trên Node 1 thay thế (module `fan_adapter`). Phía gateway được chia thành các module độc lập, chỉ trao đổi với nhau qua một MQTT broker nội bộ, để sau này thêm thiết bị khác (nhịp tim, máy lọc Dyson, máy lạnh LG) mà không sửa phần đã có.

- Môn học: Internet of Things, ĐH Bách Khoa TP.HCM, HK261. Giảng viên: TS. Lê Trọng Nhân.
- Nền tảng bắt buộc: server **CoreIOT** (dựa trên ThingsBoard) và mạch **ESP32-S3 (YoloUNO)**.
- Mục tiêu điểm: đủ 8 điểm công nghệ + 2 điểm báo cáo, có dự phòng.

## 2. Ràng buộc từ đề bài

| Hạng mục | Yêu cầu |
|---|---|
| Nhóm | Tối đa 3 sinh viên |
| Thiết bị | Phải có nhiều thiết bị cùng hoạt động; kết nối trực tiếp CoreIOT, qua IoT Gateway, hoặc kết hợp cả hai |
| Ánh xạ | Mỗi tính năng phải ánh xạ vào mã T01–T15, N01–N07 |
| Minh chứng | Một yếu tố chỉ được tính điểm khi có hình, log, video hoặc mã nguồn trong báo cáo |
| Sản phẩm nộp (tuần 16) | Báo cáo PDF theo mẫu (≥ 5 tài liệu tham khảo), mã nguồn GitHub có README và lịch sử commit, video demo 5–10 phút |
| Dùng AI | Được phép, nhưng phải ghi rõ phạm vi sử dụng trong báo cáo; mỗi thành viên phải giải thích được phần mình làm |

Công thức điểm: `min(8, Σ công nghệ) + báo cáo (≤ 2) + min(1, Σ nâng cao)`, tối đa 10.

**Hệ quả cho việc phát triển:**
- Ghi lại mọi phần do AI hỗ trợ vào `docs/ai-usage.md` (ngày, module, AI làm gì).
- Commit nhỏ, thông điệp rõ ràng, vì lịch sử commit là một phần bài nộp.
- Mỗi yếu tố công nghệ hoàn thành thì lưu minh chứng vào `docs/evidence/<mã>/`.

## 3. Phạm vi

**Trong phạm vi (phần lõi):**
- 2 node ESP32-S3: `Node_1` đọc cảm biến DHT20 thật, `Node_2` phát dữ liệu giả có cài sẵn điểm bất thường.
- 1 mạch Master YoloUNO nhận ESP-NOW từ hai node và nối USB Serial với gateway.
- Quạt: Mi Smart Standing Fan 2 Lite (`dmaker.fan.1c`) điều khiển qua mạng LAN; LED đơn của Node 1 là phương án thay thế khi không có quạt.
- Gateway trên Mac mini: broker, `serial-bridge`, `xiaomi-fan` hoặc `fan-adapter`, `cloud-connector`.
- CoreIOT: dashboard, RuleChain, cảnh báo, OTA.

**Ngoài phạm vi hiện tại (để dành cho module mở rộng):**
- Cảm biến CO₂ và ánh sáng (chưa có phần cứng).
- Theo dõi nhịp tim (đai Garmin, Forerunner 965).
- Mức gió, chế độ xoay của quạt Xiaomi (hiện chỉ bật/tắt).
- Máy lọc Dyson, Levoit, máy lạnh LG, robot hút bụi.
- Bố trí nhiều phòng. Giả thiết duy nhất: một phòng.

**Không phải thiết bị y tế.** Đây là hệ thống tiện nghi sinh hoạt.

## 4. Kiến trúc

```
                ┌──────────────────────────────────────┐
                │ CoreIOT (đám mây)                    │
                │ Dashboard · RuleChain · Cảnh báo     │
                └───────▲──────────────┬───────────────┘
   v1/gateway/telemetry │              │ v1/gateway/rpc
┌───────────────────────┴──────────────▼────────────────┐
│ Gateway trên Mac mini (mỗi module một tiến trình)     │
│                                                       │
│  cloud-connector    xiaomi-fan     ai-engine · web-ui │
│        ▲▼          (hoặc fan-adapter) · logger        │
│                         ▲▼                            │
│  ════════════ MQTT broker nội bộ (Mosquitto) ════════ │
│                         ▲▼                            │
│                    serial-bridge                      │
└───────────┬─────────────────────────────┬─────────────┘
            │ USB Serial, 115200 baud     │ miIO, UDP 54321 (LAN)
    ┌───────┴────────┐            ┌───────┴────────┐
    │ Master YoloUNO │            │ Quạt Xiaomi    │
    └──┬──────────┬──┘            │ dmaker.fan.1c  │
       │ ESP-NOW  │ ESP-NOW       └────────────────┘
┌──────┴──────┐ ┌─┴────────────┐
│ Node_1      │ │ Node_2       │
│ DHT20 + LED │ │ dữ liệu giả  │
└─────────────┘ └──────────────┘
```

**Nguyên tắc thiết kế (bắt buộc tuân theo):**
1. Không module nào gọi trực tiếp module khác. Mọi trao đổi đi qua broker.
2. Mỗi module tự chạy được một mình và không sập khi module khác tắt.
3. Hợp đồng giữa các module là bảng topic và schema ở mục 6. Đổi schema phải cập nhật file này và `gateway/README.md`.
4. Thêm thiết bị mới = thêm một adapter mới. Không sửa module cũ.
5. Cấu hình (địa chỉ, token, ngưỡng) lấy từ biến môi trường hoặc file `.env`, không viết cứng trong mã.

**Đường đi của dữ liệu:** node không dùng Wi-Fi. Số đo đi ESP-NOW → Master → USB Serial → `serial-bridge` → broker → `cloud-connector` → CoreIOT (mô hình qua IoT Gateway). Lệnh đi chiều ngược lại.

**Webserver (T07):** đặt trên Master thay vì trên node. Master phát Wi-Fi riêng ở kênh 1, trùng kênh mặc định của các node chưa nối mạng, nên ESP-NOW không phải đổi và firmware node giữ nguyên.

**OTA trên node [CHƯA LÀM]:** cần node có Wi-Fi và một kết nối MQTT trực tiếp tới CoreIOT (mô hình kết nối trực tiếp, đề bài cho phép kết hợp). Firmware hiện tại chưa có phần này. ESP-NOW và Wi-Fi dùng chung một kênh vô tuyến, nên khi node nối Wi-Fi thì Master và node phải cùng kênh với router. Đây là phần rủi ro kỹ thuật cao nhất, cần thử sớm (xem M2 và `CoreIOT-Integrate/OTA.md`).

## 5. Các module

### 5.1 Node và Master (firmware, thư mục `Things/`)

| Mục | Nội dung |
|---|---|
| Phần cứng | 3 mạch ESP32-S3 YoloUNO. `Node_1` có DHT20 (I2C, SDA=11, SCL=12). `Node_2` không có cảm biến, phát vòng lặp 15 mẫu giả gồm 3 điểm bất thường |
| Công cụ | PlatformIO (Arduino framework), FreeRTOS task |
| Liên kết | ESP-NOW giữa node và Master (địa chỉ MAC viết trong `global.h` / `global.cpp`); Master nối gateway qua USB Serial 115200 |
| Chu kỳ đo | 2 giây |
| Master → gateway | Dòng văn bản, ví dụ `TELEMETRY node: 1, Single LED: 0, Neo LED: 0, rgb: (0,0,255), temperature: 26.5 °C, humidity: 65.1 %`; ngoài ra có `PONG`, `ACK`, `SEND_STATUS` |
| Gateway → Master | `NODE1 LED_ON`, `NODE1 LED_OFF`, `NEO_ON`, `NEO_OFF`, `RGB r g b`, `PING` (tiền tố `NODE1` / `NODE2`) |
| Đọc cảm biến lỗi | Node gửi đúng 0.0 °C và 0.0 %; gateway coi cặp giá trị này là "không có số đo" |
| Webserver (T07) | Chạy trên Master: Master tự phát Wi-Fi (softAP, kênh 1) và phục vụ trang web tại `http://192.168.4.1/` hiển thị số đo hai node, bật/tắt LED và NeoPixel. Tên và mật khẩu Wi-Fi ở `Things/Master/include/web_config.h` (không commit). Chi tiết ở `Things/Master/README.md`. Đã biên dịch, **chưa thử trên mạch thật** |
| OTA (T14) | **[CHƯA LÀM]**, quy trình ở `CoreIOT-Integrate/OTA.md` |

Giới hạn đã biết của firmware Master: chỉ định tuyến `NODE1` và `NODE2`; đích khác sẽ bị phát tới mọi node. Dòng `TELEMETRY` chưa có số thứ tự gói và chưa có cờ hợp lệ.

### 5.2 Broker

Mosquitto chạy trên Mac mini (`gateway/docker-compose.yml`), cổng 1883 chỉ nghe trên `127.0.0.1`. Bật xác thực username/password.

### 5.3 `serial-bridge` (T08, `gateway/serial_bridge/`)

- Đọc dòng `TELEMETRY` từ Master, đăng `iot/<thiết bị>/telemetry` (số đo) và `iot/<thiết bị>/state` (trạng thái LED).
- Nhận `iot/<thiết bị>/cmd` và ghi lệnh tương ứng xuống Master.
- Ánh xạ số node sang ID thiết bị lấy từ `NODE_MAP` (mặc định `1:env-01,2:env-02`).
- Tự mở lại cổng Serial khi rút cáp; bỏ qua dòng hỏng.
- Công nghệ: Python, `pyserial`, `paho-mqtt`.

### 5.4 `fan-adapter` (T08, `gateway/fan_adapter/`)

- Nhận `iot/fan-01/rpc/request` (`setFan`), đăng `iot/env-01/cmd` với `LED_ON` hoặc `LED_OFF`.
- Chỉ trả `success=true` trên `iot/fan-01/rpc/response` sau khi node báo đúng trạng thái LED qua `iot/env-01/state`. Hết `FAN_CONFIRM_TIMEOUT_S` (mặc định 6 giây) thì trả `fan_unreachable`.
- Bỏ lệnh đã hết hạn (`expires_at`), xử lý lệnh lặp theo `request_id`, lệnh ngược chiều mới hơn thay thế lệnh đang chờ (`superseded`).
- Đăng `iot/fan-01/telemetry` với `fan_on` khi trạng thái đổi và mỗi `FAN_REPORT_INTERVAL_S` (mặc định 30 giây).
- Là phương án thay thế khi không có quạt thật. Không chạy cùng lúc với `xiaomi-fan` (mục 5.4a), vì cả hai phục vụ cùng topic `rpc/request`.

### 5.4a `xiaomi-fan` (T08, `gateway/xiaomi_fan/`)

- Phục vụ đúng hợp đồng `setFan` của `fan-adapter` (dùng lại lớp `FanAdapter`) nhưng điều khiển quạt Mi Smart Standing Fan 2 Lite (`dmaker.fan.1c`) qua giao thức miIO trên LAN (UDP 54321). Quạt và Mac mini phải cùng mạng.
- Thăm dò trạng thái quạt mỗi `XIAOMI_FAN_POLL_S` giây (mặc định 5), nên bật/tắt bằng remote hay Mi Home cũng cập nhật `iot/fan-01/telemetry`.
- Khi quạt không trả lời: không đăng telemetry, trả RPC `fan_unreachable`. Nếu quạt đổi địa chỉ IP, module phát miIO hello trên LAN (tối đa 30 giây một lần), thử token với từng thiết bị trả lời và dùng tiếp địa chỉ mới (chỉ giữ trong bộ nhớ). `XIAOMI_FAN_IP` có thể để trống để dò lúc khởi động.
- Cấu hình: `XIAOMI_FAN_IP`, `XIAOMI_FAN_TOKEN` (32 ký tự hex, đổi khi reset và ghép lại quạt; không commit).
- Quạt MIoT khác dùng được nếu thuộc tính bật/tắt là service 2, property 1; nếu không thì sửa `POWER_PROPERTY` trong `xiaomi_fan/device.py`.
- Công nghệ: Python, `python-miio`. Có test trong `gateway/tests/`.

### 5.5 `cloud-connector` (T08, T15, `CoreIOT-Integrate/cloud_connector.py`)

- Đăng ký `iot/<thiết bị>/telemetry` và `iot/<thiết bị>/rpc/response` cho các thiết bị trong `devices` của `config.json`, đẩy số đo lên CoreIOT bằng Gateway MQTT API.
- Nhận RPC từ CoreIOT trên `v1/gateway/rpc`, đăng thành `iot/fan-01/rpc/request`, chờ adapter trả lời tối đa 10 giây rồi mới trả kết quả về CoreIOT (quá hạn trả `adapter_timeout`).
- Khi mất CoreIOT: giữ số đo trong hàng đợi SQLite (tối đa 10.000 mẫu), gửi lại khi có kết nối.
- Hiện chỉ nhận method `setFan` cho thiết bị `fan-01`. Dấu thời gian của số đo là lúc gateway nhận được.
- Công nghệ: Python, `paho-mqtt` (hai client: một cho bus, một cho CoreIOT).

### 5.6 `ai-engine` (T09, `gateway/ai_engine/`)

- Phát hiện số đo bất thường cho từng node. Mỗi node có một mô hình riêng, học thế nào là số đo bình thường rồi báo số đo nào lệch khỏi đó.
- Quy trình ba bước (chi tiết ở `gateway/README.md`): ghi dữ liệu bằng `logger`; huấn luyện bằng `python -m ai_engine.train`, lưu mô hình ở `data/anomaly_model.joblib`; chạy `python -m ai_engine`.
- Đặc trưng: độ lệch của nhiệt độ và độ ẩm so với trung vị 10 số đo trước đó. Vì vậy nó bắt các bước nhảy đột ngột và lỗi cảm biến, không bắt việc phòng nóng dần lên.
- Mô hình: One-Class SVM (`scikit-learn`). Phải huấn luyện trên số đo bình thường; bất thường lẫn trong dữ liệu huấn luyện sẽ bị học thành bình thường. `--known-anomalies` loại các số đo đã biết là bất thường ra khỏi tập huấn luyện và dùng chúng làm mẫu kiểm tra.
- Đã thử Isolation Forest và bỏ: huấn luyện trên dữ liệu sạch thì nó bỏ sót cả ba loại bất thường của `Node_2`, để mức nhiễm tự động thì báo sai khoảng 20 % số đo bình thường.
- Kết quả đăng lên `iot/ai-01/telemetry` cho mỗi số đo: `<node>_anomaly` (0/1) và `<node>_score` (0 là sát biên bình thường, -1 là hoàn toàn lạ, dưới -0,5 là bất thường). `cloud-connector` chuyển lên thiết bị `Room-AI`.
- Kết quả với dữ liệu từ hai node thật (15 phút, khoảng 450 số đo mỗi node, ngày 03/12/2026, `docs/evidence/T09/train-report.log`): `env-02` bắt 89/89 bất thường, báo sai 0/107 số đo bình thường; `env-01` (DHT20) báo sai 0/133 số đo bình thường, chưa có bất thường nào để kiểm tra.
- Không làm dự báo nhiệt độ 30 phút như kế hoạch ban đầu: chưa có dữ liệu thật qua nhiều đêm.
- Hạn chế: bất thường của `Node_2` rất lộ nên kết quả cao là dễ; với Node 1 (cảm biến thật) cần tự tạo bất thường để có minh chứng.

### 5.7 `web-ui` (T10, `gateway/web_ui/`)

- Trang giám sát và điều khiển chạy trên gateway tại `http://127.0.0.1:8770/` (`WEB_UI_HOST`, `WEB_UI_PORT`). Chỉ đọc bus nội bộ, nên chạy được khi mất CoreIOT và chạy song song với `cloud-connector`.
- Hiển thị: số đo và trạng thái trực tuyến của từng node trong `NODE_MAP`, trạng thái quạt, module nào đang online (`sys/<module>/status`), nhật ký lệnh quạt kèm nguồn (giao diện hay CoreIOT) và kết quả từ adapter.
- Điều khiển: nút bật/tắt quạt đăng `setFan` lên `iot/fan-01/rpc/request` với `request_id` riêng và chờ `rpc/response`; chỉ báo thành công khi module quạt xác nhận. `cloud-connector` bỏ qua phản hồi có `request_id` không phải của nó.
- Lệnh tay không khóa luật tự động: khi nhiệt độ ngoài vùng 29–30 °C, RuleChain đặt lại quạt ở số đo kế tiếp. Chế độ Auto/Manual vẫn **[CẦN XÁC NHẬN]** (xem mục 8).
- Mặc định chỉ nghe trên loopback, không có đăng nhập. `POST /api/fan` chỉ nhận JSON và kiểm tra tiêu đề Host để trang web khác không điều khiển được quạt.
- Kết quả AI: mỗi thẻ node hiện "normal" hoặc "ANOMALY" kèm điểm số (giao diện dùng tiếng Anh); nhật ký ghi mỗi lần bắt đầu có bất thường.
- Công nghệ: Python thuần (`http.server`), HTML/CSS/JS thuần. Có test trong `gateway/tests/test_web_ui_*.py`.
- `CoreIOT-Integrate/gateway_ui.py` (cổng 8765) là trang demo cũ nối thẳng CoreIOT, không đọc bus; không dùng làm minh chứng T10.

### 5.8 `logger` (`gateway/logger/`)

- Ghi mọi tin trên bus vào SQLite `data/bus.sqlite3` (`LOG_DB_PATH`), bảng `messages(id, ts_ms, topic, payload)`; `ts_ms` là lúc gateway nhận, mili giây Unix.
- Là nguồn số liệu cho chương "Đo đạc, thử nghiệm" và dữ liệu huấn luyện cho `ai-engine`.
- File không được commit và không tự cắt bớt; xóa khi không cần nữa.
- Không tính điểm trực tiếp nhưng cần cho báo cáo. Dùng lại được cho T05 nếu sau này làm TinyML.

### 5.9 Công cụ mô phỏng

Để phát triển khi chưa có phần cứng:
- `gateway/tools/fake_master.py`: giả lập Master trên một cổng Serial ảo, phát dòng `TELEMETRY` của hai node và phản hồi lệnh LED.
- `CoreIOT-Integrate/demo_local.py`: giả lập node và fan-adapter ngay trên bus, để thử riêng `cloud-connector`.

Các module gateway phải chạy được hoàn toàn với `fake_master.py`.

## 6. Hợp đồng dữ liệu trên bus

Mẫu topic: `iot/<thiết bị>/<loại>` (tiền tố lấy từ `TOPIC_PREFIX`). Payload là JSON phẳng, chỉ dùng số hữu hạn. Mọi topic dùng QoS 1, **không retain**; `cloud-connector` từ chối số đo có cờ retain.

ID thiết bị trên bus: `env-01` (Node 1), `env-02` (Node 2), `fan-01` (quạt).

| Topic | Gửi | Nhận | Lên CoreIOT |
|---|---|---|---|
| `iot/env-01/telemetry`, `iot/env-02/telemetry` | serial-bridge | cloud-connector | Có |
| `iot/fan-01/telemetry` | xiaomi-fan hoặc fan-adapter | cloud-connector | Có |
| `iot/fan-01/rpc/request` | cloud-connector, web-ui | xiaomi-fan hoặc fan-adapter | — |
| `iot/fan-01/rpc/response` | xiaomi-fan hoặc fan-adapter | cloud-connector | Qua trả lời RPC |
| `iot/env-01/state`, `iot/env-02/state` | serial-bridge | fan-adapter (xiaomi-fan không dùng) | Không |
| `iot/env-01/cmd`, `iot/env-02/cmd` | fan-adapter (xiaomi-fan không dùng) | serial-bridge | Không |
| `iot/ai-01/telemetry` | ai-engine | cloud-connector, web-ui | Có |
| `sys/<module>/status` (retain, kèm Last Will) | serial-bridge, fan-adapter, xiaomi-fan, web-ui, logger, ai-engine | web-ui | Không |

```jsonc
// iot/env-01/telemetry
{ "temperature": 26.5, "humidity": 65.1 }

// iot/fan-01/telemetry
{ "fan_on": true }

// iot/fan-01/rpc/request   (expires_at: mili giây Unix)
{ "request_id": "abc", "method": "setFan", "params": { "on": true }, "expires_at": 1900000000000 }

// iot/fan-01/rpc/response
{ "request_id": "abc", "data": { "success": true, "fan_on": true } }
{ "request_id": "abc", "data": { "success": false, "error": "fan_unreachable" } }

// iot/env-01/state
{ "led_on": true, "neo_on": false, "rgb": [0, 0, 255] }

// iot/env-01/cmd   (LED_ON, LED_OFF, NEO_ON, NEO_OFF, PING, hoặc RGB kèm rgb)
{ "command": "LED_ON" }
{ "command": "RGB", "rgb": [255, 0, 0] }

// sys/<module>/status
{ "ts": 1795000000000, "status": "online" }   // Last Will: "offline"
```

Giá trị `error` của adapter: `fan_unreachable`, `superseded`, `unsupported_method`, `params_require_boolean_on`, `busy`.

Đơn vị: nhiệt độ °C, độ ẩm %RH. Khi có thêm cảm biến, thêm trường số vào payload telemetry (ví dụ `co2` ppm, `lux`, `pm25` µg/m³); `cloud-connector` chuyển tiếp mọi trường vô hướng.

Bảng chi tiết và cách chạy nằm ở `gateway/README.md` và mục 4 của `CoreIOT-Integrate/README.md`.

## 7. Tích hợp CoreIOT

CoreIOT dựa trên ThingsBoard, nên các topic dưới đây theo Gateway MQTT API của ThingsBoard. Máy chủ MQTT đang dùng: `app.coreiot.io`, cổng 8883, TLS (chứng chỉ Let's Encrypt, đã dùng từ 10/12/2026). ESP-NOW giữa node và Master được mã hóa bằng PMK/LMK trong `Things/shared/espnow_keys.h` (không commit).

**Thiết bị trên CoreIOT:**

| Thiết bị | ID trên bus | Ai kết nối | Dùng cho |
|---|---|---|---|
| `BTL Room Gateway` (bật **Is gateway**) | — | cloud-connector | Kết nối duy nhất của gateway |
| `Room-Environment` | `env-01` | qua gateway | Số đo Node 1, đầu vào RuleChain |
| `Room-Environment-2` | `env-02` | qua gateway | Số đo Node 2; phải thêm vào `devices` của `config.json` (`config.example.json` chưa có sẵn dòng này) |
| `Room-Fan` | `fan-01` | qua gateway | Trạng thái quạt, nhận RPC |
| `Room-AI` | `ai-01` | qua gateway | Kết quả phát hiện bất thường: `env_01_anomaly`, `env_01_score`, `env_02_anomaly`, `env_02_score` |
| `YoloUNO-OTA-Lab` **[CHƯA LÀM]** | — | Node (kết nối trực tiếp) | OTA và trạng thái firmware |

**Topic MQTT phía CoreIOT** (xác thực: username = access token của Gateway, đọc từ `COREIOT_GATEWAY_TOKEN`):

| Mục đích | Topic |
|---|---|
| Đăng ký thiết bị con | `v1/gateway/connect` |
| Gửi telemetry theo tên thiết bị | `v1/gateway/telemetry` |
| Nhận và trả lời RPC | `v1/gateway/rpc` |

**Khóa telemetry:** `Room-Environment` và `Room-Environment-2`: `temperature`, `humidity`. `Room-Fan`: `fan_on`.

**RPC do RuleChain hoặc dashboard gọi (đích: `Room-Fan`):**

| Method | Tham số | Tác dụng |
|---|---|---|
| `setFan` | `{ "on": true \| false }` | Đăng `iot/fan-01/rpc/request`; trả kết quả sau khi adapter xác nhận |

Widget Power Button mặc định gửi boolean trần; phải chỉnh tham số thành `{"on": value}`.

**OTA (T14) [CHƯA LÀM]:** node theo dõi các thuộc tính chia sẻ `fw_title`, `fw_version`, `fw_size`, `fw_checksum`, `fw_checksum_algorithm`; khi có phiên bản mới thì tải theo từng gói, kiểm tra checksum, rồi báo `fw_state` qua telemetry (`DOWNLOADING` → `DOWNLOADED` → `VERIFIED` → `UPDATING` → `UPDATED`, hoặc `FAILED`). Quy trình thử ở `CoreIOT-Integrate/OTA.md`.

**Dashboard (T11):** file xuất `CoreIOT-Integrate/dashboard_room_monitor.json` (dashboard `BTL Room Monitor`), gồm thẻ nhiệt độ, độ ẩm, trạng thái quạt; nút bật/tắt quạt (gọi RPC); biểu đồ nhiệt độ và độ ẩm Node 1, nhiệt độ Node 2; bảng cảnh báo Node 1. Ba alias: `Node 1`, `Node 2`, `Fan`. Báo cáo cần ghi rõ phần nào kế thừa từ template của CoreIOT và phần nào nhóm tự chỉnh.

## 8. Luật điều khiển

Luật chạy trong RuleChain `BTL Room Environment` của CoreIOT (T12), gắn qua Device Profile cùng tên cho `Room-Environment`. File xuất: `CoreIOT-Integrate/room_environment_rule_chain.json` (có thêm node lưu timeseries) và `CoreIOT-Integrate/room_fan_rule_chain.json` (chain riêng `BTL Room Fan Automation`, chỉ phần điều khiển quạt); script của từng node ở `CoreIOT-Integrate/rulechain/`; cách dựng: `CoreIOT-Integrate/RULECHAIN.md`. Các ngưỡng là giá trị khởi đầu, cần chỉnh sau khi đo thật.

| Luật | Điều kiện | Hành động | Mã | Trạng thái |
|---|---|---|---|---|
| Làm mát | Nhiệt độ > 30 °C → bật; < 29 °C → tắt; từ 29 đến 30 °C → giữ nguyên | RPC `setFan` tới `Room-Fan` | T12 | Có RuleChain |
| Quá nóng | Nhiệt độ > 30 °C (xóa khi < 29 °C) | Alarm `ROOM_OVERHEAT` (node Create Alarm / Clear Alarm trong chain) và thông báo web | T13 | Có trong file RuleChain; notification rule tạo tay theo `RULECHAIN.md` |
| Chế độ ngủ | Ánh sáng thấp và sau 22:00 | Giới hạn quạt | T12 | Cần cảm biến ánh sáng và mức gió |
| Phòng bí | CO₂ vượt ngưỡng | Gửi thông báo mở cửa thông gió | T13 | Cần cảm biến CO₂ |
| Mất cảm biến | Không có số đo quá 2 phút | Gửi thông báo, giữ nguyên quạt | T13 | **[CHƯA LÀM]** |

Ghi chú thiết kế:
- RuleChain gửi lại lệnh ở mỗi mẫu vượt ngưỡng (2 giây một lần). `setFan` là phép đặt trạng thái và adapter xử lý lặp an toàn.
- Vùng 29–30 °C đóng vai trò vùng trễ để quạt không bật tắt liên tục.
- Quạt chỉ có hai trạng thái bật/tắt. Muốn có mức gió phải mở rộng `setFan` ở cả `cloud-connector`, adapter và RuleChain.
- Chưa có chế độ Auto/Manual: lệnh tay sẽ bị luật tự động ghi đè ở mẫu kế tiếp. **[CẦN XÁC NHẬN]** cách ưu tiên mong muốn.

## 9. Ánh xạ điểm và minh chứng

Trạng thái tính đến 02/12/2026. Chưa mã nào có minh chứng trong repo (chưa có `docs/evidence/`), nên theo tiêu chí chấm thì chưa mã nào được tính điểm.

### Đã có mã hoặc cấu hình: 8,0 điểm, tối đa 10,0 nếu T15 được tính (tính tối đa 8)

| Mã | Tính năng | Module | Điểm | Trạng thái | Minh chứng cần lưu |
|---|---|---|---|---|---|
| T06 | Node gửi số đo qua ESP-NOW | `Things/` (hai node và Master) | 1,5 | Có mã | Log gửi/nhận ESP-NOW, ảnh phần cứng |
| T08 | IoT Gateway trên PC | serial-bridge, xiaomi-fan, fan-adapter, cloud-connector | 1,0 | Có mã, có test | Log tổng hợp và gửi lên CoreIOT; video lệnh từ CoreIOT xuống quạt |
| T11 | Dashboard CoreIOT | `dashboard_room_monitor.json` | 1,0 | Có file xuất | Ảnh chụp dashboard, video điều khiển từ xa |
| T12 | RuleChain | hai file rule chain | 1,0 | Có file xuất | Ảnh RuleChain, video quạt tự bật/tắt |
| T13 | Cảnh báo vượt ngưỡng | CoreIOT | 0,5 | Chạy trên CoreIOT từ 02/12/2026: chain có node tạo/xóa alarm `ROOM_OVERHEAT`, notification rule `Room overheat` gửi Web notification cho tenant admin; đã thử bằng số đo giả 32 °C và 28 °C. Rule mặc định `New alarm` còn bật nên mỗi alarm cho hai thông báo | Ảnh alarm `ROOM_OVERHEAT`, ảnh thông báo web, ảnh cấu hình notification rule |
| T07 | Webserver trên thiết bị | `Things/Master` (`task_webserver`) | 1,0 | Có mã, đã biên dịch; chưa thử trên mạch thật | Ảnh chụp trang web, video bật/tắt LED từ trang, mã nguồn |
| T10 | Giao diện trên gateway | `gateway/web_ui/` | 1,0 | Có mã, có test; đã chạy với bus và quạt Xiaomi thật, chưa thử với số đo từ node thật | Ảnh chụp, video điều khiển quạt từ giao diện |
| T09 | AI trên gateway | `gateway/ai_engine/`, `gateway/logger/` | 1,0 | Có mã, có test; đã chạy trọn quy trình với dữ liệu mô phỏng. Chưa huấn luyện trên dữ liệu node thật, chưa thấy kết quả trên CoreIOT (`Room-AI`), dashboard chưa có widget AI | Báo cáo huấn luyện (TP/FP/FN/TN), ảnh trang gateway lúc có bất thường, ảnh kết quả trên CoreIOT |
| T05 | Công cụ thu thập, huấn luyện, xuất mô hình TinyML | `gateway/tinyml/`, `gateway/logger/` | 1,0 | Có mã, có test; đã huấn luyện trên số đo Node 1 thật ngày 03/12/2026 | `docs/evidence/T05/train-report.log` |
| T04 | TinyML chạy trên Node 1 (TFLite Micro) | `Things/Node_1` (`tinyml_detector`) | 1,0 | Đã nạp cả ba mạch ngày 03/12/2026; tự kiểm tra trên node khớp với Python. Chưa có hình lúc node báo bất thường thật | `docs/evidence/T04/node1-boot.log`; cần thêm clip node báo bất thường |
| T15 | Đồng bộ gateway local với IoT Gateway trên CoreIOT | cloud-connector | 2,0 | Một phần: đã dùng Gateway API (`v1/gateway/connect`, `v1/gateway/telemetry`, `v1/gateway/rpc`). **[CẦN XÁC NHẬN]** tiêu chí chấm "đồng bộ" với giảng viên | Ảnh thiết bị con trên CoreIOT, log kết nối lại và gửi bù từ hàng đợi |

### Chưa làm

| Mã | Tính năng | Điểm | Cần gì |
|---|---|---|---|
| T14 | OTA | 2,0 | Firmware node có Wi-Fi và kết nối MQTT trực tiếp; mới có `OTA.md` |
| T02 | Cảm biến Modbus RS485 | 1,0 | Cảm biến RS485 và bộ chuyển đổi; repo chưa có mã Modbus |
| T03 | Cảm biến kết nối BLE | 1,5 | Thiết bị BLE (ví dụ đai nhịp tim, mục 13); repo chưa có mã BLE. Quạt Xiaomi dùng Wi-Fi (miIO), không phải BLE |
| T01 | Cảm biến I2C trên Tasmota | 0,5 | Không áp dụng: DHT20 dùng I2C nhưng firmware là Arduino, không phải Tasmota |
| N07 | Tự triển khai ThingsBoard trên máy local | 1,0 (nâng cao) | **Đã làm 10/12/2026**: `thingsboard/` (Docker, `provision.py`), connector thứ hai chạy với `CoreIOT-Integrate/config.thingsboard-local.json`; minh chứng ở `docs/evidence/N07/` |
| N05 | Ứng dụng mobile riêng | 1,0 (nâng cao) | React Native |

**Rủi ro:** T06, T08, T11, T12, T07, T13, T10, T09 cho 8,0 điểm, đủ mức tối đa mà không cần T15; T15 (2,0) là dự phòng. Mỗi mã vẫn cần minh chứng mới được tính. T07 còn phải chạy được trên mạch thật và giảng viên phải chấp nhận webserver đặt trên Master. T15 phụ thuộc tiêu chí của giảng viên. Phương án dự phòng ít rủi ro nhất là T09 (+1,0); T14 (+2,0) rủi ro kỹ thuật cao nhất.

Lưu ý cho OTA: thiết bị kết nối trực tiếp để nhận OTA (`YoloUNO-OTA-Lab`) không được trùng tên với thiết bị con của gateway (`Room-Environment`).

## 10. Cấu trúc thư mục

```
.
├── PROJECT.md                  # file này
├── Things/                     # firmware và công cụ thử Serial
│   ├── Master/                 # PlatformIO: ESP-NOW ⇄ USB Serial
│   ├── Node_1/                 # PlatformIO: DHT20 thật
│   ├── Node_2/                 # PlatformIO: dữ liệu giả
│   ├── GetMacAdd/              # đọc địa chỉ MAC của mạch
│   └── Gateway/                # CLI gõ lệnh Serial bằng tay
├── gateway/                    # gateway trên Mac mini
│   ├── README.md
│   ├── docker-compose.yml      # Mosquitto
│   ├── mosquitto/config/mosquitto.conf
│   ├── .env.example
│   ├── common/                 # client MQTT dùng chung, đọc cấu hình
│   ├── serial_bridge/
│   ├── fan_adapter/            # "quạt" là LED của Node 1
│   ├── xiaomi_fan/             # quạt Xiaomi thật qua miIO
│   ├── web_ui/                 # trang giám sát và điều khiển trên gateway
│   ├── logger/                 # ghi mọi tin trên bus vào SQLite
│   ├── ai_engine/              # huấn luyện và chạy phát hiện bất thường
│   ├── tools/fake_master.py
│   └── tests/
└── CoreIOT-Integrate/
    ├── cloud_connector.py      # bus nội bộ ⇄ CoreIOT Gateway API
    ├── demo_gateway.py, demo_local.py
    ├── gateway_ui.py, gateway_web/     # trang theo dõi Gateway trên trình duyệt
    ├── dashboard_room_monitor.json     # dashboard xuất từ CoreIOT
    ├── room_environment_rule_chain.json, room_fan_rule_chain.json
    ├── rulechain/              # script JS của các node RuleChain
    └── README.md, RULECHAIN.md, OTA.md
```

Chưa có: `README.md` ở gốc repo (bắt buộc nộp), `docs/ai-usage.md`, `docs/evidence/<mã>/`, `docs/report/`.

Mỗi module gateway là một package chạy bằng `python -m <tên_module>` trong thư mục `gateway/`. Không commit token, mật khẩu hay file `.env`, `config.json`.

## 11. Lộ trình

| Mốc | Nội dung | Tiêu chí hoàn thành | Trạng thái |
|---|---|---|---|
| M0 | Khung dự án: broker, `common`, `serial-bridge`, `fan-adapter`, công cụ mô phỏng | `fake_master` gửi tin, xem được bằng `mosquitto_sub` | Có mã |
| M1 | `cloud-connector` + dashboard CoreIOT | Số đo giả hiện trên dashboard; RPC `setFan` tới được `fan-adapter` (T08, T11) | Có mã và file xuất dashboard |
| M2 | Thử nghiệm OTA tối thiểu trên node thật | Node tự cập nhật từ CoreIOT trong khi vẫn gửi số đo qua ESP-NOW (T14) | Chưa làm |
| M3 | Ghép phần cứng thật, webserver trên Master | Số đo thật lên dashboard; trang web của Master chạy (T07) | Webserver có mã, chưa thử trên mạch |
| M4 | Quạt thật thay cho LED | Bật/tắt quạt từ dashboard | Có mã (`xiaomi_fan`) |
| M5 | RuleChain và cảnh báo | Quạt tự bật/tắt theo nhiệt độ; nhận thông báo quá nóng (T12, T13) | Có file RuleChain; cảnh báo mới có hướng dẫn |
| M6 | `logger`, `web-ui`, `ai-engine` | Giao diện local chạy; dự báo hiện trên CoreIOT (T09, T10) | Cả ba có mã và test; AI là phát hiện bất thường (không làm dự báo), chưa chạy với node thật |
| M7 | Module mở rộng (ưu tiên T15), đo đạc, báo cáo, video | Đủ minh chứng cho mọi mã đã đăng ký | Chưa làm; mẫu báo cáo còn trống |

M2 từng đặt sớm vì OTA trên node đang dùng ESP-NOW là rủi ro lớn nhất và chiếm 2 điểm, nhưng đã bị bỏ qua. Thời hạn nộp: tuần 16. Tuần hiện tại: **[CẦN XÁC NHẬN]**.

## 12. Kịch bản đo đạc cho báo cáo

- Độ trễ từ lúc số đo vượt ngưỡng đến lúc quạt đổi mức (đo qua dấu thời gian trong `logger`).
- Tỉ lệ mất tin giữa node và broker trong 24 giờ.
- Thời gian và tỉ lệ thành công của OTA qua nhiều lần thử.
- Sai số dự báo nhiệt độ 30 phút (MAE) trên dữ liệu vài đêm.
- Hành vi khi mất Internet, mất broker, mất quạt.

## 13. Cách thêm một module mới

1. Tạo thư mục `gateway/<tên_module>/` với `__main__.py`, theo mẫu `fan_adapter`.
2. Chọn topic theo mẫu `iot/<thiết bị>/<loại>` và thêm schema vào mục 6.
3. Gọi `bus.connect("<tên_module>", ...)` trong `gateway/common/bus.py`; hàm này tự đăng `sys/<tên_module>/status` kèm Last Will.
4. Thêm lệnh chạy vào `gateway/README.md`.
5. Nếu cần lên CoreIOT: đăng số đo phẳng trên `iot/<thiết bị>/telemetry` và thêm thiết bị vào `devices` của `CoreIOT-Integrate/config.json`; không sửa mã `cloud-connector`.

Ví dụ module nhịp tim sau này: một node ESP32-S3 đọc đai Garmin qua BLE (T03), adapter đăng `iot/hr-01/telemetry` với `heart_rate`. Thêm `"hr-01": "Room-HeartRate"` vào `devices`; RuleChain thêm luật mới dùng khóa `heart_rate`.

## 14. Việc cần xác nhận

- [ ] Có bổ sung cảm biến CO₂ và ánh sáng không (hiện chỉ có DHT20).
- [x] Model quạt Xiaomi: Mi Smart Standing Fan 2 Lite (`dmaker.fan.1c`), điều khiển bằng `python-miio`.
- [ ] Tài liệu OTA của môn học.
- [x] Tên thiết bị trên CoreIOT cho Node 2: `Room-Environment-2`.
- [ ] Nhóm có định làm T02 (Modbus RS485) và T03 (BLE) không; repo chưa có mã cho cả hai.
- [ ] Đề tài là "phòng ngủ" (file này) hay "phòng học" (`CoreIOT-Integrate/README.md`); thống nhất một tên.
- [ ] Nhờ người làm firmware: thêm số thứ tự gói và cờ hợp lệ vào dòng `TELEMETRY`; sửa Master phát lệnh tới mọi node khi đích không hợp lệ.
- [ ] Hỏi giảng viên: hai node ESP-NOW + Master + gateway có đạt yêu cầu "nhiều thiết bị cùng hoạt động" không.
- [ ] Hỏi giảng viên: tiêu chí chấm T15.
- [ ] Số thành viên nhóm và phân công.
- [ ] Tuần hiện tại của học kỳ.
- [ ] Cách ưu tiên giữa lệnh tay và luật tự động (chế độ Auto/Manual).
