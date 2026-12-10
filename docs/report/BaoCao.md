# Báo cáo Bài tập lớn IoT HK261 (bản nháp theo mẫu)

Bản nháp này đi theo đúng thứ tự mục của `BaoCaoMau_BaiTapLon_IoT.docx`. Viết và sửa ở đây, khi xong thì chép từng mục sang file Word.

Ba loại đánh dấu cần xử lý trước khi nộp:

| Đánh dấu | Nghĩa | Ai làm |
|---|---|---|
| `[ĐIỀN]` | Thông tin chỉ nhóm biết (họ tên, MSSV, lớp, link video, ngày nộp) | Nhóm |
| `[MINH CHỨNG]` | Cần ảnh, log hoặc video; kèm tên file đề xuất trong `docs/evidence/` | Nhóm, phần lớn phải cắm mạch thật |
| `[CẦN CHỐT]` | Nội dung phụ thuộc một quyết định chưa có (tên đề tài, tiêu chí T15, ngưỡng mục tiêu) | Nhóm hoặc hỏi giảng viên |

## Bảng theo dõi tiến độ

Trạng thái ngày 03/12/2026. Cập nhật cột cuối khi làm xong.

| Mục | Nội dung chữ | Còn thiếu | Xong |
|---|---|---|---|
| Trang bìa, thông tin nộp bài | Khung | Tên đề tài, lớp, nhóm, thành viên, link video, ngày nộp | ☐ |
| Bảng phân công | Đề xuất theo lịch sử commit | Nhóm xác nhận, điền tỉ lệ | ☐ |
| Bảng tự đánh giá | Đã điền | Link minh chứng cho cả 8 mã | ☐ |
| Từ viết tắt | Đã viết | — | ☐ |
| Chương 1 | Đã viết | Số liệu thống kê có trích dẫn cho 1.1; chốt ngưỡng ở 1.3 | ☐ |
| Chương 2 | Đã viết | Vẽ lại Hình 2.1, 2.2 thành ảnh | ☐ |
| 3.1 Phần cứng | Đã viết | Ảnh chụp mạch thật | ☐ |
| 3.2 Firmware, 3.2.2 Webserver (T07) | Đã viết | Nạp Master, chụp trang web, video bật LED | ☐ |
| 3.3 ESP-NOW (T06) | Đã viết, có log Master với node thật | Log Serial phía Node 1 | ☐ |
| 3.4 Gateway (T08, T10) | Đã viết, có ảnh trang gateway với node thật | Log gateway, video lệnh xuống quạt | ☐ |
| 3.5 AI (T09) | Đã viết với số liệu node thật | Ảnh `Room-AI` trên CoreIOT, bất thường tự tạo cho Node 1 | ☐ |
| 3.6 CoreIOT (T11, T12, T13) | Đã viết | Ảnh dashboard, rule chain, alarm, thông báo | ☐ |
| Chương 4 | Kịch bản và cách đo | Toàn bộ số đo | ☐ |
| Chương 5 | Đã viết | Cập nhật sau khi đo | ☐ |
| Chương 6 | Đã viết | Đối chiếu lại với `README.md` ở gốc repo (đã tạo 03/12/2026) | ☐ |
| Tài liệu tham khảo | 12 tài liệu | Mở từng đường dẫn, ghi ngày truy cập | ☐ |
| Phụ lục | Khung | Khai báo phạm vi dùng AI | ☐ |

Minh chứng đã có trong `docs/evidence/` (03/12/2026): T10 ảnh trang gateway; T08 ảnh và GIF bật/tắt quạt thật từ dashboard; đo độ trễ 20 lệnh quạt (Bảng 4.1 dòng 4, 5, Hình 4.2); `T07/pio-build-master.log`; Hình 2.1, 2.2; T12 sơ đồ RuleChain; T13 alarm, cấu hình rule, hộp thư thông báo (từ số đo giả ngày 02/12); T08 danh sách thiết bị; T11 ảnh dashboard với số đo cũ 17 giờ (`T11/hinh-3-10-dashboard-so-cu.jpg`, chỉ để tham khảo bố cục, cần chụp lại khi có số đo); `kiem-thu/pytest.log`. Ảnh chụp CoreIOT rộng 934 px; nếu in ra bị mờ thì chụp lại ở độ phân giải cao hơn.

Bổ sung tối 03/12/2026 với ba mạch thật: `T06/master-serial-espnow.log`; `T09/train-report.log`; `T10/hinh-3-7-trang-gateway.png` (giao diện tiếng Anh, số đo node thật; ảnh cũ tiếng Việt giữ ở `T10/hinh-3-7-trang-gateway-ban-cu-tieng-viet.png`); `T09/hinh-3-9-bat-thuong-gateway.png`; `T10/video-trang-gateway-bam-nut-quat.mp4`; `T08/gateway-modules.log`; `T09/ai-engine.log`; `do-dac/mat-mang-coreiot.log`.

Hai vấn đề lộ ra khi chạy với node thật (03/12/2026), đã sửa trong ngày:

- Khi phòng dưới 29 °C, RuleChain gửi `setFan off` ở mỗi số đo, nên lệnh bật tay trên trang gateway bị thay thế gần như ngay. Đã sửa: lệnh quạt chỉ phát khi alarm `ROOM_OVERHEAT` được tạo hoặc được xóa (mục 3.6.2). Clip T10 quay sau khi sửa.
- `cloud_connector` gửi lên CoreIOT từng số đo một, khoảng 80 số đo mỗi phút, xấp xỉ tốc độ số đo đi vào. Sau lần mất mạng 16 phút (21:17–21:33), hàng đợi giữ khoảng 3.000 số đo và không vơi đi, nên CoreIOT trễ khoảng 25 phút. Đã sửa: gửi gộp tối đa 50 số đo mỗi bản tin; hàng đợi 3.181 số đo gửi hết trong khoảng 30 giây sau khi khởi động lại.

Việc ngoài báo cáo nhưng chặn việc nộp: ghép các clip thành video demo 5–10 phút và ghi mốc thời gian vào Bảng A.

---

## Trang bìa

ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH · TRƯỜNG ĐẠI HỌC BÁCH KHOA · KHOA KHOA HỌC VÀ KỸ THUẬT MÁY TÍNH

BÁO CÁO BÀI TẬP LỚN · MÔN HỌC: INTERNET OF THINGS (IoT)

ĐỀ TÀI: **HỆ THỐNG ĐIỀU KHIỂN QUẠT PHÒNG NGỦ THÔNG MINH**

> `PROJECT.md` gọi là "phòng ngủ", `CoreIOT-Integrate/README.md` gọi là "phòng học". Báo cáo này dùng "phòng ngủ"; nếu nhóm chọn "phòng học" thì phải sửa mục 1.1 và 1.2.

Giảng viên hướng dẫn: TS. Lê Trọng Nhân

Lớp: `[ĐIỀN]` – Nhóm: `[ĐIỀN]`

| STT | Họ và tên | MSSV | Email |
|---|---|---|---|
| 1 | Trần Lê Phú | 2470307 | tlphu.sdh241@hcmut.edu.vn |
| 2 | Đàm Quang Phục | 2570483 | phuc.damquang@hcmut.edu.vn |
| 3 | Trần Hữu Lý | 2370502 | thly.sdh232@hcmut.edu.vn |

TP. Hồ Chí Minh, tháng 12 năm 2026

## Thông tin nộp bài

| Hạng mục | Đường dẫn / Thông tin |
|---|---|
| Kho mã nguồn GitHub | https://github.com/tranlephu1207/iot-261-assignment |
| Video demo | `docs/evidence/video-demo.mp4` trong repo (4 phút 28 giây); `[ĐIỀN]` link nếu tải lên YouTube hoặc Drive |
| Dashboard CoreIOT (public link, nếu có) | `[ĐIỀN]` (dashboard `BTL Room Monitor`; phải bật chia sẻ công khai trên CoreIOT mới có link) |
| Ngày nộp | `[ĐIỀN]` |

> Kiểm tra repo để ở chế độ public hoặc đã mời giảng viên trước khi nộp.

## Bảng phân công công việc

Đề xuất dưới đây suy ra từ lịch sử commit (ba tác giả), không phải thông tin nhóm cung cấp. Nhóm sửa lại cho đúng thực tế; tổng đóng góp phải bằng 100 %.

| STT | Họ và tên | MSSV | Công việc phụ trách | Đóng góp |
|---|---|---|---|---|
| 1 | Đàm Quang Phục | 2570483 | Firmware hai node và Master, giao tiếp ESP-NOW (T06), công cụ Serial `Things/Gateway` | `[ĐIỀN]` % |
| 2 | Trần Hữu Lý | 2370502 | `cloud_connector` nối bus nội bộ với CoreIOT (T08), RuleChain (T12) | `[ĐIỀN]` % |
| 3 | Trần Lê Phú | 2470307 | Gateway: `serial_bridge`, `xiaomi_fan`, `web_ui` (T08, T10); AI (T09); webserver trên Master (T07); dashboard (T11); cảnh báo (T13) | `[ĐIỀN]` % |

## Bảng tự đánh giá các yếu tố công nghệ

### Bảng A. Các yếu tố công nghệ (tối đa 8 điểm)

| Mã | Yếu tố công nghệ | Điểm | Hiện thực | Mục báo cáo | Minh chứng |
|---|---|---|---|---|---|
| T01 | Cảm biến I2C trên Tasmota | 0.5 | Không | — | — |
| T02 | Cảm biến Modbus RS485 | 1.0 | Không | — | — |
| T03 | Cảm biến kết nối BLE | 1.5 | Không | — | — |
| T04 | TinyML chạy trên thiết bị | 1.0 | Có | 3.5.4 | Hình 3.9d; clip `docs/evidence/T04/video-on-device-anomaly.mp4`; `docs/evidence/T04/node1-boot.log`, `node1-anomaly.log`; `Things/Node_1/src/tinyml_detector.cpp` |
| T05 | Công cụ thu thập, huấn luyện, export model TinyML | 1.0 | Có | 3.5.4 | `docs/evidence/T05/train-report.log`; `gateway/tinyml/`; `Things/Node_1/include/anomaly_model.h` |
| T06 | Giao tiếp không dây ESP-NOW | 1.5 | Có | 3.2.1, 3.3 | Hình 3.4; video demo 00:06; `Things/Node_1/src/task_esp_now.cpp` |
| T07 | Webserver trên thiết bị | 1.0 | Có | 3.2.2 | Hình 3.3; video demo 00:32; `Things/Master/src/task_webserver.cpp` |
| T08 | IoT Gateway trên PC | 1.0 | Có | 3.4 | Hình 3.5, 3.6; video demo 01:06; `gateway/`, `CoreIOT-Integrate/cloud_connector.py` |
| T09 | AI trên IoT Gateway local | 1.0 | Có | 3.5 | Hình 3.8, 3.9; video demo 01:39; `gateway/ai_engine/` |
| T10 | Giao diện giám sát – điều khiển trên Gateway local | 1.0 | Có | 3.4 | Hình 3.7; video demo 02:02; `gateway/web_ui/` |
| T11 | Template, dashboard, giám sát và điều khiển từ xa | 1.0 | Có | 3.6.1 | Hình 3.10; video demo 02:24; `CoreIOT-Integrate/dashboard_room_monitor.json` |
| T12 | RuleChain | 1.0 | Có | 3.6.2 | Hình 3.11; video demo 02:36; `CoreIOT-Integrate/room_environment_rule_chain.json` |
| T13 | Cảnh báo notification khi vượt ngưỡng | 0.5 | Có | 3.6.2 | Hình 3.12, 3.13; video demo 03:38 |
| T14 | Cập nhật firmware OTA | 2.0 | Không | 3.6.3 | — |
| T15 | IoT Gateway trên CoreIOT đồng bộ với Gateway local | 2.0 | `[CẦN CHỐT]` | 3.4 | Xem ghi chú |

> T15: `cloud_connector` đã dùng Gateway MQTT API (đăng ký thiết bị con, gửi telemetry, nhận RPC, hàng đợi gửi bù khi mất mạng). Tiêu chí "đồng bộ" của giảng viên chưa rõ. Tám mã còn lại đã đủ 8,0 điểm, nên khai T15 là "Không" thì an toàn; khai "Có" thì cần hỏi giảng viên trước và thêm ảnh thiết bị con cùng log gửi bù.
>
> T07: webserver chạy trên mạch Master (ESP32-S3), không phải trên node cảm biến. Đề ghi "trên thiết bị", nên nhiều khả năng được chấp nhận, nhưng chưa hỏi giảng viên.

### Bảng B. Các tính năng nâng cao (tối đa 1 điểm)

| Mã | Tính năng nâng cao | Điểm | Hiện thực | Mục báo cáo | Minh chứng |
|---|---|---|---|---|---|
| N01 | Trợ lý ảo – LLM | 1.0 | Không | — | — |
| N02 | Giọng nói – Âm thanh | 1.0 | Không | — | — |
| N03 | Màn hình LVGL | 1.0 | Không | — | — |
| N04 | AI chạy bằng GPU của thiết bị | 1.0 | Không | — | — |
| N05 | Ứng dụng mobile riêng | 1.0 | Không | — | — |
| N06 | Dashboard thiết kế riêng, phát hiện và ghi nhận sự kiện | 1.0 | `[CẦN CHỐT]` | 3.7 | Xem ghi chú |
| N07 | Tự triển khai ThingsBoard local | 1.0 | Có | 3.7 | Hình 3.14–3.16; video demo 03:55; `docs/evidence/N07/deploy.log`, `connector.log`, `fan-rpc-bus.log`; `thingsboard/docker-compose.yml`, `thingsboard/provision.py` |

> N06: trang `web_ui` của gateway là giao diện tự viết, hiển thị kết quả phát hiện bất thường và ghi nhật ký sự kiện. Trang này đã được khai cho T10. Nếu muốn khai thêm N06 thì cần hỏi giảng viên xem một trang có được tính cho hai mã không; hiện báo cáo ghi "Không thực hiện" ở mục 3.7.

**Tổng điểm tự đánh giá:** Công nghệ: 8/8 (T06 1,5 + T07 1,0 + T08 1,0 + T09 1,0 + T10 1,0 + T11 1,0 + T12 1,0 + T13 0,5) – Nâng cao: 1/1 (N07 1,0)

## Danh mục từ viết tắt

| Từ viết tắt | Ý nghĩa |
|---|---|
| AP | Access Point (điểm phát Wi-Fi) |
| API | Application Programming Interface |
| BLE | Bluetooth Low Energy |
| ESP-NOW | Giao thức không dây không kết nối của Espressif |
| I2C | Inter-Integrated Circuit |
| JSON | JavaScript Object Notation |
| LAN | Local Area Network |
| MAC | Media Access Control (địa chỉ phần cứng) |
| miIO | Giao thức điều khiển thiết bị Xiaomi qua mạng nội bộ |
| MQTT | Message Queuing Telemetry Transport |
| OTA | Over-The-Air (cập nhật firmware từ xa) |
| QoS | Quality of Service |
| RPC | Remote Procedure Call |
| SVM | Support Vector Machine |
| TinyML | Tiny Machine Learning |
| TP / FP / FN / TN | True Positive / False Positive / False Negative / True Negative |

---

# Chương 1. Giới thiệu

## 1.1. Phát biểu vấn đề

Nhiệt độ phòng là yếu tố môi trường ảnh hưởng trực tiếp đến giấc ngủ. Tổng quan của Okamoto-Mizuno và Mizuno cho thấy phòng quá nóng làm tăng thời gian thức và giảm thời lượng giấc ngủ sâu lẫn giấc ngủ REM [1]. Ở khí hậu nóng ẩm như TP. Hồ Chí Minh, nhiệt độ trong phòng thay đổi suốt đêm, trong khi người đang ngủ không thể tự điều chỉnh quạt.

> `[CẦN CHỐT]` Mẫu yêu cầu "nên có số liệu minh chứng". Đoạn trên mới có kết luận định tính từ [1]. Nếu muốn có con số (ví dụ nhiệt độ ban đêm trung bình tại TP.HCM, tỉ lệ hộ dùng quạt), nhóm cần tìm nguồn thống kê và thêm trích dẫn; tôi không tự đặt số.

Quạt thông thường chỉ có hẹn giờ. Quạt thông minh thương mại điều khiển được qua ứng dụng của hãng, nhưng luật tự động chạy trên đám mây của hãng, chỉ dùng được với thiết bị cùng hệ sinh thái và người dùng không xem được dữ liệu thô. Khi nhà có thiết bị của nhiều hãng (quạt Xiaomi, máy lọc Dyson, máy lạnh LG), mỗi thiết bị nằm trong một ứng dụng riêng và không dùng chung được số đo của một cảm biến.

Đối tượng sử dụng là người ở phòng trọ hoặc hộ gia đình muốn: xem nhiệt độ, độ ẩm trong phòng từ xa; để quạt tự bật khi phòng nóng và tự tắt khi phòng mát; được báo khi phòng quá nóng hoặc cảm biến trả số đo bất thường; thêm thiết bị mới sau này mà không phải viết lại hệ thống.

## 1.2. Các giải pháp liên quan

| Giải pháp | Chức năng chính | Công nghệ | Ưu điểm | Hạn chế |
|---|---|---|---|---|
| Mi Home (Xiaomi) [2] | Điều khiển và hẹn kịch bản cho thiết bị Xiaomi | Wi-Fi, đám mây của hãng, giao thức miIO | Cài đặt nhanh, ứng dụng hoàn chỉnh | Chỉ dùng thiết bị trong hệ sinh thái; dữ liệu và luật nằm trên đám mây của hãng |
| Home Assistant [3] | Trung tâm nhà thông minh mã nguồn mở, chạy tại nhà | Python, nhiều tích hợp, tự động hóa cục bộ | Hỗ trợ nhiều hãng, chạy được khi mất Internet | Cấu hình phức tạp; không gắn với nền tảng CoreIOT mà môn học yêu cầu |
| ThingsBoard IoT Gateway [4] | Phần mềm gateway có sẵn, nối thiết bị cũ với ThingsBoard | Python, các connector MQTT, Modbus, BLE | Chính thức, nhiều connector | Không có connector cho ESP-NOW qua Serial hay miIO; phải viết connector riêng |

Khoảng trống mà đề tài hướng đến: một gateway nhỏ, tự viết, trong đó mỗi thiết bị là một module độc lập chỉ trao đổi qua MQTT broker nội bộ. Nhờ vậy node ESP-NOW tự làm và quạt Xiaomi thương mại dùng chung một luật điều khiển trên CoreIOT, và phần giám sát tại chỗ vẫn chạy khi mất Internet.

## 1.3. Mục tiêu đề tài

Mục tiêu tổng quát: xây dựng hệ thống đo nhiệt độ, độ ẩm trong phòng bằng nhiều node không dây, đưa dữ liệu lên CoreIOT qua một IoT Gateway trên PC, và tự điều khiển quạt theo nhiệt độ.

Mục tiêu cụ thể, kiểm chứng ở Chương 4:

| Mã | Mục tiêu | Ngưỡng |
|---|---|---|
| G1 | Hệ thống gồm 2 node cảm biến, 1 mạch Master, 1 gateway và 1 quạt cùng hoạt động | Đủ 5 thành phần |
| G2 | Chu kỳ đo của mỗi node | 2 giây |
| G3 | Độ trễ từ lúc node gửi số đo đến lúc số đo có trên bus của gateway | `[CẦN CHỐT]` đề xuất < 1 giây |
| G4 | Tỉ lệ số đo bị mất giữa node và gateway | `[CẦN CHỐT]` đề xuất < 5 % |
| G5 | Thời gian từ lúc nhiệt độ vượt 30 °C đến lúc quạt xác nhận đã bật | `[CẦN CHỐT]` đề xuất < 10 giây |
| G6 | Thời gian từ lúc bấm nút trên giao diện gateway đến lúc quạt xác nhận | < 6 giây (bằng `FAN_CONFIRM_TIMEOUT_S`) |
| G7 | Mô hình phát hiện bất thường: tỉ lệ bắt được (recall) và tỉ lệ báo sai trên số đo bình thường | `[CẦN CHỐT]` đề xuất recall > 90 %, báo sai < 5 % |
| G8 | Khi mất kết nối CoreIOT, số đo được giữ lại và gửi bù khi có mạng | Không mất mẫu nào trong giới hạn 10.000 mẫu |

> Các ngưỡng G3, G4, G5, G7 là đề xuất của tôi, chưa có số đo nào để biết hệ thống đạt hay không. Nhóm nên đo thử một lần rồi mới chốt.

## 1.4. Đề xuất tính năng hệ thống

**Bảng 1.1. Danh sách tính năng của hệ thống**

| Mã | Mô tả tính năng | Thiết bị thực hiện | Mức ưu tiên |
|---|---|---|---|
| F01 | Node 1 đo nhiệt độ và độ ẩm bằng cảm biến DHT20 mỗi 2 giây và gửi về Master qua ESP-NOW | Node 1 | Bắt buộc |
| F02 | Node 2 phát chuỗi 15 số đo lặp lại mỗi 2 giây, trong đó có 3 số đo bất thường cài sẵn, để kiểm tra chức năng phát hiện bất thường | Node 2 | Bắt buộc |
| F03 | Master nhận gói ESP-NOW từ hai node, chuyển thành dòng văn bản trên USB Serial, và chuyển lệnh từ gateway xuống đúng node | Master | Bắt buộc |
| F04 | Master tự phát Wi-Fi và phục vụ trang web tại `http://192.168.4.1/` hiển thị số đo hai node, bật/tắt LED và NeoPixel của từng node | Master | Bắt buộc |
| F05 | Gateway tổng hợp số đo của các node lên MQTT broker nội bộ và đẩy lên CoreIOT; giữ số đo trong hàng đợi khi mất CoreIOT | Gateway (PC) | Bắt buộc |
| F06 | Gateway nhận lệnh `setFan` từ CoreIOT, bật/tắt quạt Xiaomi qua mạng LAN, và chỉ báo thành công sau khi quạt xác nhận | Gateway, quạt | Bắt buộc |
| F07 | Gateway có trang web tại `http://127.0.0.1:8770/` hiển thị số đo, trạng thái quạt, trạng thái từng module, nhật ký lệnh, và có nút bật/tắt quạt | Gateway | Bắt buộc |
| F08 | Gateway kiểm tra từng số đo bằng mô hình One-Class SVM, đánh dấu số đo bất thường và gửi kết quả lên CoreIOT | Gateway | Bắt buộc |
| F09 | Dashboard CoreIOT hiển thị nhiệt độ, độ ẩm, trạng thái quạt, biểu đồ theo thời gian, bảng cảnh báo, và có nút bật/tắt quạt từ xa | CoreIOT | Bắt buộc |
| F10 | RuleChain tự bật quạt khi nhiệt độ Node 1 trên 30 °C, tắt khi dưới 29 °C, giữ nguyên trong khoảng 29–30 °C | CoreIOT | Bắt buộc |
| F11 | Tạo cảnh báo `ROOM_OVERHEAT` và gửi thông báo web khi nhiệt độ trên 30 °C; xóa cảnh báo khi dưới 29 °C | CoreIOT | Bắt buộc |
| F12 | Cập nhật firmware OTA cho node | Node, CoreIOT | Mở rộng (chưa thực hiện) |

## 1.5. Phạm vi và giới hạn

Trong phạm vi:
- Một phòng, hai node ESP32-S3, một Master, một gateway trên máy Mac, một quạt Mi Smart Standing Fan 2 Lite.
- Đại lượng đo: nhiệt độ và độ ẩm. Điều khiển: bật/tắt quạt.
- Thử nghiệm trong nhà, các thiết bị cùng một phòng và cùng mạng LAN.

Ngoài phạm vi:
- Node 2 không có cảm biến thật; số đo của nó là dữ liệu cài sẵn trong firmware.
- Không điều khiển mức gió hay chế độ xoay của quạt.
- Chưa có chế độ Auto/Manual: lệnh bật/tắt bằng tay bị luật tự động ghi đè ở số đo kế tiếp khi nhiệt độ nằm ngoài khoảng 29–30 °C.
- Không có OTA, Modbus, BLE.
- Node chạy bằng nguồn USB; chưa xét pin và tiết kiệm năng lượng.
- Trang web của gateway không có đăng nhập và mặc định chỉ mở trên chính máy gateway. Broker MQTT nội bộ không dùng TLS vì chỉ nghe trên `127.0.0.1`.
- Đây là hệ thống tiện nghi sinh hoạt, không phải thiết bị y tế.

## 1.6. Cấu trúc báo cáo

Chương 2 phân tích kiến trúc hệ thống theo từng lớp và ánh xạ các tính năng F01–F12 vào các yếu tố công nghệ. Chương 3 trình bày phần hiện thực của firmware, giao tiếp ESP-NOW, gateway, mô hình AI và cấu hình CoreIOT, kèm minh chứng. Chương 4 mô tả kịch bản thử nghiệm và kết quả đo so với các mục tiêu G1–G8. Chương 5 tổng kết kết quả, hạn chế và hướng mở rộng. Chương 6 hướng dẫn cài đặt và chạy lại hệ thống từ mã nguồn.

---

# Chương 2. Phân tích hệ thống

## 2.1. Kiến trúc tổng thể

Nhóm chọn **mô hình kết nối qua IoT Gateway**. Lý do: các node dùng ESP-NOW nên không cần nối Wi-Fi và không cần giữ token CoreIOT; quạt Xiaomi chỉ điều khiển được trong mạng LAN nên bắt buộc phải có một máy trong LAN làm trung gian; gateway cũng là nơi chạy AI và giao diện tại chỗ.

```
                ┌──────────────────────────────────────┐
                │ CoreIOT (đám mây)                    │
                │ Dashboard · RuleChain · Cảnh báo     │
                └───────▲──────────────┬───────────────┘
   v1/gateway/telemetry │              │ v1/gateway/rpc
     (MQTT TLS, 8883)   │              │ (MQTT TLS, 8883)
┌───────────────────────┴──────────────▼────────────────┐
│ Gateway trên máy Mac (mỗi module một tiến trình)     │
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
    │ Wi-Fi AP + web │            │ dmaker.fan.1c  │
    └──┬──────────┬──┘            └────────────────┘
       │ ESP-NOW  │ ESP-NOW
┌──────┴──────┐ ┌─┴────────────┐
│ Node_1      │ │ Node_2       │
│ DHT20 (I2C) │ │ dữ liệu giả  │
└─────────────┘ └──────────────┘
```

![Hình 2.1](img/hinh-2-1-kien-truc.png)

**Hình 2.1. Sơ đồ kiến trúc tổng thể hệ thống**

Luồng dữ liệu (telemetry): Node → ESP-NOW → Master → USB Serial → `serial-bridge` → broker → `cloud-connector` → CoreIOT.

Luồng điều khiển (RPC): Dashboard hoặc RuleChain → `v1/gateway/rpc` → `cloud-connector` → broker → `xiaomi-fan` → quạt; kết quả đi ngược lại cùng đường.

Nguyên tắc thiết kế của gateway:
1. Không module nào gọi trực tiếp module khác; mọi trao đổi đi qua broker.
2. Mỗi module là một tiến trình riêng, chạy được một mình và không dừng khi module khác tắt.
3. Hợp đồng giữa các module là bảng topic và cấu trúc JSON (mục 2.3.2).
4. Thêm thiết bị mới bằng cách thêm một module mới, không sửa module cũ.
5. Địa chỉ, token, ngưỡng lấy từ biến môi trường hoặc file `.env`.

## 2.2. Phân rã chức năng

```
Hệ thống phòng ngủ thông minh
├── Thu thập
│   ├── Đọc DHT20 qua I2C (F01)
│   └── Phát dữ liệu giả có bất thường (F02)
├── Truyền
│   ├── Node → Master bằng ESP-NOW (F01, F02, F03)
│   ├── Master → gateway bằng USB Serial (F03)
│   ├── Trao đổi giữa các module qua MQTT nội bộ (F05)
│   └── Gateway ⇄ CoreIOT bằng Gateway MQTT API (F05, F06)
├── Xử lý
│   ├── Phân tích dòng Serial thành bản tin JSON (F05)
│   ├── Phát hiện bất thường (F08)
│   └── Luật bật/tắt quạt có vùng trễ 29–30 °C (F10)
├── Lưu trữ
│   ├── Hàng đợi gửi bù SQLite khi mất CoreIOT (F05)
│   ├── Nhật ký bus SQLite cho huấn luyện và đo đạc (F08)
│   └── Timeseries trên CoreIOT (F09)
├── Hiển thị
│   ├── Trang web trên Master (F04)
│   ├── Trang web trên gateway (F07)
│   └── Dashboard CoreIOT (F09)
├── Điều khiển
│   ├── Bật/tắt LED của node từ trang Master (F04)
│   ├── Bật/tắt quạt từ trang gateway (F07)
│   ├── Bật/tắt quạt từ dashboard (F09)
│   └── Bật/tắt quạt tự động (F10)
└── Cảnh báo
    └── Alarm ROOM_OVERHEAT và thông báo web (F11)
```

![Hình 2.2](img/hinh-2-2-phan-ra.png)

**Hình 2.2. Sơ đồ phân rã chức năng**

## 2.3. Phân lớp tính năng

### 2.3.1. Lớp cảm biến

Yêu cầu: đo nhiệt độ và độ ẩm phòng với chu kỳ vài giây, sai số đủ nhỏ để một ngưỡng 30 °C có ý nghĩa.

| Phương án | Giao tiếp | Nhận xét |
|---|---|---|
| DHT11 | 1 dây | Rẻ, sai số nhiệt độ lớn hơn, chu kỳ đọc chậm |
| DHT20 (chọn) | I2C, địa chỉ 0x38 | Có sẵn trong bộ YoloUNO; sai số ±0,5 °C và ±3 %RH theo datasheet [5] |
| Cảm biến RS485 Modbus | RS485 | Hợp môi trường công nghiệp, cần thêm bộ chuyển đổi; nhóm không có phần cứng |

Node 1 đọc DHT20 qua I2C (SDA = GPIO 11, SCL = GPIO 12, 100 kHz) mỗi 2 giây. Firmware viết trên Arduino framework, không dùng Tasmota, nên không tính T01. Khi đọc lỗi, node gửi đúng 0.0 °C và 0.0 %; gateway coi cặp giá trị này là "không có số đo" và không đăng telemetry.

> Kiểm tra lại sai số ±0,5 °C và ±3 %RH trong datasheet DHT20 trước khi nộp.

Node 2 không có cảm biến. Nó phát vòng lặp 15 mẫu, trong đó có ba mẫu bất thường: 48,5 °C / 22,1 % (nhiệt độ vọt lên), 26,95 °C / 98,8 % (độ ẩm vọt lên), 5,2 °C / 12,4 % (cảm biến lỗi). Mục đích là có nguồn bất thường lặp lại được để kiểm tra F08.

### 2.3.2. Lớp giao tiếp

**Giữa node và Master.**

| Phương án | Nhận xét |
|---|---|
| Wi-Fi + MQTT trực tiếp | Mỗi node phải giữ mật khẩu Wi-Fi và token; phụ thuộc router |
| BLE | Tầm ngắn hơn, lập trình ghép nối phức tạp hơn |
| ESP-NOW (chọn, T06) | Không cần router và không cần bắt tay kết nối; gói tối đa 250 byte; có xác nhận ở tầng MAC [6] |

Gói tin là một cấu trúc cố định 22 byte dùng cho cả bốn loại bản tin (mục 3.3).

**Giữa Master và gateway:** USB Serial 115200 baud, mỗi bản tin một dòng văn bản. Chọn văn bản thay vì nhị phân để đọc được bằng Serial Monitor khi gỡ lỗi.

**Giữa các module của gateway:** MQTT [7] qua broker Mosquitto [8] trên chính máy gateway, cổng 1883 chỉ nghe trên `127.0.0.1`, có username và mật khẩu. Topic theo mẫu `iot/<thiết bị>/<loại>`, QoS 1, không retain. Payload là JSON phẳng.

| Topic | Bên gửi | Bên nhận | Ví dụ payload |
|---|---|---|---|
| `iot/env-01/telemetry`, `iot/env-02/telemetry` | serial-bridge | cloud-connector, ai-engine, web-ui | `{"temperature":26.5,"humidity":65.1}` |
| `iot/fan-01/telemetry` | xiaomi-fan | cloud-connector, web-ui | `{"fan_on":true}` |
| `iot/fan-01/rpc/request` | cloud-connector, web-ui | xiaomi-fan | `{"request_id":"abc","method":"setFan","params":{"on":true},"expires_at":1900000000000}` |
| `iot/fan-01/rpc/response` | xiaomi-fan | cloud-connector, web-ui | `{"request_id":"abc","data":{"success":true,"fan_on":true}}` |
| `iot/ai-01/telemetry` | ai-engine | cloud-connector, web-ui | `{"env_02_anomaly":1,"env_02_score":-1.0}` |
| `iot/env-01/state` | serial-bridge | fan-adapter | `{"led_on":true,"neo_on":false,"rgb":[0,0,255]}` |
| `iot/env-01/cmd` | fan-adapter | serial-bridge | `{"command":"LED_ON"}` |
| `sys/<module>/status` (retain, có Last Will) | mọi module | web-ui | `{"ts":1795000000000,"status":"online"}` |

**Giữa gateway và CoreIOT:** MQTT qua TLS tới `app.coreiot.io:8883`, dùng Gateway MQTT API của ThingsBoard [9], xác thực bằng access token của thiết bị gateway. Chứng chỉ của máy chủ được kiểm tra bằng kho chứng chỉ của hệ điều hành.

| Topic | Chiều | Mục đích |
|---|---|---|
| `v1/gateway/connect` | Gateway → CoreIOT | Đăng ký thiết bị con |
| `v1/gateway/telemetry` | Gateway → CoreIOT | Gửi số đo theo tên thiết bị |
| `v1/gateway/rpc` | Hai chiều | Nhận lệnh và trả kết quả theo request id |

**Giữa gateway và quạt:** giao thức miIO trên UDP cổng 54321 trong mạng LAN, qua thư viện `python-miio` [2].

### 2.3.3. Lớp IoT Gateway

Nền tảng: máy Mac, Python 3.10. Chọn PC thay vì Raspberry Pi vì máy có sẵn và đủ chạy Docker cho broker.

| Module | Nhiệm vụ | Mã |
|---|---|---|
| `serial_bridge` | Đọc dòng `TELEMETRY` từ Master và đăng lên bus; nhận lệnh từ bus và ghi xuống Master; tự mở lại cổng khi rút cáp | T08 |
| `xiaomi_fan` | Phục vụ RPC `setFan` bằng quạt Xiaomi thật; thăm dò trạng thái quạt mỗi 5 giây | T08 |
| `fan_adapter` | Phương án thay thế khi không có quạt: "quạt" là LED đơn của Node 1 | T08 |
| `cloud_connector` | Nối bus với CoreIOT: đẩy telemetry, nhận RPC, hàng đợi gửi bù | T08 |
| `web_ui` | Trang giám sát và điều khiển tại chỗ | T10 |
| `logger` | Ghi mọi bản tin trên bus vào SQLite | phục vụ T09 và Chương 4 |
| `ai_engine` | Phát hiện số đo bất thường | T09 |

Cơ chế đồng bộ với Gateway trên CoreIOT (T15): `cloud_connector` kết nối bằng một thiết bị có cờ **Is gateway**, đăng ký các thiết bị con qua `v1/gateway/connect` và giữ số đo trong hàng đợi SQLite khi mất kết nối. `[CẦN CHỐT]` có khai T15 hay không.

### 2.3.4. Lớp trí tuệ nhân tạo

Bài toán: phát hiện số đo bất thường (nhiệt độ hoặc độ ẩm nhảy đột ngột, cảm biến lỗi) trên từng node. Đây là bài toán phát hiện bất thường không giám sát, vì trong vận hành thật không có nhãn và bất thường hiếm.

Vị trí chạy: có hai mô hình. Mô hình chính chạy trên gateway (T09) cho cả hai node, vì gateway có sẵn toàn bộ lịch sử số đo và huấn luyện lại không cần nạp firmware. Mô hình thứ hai, nhỏ hơn, chạy ngay trên Node 1 bằng TensorFlow Lite Micro (T04), để node tự báo bất thường kể cả khi gateway không chạy; mục 3.5.4 mô tả mô hình này và công cụ tạo ra nó (T05). Phần còn lại của mục này nói về mô hình trên gateway.

- Đầu vào: nhiệt độ và độ ẩm của một node, cùng 10 số đo trước đó của node ấy.
- Đầu ra, mỗi số đo: `<node>_anomaly` (0 hoặc 1) và `<node>_score` (0 là sát biên bình thường, -1 là hoàn toàn lạ).
- Công cụ: `scikit-learn` [10].

| Phương án | Nhận xét |
|---|---|
| Ngưỡng cố định | Đơn giản, nhưng phải chỉnh tay cho từng phòng và từng mùa |
| Isolation Forest [11] | Đã thử và bỏ: huấn luyện trên dữ liệu sạch thì bỏ sót cả ba loại bất thường của Node 2; để mức nhiễm tự động thì báo sai khoảng 20 % số đo bình thường |
| One-Class SVM [12] (chọn) | Học biên của vùng dữ liệu bình thường; hợp khi chỉ có dữ liệu bình thường để huấn luyện |

### 2.3.5. Lớp ứng dụng và nền tảng CoreIOT

| Thành phần | Nội dung | Mã |
|---|---|---|
| Thiết bị | `BTL Room Gateway` (Is gateway) và các thiết bị con `Room-Environment` (Node 1), `Room-Environment-2` (Node 2), `Room-Fan`, `Room-AI` | T08 |
| Device profile | `BTL Room Environment`, đặt RuleChain cùng tên làm mặc định, gán cho `Room-Environment` | T11, T12 |
| Dashboard | `BTL Room Monitor`: thẻ giá trị, nút nguồn, biểu đồ, bảng cảnh báo | T11 |
| RuleChain | `BTL Room Environment`: lưu timeseries, điều khiển quạt, tạo và xóa alarm | T12 |
| Notification | Notification rule `Room overheat`, gửi Web notification cho tenant admin | T13 |
| OTA | Không thực hiện | T14 |

## 2.4. Ánh xạ tính năng – yếu tố công nghệ

**Bảng 2.1. Ánh xạ tính năng với các yếu tố công nghệ**

| Tính năng | Mô tả ngắn | Mã công nghệ | Thiết bị / Thành phần |
|---|---|---|---|
| F01 | Đo DHT20, gửi qua ESP-NOW | T06 | Node 1 → Master |
| F02 | Phát dữ liệu giả có bất thường qua ESP-NOW | T06 | Node 2 → Master |
| F03 | Chuyển tiếp ESP-NOW ⇄ USB Serial | T06, T08 | Master |
| F04 | Trang web trên Master | T07 | Master |
| F05 | Tổng hợp và gửi số đo lên CoreIOT | T08 | serial-bridge, cloud-connector |
| F06 | Nhận lệnh từ CoreIOT, điều khiển quạt | T08 | cloud-connector, xiaomi-fan |
| F07 | Trang giám sát và điều khiển trên gateway | T10 | web-ui |
| F08 | Phát hiện bất thường, gửi kết quả lên CoreIOT | T09 | logger, ai-engine |
| F09 | Dashboard giám sát và điều khiển từ xa | T11 | CoreIOT dashboard |
| F10 | Tự bật/tắt quạt theo nhiệt độ | T12 | CoreIOT RuleChain |
| F11 | Cảnh báo quá nóng | T13 | CoreIOT RuleChain, Notification |
| F12 | OTA (chưa thực hiện) | T14 | — |
| F13 | Phát hiện bất thường ngay trên node bằng mô hình TFLite Micro | T04, T05 | Node 1, công cụ `tinyml` trên gateway |

## 2.5. Công nghệ mới

**Giao thức miIO của Xiaomi.** miIO là giao thức điều khiển thiết bị Xiaomi trong mạng nội bộ, chạy trên UDP cổng 54321. Mỗi thiết bị có một token 32 ký tự hex dùng để mã hóa gói tin; token đổi khi thiết bị được reset và ghép lại. Thư viện mã nguồn mở `python-miio` [2] hiện thực giao thức này. Nhóm dùng miIO để gateway bật/tắt quạt Mi Smart Standing Fan 2 Lite (`dmaker.fan.1c`) và đọc lại trạng thái, không cần đi qua đám mây của Xiaomi. Vai trò trong hệ thống: thiết bị chấp hành của tính năng F06 và F10.

## 2.6. Danh sách thiết bị phần cứng

**Bảng 2.2. Danh sách thiết bị phần cứng**

| STT | Thiết bị / Linh kiện | Giao tiếp | SL | Vai trò trong hệ thống |
|---|---|---|---|---|
| 1 | YoloUNO (ESP32-S3) | ESP-NOW, I2C | 2 | Node 1 (có DHT20) và Node 2 (dữ liệu giả) |
| 2 | YoloUNO (ESP32-S3) | ESP-NOW, USB Serial, Wi-Fi AP | 1 | Master: nhận ESP-NOW, nối gateway, phục vụ trang web |
| 3 | Cảm biến DHT20 | I2C (0x38) | 1 | Đo nhiệt độ, độ ẩm trên Node 1 |
| 4 | LED đơn (GPIO 48) và NeoPixel (GPIO 45) trên mạch | GPIO | 3 | Hiển thị trạng thái; LED Node 1 thay quạt khi không có quạt thật |
| 5 | Máy Mac | USB, Ethernet/Wi-Fi | 1 | IoT Gateway |
| 6 | Mi Smart Standing Fan 2 Lite (`dmaker.fan.1c`) | Wi-Fi (miIO) | 1 | Thiết bị chấp hành |
| 7 | Cáp USB-C | USB | 3 | Nguồn cho node, dữ liệu cho Master |

---

# Chương 3. Hiện thực hệ thống

## 3.1. Phần cứng và sơ đồ kết nối

| Mạch | Kết nối | Chân |
|---|---|---|
| Node 1 | DHT20 SDA | GPIO 11 |
| Node 1 | DHT20 SCL | GPIO 12 |
| Node 1 | DHT20 VCC, GND | 3V3, GND |
| Node 1, Node 2, Master | LED đơn trên mạch | GPIO 48 |
| Node 1, Node 2, Master | NeoPixel trên mạch | GPIO 45 |
| Master | USB-C tới máy Mac | Serial 115200 baud |
| Node 1, Node 2 | USB-C | Chỉ cấp nguồn |

Địa chỉ MAC của từng mạch đọc bằng project `Things/GetMacAdd` rồi khai trong `global.h` (Master) và `global.cpp` (node).

![Hình 3.1](../evidence/T06/hinh-3-1-node1.jpg)

**Hình 3.1. Node 1 thực tế: mạch YoloUNO (ESP32-S3) và cảm biến DHT20 nối vào cổng I2C bằng cáp Grove, cấp nguồn qua USB-C.**

![Hình 3.2](../evidence/T06/hinh-3-2-he-thong.jpg)

**Hình 3.2. Toàn bộ hệ thống: hai node và Master (ba mạch YoloUNO), máy Mac chạy gateway đang mở trang giám sát, và quạt Xiaomi** (03/12/2026).

## 3.2. Firmware trên thiết bị

Cả ba mạch dùng PlatformIO với Arduino framework (`platform = espressif32`, `board = yolo_uno`), mỗi mạch một project riêng trong `Things/`. Công việc chia thành các FreeRTOS task.

### 3.2.1. Node cảm biến (T06)

Node 1 (`Things/Node_1`) có hai task:

| Task | Ưu tiên | Chu kỳ | Việc làm |
|---|---|---|---|
| `task_read_dht20` | 20 | 2 giây | Đọc DHT20, ghi vào `latestData` có mutex bảo vệ; khi mất cảm biến thì ghi giá trị không hợp lệ và thử lại sau 3 giây |
| `task_publish_telemetry` | 10 | 2 giây | Lấy số đo mới nhất, đóng gói `EspNowMessage` kèm trạng thái LED, gửi tới Master |

Lúc khởi động, node quét bus I2C và chỉ tiếp tục khi thấy địa chỉ 0x38. Thư viện: `robtillaart/DHT20`, `Adafruit NeoPixel`.

Ngoài hai task, hàm callback `onDataReceived` xử lý gói từ Master: `MSG_PING` thì trả `MSG_PONG` với cùng số thứ tự, `MSG_SET_LED` thì đặt LED đơn và NeoPixel.

Node 2 (`Things/Node_2`) dùng cùng cấu trúc và cùng gói tin, với `DEVICE_ID = 2`. Lớp `DHT20Sensor` của nó không đọc I2C mà trả lần lượt 15 mẫu trong mảng `DUMMY_DHT20_DATA`.

Node không kết nối trực tiếp CoreIOT; đường lên CoreIOT đi qua Master và gateway.

### 3.2.2. Webserver trên thiết bị (T07)

Webserver chạy trên Master (`Things/Master/src/task_webserver.cpp`), dùng thư viện `WebServer` có sẵn của Arduino-ESP32. Trang HTML, CSS và JavaScript do nhóm tự viết, nhúng trong `include/web_page.h`; không dùng tài nguyên từ Internet vì mạng của Master không có Internet.

Master tự phát Wi-Fi (softAP) và phục vụ trang tại `http://192.168.4.1/`. Điểm phát cố định ở kênh 1: các node không nối mạng nào nên radio của chúng ở kênh 1, và ESP-NOW chỉ tới được chúng khi Master cùng kênh. Vì vậy Master chạy ở chế độ `WIFI_AP_STA` và firmware node không phải sửa.

| Đường dẫn | Chức năng |
|---|---|
| `GET /` | Trang web |
| `GET /api/state` | JSON: thời gian chạy và, với mỗi node, trạng thái online, nhiệt độ, độ ẩm, LED, NeoPixel, tuổi của gói cuối |
| `POST /api/led` | Trường `node` (1 hoặc 2) và `action` (`LED_ON`, `LED_OFF`, `NEO_ON`, `NEO_OFF`); trả `{"success":true}` khi lệnh đã vào hàng gửi ESP-NOW |

Trang gọi `/api/state` mỗi 2 giây. Node được coi là online khi gói cuối chưa quá 10 giây. Lệnh từ trang đi cùng đường với lệnh từ gateway (`sendLedCommand`), nên cũng in dòng `ACK` ra Serial. Tên và mật khẩu Wi-Fi nằm trong `include/web_config.h`, file này không đưa lên git; mật khẩu ngắn hơn 8 ký tự thì Master bỏ qua webserver và vẫn chạy ESP-NOW.

Hạn chế: không có đăng nhập ngoài mật khẩu Wi-Fi; tối đa 4 máy nối cùng lúc.

![Hình 3.3](../evidence/T07/hinh-3-3-trang-master.png)

**Hình 3.3. Trang web trên Master hiển thị số đo hai node** (chụp trên điện thoại nối Wi-Fi `BTL-Master`, 03/12/2026, 21:39). Clip bấm nút và LED trên node sáng: `docs/evidence/T07/video-bat-led.mp4`.

## 3.3. Truyền thông giữa các thiết bị (T06)

**Ghép cặp.** Không có bước ghép động. Master thêm hai node làm peer bằng địa chỉ MAC khai sẵn; mỗi node thêm Master làm peer. Peer dùng `channel = 0` (kênh hiện tại của radio).

**Mã hóa.** Cả ba mạch đặt chung một khóa chính (PMK) bằng `esp_now_set_pmk` và khai peer với `encrypt = true` cùng một khóa cục bộ (LMK); ESP-NOW khi đó mã hóa gói bằng CCMP. Hai khóa 16 byte nằm trong `Things/shared/espnow_keys.h`, file này không đưa lên git. Hàm nhận còn bỏ mọi gói có địa chỉ MAC nguồn không phải peer đã khai, vì ESP-NOW vẫn giao gói không mã hóa từ thiết bị lạ cho ứng dụng. Thử ngày 10/12/2026: khi chỉ Master chạy bản mã hóa còn hai node chạy bản cũ, Master không nhận được số đo hay PONG nào (`docs/evidence/bao-mat/espnow-master-ma-hoa-node-chua-ma-hoa.log`); sau khi nạp cả ba mạch, số đo, PONG và lệnh LED chạy lại bình thường (`docs/evidence/bao-mat/espnow-ca-ba-mach-ma-hoa.log`).

**Cấu trúc gói tin.** Mọi bản tin dùng chung một cấu trúc 22 byte:

```cpp
enum MessageType : uint8_t { MSG_PING = 1, MSG_PONG = 2, MSG_SET_LED = 3, MSG_TELEMETRY = 4 };

struct EspNowMessage {
    uint8_t  messageType;
    uint32_t deviceID;
    uint32_t sequence;
    bool     singleLedOn;
    bool     neoLedOn;
    uint8_t  neoRed, neoGreen, neoBlue;
    float    temperature;
    float    humidity;
} __attribute__((packed));
```

Bên nhận bỏ gói có độ dài khác `sizeof(EspNowMessage)`. Master bỏ gói có `deviceID` không phải 1 hoặc 2.

| Loại | Chiều | Ý nghĩa |
|---|---|---|
| `MSG_TELEMETRY` | Node → Master | Số đo và trạng thái LED, mỗi 2 giây |
| `MSG_SET_LED` | Master → Node | Đặt LED đơn, NeoPixel và màu |
| `MSG_PING` / `MSG_PONG` | Master → Node / Node → Master | Kiểm tra node còn sống; PONG mang cùng `sequence` |

**Xác nhận và gửi lại.** ESP-NOW tự xác nhận ở tầng MAC; Master in kết quả qua callback `onDataSent` thành dòng `SEND_STATUS SUCCESS` hoặc `SEND_STATUS FAILED` kèm địa chỉ MAC. Ở tầng ứng dụng, firmware không gửi lại: số đo mất thì được thay bằng số đo kế tiếp sau 2 giây. Lệnh điều khiển được xác nhận gián tiếp, vì gói telemetry kế tiếp của node mang trạng thái LED thật, và `fan_adapter` trên gateway chỉ báo thành công khi thấy trạng thái đó.

**Giao thức dòng trên Serial (Master ⇄ gateway).**

```
TELEMETRY node: 1, Single LED: 0, Neo LED: 0, rgb: (0,0,255), temperature: 26.5 °C, humidity: 65.1 %
ACK QUEUE_OK CMD = LED, NODE = 1, ACTION = LED_ON, SEQUENCE = 12
SEND_STATUS SUCCESS, MAC = 28:84:85:82:F4:F4
PONG NODE = 1, SEQUENCE = 13
```

Lệnh từ gateway: `NODE1 LED_ON`, `NODE1 LED_OFF`, `NODE2 NEO_ON`, `NODE1 RGB 255 0 0`, `NODE1 PING`, hoặc `PING` cho cả hai node.

Hạn chế đã biết: dòng `TELEMETRY` không in số thứ tự gói, nên gateway không đếm trực tiếp được gói mất (cách ước lượng ở mục 4.2); lệnh có đích không hợp lệ bị Master phát tới mọi node, nên `serial_bridge` từ chối gửi lệnh cho node khác 1 và 2.

Log Serial của Master khi chạy với hai node thật (03/12/2026, trích từ `docs/evidence/T06/master-serial-espnow.log`; dòng có `>>>` là lệnh gateway gửi xuống):

```
20:33:38.499 TELEMETRY node: 1, Single LED: 0, Neo LED: 0, rgb: (0,0,255), temperature: 28.0 °C, humidity: 53.2 %
20:33:39.509 >>> PING
20:33:39.510 TELEMETRY node: 2, Single LED: 0, Neo LED: 0, rgb: (0,0,255), temperature: 27.1 °C, humidity: 63.8 %
20:33:39.511 ACK QUEUE_OK CMD = PING, NODE = 1, SEQUENCE = 5
20:33:39.511 ACK QUEUE_OK CMD = PING, NODE = 2, SEQUENCE = 6
20:33:39.512 SEND_STATUS SUCCESS, MAC = 28:84:85:82:F4:F4
20:33:39.512 SEND_STATUS SUCCESS, MAC = 80:B5:4E:DF:FD:8C
20:33:39.513 PONG NODE = 1, SEQUENCE = 5
20:33:39.514 PONG NODE = 2, SEQUENCE = 6
20:33:44.486 >>> NODE1 LED_ON
20:33:44.491 ACK QUEUE_OK CMD = LED, NODE = 1, ACTION = LED_ON, SEQUENCE = 7
20:33:44.492 SEND_STATUS SUCCESS, MAC = 28:84:85:82:F4:F4
20:33:46.487 TELEMETRY node: 1, Single LED: 1, Neo LED: 0, rgb: (0,0,255), temperature: 28.0 °C, humidity: 53.2 %
```

**Hình 3.4. Log Serial của Master: nhận `TELEMETRY` từ hai node, gửi `PING` và `LED_ON`, nhận `SEND_STATUS` và `PONG`.** Sau lệnh `NODE1 LED_ON`, số đo kế tiếp của Node 1 báo `Single LED: 1`, tức lệnh đã tới node và được thực hiện. 

Log Serial phía Node 1 (chiều gửi, 03/12/2026, `docs/evidence/T06/node1-serial.log`; Node 2 ở `node2-serial.log`). Mỗi gói có số thứ tự `sequence` tăng dần:

```
22:28:12.441 deviceID: 1, sequence: 3487, singleLed: 0, neoLed: 0, temperature: 28.4 °C, humidity: 41.9 %
22:28:14.441 deviceID: 1, sequence: 3488, singleLed: 0, neoLed: 0, temperature: 28.4 °C, humidity: 41.9 %
22:28:16.441 deviceID: 1, sequence: 3489, singleLed: 0, neoLed: 0, temperature: 28.4 °C, humidity: 41.9 %
22:28:20.441 deviceID: 1, sequence: 3490, singleLed: 0, neoLed: 0, temperature: 28.4 °C, humidity: 41.9 %
```

## 3.4. IoT Gateway (T08, T10)

Ngôn ngữ: Python 3.10. Thư viện: `paho-mqtt`, `pyserial`, `python-miio`, `python-dotenv`, `scikit-learn`; broker Mosquitto chạy bằng Docker Compose. Mỗi module chạy bằng `python -m <tên module>` trong thư mục `gateway/`. Bộ kiểm thử tự động có 180 test, chạy bằng `pytest`, tất cả đều qua (chạy ngày 03/12/2026).

**Tổng hợp dữ liệu và gửi lên CoreIOT.** `serial_bridge` đọc từng dòng `TELEMETRY`, tách các trường bằng biểu thức chính quy, ánh xạ số node sang ID thiết bị theo `NODE_MAP` (`1:env-01,2:env-02`), rồi đăng `iot/<thiết bị>/telemetry` và `iot/<thiết bị>/state`. Dòng hỏng bị bỏ qua; khi rút cáp, module tự mở lại cổng. `cloud_connector` đăng ký các topic telemetry của những thiết bị khai trong `config.json`, ghi từng mẫu vào hàng đợi SQLite, gửi lên `v1/gateway/telemetry` và chỉ xóa mẫu khỏi hàng đợi sau khi CoreIOT xác nhận (PUBACK). Hàng đợi chứa tối đa 10.000 mẫu.

**Nhận lệnh từ CoreIOT và phân phối.** Lệnh `setFan` đi theo các bước:

1. CoreIOT gửi RPC trên `v1/gateway/rpc` cho thiết bị `Room-Fan`.
2. `cloud_connector` đăng `iot/fan-01/rpc/request` kèm `request_id` và `expires_at`.
3. `xiaomi_fan` gửi lệnh tới quạt qua miIO, đọc lại trạng thái, rồi đăng `iot/fan-01/rpc/response`.
4. `cloud_connector` trả kết quả về CoreIOT. Nếu sau 10 giây không có trả lời, nó trả `adapter_timeout`.

Module quạt bỏ lệnh đã hết hạn, xử lý lệnh lặp theo `request_id`, và thay lệnh đang chờ bằng lệnh ngược chiều mới hơn (`superseded`). Nó thăm dò quạt mỗi 5 giây, nên bật/tắt bằng remote hay ứng dụng Mi Home cũng cập nhật `fan_on` trên CoreIOT. Khi quạt đổi địa chỉ IP, module dò lại trên LAN bằng token.

**Giao diện giám sát – điều khiển tại chỗ (T10).** `web_ui` phục vụ trang tại `http://127.0.0.1:8770/`, viết bằng `http.server` của Python và HTML, CSS, JavaScript thuần. Trang chỉ đọc bus nội bộ, nên chạy được khi mất CoreIOT. Trang hiển thị:

- từng node: nhiệt độ, độ ẩm, trạng thái LED, tuổi của số đo cuối (offline sau 10 giây), kết quả AI "normal" hoặc "ANOMALY" kèm điểm số;
- quạt: bật hay tắt, lần báo cáo cuối (offline sau 75 giây);
- module nào đang online, lấy từ `sys/<module>/status`;
- nhật ký: lệnh quạt, nguồn lệnh (trang này hay CoreIOT), kết quả, thay đổi trạng thái module, mỗi lần bắt đầu có bất thường.

Giao diện dùng tiếng Anh. Nút **Turn fan on** / **Turn fan off** gọi `POST /api/fan`, đăng `setFan` lên bus và chờ module quạt trả lời; trang chỉ báo thành công khi quạt xác nhận. `POST /api/fan` chỉ nhận JSON và kiểm tra tiêu đề Host, để trang web khác mở trên cùng máy không điều khiển được quạt.

Log của các module khi chạy với mạch thật (03/12/2026, trích từ `docs/evidence/T08/gateway-modules.log`):

```
INFO serial-bridge Serial /dev/cu.usbmodem2101 open at 115200 baud
INFO bus serial-bridge connected to broker 127.0.0.1:1883
INFO xiaomi-fan Fan fan-01 is the Xiaomi fan at 192.168.1.181
INFO Local broker connected
INFO CoreIOT connected; queued registration for 4 devices
INFO Forwarded setFan to Room-Fan; waiting for adapter confirmation
INFO fan-adapter RPC fd7292bb172c4f53903d8e66afc05ed6 -> {'success': True, 'fan_on': False}
```

**Hình 3.5. Log của `serial_bridge`, `xiaomi_fan` và `cloud_connector`.**

![Thiết bị trên CoreIOT](../evidence/T08/danh-sach-thiet-bi.jpg)

**Hình 3.5b. Danh sách thiết bị trên CoreIOT**: `BTL Room Gateway` có cờ Is gateway; `Room-Environment`, `Room-Environment-2`, `Room-Fan` là thiết bị con do gateway đăng ký (chụp 03/12/2026).

![Hình 3.6a](../evidence/T08/hinh-3-6a-latest-telemetry-room-environment.png)

![Hình 3.6b](../evidence/T08/hinh-3-6b-latest-telemetry-room-environment-2.png)

![Hình 3.6c](../evidence/T08/hinh-3-6c-latest-telemetry-room-fan.png)

**Hình 3.6. Latest telemetry của `Room-Environment`, `Room-Environment-2`, `Room-Fan` trên CoreIOT** (03/12/2026, 21:56, số đo từ node thật; hai khóa `pm25` và `simulated` ngày 26/11 là dữ liệu thử cũ). Clip gửi lệnh từ dashboard CoreIOT và quạt thật quay (22 giây): `docs/evidence/T08/video-lenh-coreiot-quat-quay.mp4`.

![Hình 3.7](../evidence/T10/hinh-3-7-trang-gateway.png)

**Hình 3.7. Trang gateway với số đo từ hai node thật và quạt Xiaomi thật: thẻ quạt, hai thẻ node, trạng thái module và nhật ký lệnh quạt** (chụp 03/12/2026, 21:03). Module `logger` ghi "offline" vì lúc chụp không chạy; nó chỉ cần khi thu dữ liệu huấn luyện. Clip bấm nút và quạt đổi trạng thái: `docs/evidence/T10/video-trang-gateway-bam-nut-quat.mp4` (video demo 02:02).

## 3.5. Trí tuệ nhân tạo (T09)

### 3.5.1. Thu thập và chuẩn bị dữ liệu

Module `logger` ghi mọi bản tin trên bus vào SQLite `data/bus.sqlite3`, bảng `messages(id, ts_ms, topic, payload)`, với `ts_ms` là thời điểm gateway nhận (mili giây Unix). Dữ liệu huấn luyện là các bản tin `iot/<node>/telemetry` trong file này.

Không gán nhãn bằng tay. Tham số `--known-anomalies` nhận danh sách cặp `NHIỆT_ĐỘ:ĐỘ_ẨM` đã biết là bất thường; các số đo khớp bị loại khỏi tập huấn luyện và được dùng làm mẫu bất thường khi kiểm tra. Với Node 2, đó là ba cặp cài sẵn trong firmware.

Tiền xử lý: với mỗi số đo, tính hai đặc trưng là độ lệch của nhiệt độ và của độ ẩm so với trung vị của 10 số đo trước đó của cùng node. Dùng trung vị để một bất thường vừa xảy ra không kéo lệch mốc so sánh. Hệ quả: mô hình bắt được bước nhảy đột ngột và lỗi cảm biến, không bắt được việc phòng nóng dần lên (việc đó do luật ngưỡng ở F10 và F11 xử lý).

Tập kiểm tra gồm 30 % số đo bình thường cuối cùng theo thời gian (`--holdout`) cộng toàn bộ số đo bất thường đã biết, nên mô hình chưa thấy mẫu nào trong tập kiểm tra.

| Node | Nguồn | Tổng số đo | Dùng huấn luyện | Kiểm tra: bất thường | Kiểm tra: bình thường |
|---|---|---|---|---|---|
| `env-02` | `fake_master` mô phỏng vòng lặp của Node 2, ngày 03/12/2026 | 394 | 219 | 77 | 93 |
| `env-02` | Node 2 thật, 15 phút, ngày 03/12/2026 | 451 | 250 | 89 | 107 |
| `env-01` | Node 1 thật (DHT20), 15 phút, ngày 03/12/2026 | 450 | 312 | 0 | 133 |

Năm số đo đầu của mỗi node chỉ dùng để lấp lịch sử nên không nằm trong tập nào.

### 3.5.2. Huấn luyện và đánh giá mô hình

Mỗi node có một mô hình riêng: `StandardScaler` nối với `OneClassSVM` (`nu = 0.02`) của scikit-learn [10], [12]. Điểm quyết định được chuẩn hóa về khoảng từ 0 (sát biên bình thường) đến -1 (hoàn toàn lạ); số đo có điểm dưới -0,5 được coi là bất thường.

Lệnh huấn luyện:

```sh
python -m ai_engine.train --known-anomalies "48.5:22.1,27.0:98.8,5.2:12.4"
```

Kết quả với dữ liệu **mô phỏng** (`fake_master`, không phải node thật):

```
env-02: 394 readings, trained on 219 normal | test: TP 77, FP 0, FN 0, TN 93 | precision 100.0%, recall 100.0%
```

| | Dự đoán bất thường | Dự đoán bình thường |
|---|---|---|
| Thực tế bất thường | 77 | 0 |
| Thực tế bình thường | 0 | 93 |

Kết quả 100 % cần đọc đúng mức: ba loại bất thường của Node 2 lệch rất xa số đo bình thường (48,5 °C so với khoảng 27 °C), nên đây là bài toán dễ. Nó cho thấy quy trình chạy đúng, chưa cho thấy mô hình tốt với bất thường nhỏ.

Kết quả với dữ liệu từ **hai node thật** (03/12/2026, `docs/evidence/T09/train-report.log`):

```
env-01: 450 readings, trained on 312 normal | test: TP 0, FP 0, FN 0, TN 133 | precision n/a, recall n/a
env-02: 451 readings, trained on 250 normal | test: TP 89, FP 0, FN 0, TN 107 | precision 100.0%, recall 100.0%
```

**Hình 3.8. Kết quả lệnh huấn luyện trên dữ liệu node thật.**

| `env-02` (Node 2 thật) | Dự đoán bất thường | Dự đoán bình thường |
|---|---|---|
| Thực tế bất thường | 89 | 0 |
| Thực tế bình thường | 0 | 107 |

Với `env-01`, mô hình không báo sai số đo nào trong 133 số đo kiểm tra, nhưng 15 phút dữ liệu huấn luyện đó gần như đứng yên (27,6–27,9 °C, 51,1–53,5 %). Khi chạy tiếp cùng tối 03/12/2026 (theo `bus.sqlite3`):

| Giai đoạn của Node 1 | Số đo | Bị báo bất thường |
|---|---|---|
| Phòng yên, 21:43–22:03 (28,3–28,9 °C, độ ẩm giảm dần từ 49,2 xuống 44,6 %) | 599 | 43 (7,2 %) |
| Làm nóng DHT20 bằng tay, 22:09–22:21 | 360 | 249 (69 %) |
| Sau khi nguội, từ 22:23 | 177 | 4 (2,3 %) |

Mô hình bắt được đợt nhiệt độ nhảy do làm nóng cảm biến, nhưng báo sai 7,2 % lúc phòng yên, cao hơn mục tiêu 5 %. Nguyên nhân là dữ liệu huấn luyện quá ngắn và quá phẳng, nên thay đổi 0,1 °C cũng lệch khỏi vùng đã học. Cần thu số đo bình thường dài hơn (ít nhất vài giờ, tốt nhất qua đêm) rồi huấn luyện lại.

### 3.5.3. Triển khai mô hình

Mô hình lưu ở `data/anomaly_model.joblib`. `python -m ai_engine` nạp file này, đăng ký telemetry của các node đã huấn luyện, và với mỗi số đo đăng lên `iot/ai-01/telemetry`:

```json
{"env_02_anomaly":1,"env_02_score":-1.0}
```

Năm số đo đầu sau khi khởi động chỉ dùng để lấp lịch sử và không có kết quả. `cloud_connector` chuyển bản tin này lên thiết bị `Room-AI` trên CoreIOT; `web_ui` hiện kết quả trên thẻ của từng node và ghi nhật ký mỗi lần bắt đầu có bất thường.

| Chỉ số | Giá trị |
|---|---|
| Kích thước file mô hình (hai node) | 4.025 byte (`ls -l data/anomaly_model.joblib`) |
| Thời gian suy luận mỗi số đo | trung bình 0,088 ms, lớn nhất 0,29 ms (1.000 lần gọi `Engine.on_reading`, Apple M5 Pro, Python 3.10, ngày 03/12/2026) |

![Hình 3.9](../evidence/T09/hinh-3-9-bat-thuong-gateway.png)

**Hình 3.9. Trang gateway lúc Node 2 thật gửi số đo 5,2 °C / 12,4 %: thẻ `env-02` ghi "ANOMALY (−1.00)", nhật ký ghi "AI flagged an anomalous reading on env-02"** (chụp 03/12/2026, 21:02). 
![Hình 3.9b](../evidence/T09/hinh-3-9b-room-ai.jpg)

**Hình 3.9b. Latest telemetry của thiết bị `Room-AI` trên CoreIOT** (03/12/2026, 21:55): bốn khóa `env_01_anomaly`, `env_01_score`, `env_02_anomaly`, `env_02_score`.

![Hình 3.9c](../evidence/T09/hinh-3-9c-dashboard-ai.jpg)

**Hình 3.9c. Biểu đồ `AI anomaly score · Node 1 and Node 2` trên dashboard `BTL Room Monitor`** (03/12/2026, 22:31): điểm của Node 2 rơi xuống −1 theo chu kỳ bất thường cài sẵn; điểm của Node 1 xuống −1 trong lúc cảm biến bị làm nóng (22:16–22:21).

### 3.5.4. TinyML trên thiết bị (T04) và công cụ huấn luyện (T05)

Ngoài mô hình trên gateway, Node 1 tự chạy một mô hình nhỏ bằng TensorFlow Lite Micro. Mô hình này được tạo bởi công cụ `gateway/tinyml/`, gồm ba bước: thu thập, huấn luyện, xuất mô hình.

**Thu thập.** Dùng lại module `logger` của mục 3.5.1: mọi số đo của Node 1 đã nằm trong `data/bus.sqlite3`. Không cần công cụ thu riêng.

**Huấn luyện.** Lệnh chạy trong `gateway/`:

```sh
.venv-tinyml/bin/python -m tinyml.train --disturbed "2026-12-03T22:01/2026-12-03T22:23"
```

- Đầu vào của mô hình là một cửa sổ 10 số đo liên tiếp (khoảng 20 giây). Mỗi số đo được đổi thành độ lệch so với trung vị của cửa sổ, nhiệt độ tính theo đơn vị 0,5 °C và độ ẩm theo đơn vị 2 %RH, cho ra 20 số.
- Mô hình là một autoencoder 20 → 8 → 4 → 8 → 20 (hàm kích hoạt tanh), huấn luyện bằng Keras để tái tạo lại các cửa sổ của phòng yên tĩnh. Cửa sổ nào mô hình tái tạo kém thì bị coi là bất thường.
- Điểm bất thường là sai số bình phương trung bình giữa đầu vào và đầu ra, chia cho ngưỡng; lớn hơn 1 là bất thường.
- `--disturbed` khai báo khoảng thời gian cảm biến bị tác động có chủ ý (22:01–22:23 ngày 03/12/2026, lúc làm nóng và hà hơi vào cảm biến). Các số đo này không vào tập huấn luyện.
- Trong mỗi đoạn yên tĩnh, 60 % số đo đầu dùng để huấn luyện, 20 % kế tiếp dùng để đặt ngưỡng (1,5 lần sai số lớn nhất), 20 % cuối dùng để kiểm tra.
- Tập huấn luyện được thêm nhiễu Gauss nhỏ (0,05 °C và 0,2 %RH) để mô hình không coi dao động 0,1 °C của cảm biến là điều lạ. Đây là cách xử lý lỗi báo sai của mô hình trên gateway nêu ở mục 3.5.2.

**Bảng 3.5. Kết quả huấn luyện mô hình TinyML cho Node 1** (03/12/2026, 23:13; `docs/evidence/T05/train-report.log`)

| Chỉ số | Giá trị |
|---|---|
| Số đo trong log | 3.157 |
| Số cửa sổ huấn luyện / đặt ngưỡng / kiểm tra | 1.470 / 471 / 475 |
| Kích thước mô hình `.tflite` | 4.392 byte (float32, chưa lượng tử hóa) |
| Báo sai trên cửa sổ yên tĩnh chưa dùng để huấn luyện | 0 / 475 |
| Cửa sổ bị gắn cờ trong khoảng cảm biến bị tác động | 127 / 651 (19,5 %) |
| Bắt được lỗi giả lập ±1,0 °C ở số đo mới nhất | 475 / 475 mỗi chiều |
| Bắt được lỗi giả lập ±5 %RH ở số đo mới nhất | 475 / 475 mỗi chiều |

Hai dòng cuối là lỗi do công cụ tự chèn vào cửa sổ kiểm tra, không phải lỗi đo được. Con số 19,5 % không phải tỉ lệ bắt đúng: trong 22 phút đó chỉ có vài lần nhảy đột ngột, phần lớn thời gian nhiệt độ thay đổi chậm và mô hình cố ý không báo.

**Xuất mô hình.** Công cụ chuyển mô hình Keras sang TensorFlow Lite rồi ghi ba file: `data/anomaly_autoencoder.tflite`, báo cáo `data/tinyml_report.json`, và `Things/Node_1/include/anomaly_model.h`. File `.h` chứa mô hình dưới dạng mảng byte, cùng kích thước cửa sổ, hai hệ số chia, ngưỡng và một véc-tơ tự kiểm tra kèm kết quả mà Python tính được.

**Chạy trên Node 1.** Firmware dùng thư viện `Chirale_TensorFLowLite` 2.0.0 (bản TensorFlow Lite Micro cho Arduino). `Things/Node_1/src/tinyml_detector.cpp` giữ 10 số đo gần nhất, tính đặc trưng giống hệt phía Python, gọi mô hình và trả về điểm. Node gửi kết quả trong gói ESP-NOW (thêm hai trường `inferenceState`, `inferenceScore`); Master in thêm vào dòng `TELEMETRY`; `serial_bridge` thêm hai khóa vào telemetry của node:

```json
{"temperature":28.6,"humidity":43.2,"tinyml_anomaly":0,"tinyml_score":0.015}
```

`cloud_connector` chuyển nguyên hai khóa này lên thiết bị `Room-Environment` trên CoreIOT. Vì gói ESP-NOW dài thêm 5 byte, cả ba mạch đã được nạp lại firmware cùng lúc.

Khi khởi động, node chạy véc-tơ tự kiểm tra và so với kết quả của Python. Dòng sau lấy từ cổng Serial của Node 1 thật sau khi nạp (03/12/2026, 23:22; `docs/evidence/T04/node1-boot.log`):

```
TINYML model: 4392 bytes, arena used: 1264 of 8192 bytes
TINYML SELF-TEST expected: 0.400176, got: 0.400176, inference: 248 us, PASS
deviceID: 1, sequence: 12, singleLed: 0, neoLed: 0, temperature: 28.6 °C, humidity: 43.0 %, tinyml: 1, score: 0.013
```

| Chỉ số trên Node 1 (ESP32-S3) | Giá trị |
|---|---|
| Kết quả tự kiểm tra | Python 0,400176; node 0,400176 |
| Thời gian một lần suy luận | 248 µs |
| Bộ nhớ tensor arena đã dùng | 1.264 / 8.192 byte |
| Kích thước firmware Node 1 (gồm TFLite Micro) | 756.033 byte, 22,6 % vùng ứng dụng |

Hạn chế:

- Một số đo nhảy sẽ nằm trong cửa sổ 10 số đo, nên một lần nhảy được báo trong khoảng 20 giây.
- Mô hình chỉ phát hiện thay đổi đột ngột; phòng nóng dần lên thì do RuleChain xử lý theo ngưỡng (mục 3.6.2).
- Dữ liệu huấn luyện mới có khoảng 100 phút của một buổi tối. Cần thu thêm nhiều giờ, gồm cả lúc bật tắt quạt, rồi huấn luyện lại.

**Thử trên Node 1 thật.** Lúc 23:32 ngày 03/12/2026, cảm biến DHT20 của Node 1 bị tác động bằng tay (độ ẩm từ 43 % lên 71 %, nhiệt độ từ 28,6 °C lên 31,0 °C). Mô hình trên node gắn cờ 44 số đo liên tiếp từ 23:32:29 đến 23:33:55, điểm cao nhất 180,75, rồi trở lại bình thường lúc 23:33:57 khi số đo ổn định. Trước đó, từ lúc nạp firmware (23:23), không số đo nào bị gắn cờ. Trích từ bus (`docs/evidence/T04/node1-anomaly.log`):

```
23:32:17|{"temperature":28.6,"humidity":43.2,"tinyml_anomaly":0,"tinyml_score":0.252}
23:32:29|{"temperature":28.7,"humidity":47.9,"tinyml_anomaly":1,"tinyml_score":7.332}
23:32:41|{"temperature":29.4,"humidity":64.3,"tinyml_anomaly":1,"tinyml_score":163.223}
23:33:57|{"temperature":30.8,"humidity":40.1,"tinyml_anomaly":0,"tinyml_score":0.795}
```

Trang gateway hiện kết quả của node ở dòng **On-device** trên thẻ `env-01`, ngay dưới dòng AI của gateway, và ghi nhật ký mỗi lần node bắt đầu báo bất thường. Lần thử thứ hai (23:39:33–23:42:17, 75 số đo bị gắn cờ, điểm cao nhất 149,05, độ ẩm lên 60,1 %) được quay lại từ trang này.

![Hình 3.9d](../evidence/T04/hinh-3-9d-on-device.png)

**Hình 3.9d. Trang gateway lúc Node 1 thật tự báo bất thường** (03/12/2026, khoảng 23:40): dòng On-device ghi "ANOMALY (5.34)", nhật ký ghi "On-device model flagged an anomalous reading on env-01" lúc 23:39:33, hai giây sau mô hình trên gateway. Clip `docs/evidence/T04/video-on-device-anomaly.mp4` (38 giây, tua nhanh 4 lần) quay từ lúc bình thường đến lúc trở lại bình thường.

## 3.6. Nền tảng CoreIOT

### 3.6.1. Device profile, template và dashboard (T11)

Thiết bị `Room-Environment` dùng device profile `BTL Room Environment`; profile này đặt RuleChain cùng tên làm Default rule chain. Các thiết bị con được tạo tự động khi gateway gửi `v1/gateway/connect`.

Dashboard `BTL Room Monitor` (file xuất `CoreIOT-Integrate/dashboard_room_monitor.json`) gồm 9 widget lấy từ thư viện widget của CoreIOT, dùng ba alias `Node 1`, `Node 2`, `Fan`:

| Widget | Loại | Nguồn dữ liệu |
|---|---|---|
| Header | HTML card | — |
| Temperature, Humidity | Value card | `Room-Environment` |
| Fan | Value card | `Room-Fan`, khóa `fan_on` |
| Fan control | Power button | RPC `setFan` tới `Room-Fan`, đọc lại `fan_on` |
| Temperature · Node 1, Humidity · Node 1 | Time series chart | `Room-Environment` |
| Temperature · Node 2 | Time series chart | `Room-Environment-2` |
| Alarms · Node 1 | Alarms table | `Room-Environment` |

Phần nhóm tự chỉnh: nút Power button mặc định gửi một giá trị boolean trần, nhóm sửa tham số thành `{"on": value}` cho khớp hợp đồng `setFan`; cấu hình đọc lại trạng thái từ telemetry `fan_on`, nên nút chỉ đổi khi quạt thật đã đổi.

> `[CẦN CHỐT]` T11 ghi "sử dụng template". Tôi không xác định được từ repo là dashboard này bắt đầu từ template nào của CoreIOT. Nhóm cần ghi rõ: tên template gốc (nếu có) và những gì đã thêm hoặc sửa. Nếu dashboard dựng từ đầu bằng widget có sẵn thì viết đúng như vậy.

![Dashboard quạt tắt](../evidence/T08/hinh-3-5-dashboard-quat-tat.jpg)
![Dashboard quạt bật](../evidence/T08/hinh-3-5-dashboard-quat-bat.jpg)

**Hình 3.10a. Bấm nút Fan control trên dashboard, quạt thật chuyển từ OFF sang ON** (03/12/2026; ảnh động `docs/evidence/T08/dashboard-bat-tat-quat.gif` ghi 5 lần bật/tắt). Nhiệt độ và độ ẩm trong ảnh là số cũ 17 giờ vì chưa cắm board.

![Hình 3.10](../evidence/T11/hinh-3-10-dashboard.jpg)

**Hình 3.10. Dashboard `BTL Room Monitor` với số đo từ Node 1 thật** (03/12/2026, 21:55, chế độ Realtime 15 phút). Clip bấm nút trên dashboard và quạt đổi trạng thái: video demo 01:06.

### 3.6.2. RuleChain (T12) và cảnh báo notification (T13)

RuleChain `BTL Room Environment` (file xuất `CoreIOT-Integrate/room_environment_rule_chain.json`, script của từng node trong `CoreIOT-Integrate/rulechain/`) có 11 node:

| Node | Loại | Việc làm |
|---|---|---|
| Telemetry only | Message Type Filter | Chỉ cho bản tin Post telemetry đi tiếp |
| Save Timeseries | Save Timeseries | Lưu số đo |
| Room-Environment | Script Filter | Chỉ nhận bản tin của `Room-Environment` có `temperature` là số hữu hạn |
| Temperature above 30 C | Script Filter | `msg.temperature > 30` |
| Temperature below 29 C | Script Filter | Chạy khi nhánh trên sai: `msg.temperature < 29` |
| Build fan ON command / Build fan OFF command | Script Transformation | Tạo bản tin RPC `{method: "setFan", params: {on: true}}` hoặc `on: false` |
| Target Room-Fan | Change Originator | Đổi nơi nhận sang thiết bị `Room-Fan` |
| Send setFan RPC | RPC Call Request | Gửi lệnh xuống gateway |
| Raise ROOM_OVERHEAT | Create Alarm | Alarm loại `ROOM_OVERHEAT`, mức Critical, chi tiết là số đo mới nhất |
| Clear ROOM_OVERHEAT | Clear Alarm | Xóa alarm khi nhiệt độ dưới 29 °C |

Điều kiện kích hoạt:

| Nhiệt độ Node 1 | Quạt | Alarm |
|---|---|---|
| Trên 30 °C | Gửi `setFan on=true` một lần, lúc alarm được tạo | Tạo (hoặc cập nhật) `ROOM_OVERHEAT` |
| Từ 29 đến 30 °C | Giữ nguyên | Giữ nguyên |
| Dưới 29 °C | Gửi `setFan on=false` một lần, lúc alarm được xóa | Xóa |

Khoảng 29–30 °C là vùng trễ để quạt không bật tắt liên tục khi nhiệt độ dao động quanh ngưỡng. Hai node dựng lệnh quạt nối sau hai node alarm: nhánh `Created` của Create Alarm dẫn tới lệnh bật, nhánh `Cleared` của Clear Alarm dẫn tới lệnh tắt. Lệnh vì vậy chỉ phát khi nhiệt độ vượt qua ngưỡng, không lặp ở mỗi mẫu, và lệnh bật tắt bằng tay giữ nguyên cho tới lần vượt ngưỡng kế tiếp. Bản đầu gửi lại lệnh ở mỗi mẫu; khi chạy với node thật ngày 03/12/2026, cách đó ghi đè lệnh tay trong vòng một giây nên đã đổi. Hạn chế: nếu lệnh ở lần vượt ngưỡng bị lỗi, RuleChain không gửi lại.

Hai node alarm đứng trước node Change Originator, nên alarm thuộc về `Room-Environment`. Nhóm không dùng alarm rule của device profile, vì chain riêng này không có node Device Profile nên rule đó sẽ không bao giờ chạy.

**Notification (T13).** Trong Notification Center, notification rule `Room overheat` có trigger là Alarm, chỉ bắt sự kiện tạo mới, lọc loại `ROOM_OVERHEAT`, gửi Web notification cho tenant admin. Khi phòng còn nóng, các mẫu sau chỉ cập nhật alarm cũ, nên mỗi đợt nóng cho một thông báo từ rule này. Rule mặc định `New alarm` của CoreIOT vẫn đang bật, nên thực tế mỗi alarm cho hai thông báo; tắt rule mặc định trước khi chụp minh chứng nếu muốn đúng một thông báo.

Đã thử ngày 02/12/2026 bằng **số đo giả** gửi qua gateway: 32 °C tạo alarm, 28 °C xóa alarm, và quạt thật bật/tắt theo lệnh `setFan`. Ngày 03/12/2026 đã thử với nhiệt độ đo từ DHT20 thật (làm nóng cảm biến): Node 1 vượt 30 °C lúc 22:09:39 và 22:18:18, mỗi lần RuleChain gửi đúng một lệnh bật và quạt xác nhận sau khoảng 1,2–1,3 giây; khi xuống dưới 29 °C lúc 22:17:48 và 22:20:44, mỗi lần gửi đúng một lệnh tắt. Lúc nhiệt độ dao động quanh 28,9–29,0 °C không có lệnh nào phát thêm (Hình 4.1).

![Hình 3.11](../evidence/T12/hinh-3-11-rulechain.jpg)

**Hình 3.11. Sơ đồ RuleChain `BTL Room Environment` trên CoreIOT** (bản 4, chụp 03/12/2026 sau khi nối lệnh quạt vào nhánh `Created` và `Cleared`; hai node cuối `Target Room-Fan` và `Send setFan RPC` nằm ngoài mép phải). Clip làm nóng DHT20 và quạt tự bật (43 giây): `docs/evidence/T12/video-qua-nhiet-quat-tu-bat.mp4`.

![Hình 3.12](../evidence/T13/hinh-3-12-alarm.jpg)

**Hình 3.12. Bốn alarm `ROOM_OVERHEAT` mức Critical của `Room-Environment`, đã được xóa tự động.** Hai alarm ngày 03/12/2026 (22:09:39 và 22:18:18) sinh từ nhiệt độ DHT20 thật khi cảm biến bị làm nóng; hai alarm ngày 02/12 sinh từ số đo giả.

![Hình 3.12b](../evidence/T13/hinh-3-12b-rule-buoc1.jpg)
![Hình 3.12c](../evidence/T13/hinh-3-12b-rule-buoc2.jpg)

**Hình 3.12b. Cấu hình notification rule `Room overheat`**: trigger Alarm, người nhận Tenant administrators, lọc loại `ROOM_OVERHEAT`, thông báo khi alarm được tạo. Danh sách rule: `docs/evidence/T13/danh-sach-notification-rule.jpg`.

![Hình 3.13](../evidence/T13/hinh-3-13-thong-bao-inbox.jpg)

**Hình 3.13. Thông báo web nhận được trong Notification center.** Sáu dòng trên cùng (03/12/2026, 22:09–22:20) thuộc hai đợt nóng thật. Mỗi alarm có hai dòng "New alarm" vì rule mặc định `New alarm` còn bật, và có thêm dòng "cleared" từ rule mặc định.

### 3.6.3. Cập nhật firmware OTA (T14)

Không thực hiện. Node hiện không nối Wi-Fi, trong khi OTA của CoreIOT cần node có kết nối MQTT trực tiếp. ESP-NOW và Wi-Fi dùng chung một kênh vô tuyến, nên khi node nối router thì Master cũng phải chuyển sang kênh của router. Quy trình dự kiến được ghi ở `CoreIOT-Integrate/OTA.md`.

## 3.7. Các tính năng nâng cao

### 3.7.1. Tự triển khai ThingsBoard local (N07)

Ngoài CoreIOT, nhóm tự dựng một máy chủ ThingsBoard Community Edition 4.2.1.1 ngay trên máy gateway và cho hệ thống chạy song song với cả hai máy chủ. Mục đích là hệ thống vẫn có dashboard, rule chain và cảnh báo khi mất Internet, và nhóm kiểm chứng được rằng cấu hình đã xuất từ CoreIOT dựng lại được trên một máy chủ khác.

**Triển khai.** File `thingsboard/docker-compose.yml` chạy image `thingsboard/tb-postgres:4.2.1.1` (ThingsBoard kèm PostgreSQL trong một container), dữ liệu nằm trong volume Docker. Hai cổng chỉ mở trên loopback: giao diện web ở `127.0.0.1:8090`, MQTT ở `127.0.0.1:1884` (cổng 1883 đã dành cho Mosquitto nội bộ). Mật khẩu mặc định của tài khoản tenant và sysadmin được đổi sang giá trị ngẫu nhiên, lưu trong `thingsboard/.env` không đưa lên git.

**Dựng lại cấu hình.** Script `thingsboard/provision.py` gọi REST API của ThingsBoard để tạo lại đúng những gì đang có trên CoreIOT, từ chính các file đã xuất:

| Đối tượng | Nguồn | Ghi chú |
|---|---|---|
| Rule chain `BTL Room Environment` | `CoreIOT-Integrate/room_environment_rule_chain.json` | 11 node, không sửa node nào |
| Device profile `BTL Room Environment` | tạo mới | Default rule chain trỏ vào chain trên |
| `Room-Environment`, `Room-Environment-2`, `Room-Fan`, `Room-AI` | tên trong `config.example.json` | Chỉ `Room-Environment` dùng profile riêng |
| Gateway `BTL Room Gateway` | tạo mới | Bật cờ Is gateway |
| Dashboard `BTL Room Monitor` | `CoreIOT-Integrate/dashboard_room_monitor.json` | Không sửa widget nào |

Script chạy lại được nhiều lần: đối tượng đã có thì bỏ qua (`docs/evidence/N07/deploy.log`). Khi import rule chain, trường `version` trong file xuất phải thay bằng số phiên bản của chain vừa tạo, nếu không máy chủ trả lỗi 409.

**Kết nối.** Không sửa mã `cloud_connector.py`. Một tiến trình thứ hai của nó chạy với `CoreIOT-Integrate/config.thingsboard-local.json` (host `127.0.0.1`, cổng 1884, hàng đợi SQLite riêng), song song với tiến trình đang gửi lên CoreIOT. Hai tiến trình cùng đọc một bus MQTT nội bộ, nên mỗi số đo lên cả hai máy chủ. Lệnh quạt từ máy chủ nào thì tiến trình của máy chủ đó trả lời, vì mỗi lệnh mang `request_id` riêng.

![Hình 3.14](../evidence/N07/devices-local.png)

**Hình 3.14. Danh sách thiết bị trên ThingsBoard local** (10/12/2026): gateway và bốn thiết bị con đều Active; các thiết bị Inactive bên dưới là dữ liệu mẫu có sẵn của ThingsBoard.

![Hình 3.15](../evidence/N07/dashboard-local.png)

**Hình 3.15. Dashboard `BTL Room Monitor` chạy trên ThingsBoard local** với số đo thật từ Node 1 và Node 2. Góc dưới phải ghi phiên bản ThingsBoard 4.2.1.1; dòng "COREIOT" ở tiêu đề là chữ trong widget của dashboard đã xuất. Đỉnh 32 °C lúc 16:01 là mẫu thử ở dưới.

![Hình 3.16](../evidence/N07/rulechain-local.png)

**Hình 3.16. Rule chain `BTL Room Environment` sau khi import vào ThingsBoard local.**

**Thử vòng tự động.** Lúc 16:01:58 ngày 10/12/2026, một mẫu 32 °C được gửi thẳng vào thiết bị `Room-Environment` của ThingsBoard local (không qua bus, nên CoreIOT không nhận mẫu này). Rule chain local tạo alarm `ROOM_OVERHEAT` mức Critical sau 0,1 giây và gửi lệnh bật quạt; quạt Xiaomi thật xác nhận bật sau 1,0 giây. Mẫu thật kế tiếp (28,8 °C) xóa alarm sau 1,8 giây và quạt tắt. Trích từ bus (`docs/evidence/N07/fan-rpc-bus.log`):

```text
16:01:58.801 iot/fan-01/rpc/request  {"method":"setFan","params":{"on":true}, ...}
16:01:59.828 iot/fan-01/rpc/response {"data":{"success":true,"fan_on":true}}
16:02:00.430 iot/fan-01/rpc/request  {"method":"setFan","params":{"on":false}, ...}
16:02:01.244 iot/fan-01/rpc/response {"data":{"success":true,"fan_on":false}}
```

Video demo có đoạn N07 từ 03:55: log triển khai, danh sách thiết bị, rule chain, và từ 04:16 là dashboard local lúc gửi một mẫu thử 32 °C thứ hai (16:18:23), alarm được tạo rồi xóa và quạt bật rồi tắt.

**Giới hạn.** Khi nhiệt độ thật vượt ngưỡng, cả CoreIOT lẫn ThingsBoard local đều gửi lệnh quạt, nên quạt nhận hai lệnh giống nhau; lệnh thứ hai không đổi trạng thái. Notification rule `Room overheat` chưa được dựng trên bản local. Log của tiến trình thứ hai vẫn ghi chữ "CoreIOT" vì dùng chung mã.

### 3.7.2. Các tính năng nâng cao khác

Không thực hiện. `[CẦN CHỐT]` xem ghi chú N06 ở Bảng B.

---

# Chương 4. Đo đạc và thử nghiệm hệ thống

> Chương này chưa có số đo nào từ phần cứng thật. Dưới đây là kịch bản và cách lấy số liệu; mọi ô kết quả để trống cho đến khi nhóm chạy. Số liệu duy nhất đang có là kết quả AI trên dữ liệu mô phỏng, và được ghi rõ như vậy.

## 4.1. Môi trường và kịch bản thử nghiệm

Môi trường: `[ĐIỀN]` phòng thử (kích thước), khoảng cách từ mỗi node đến Master, có vật cản hay không, router Wi-Fi và nhà mạng, ngày giờ thử.

Thiết bị: 2 node, 1 Master cắm USB vào máy Mac, 1 quạt Xiaomi cùng mạng LAN. Các module `serial_bridge`, `xiaomi_fan`, `cloud_connector`, `web_ui`, `logger`, `ai_engine` cùng chạy. `logger` ghi toàn bộ bus vào `data/bus.sqlite3`, là nguồn số liệu chính.

| Mã | Kịch bản | Cách thực hiện | Mục tiêu kiểm chứng |
|---|---|---|---|
| K1 | Vận hành liên tục | Để hệ thống chạy `[ĐIỀN]` giờ (đề xuất tối thiểu 1 giờ, tốt hơn là qua đêm) | G1, G2, G4 |
| K2 | Vượt ngưỡng nhiệt | Làm nóng DHT20 (máy sấy tóc ở xa, hoặc áp tay) cho vượt 30 °C, rồi để nguội dưới 29 °C; lặp 5–10 lần | G5 |
| K3 | Điều khiển tay | Bấm nút trên trang gateway 10–20 lần, ghi thời gian đến khi có `rpc/response` | G6 |
| K4 | Điều khiển từ dashboard | Bấm nút Power trên CoreIOT 10–20 lần | G6 |
| K5 | Mất Internet | Ngắt mạng của máy Mac 5 phút rồi nối lại | G8 |
| K6 | Mất quạt | Rút điện quạt rồi gửi lệnh | Lệnh trả `fan_unreachable`, không báo thành công giả |
| K7 | Rút cáp Master | Rút USB 30 giây rồi cắm lại | `serial_bridge` tự nối lại |
| K8 | Bất thường | Node 2 chạy vòng lặp; với Node 1 tự tạo bất thường | G7 |
| K9 | Tầm xa ESP-NOW | Đặt Node 1 ở 1 m, 5 m, 10 m, qua một bức tường; mỗi vị trí 5 phút | G4 |

## 4.2. Kết quả đo đạc

Cách tính từng chỉ số:

- **Tỉ lệ mất số đo node → gateway.** Dòng `TELEMETRY` không có số thứ tự, nên ước lượng bằng số lượng: số đo kỳ vọng = thời gian chạy (giây) / 2; tỉ lệ mất = 1 − (số bản tin `iot/env-0x/telemetry` trong `logger`) / (số kỳ vọng). Cách này gộp cả mất gói ESP-NOW lẫn dòng Serial hỏng và sai lệch đồng hồ của node. Với Node 1, số đo 0.0/0.0 (đọc cảm biến lỗi) không được đăng, nên phải đếm riêng bằng topic `state`.
- **Độ trễ vượt ngưỡng → quạt bật.** Trong `logger`: `ts_ms` của bản tin `iot/env-01/telemetry` đầu tiên có `temperature > 30` đến `ts_ms` của `iot/fan-01/rpc/response` có `success=true` kế tiếp.
- **Độ trễ điều khiển tay.** `ts_ms` của `iot/fan-01/rpc/request` đến `ts_ms` của `rpc/response` cùng `request_id`.
- **Độ trễ số đo → dashboard.** Không đo được chỉ bằng `logger`, vì dấu thời gian trên CoreIOT là lúc gateway nhận. Cách khả thi: quay video màn hình có cả trang gateway và dashboard, đếm khung hình giữa hai lần cập nhật.
- **Gửi bù khi mất mạng.** So số bản tin telemetry trong `logger` trong khoảng mất mạng với số điểm dữ liệu trên CoreIOT trong cùng khoảng.

Mẫu truy vấn:

```sh
sqlite3 gateway/data/bus.sqlite3 \
  "SELECT topic, COUNT(*), MIN(ts_ms), MAX(ts_ms) FROM messages WHERE topic LIKE 'iot/env-%/telemetry' GROUP BY topic;"
```

**Bảng 4.1. Tổng hợp kết quả đo đạc**

| STT | Chỉ số đo | Số lần đo | Trung bình | Min / Max | Mục tiêu |
|---|---|---|---|---|---|
| 1 | Tỉ lệ mất số đo Node 1 → gateway (%) | 1.279 số đo trong 42,6 phút (03/12/2026, 21:43–22:25) | 0 | khoảng cách giữa hai số đo: trung vị 2,0 s, lớn nhất 2,6 s | G4 |
| 2 | Tỉ lệ mất số đo Node 2 → gateway (%) | 1.277 số đo trong 42,6 phút (cùng buổi) | khoảng 0,2 (thiếu 2 so với 1.279 kỳ vọng) | khoảng cách: trung vị 2,0 s, lớn nhất 6,0 s | G4 |
| 3 | Độ trễ vượt ngưỡng → quạt xác nhận bật (s) | 2 (03/12/2026, DHT20 thật) | 1,25 | 1,18 / 1,31 | G5 |
| 4 | Độ trễ nút trên trang gateway → quạt xác nhận (s) | 10 (03/12/2026) | 0,68 (trung vị 0,62) | 0,61 / 0,83 | G6 |
| 5 | Độ trễ lệnh từ dashboard, chặng gateway → quạt xác nhận (s) | 10 (03/12/2026) | 0,61 (trung vị 0,61) | 0,61 / 0,62 | G6 |
| 6 | Thời gian từ số đo vượt ngưỡng đến khi có thông báo web (s) | 1 (03/12/2026, 22:18:18) | 0,21 | alarm được tạo sau 0,20 và 0,25 s ở hai đợt | — |
| 7 | Số mẫu mất sau khi ngắt Internet (lần ngắt ngoài ý muốn dài 16 phút 22 giây, 21:17:34–21:33:56 ngày 03/12/2026) | 492 số đo nhiệt độ của Node 1 có trên CoreIOT trong khoảng mất mạng, so với 491 kỳ vọng | 0 | khoảng trống lớn nhất 2,5 s | G8: 0 |
| 8 | AI, dữ liệu mô phỏng Node 2: recall / tỉ lệ báo sai | 1 lần huấn luyện, 170 mẫu kiểm tra | 100 % / 0 % | — | G7 |
| 9 | AI, Node 2 thật: recall / tỉ lệ báo sai | 1 lần huấn luyện, 196 mẫu kiểm tra (03/12/2026) | 100 % / 0 % | — | G7 |
| 10 | AI, Node 1 thật: tỉ lệ báo trong lúc làm nóng / tỉ lệ báo sai lúc phòng yên | 360 và 599 số đo (03/12/2026, sau huấn luyện) | 69 % / 7,2 % | — | G7 |
| 11 | Tỉ lệ mất số đo theo khoảng cách (1 m / 5 m / 10 m / qua tường) | `[MINH CHỨNG]` | | | G4 |

Mẫu yêu cầu chỉ số "Thời gian cập nhật OTA"; nhóm không làm OTA nên bỏ dòng này.

![Hình 4.1](../evidence/do-dac/hinh-4-1-nhiet-do-quat.png)

**Hình 4.1. Nhiệt độ Node 1 (DHT20 thật, được làm nóng bằng tay) và trạng thái quạt, 22:05–22:23 ngày 03/12/2026**, vẽ từ `bus.sqlite3`. Quạt tự bật khi nhiệt độ vượt 30 °C (22:09:39 và 22:18:18) và tự tắt khi xuống dưới 29 °C (22:17:48 và 22:20:44). Các lần bật tắt ngắn trước 22:09 và quanh 22:12 là lệnh tay từ dashboard trong lúc quay clip; lần tắt lúc 22:09:55 không có lệnh nào trên bus, tức quạt được tắt từ bên ngoài gateway.

Cách tính dòng 1–3 của Bảng 4.1: bản tin `TELEMETRY` không có số thứ tự, nên tỉ lệ mất được ước lượng bằng cách so số bản tin nhận được với số kỳ vọng theo chu kỳ 2 giây. Node 2 gửi không đều nhịp (khoảng cách từ 0 đến 4 giây, trung bình 2 giây), nên với Node 2 không tách được gói mất khỏi gói trễ. Độ trễ ở dòng 3 tính từ lúc gateway nhận số đo đầu tiên trên 30 °C đến lúc module quạt trả lời thành công, gồm cả chặng lên CoreIOT và về.

![Hình 4.2](../evidence/do-dac/hinh-4-2-do-tre-lenh-quat.png)

**Hình 4.2. Độ trễ 20 lệnh `setFan` với quạt Xiaomi thật (K3, K4)**, tính từ `rpc/request` đến `rpc/response` trong `bus.sqlite3`; số liệu gốc ở `docs/evidence/do-dac/do-tre-lenh-quat.csv`. Cả 20 lệnh đều thành công. Dòng 4 đo trọn đường đi (thời gian HTTP của `POST /api/fan` là 0,62–0,82 s). Dòng 5 chỉ đo chặng gateway → quạt: chặng trình duyệt → CoreIOT → gateway không có dấu thời gian nên chưa đo; trên dashboard, nút đổi trạng thái trong vòng 5 s sau khi bấm. `[MINH CHỨNG]` muốn có con số trọn đường thì quay video màn hình và đếm khung hình.

## 4.3. Đánh giá

Đối chiếu với mục tiêu ở mục 1.3 (số liệu ngày 03/12/2026, một phòng, các mạch đặt cách nhau dưới 1 m):

| Mục tiêu | Kết quả | Đánh giá |
|---|---|---|
| G1 | Hai node, Master, gateway và quạt cùng chạy (Hình 3.2, 3.7) | Đạt |
| G2 | Khoảng cách trung vị giữa hai số đo là 2,0 s ở cả hai node | Đạt; Node 2 gửi không đều nhịp (0–4 s) |
| G3 | Chưa đo: bản tin không mang thời điểm gửi của node | Chưa có số liệu |
| G4 | Node 1 mất 0 %, Node 2 khoảng 0,2 % trong 42,6 phút | Đạt so với ngưỡng đề xuất 5 %, mới đo ở khoảng cách gần |
| G5 | 1,18 và 1,31 s | Đạt so với ngưỡng đề xuất 10 s, mới có 2 lần đo |
| G6 | Trung bình 0,68 s (trang gateway) và 0,61 s (chặng gateway của lệnh từ dashboard) | Đạt |
| G7 | Node 2: recall 100 %, báo sai 0 %. Node 1: báo sai 7,2 % lúc phòng yên | Node 2 đạt; Node 1 chưa đạt mức báo sai 5 % |
| G8 | Không mất số đo nào sau 16 phút mất mạng | Đạt, nhưng xem ghi chú dưới |

Ba điểm cần đọc cùng bảng trên:

- G8 chỉ đạt sau khi sửa `cloud_connector`. Bản đầu gửi từng số đo một nên không gửi bù kịp: sau lần mất mạng, CoreIOT trễ 25 phút cho tới khi connector được sửa để gửi gộp 50 số đo mỗi bản tin (hàng đợi 3.181 số đo vơi trong khoảng 30 giây).
- Kết quả AI của Node 2 là bài toán dễ vì bất thường cài sẵn lệch rất xa. Kết quả của Node 1 cho thấy mô hình huấn luyện trên 15 phút dữ liệu phẳng chưa dùng được cho cảm biến thật.
- Chưa đo: vận hành qua đêm, tỉ lệ mất số đo theo khoảng cách và qua tường (dòng 11), độ trễ node → gateway (G3).

Các điểm đã biết trước, cần xác nhận lại bằng số đo:

- Độ trễ điều khiển quạt có sàn do thiết kế: module quạt đọc lại trạng thái sau khi gửi lệnh, và miIO qua Wi-Fi mất thêm thời gian. Độ trễ vượt ngưỡng còn cộng thêm tối đa 2 giây chờ mẫu kế tiếp.
- Lỗi đã gặp khi phát triển và cách xử lý:
  - Quạt đổi địa chỉ IP sau khi router cấp lại, lệnh báo `fan_unreachable`. Khắc phục: module tự dò lại quạt trên LAN bằng token (commit `197875d`).
  - Nhập file RuleChain báo `UnrecognizedPropertyException: preserveOriginatorIfCustomer` ở node Change Originator. Khắc phục: bỏ trường này khỏi file xuất.
  - Hai chương trình cùng dùng một token gateway (connector và trang demo) tranh nhau RPC. Khắc phục: chỉ chạy một client cho mỗi token.
  - Isolation Forest báo sai khoảng 20 % số đo bình thường hoặc bỏ sót toàn bộ bất thường. Khắc phục: đổi sang One-Class SVM.

---

# Chương 5. Kết luận và hướng mở rộng

## 5.1. Kết quả đạt được

Trạng thái ngày 03/12/2026. "Hoàn thành" ở đây nghĩa là có mã và đã chạy; cột cuối ghi mức độ đã kiểm chứng với thiết bị thật. Cập nhật lại sau khi thu minh chứng.

| Tính năng | Trạng thái | Đã kiểm chứng với thiết bị thật |
|---|---|---|
| F01 Node 1 đo và gửi ESP-NOW | Hoàn thành | Đã nạp và chạy; chưa lưu log |
| F02 Node 2 dữ liệu giả | Hoàn thành | Đã nạp và chạy; chưa lưu log |
| F03 Master chuyển tiếp | Hoàn thành | Đã chạy; chưa lưu log |
| F04 Trang web trên Master | Một phần | Mới biên dịch, chưa nạp |
| F05 Tổng hợp và gửi lên CoreIOT | Hoàn thành | Đã chạy với số đo giả; chưa chạy trọn với node thật |
| F06 Điều khiển quạt từ CoreIOT | Hoàn thành | Đã chạy với quạt Xiaomi thật |
| F07 Trang gateway | Hoàn thành | Đã chạy với quạt thật; chưa có số đo node thật |
| F08 Phát hiện bất thường | Một phần | Chỉ với dữ liệu mô phỏng; chưa lên CoreIOT |
| F09 Dashboard | Hoàn thành | Chưa có widget AI |
| F10 Tự bật/tắt quạt | Hoàn thành | Đã chạy với số đo giả và quạt thật |
| F11 Cảnh báo quá nóng | Hoàn thành | Đã chạy với số đo giả |
| F12 OTA | Chưa thực hiện | — |

## 5.2. Hạn chế

- Node 2 không có cảm biến thật; hệ thống chỉ có một điểm đo thật.
- Số đo không có số thứ tự gói khi tới gateway, nên tỉ lệ mất gói chỉ ước lượng được.
- Firmware không gửi lại số đo bị mất; Master phát lệnh có đích không hợp lệ tới mọi node.
- Dấu thời gian của số đo là lúc gateway nhận, không phải lúc node đo.
- Không có chế độ Auto/Manual: lệnh tay bị luật tự động ghi đè ở số đo kế tiếp.
- Luật chỉ chạy trên CoreIOT: mất Internet thì quạt không tự bật/tắt, dù giám sát và điều khiển tay tại chỗ vẫn chạy.
- Alarm xét từng mẫu, chưa có điều kiện "quá ngưỡng liên tục N giây"; mất dữ liệu không sinh cảnh báo.
- Mô hình AI chỉ bắt bước nhảy đột ngột, và mới được đánh giá trên dữ liệu mô phỏng có bất thường rất lộ.
- Bảo mật: trang web trên Master chỉ được bảo vệ bằng mật khẩu Wi-Fi và dùng HTTP thường; trang gateway không có đăng nhập; ba mạch dùng chung một khóa ESP-NOW nằm trong firmware, nên lộ một mạch là lộ khóa của cả ba.
- Quy mô thử nghiệm: một phòng, thời gian ngắn, `[ĐIỀN]` sau khi đo.

## 5.3. Hướng mở rộng

- Thêm chế độ Auto/Manual vào hợp đồng `setFan` và RuleChain.
- Chuyển luật bật/tắt quạt thành một module trên gateway để chạy được khi mất Internet, CoreIOT giữ vai trò giám sát.
- Thêm số thứ tự gói và cờ hợp lệ vào dòng `TELEMETRY` để đo chính xác tỉ lệ mất gói.
- Làm OTA cho node (T14): cho node nối Wi-Fi, đồng bộ kênh ESP-NOW với router.
- Thêm cảm biến thật cho Node 2 (CO₂, ánh sáng) và luật "phòng bí", "chế độ ngủ".
- Thêm node đọc đai nhịp tim qua BLE (T03) dưới dạng một module mới, không sửa module cũ.
- Điều khiển mức gió của quạt; thêm adapter cho máy lọc không khí và máy lạnh.
- Cảnh báo mất cảm biến khi không có số đo quá 2 phút.
- Dùng khóa ESP-NOW riêng cho từng node và thêm số thứ tự gói để chống phát lại ở tầng ứng dụng.

---

# Chương 6. Hướng dẫn sử dụng mã nguồn

> Mẫu yêu cầu chương này đồng bộ với `README.md` trên GitHub. `README.md` ở gốc repo đã được tạo ngày 03/12/2026, tóm tắt chương này.

## 6.1. Đường dẫn và cấu trúc thư mục

Kho mã nguồn: https://github.com/tranlephu1207/iot-261-assignment

```
iot-261-assignment/
├── Things/                     # firmware (PlatformIO)
│   ├── Master/                 # ESP-NOW ⇄ USB Serial, webserver (T06, T07)
│   ├── Node_1/                 # node DHT20 (T06)
│   ├── Node_2/                 # node dữ liệu giả (T06)
│   ├── GetMacAdd/              # đọc địa chỉ MAC của mạch
│   └── Gateway/                # công cụ gõ lệnh Serial bằng tay
├── gateway/                    # IoT Gateway trên PC (T08, T09, T10)
│   ├── docker-compose.yml      # broker Mosquitto
│   ├── common/                 # client MQTT và cấu hình dùng chung
│   ├── serial_bridge/          # Master ⇄ bus
│   ├── xiaomi_fan/             # quạt Xiaomi qua miIO
│   ├── fan_adapter/            # "quạt" là LED của Node 1
│   ├── web_ui/                 # trang giám sát và điều khiển (T10)
│   ├── logger/                 # ghi bus vào SQLite
│   ├── ai_engine/              # huấn luyện và chạy phát hiện bất thường (T09)
│   ├── tools/fake_master.py    # giả lập Master khi không có mạch
│   └── tests/
├── CoreIOT-Integrate/          # bus ⇄ CoreIOT và cấu hình CoreIOT (T08, T11, T12, T13)
│   ├── cloud_connector.py
│   ├── dashboard_room_monitor.json
│   ├── room_environment_rule_chain.json, room_fan_rule_chain.json
│   ├── rulechain/              # script của các node RuleChain
│   └── README.md, RULECHAIN.md, OTA.md
├── docs/                       # báo cáo và minh chứng
└── PROJECT.md                  # tài liệu thiết kế
```

## 6.2. Yêu cầu môi trường

Phần cứng: 3 mạch YoloUNO (ESP32-S3), 1 cảm biến DHT20, 1 máy tính (đã thử trên macOS), 1 quạt Mi Smart Standing Fan 2 Lite cùng mạng LAN với máy tính (không có quạt thì dùng `fan_adapter`).

Phần mềm:

| Thành phần | Phiên bản |
|---|---|
| PlatformIO (VS Code extension hoặc CLI) | `[ĐIỀN]` phiên bản đang dùng |
| Python | 3.10 trở lên |
| Docker Desktop | để chạy Mosquitto 2 |
| `paho-mqtt` | ≥ 2.1, < 3 |
| `pyserial` | ≥ 3.5, < 4 |
| `python-miio` | ≥ 0.5.12, < 0.6 |
| `python-dotenv` | ≥ 1, < 2 |
| `scikit-learn` | ≥ 1.5, < 2 |
| `pytest` (chỉ để chạy test) | ≥ 8, < 9 |

Tài khoản CoreIOT tại https://app.coreiot.io.

## 6.3. Cài đặt và cấu hình

**Firmware.**
1. Nạp `Things/GetMacAdd` lên từng mạch để đọc địa chỉ MAC.
2. Ghi MAC của hai node vào `Things/Master/include/global.h` (`node1Mac`, `node2Mac`); ghi MAC của Master vào `masterMac` trong `src/global.cpp` của `Node_1` và `Node_2`.
3. Chép `Things/Master/include/web_config.example.h` thành `web_config.h`, đặt tên Wi-Fi và mật khẩu ít nhất 8 ký tự. File này không đưa lên git.
4. Chép `Things/shared/espnow_keys.example.h` thành `espnow_keys.h` và thay hai khóa 16 byte (ví dụ lấy từ `openssl rand -hex 16`). Ba mạch phải nạp cùng một file khóa. File này không đưa lên git.

**Gateway.**

```sh
git clone https://github.com/tranlephu1207/iot-261-assignment.git
cd iot-261-assignment/gateway
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
cp .env.example .env
```

Sửa `.env`: đặt `LOCAL_MQTT_PASSWORD`, `SERIAL_PORT` (tìm bằng `ls /dev/cu.*` sau khi cắm Master), `XIAOMI_FAN_IP` và `XIAOMI_FAN_TOKEN` (lấy sau khi ghép quạt trong Mi Home).

Tạo tài khoản broker và khởi động:

```sh
docker compose run --rm mosquitto mosquitto_passwd -c -b /mosquitto/config/passwd gateway MAT_KHAU
docker compose up -d
```

**CoreIOT.**
1. Tạo thiết bị `BTL Room Gateway`, bật **Is gateway**, chép access token.
2. Nhập `CoreIOT-Integrate/room_environment_rule_chain.json` (Rule chains → Import).
3. Tạo device profile `BTL Room Environment` với Default rule chain là chain vừa nhập; sau khi gateway chạy lần đầu, gán profile này cho `Room-Environment`.
4. Nhập `CoreIOT-Integrate/dashboard_room_monitor.json` (Dashboards → Import) và trỏ ba alias về đúng thiết bị.
5. Tạo notification rule `Room overheat` theo mục 3 của `CoreIOT-Integrate/RULECHAIN.md`.

**Cloud connector.**

```sh
cd ../CoreIOT-Integrate
cp config.example.json config.json
```

Trong `config.json`, khai các thiết bị:

```json
"devices": {
  "env-01": "Room-Environment",
  "env-02": "Room-Environment-2",
  "fan-01": "Room-Fan",
  "ai-01": "Room-AI"
}
```

Đặt token trong `CoreIOT-Integrate/.env` dạng `export COREIOT_GATEWAY_TOKEN=...`. Các file `.env`, `config.json`, `web_config.h`, `espnow_keys.h` đều nằm trong `.gitignore`; repo chỉ chứa file mẫu.

## 6.4. Biên dịch, nạp và vận hành

Nạp firmware (lặp lại cho `Node_1`, `Node_2`, `Master`):

```sh
cd Things/Node_1
pio run -e yolo_uno -t upload
pio device monitor -b 115200
```

Thứ tự khởi động, mỗi dòng một cửa sổ terminal:

| # | Thư mục | Lệnh | Sẵn sàng khi |
|---|---|---|---|
| 1 | `gateway/` | `docker compose up -d` | `docker compose ps` báo `running` |
| 2 | — | Cấp nguồn hai node, cắm Master vào USB | Serial của Master in dòng `TELEMETRY` |
| 3 | `gateway/` | `.venv/bin/python -m serial_bridge` | Có dòng telemetry |
| 4 | `gateway/` | `.venv/bin/python -m xiaomi_fan` (hoặc `-m fan_adapter`, không chạy cả hai) | `xiaomi-fan connected to broker` |
| 5 | `CoreIOT-Integrate/` | `set -a; . ../gateway/.env; . ./.env; set +a` rồi `../gateway/.venv/bin/python cloud_connector.py` | `Local broker connected` và `CoreIOT connected` |
| 6 | `gateway/` | `.venv/bin/python -m web_ui` | `Gateway page at http://127.0.0.1:8770/` |
| 7 | `gateway/` | `.venv/bin/python -m logger` | Bắt đầu ghi `data/bus.sqlite3` |
| 8 | `gateway/` | `.venv/bin/python -m ai_engine.train --known-anomalies "48.5:22.1,27.0:98.8,5.2:12.4"` rồi `.venv/bin/python -m ai_engine` | `Checking env-01, env-02; results go to iot/ai-01/telemetry` |

Bước 8 cần `logger` đã ghi vài phút số đo bình thường (ít nhất 40 số đo mỗi node sau khi tách tập kiểm tra).

Kiểm tra hệ thống chạy đúng:
1. Trên CoreIOT, `Room-Environment → Latest telemetry` có `temperature`, `humidity` mới; `Room-Fan` có `fan_on`.
2. Bấm nút trên dashboard: quạt đổi trạng thái và `fan_on` đổi theo.
3. Mở `http://127.0.0.1:8770/`: thấy hai node, quạt và danh sách module online.
4. Nối vào Wi-Fi của Master và mở `http://192.168.4.1/`: thấy số đo hai node, bật được LED.
5. Làm nóng DHT20 quá 30 °C: quạt tự bật và có alarm `ROOM_OVERHEAT`.

Chạy khi không có mạch:

```sh
.venv/bin/python tools/fake_master.py --link fake-master.tty --temperature 32
SERIAL_PORT=$PWD/fake-master.tty .venv/bin/python -m serial_bridge
```

Chạy test: `.venv/bin/python -m pytest` trong `gateway/`.

Xử lý sự cố thường gặp: xem bảng "When it does not work" trong `gateway/README.md`.

---

# Tài liệu tham khảo

Đánh số theo thứ tự xuất hiện. Trước khi nộp: mở từng đường dẫn để chắc nó còn sống và thay `[ĐIỀN]` bằng ngày truy cập. Tôi chưa mở các đường dẫn này trong lúc soạn.

[1] K. Okamoto-Mizuno and K. Mizuno, "Effects of thermal environment on sleep and circadian rhythm," *Journal of Physiological Anthropology*, vol. 31, no. 14, 2012.

[2] T. Rytilahti et al., "python-miio: Python library and CLI for interfacing with Xiaomi smart appliances." [Online]. Available: https://python-miio.readthedocs.io/ (truy cập: `[ĐIỀN]`).

[3] Home Assistant, "Home Assistant Documentation." [Online]. Available: https://www.home-assistant.io/docs/ (truy cập: `[ĐIỀN]`).

[4] ThingsBoard, "ThingsBoard IoT Gateway Documentation." [Online]. Available: https://thingsboard.io/docs/iot-gateway/ (truy cập: `[ĐIỀN]`).

[5] Aosong Electronics, "DHT20 Humidity and Temperature Module Data Sheet." [Online]. Available: `[ĐIỀN]` đường dẫn datasheet nhóm dùng (truy cập: `[ĐIỀN]`).

[6] Espressif Systems, "ESP-NOW," *ESP-IDF Programming Guide*. [Online]. Available: https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/network/esp_now.html (truy cập: `[ĐIỀN]`).

[7] A. Banks and R. Gupta, Eds., "MQTT Version 3.1.1," OASIS Standard, Oct. 2014. [Online]. Available: https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/mqtt-v3.1.1.html (truy cập: `[ĐIỀN]`).

[8] R. A. Light, "Mosquitto: server and client implementation of the MQTT protocol," *Journal of Open Source Software*, vol. 2, no. 13, p. 265, 2017.

[9] ThingsBoard, "MQTT Gateway API Reference." [Online]. Available: https://thingsboard.io/docs/reference/gateway-mqtt-api/ (truy cập: `[ĐIỀN]`).

[10] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.

[11] F. T. Liu, K. M. Ting, and Z.-H. Zhou, "Isolation forest," in *Proc. 8th IEEE Int. Conf. Data Mining (ICDM)*, 2008, pp. 413–422.

[12] B. Schölkopf, J. C. Platt, J. Shawe-Taylor, A. J. Smola, and R. C. Williamson, "Estimating the support of a high-dimensional distribution," *Neural Computation*, vol. 13, no. 7, pp. 1443–1471, 2001.

Tài liệu của CoreIOT đã dùng khi cấu hình, có thể thêm vào danh sách nếu trích trong bài: "Kết nối và gửi dữ liệu" (https://coreiot.io/docs/ket-noi-va-gui-du-lieu/), "Giới thiệu Rule Engine" (https://coreiot.io/docs/gioi-thieu-rule-engine-2/), "Điều khiển thiết bị với RPC" (https://coreiot.io/docs/dieu-khien-thiet-bi-voi-rpc/).

---

# Phụ lục

## A. Khai báo phạm vi sử dụng công cụ AI

Đề bài cho phép dùng AI nhưng yêu cầu ghi rõ phạm vi, và mỗi thành viên phải giải thích được phần mình làm. Nhóm tự điền bảng này cho đúng thực tế.

| Phần việc | Công cụ AI | AI đã làm gì | Thành viên kiểm tra và chịu trách nhiệm |
|---|---|---|---|
| `[ĐIỀN]` | `[ĐIỀN]` | `[ĐIỀN]` | `[ĐIỀN]` |

## B. Danh sách minh chứng cần thu

Gom từ các đánh dấu `[MINH CHỨNG]` ở trên, xếp theo buổi làm việc để thu một lượt. Đường dẫn tính từ `docs/evidence/`.

**Buổi 1, có đủ ba mạch và quạt (cần nhất):**

| File | Nội dung | Mã |
|---|---|---|
| `T06/hinh-3-1-node1.jpg`, `T06/hinh-3-2-he-thong.jpg` | Ảnh phần cứng | T06 |
| `T06/master-serial-espnow.log` (đã có), `T06/node1-serial.log` | Log Serial Master và Node 1 | T06 |
| `T07/hinh-3-3-trang-master.png` | Trang web trên Master (phải nạp Master trước) | T07 |
| `T08/hinh-3-5-log-gateway.png`, `T08/hinh-3-6-latest-telemetry.png` | Log gateway, Latest telemetry | T08 |
| `T10/hinh-3-7-trang-gateway.png` (đã có) | Trang gateway với số đo thật | T10 |
| `T11/hinh-3-10-dashboard.png` | Dashboard với số đo thật | T11 |
| `T12/hinh-3-11-rulechain.png` | Sơ đồ RuleChain | T12 |
| `T13/hinh-3-12-alarm.png`, `T13/hinh-3-12b-rule.png`, `T13/hinh-3-13-thong-bao.png` | Alarm, cấu hình rule, thông báo | T13 |
| `gateway/data/bus.sqlite3` (không commit) | `logger` chạy suốt buổi, dùng cho Chương 4 và huấn luyện | T09 |

**Buổi 2, sau khi có dữ liệu:**

| File | Nội dung | Mã |
|---|---|---|
| `T09/train-report.log` (đã có) | Kết quả huấn luyện trên dữ liệu thật | T09 |
| `T09/hinh-3-9-bat-thuong-gateway.png` (đã có), `T09/hinh-3-9b-room-ai.png` | Trang gateway báo bất thường, `Room-AI` trên CoreIOT | T09 |
| `do-dac/hinh-4-1-nhiet-do-quat.png`, `do-dac/hinh-4-2-do-tre.png` | Biểu đồ Chương 4 | — |

**Video demo 5–10 phút**, nên có đủ các cảnh sau và ghi mốc thời gian vào Bảng A: phần cứng và log ESP-NOW (T06); trang Master bật LED (T07); lệnh từ CoreIOT xuống quạt (T08); trang gateway bấm nút quạt (T10); thẻ node báo bất thường và `Room-AI` (T09); dashboard (T11); làm nóng cảm biến, quạt tự bật (T12); alarm và thông báo (T13).

## C. Các tệp cấu hình xuất từ CoreIOT

- `CoreIOT-Integrate/dashboard_room_monitor.json`
- `CoreIOT-Integrate/room_environment_rule_chain.json`
- `CoreIOT-Integrate/room_fan_rule_chain.json`
