# Chạy thử OTA trực tiếp từ CoreIOT đến YoloUNO

OTA trong sơ đồ cập nhật firmware của YoloUNO. Service Python trên PC đảm nhiệm dữ liệu và lệnh Gateway. Firmware trên YoloUNO thiết lập thêm kết nối trực tiếp đến CoreIOT để nhận thông tin gói và tải cập nhật.

## 1 Chốt danh tính thiết bị cho bài thử

Tạo thiết bị riêng `YoloUNO-OTA-Lab`, dùng token của thiết bị này trong firmware. Giữ `Room-Environment` là thiết bị dữ liệu qua Gateway trong giai đoạn nghiên cứu. Cách tách này là lựa chọn cho bài thử để hai client có đường kết nối rõ ràng. Khi ghép chính thức, nhóm quyết định có giữ hai entity hay hợp nhất sau khi kiểm tra routing và quản lý phiên kết nối.

Trên tài khoản lab, kiểm tra mục OTA updates hoặc Firmware/Software packages. Nếu không thấy, cần xác minh role, phiên bản và tính năng CoreIOT với người quản trị. Tên menu dưới đây tham chiếu ThingsBoard và cần đối chiếu giao diện CoreIOT thật.

## 2 Firmware cần chuẩn bị cùng người phụ trách YoloUNO

1. Chọn SDK CoreIOT/ThingsBoard đang dùng và ví dụ OTA phù hợp ESP32 Arduino hoặc ESP-IDF. Chốt phiên bản thư viện để firmware toàn nhóm dùng chung.
2. Chọn đúng loại board ESP32-S3, dung lượng flash thực tế, partition hỗ trợ OTA với đủ chỗ cho hai app slot. Dung lượng mỗi app slot phải chứa được firmware hiện tại và bản mới.
3. Firmware v1 khai báo title `room-env`, version `1.0.0`, gửi current_fw_title và current_fw_version, nhận thông báo shared attributes về firmware mới, tải gói và báo tiến trình.
4. Firmware v2 dùng cùng title, đổi version thành `1.0.1`. Đổi nhịp LED hoặc thêm telemetry `ota_demo_version` để dễ kiểm tra sau khởi động.
5. Build và lưu application `.bin` đúng board/partition cho v2. Phân biệt application binary với merged image có bootloader/partition table.
6. Nạp v1 có sẵn OTA client bằng USB lần đầu, xác nhận thiết bị kết nối được CoreIOT và báo version 1.0.0.

Ví dụ SDK tham khảo là `0009-esp8266_esp32_process_OTA_MQTT`, `0011-esp8266_esp32_subscribe_OTA_MQTT` hoặc `0015-espressif_esp32_process_OTA_MQTT`. Cần xem README đúng phiên bản SDK trước khi tích hợp. Bộ mã Python hiện tại chưa kèm firmware ESP32 được build và kiểm tra trên mạch.

## 3 Thao tác trên CoreIOT

1. Mở OTA updates, tạo package loại Firmware, title `room-env`, version `1.0.1`, upload application `.bin` đã build cho YoloUNO.
2. Kiểm tra checksum, size và device profile tương thích nếu có. Gán package cho riêng YoloUNO-OTA-Lab để thử lần đầu.
3. Theo dõi trên thiết bị các giá trị target firmware và trạng thái cập nhật. Theo giao thức ThingsBoard, server cung cấp thông tin như `fw_title`, `fw_version`, `fw_checksum`, `fw_checksum_algorithm`, `fw_size`; thiết bị báo `current_fw_title`, `current_fw_version`, `fw_state`.
4. Quan sát log tải gói, kiểm tra checksum, cập nhật và reboot. Thứ tự trạng thái thường gồm DOWNLOADING, DOWNLOADED, VERIFIED, UPDATING, UPDATED. Giá trị chi tiết tùy SDK đang dùng.
5. Xác nhận sau reboot, mạch vẫn đọc DHT20, kết nối broker local được và current_fw_version thành 1.0.1. Kiểm tra dấu hiệu hành vi v2 đã thiết kế.

## 4 Kịch bản thử và minh chứng

| Kịch bản | Kết quả cần xác minh |
| --- | --- |
| v1 nhận package v2 đúng board | Cập nhật, reboot và báo v2 |
| Gán lại cùng phiên bản | SDK không cập nhật lặp vô hạn |
| Mạng bị ngắt khi tải | Có trạng thái/lỗi rõ, firmware đang chạy vẫn có thể khởi động |
| Package không khớp title/checksum | SDK phát hiện và từ chối gói theo cơ chế kiểm tra đã triển khai |
| Reboot sau OTA | Dữ liệu và chức năng hệ thống vẫn hoạt động |

Chỉ thử gián đoạn ở giai đoạn tải khi đã biết cơ chế SDK. Thời điểm reboot và rollback cần tuân theo bootloader/partition thực tế. Log trước và sau cần có cùng mã thiết bị, phiên bản, thời điểm bắt đầu/kết thúc và kết quả. Video cuối phải thấy thao tác gán firmware từ CoreIOT cùng hành vi v2 trên YoloUNO.

## Tài liệu nguồn

- [ThingsBoard OTA Updates](https://thingsboard.io/docs/user-guide/ota-updates/)
- [SDK và danh sách ví dụ OTA](https://github.com/thingsboard/thingsboard-client-sdk/blob/master/examples/README.md)
- [ESP32-S3 OTA và partition](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/ota.html)

Trạng thái hiện tại là quy trình triển khai và kiểm thử. Cấu hình thực trên CoreIOT và OTA trên mạch cần thực hiện bằng phiên đăng nhập, token thiết bị và firmware cụ thể của nhóm.
