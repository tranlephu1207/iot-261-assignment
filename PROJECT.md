# Phòng ngủ thông minh dạng module (Bài tập lớn IoT, HK261)

> Tài liệu ngữ cảnh cho việc phát triển. Đọc file này trước khi viết mã.
> Các mục ghi **[CẦN XÁC NHẬN]** là chỗ chưa có thông tin thật; không tự đoán, hãy hỏi lại chủ dự án.
> Các mục ghi **[CHƯA LÀM]** là phần có trong kế hoạch nhưng chưa có mã trong repo.

## 1. Tóm tắt

Hai node ESP32-S3 (YoloUNO) đo nhiệt độ và độ ẩm, gửi qua ESP-NOW về một mạch Master cắm USB vào máy gateway (Mac mini). Hệ thống tự bật/tắt quạt theo nhiệt độ. Hiện "quạt" được thay bằng LED đơn trên Node 1; quạt thật sẽ thay vào sau. Phía gateway được chia thành các module độc lập, chỉ trao đổi với nhau qua một MQTT broker nội bộ, để sau này thêm thiết bị khác (quạt Xiaomi, nhịp tim, máy lọc Dyson, máy lạnh LG) mà không sửa phần đã có.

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
- Quạt: tạm thay bằng LED đơn của Node 1. Quạt Xiaomi là bước mở rộng.
- Gateway trên Mac mini: broker, `serial-bridge`, `fan-adapter`, `cloud-connector`.
- CoreIOT: dashboard, RuleChain, cảnh báo, OTA.

**Ngoài phạm vi hiện tại (để dành cho module mở rộng):**
- Cảm biến CO₂ và ánh sáng (chưa có phần cứng).
- Theo dõi nhịp tim (đai Garmin, Forerunner 965).
- Quạt Xiaomi, máy lọc Dyson, Levoit, máy lạnh LG, robot hút bụi.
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
│  cloud-connector    fan-adapter    ai-engine · web-ui │
│        ▲▼               ▲▼         · logger [CHƯA LÀM]│
│  ════════════ MQTT broker nội bộ (Mosquitto) ════════ │
│                         ▲▼                            │
│                    serial-bridge                      │
└─────────────────────────┬─────────────────────────────┘
                          │ USB Serial, 115200 baud
                  ┌───────┴────────┐
                  │ Master YoloUNO │
                  └──┬──────────┬──┘
             ESP-NOW │          │ ESP-NOW
          ┌──────────┴──┐   ┌───┴──────────┐
          │ Node_1      │   │ Node_2       │
          │ DHT20 + LED │   │ dữ liệu giả  │
          └─────────────┘   └──────────────┘
```

**Nguyên tắc thiết kế (bắt buộc tuân theo):**
1. Không module nào gọi trực tiếp module khác. Mọi trao đổi đi qua broker.
2. Mỗi module tự chạy được một mình và không sập khi module khác tắt.
3. Hợp đồng giữa các module là bảng topic và schema ở mục 6. Đổi schema phải cập nhật file này và `gateway/README.md`.
4. Thêm thiết bị mới = thêm một adapter mới. Không sửa module cũ.
5. Cấu hình (địa chỉ, token, ngưỡng) lấy từ biến môi trường hoặc file `.env`, không viết cứng trong mã.

**Đường đi của dữ liệu:** node không dùng Wi-Fi. Số đo đi ESP-NOW → Master → USB Serial → `serial-bridge` → broker → `cloud-connector` → CoreIOT (mô hình qua IoT Gateway). Lệnh đi chiều ngược lại.

**OTA và webserver trên node [CHƯA LÀM]:** cả hai cần node có Wi-Fi và một kết nối MQTT trực tiếp tới CoreIOT (mô hình kết nối trực tiếp, đề bài cho phép kết hợp). Firmware hiện tại chưa có phần này. ESP-NOW và Wi-Fi dùng chung một kênh vô tuyến, nên khi node nối Wi-Fi thì Master và node phải cùng kênh với router. Đây là phần rủi ro kỹ thuật cao nhất, cần thử sớm (xem M2 và `CoreIOT-Integrate/OTA.md`).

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
| Webserver (T07) | **[CHƯA LÀM]** |
| OTA (T14) | **[CHƯA LÀM]**, quy trình ở `CoreIOT-Integrate/OTA.md` |

Giới hạn đã biết của firmware Master: chỉ định tuyến `NODE1` và `NODE2`; đích khác sẽ bị phát tới mọi node. Dòng `TELEMETRY` chưa có số thứ tự gói và chưa có cờ hợp lệ.

### 5.2 Broker

Mosquitto chạy trên Mac mini (`gateway/docker-compose.yml`), cổng 1883, chỉ dùng trong mạng nội bộ. Bật xác thực username/password.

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
- Khi có quạt thật: viết adapter mới phục vụ cùng hai topic `rpc/request` và `telemetry`, rồi thôi chạy module này. Model quạt Xiaomi: **[CẦN XÁC NHẬN]**.

### 5.5 `cloud-connector` (T08, T15, `CoreIOT-Integrate/cloud_connector.py`)

- Đăng ký `iot/<thiết bị>/telemetry` và `iot/<thiết bị>/rpc/response` cho các thiết bị trong `devices` của `config.json`, đẩy số đo lên CoreIOT bằng Gateway MQTT API.
- Nhận RPC từ CoreIOT trên `v1/gateway/rpc`, đăng thành `iot/fan-01/rpc/request`, chờ adapter trả lời tối đa 10 giây rồi mới trả kết quả về CoreIOT (quá hạn trả `adapter_timeout`).
- Khi mất CoreIOT: giữ số đo trong hàng đợi SQLite (tối đa 10.000 mẫu), gửi lại khi có kết nối.
- Hiện chỉ nhận method `setFan` cho thiết bị `fan-01`. Dấu thời gian của số đo là lúc gateway nhận được.
- Công nghệ: Python, `paho-mqtt` (hai client: một cho bus, một cho CoreIOT).

### 5.6 `ai-engine` (T09) [CHƯA LÀM]

- Đăng ký `iot/env-01/telemetry` và `iot/env-02/telemetry`.
- Chức năng 1: dự báo nhiệt độ 30 phút tới (hồi quy trên cửa sổ trượt).
- Chức năng 2: phát hiện số đo bất thường (Isolation Forest hoặc ngưỡng thống kê). `Node_2` đã phát sẵn dữ liệu có bất thường để thử.
- Topic kết quả và tên thiết bị trên CoreIOT sẽ thêm vào mục 6 và 7 khi làm.
- Công nghệ: Python, `scikit-learn`. Dữ liệu huấn luyện lấy từ `logger`.

### 5.7 `web-ui` (T10) [CHƯA LÀM]

- Giao diện giám sát và điều khiển chạy trên gateway: số đo trực tiếp, trạng thái quạt, kết quả AI, nút bật/tắt quạt.
- `CoreIOT-Integrate/gateway_ui.py` hiện là trang theo dõi nối thẳng CoreIOT, chưa đọc bus nội bộ.
- Cách gửi lệnh tay qua bus và cách ưu tiên so với luật tự động: **[CẦN XÁC NHẬN]** (xem mục 8).

### 5.8 `logger` [CHƯA LÀM]

- Ghi mọi tin trên bus vào SQLite.
- Là nguồn số liệu cho chương "Đo đạc, thử nghiệm" và dữ liệu huấn luyện cho `ai-engine`.
- Không tính điểm trực tiếp nhưng cần cho báo cáo.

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
| `iot/fan-01/telemetry` | fan-adapter | cloud-connector | Có |
| `iot/fan-01/rpc/request` | cloud-connector | fan-adapter | — |
| `iot/fan-01/rpc/response` | fan-adapter | cloud-connector | Qua trả lời RPC |
| `iot/env-01/state`, `iot/env-02/state` | serial-bridge | fan-adapter | Không |
| `iot/env-01/cmd`, `iot/env-02/cmd` | fan-adapter | serial-bridge | Không |
| `sys/<module>/status` (retain, kèm Last Will) | serial-bridge, fan-adapter | — | Không |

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

CoreIOT dựa trên ThingsBoard, nên các topic dưới đây theo Gateway MQTT API của ThingsBoard. Máy chủ MQTT đang dùng: `app.coreiot.io`, cổng 1883, không mã hóa. **[CẦN XÁC NHẬN]** CoreIOT có endpoint MQTT TLS hay không.

**Thiết bị trên CoreIOT:**

| Thiết bị | ID trên bus | Ai kết nối | Dùng cho |
|---|---|---|---|
| `BTL Room Gateway` (bật **Is gateway**) | — | cloud-connector | Kết nối duy nhất của gateway |
| `Room-Environment` | `env-01` | qua gateway | Số đo Node 1, đầu vào RuleChain |
| `Room-Environment-2` (tên đề xuất, **[CẦN XÁC NHẬN]**) | `env-02` | qua gateway | Số đo Node 2; phải thêm vào `devices` của `config.json` |
| `Room-Fan` | `fan-01` | qua gateway | Trạng thái quạt, nhận RPC |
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

**Dashboard (T11):** biểu đồ nhiệt độ, độ ẩm theo thời gian; thẻ trạng thái quạt; nút bật/tắt quạt (gọi RPC); bảng cảnh báo; nếu CoreIOT có template phù hợp thì phát triển từ template và ghi rõ phần kế thừa.

## 8. Luật điều khiển

Luật chạy trong RuleChain `BTL Room Environment` của CoreIOT (T12), gắn qua Device Profile cùng tên cho `Room-Environment`. File xuất: `CoreIOT-Integrate/room_environment_rule_chain.json`; cách dựng: `CoreIOT-Integrate/RULECHAIN.md`. Các ngưỡng là giá trị khởi đầu, cần chỉnh sau khi đo thật.

| Luật | Điều kiện | Hành động | Mã | Trạng thái |
|---|---|---|---|---|
| Làm mát | Nhiệt độ > 30 °C → bật; < 29 °C → tắt; từ 29 đến 30 °C → giữ nguyên | RPC `setFan` tới `Room-Fan` | T12 | Có RuleChain |
| Quá nóng | Nhiệt độ > 30 °C (xóa khi < 29 °C) | Alarm `ROOM_OVERHEAT` và thông báo web | T13 | Theo `RULECHAIN.md` |
| Chế độ ngủ | Ánh sáng thấp và sau 22:00 | Giới hạn quạt | T12 | Cần cảm biến ánh sáng và mức gió |
| Phòng bí | CO₂ vượt ngưỡng | Gửi thông báo mở cửa thông gió | T13 | Cần cảm biến CO₂ |
| Mất cảm biến | Không có số đo quá 2 phút | Gửi thông báo, giữ nguyên quạt | T13 | **[CHƯA LÀM]** |

Ghi chú thiết kế:
- RuleChain gửi lại lệnh ở mỗi mẫu vượt ngưỡng (2 giây một lần). `setFan` là phép đặt trạng thái và adapter xử lý lặp an toàn.
- Vùng 29–30 °C đóng vai trò vùng trễ để quạt không bật tắt liên tục.
- Quạt chỉ có hai trạng thái bật/tắt. Muốn có mức gió phải mở rộng `setFan` ở cả `cloud-connector`, adapter và RuleChain.
- Chưa có chế độ Auto/Manual: lệnh tay sẽ bị luật tự động ghi đè ở mẫu kế tiếp. **[CẦN XÁC NHẬN]** cách ưu tiên mong muốn.

## 9. Ánh xạ điểm và minh chứng

### Phần lõi: 8,5 điểm (tính tối đa 8)

| Mã | Tính năng | Module | Điểm | Minh chứng cần lưu |
|---|---|---|---|---|
| T07 | Webserver trên thiết bị | Node | 1,0 | Ảnh chụp trang web của node, mã nguồn |
| T08 | IoT Gateway trên PC | serial-bridge, fan-adapter, cloud-connector | 1,0 | Log tổng hợp và gửi lên CoreIOT; video lệnh từ CoreIOT xuống LED/quạt |
| T09 | AI trên gateway | ai-engine | 1,0 | Biểu đồ dự báo so với thực tế; một lần phát hiện bất thường hiển thị trên CoreIOT |
| T10 | Giao diện trên gateway | web-ui | 1,0 | Ảnh chụp, video điều khiển quạt từ giao diện |
| T11 | Dashboard CoreIOT | CoreIOT | 1,0 | Ảnh chụp dashboard, video điều khiển từ xa |
| T12 | RuleChain | CoreIOT | 1,0 | Ảnh RuleChain, video quạt tự bật/tắt |
| T13 | Cảnh báo vượt ngưỡng | CoreIOT | 0,5 | Ảnh thông báo quá nóng và mất cảm biến |
| T14 | OTA | Node | 2,0 | Video cập nhật từ bản 1.0.0 lên 1.0.1, log `fw_state` |

**Rủi ro:** dự phòng chỉ 0,5 điểm. T07 và T14 (3 điểm) chưa có firmware. Nếu T14 không chạy, phần lõi còn 6,5 điểm.

### Module mở rộng (xếp theo công sức tăng dần)

| Mã | Nội dung | Cần gì | Điểm |
|---|---|---|---|
| T15 | Đồng bộ gateway local với IoT Gateway trên CoreIOT | `cloud-connector` đã dùng Gateway API (`v1/gateway/connect`, `v1/gateway/telemetry`, `v1/gateway/rpc`) để tạo thiết bị con. **[CẦN XÁC NHẬN]** tiêu chí chấm "đồng bộ" với giảng viên | +2,0 |
| T06 | Node gửi số đo qua ESP-NOW | Đã có trong `Things/` (hai node và Master); cần lưu minh chứng | +1,5 |
| T04, T05 | TinyML trên node và công cụ huấn luyện | Thu dữ liệu, huấn luyện, xuất mô hình; `Node_2` là chỗ dự kiến đặt mô hình | +2,0 |
| N07 | Tự triển khai ThingsBoard trên máy local | Docker | +1,0 (nâng cao) |
| N05 | Ứng dụng mobile riêng | React Native | +1,0 (nâng cao) |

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
│   ├── fan_adapter/
│   ├── tools/fake_master.py
│   └── tests/
└── CoreIOT-Integrate/          # cloud_connector, demo, RuleChain, tài liệu OTA
```

Chưa có: `README.md` ở gốc repo (bắt buộc nộp), `docs/ai-usage.md`, `docs/evidence/<mã>/`, `docs/report/`.

Mỗi module gateway là một package chạy bằng `python -m <tên_module>` trong thư mục `gateway/`. Không commit token, mật khẩu hay file `.env`, `config.json`.

## 11. Lộ trình

| Mốc | Nội dung | Tiêu chí hoàn thành |
|---|---|---|
| M0 | Khung dự án: broker, `common`, `serial-bridge`, `fan-adapter`, công cụ mô phỏng | `fake_master` gửi tin, xem được bằng `mosquitto_sub` |
| M1 | `cloud-connector` + dashboard CoreIOT | Số đo giả hiện trên dashboard; RPC `setFan` tới được `fan-adapter` (T08, T11) |
| M2 | Thử nghiệm OTA tối thiểu trên node thật | Node tự cập nhật từ CoreIOT trong khi vẫn gửi số đo qua ESP-NOW (T14) |
| M3 | Ghép phần cứng thật, webserver trên node | Số đo thật lên dashboard; trang web của node chạy (T07) |
| M4 | Quạt thật thay cho LED | Bật/tắt quạt từ dashboard |
| M5 | RuleChain và cảnh báo | Quạt tự bật/tắt theo nhiệt độ; nhận thông báo quá nóng (T12, T13) |
| M6 | `logger`, `web-ui`, `ai-engine` | Giao diện local chạy; dự báo hiện trên CoreIOT (T09, T10) |
| M7 | Module mở rộng (ưu tiên T15), đo đạc, báo cáo, video | Đủ minh chứng cho mọi mã đã đăng ký |

M2 đặt sớm vì OTA trên node đang dùng ESP-NOW là rủi ro lớn nhất và chiếm 2 điểm. Thời hạn nộp: tuần 16. Tuần hiện tại: **[CẦN XÁC NHẬN]**.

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
- [ ] Model quạt Xiaomi, và nó có được `python-miio` hỗ trợ không.
- [ ] CoreIOT có endpoint MQTT TLS không; tài liệu OTA của môn học.
- [ ] Tên thiết bị trên CoreIOT cho Node 2 (đề xuất `Room-Environment-2`).
- [ ] Đề tài là "phòng ngủ" (file này) hay "phòng học" (`CoreIOT-Integrate/README.md`); thống nhất một tên.
- [ ] Nhờ người làm firmware: thêm số thứ tự gói và cờ hợp lệ vào dòng `TELEMETRY`; sửa Master phát lệnh tới mọi node khi đích không hợp lệ.
- [ ] Hỏi giảng viên: hai node ESP-NOW + Master + gateway có đạt yêu cầu "nhiều thiết bị cùng hoạt động" không.
- [ ] Hỏi giảng viên: tiêu chí chấm T15.
- [ ] Số thành viên nhóm và phân công.
- [ ] Tuần hiện tại của học kỳ.
- [ ] Cách ưu tiên giữa lệnh tay và luật tự động (chế độ Auto/Manual).
