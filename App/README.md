# AirRoom: ứng dụng di động (N05)

Ứng dụng Expo / React Native đọc số đo và điều khiển quạt qua REST API của CoreIOT (ThingsBoard). Ứng dụng không nói chuyện trực tiếp với gateway: mọi thứ đi qua CoreIOT, giống dashboard web.

## Ứng dụng hiển thị gì

| Màn hình | Nội dung                                                                                             | Thiết bị và khóa trên CoreIOT                                                                                                                                                        |
| -------- | ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Overview | Nhiệt độ, độ ẩm của node đang chọn; kết quả phát hiện bất thường; nút bật/tắt quạt; cảnh báo đang mở | `Room-Environment`, `Room-Environment-2`: `temperature`, `humidity`, `tinyml_anomaly`, `tinyml_score`. `Room-AI`: `env_01_anomaly`, `env_01_score`, `env_02_anomaly`, `env_02_score` |
| Charts   | Lịch sử 1 giờ, 24 giờ, 7 ngày của từng node, lấy trung bình theo 60 khoảng                           | Như trên                                                                                                                                                                             |
| Devices  | Bảng điều khiển quạt, trạng thái ba thiết bị, tài khoản đang đăng nhập                               | `Room-Fan`: `fan_on`; RPC hai chiều `setFan` với `{"on": true}` hoặc `{"on": false}`                                                                                                 |

Lệnh quạt chỉ được báo thành công khi gateway trả `success: true` và `fan_on` đúng với lệnh. Mẫu có `simulated: true` (từ các script demo) được đánh dấu và không hiển thị như số đo thật. Số đo cũ hơn 60 giây được đánh dấu là cũ.

Tên thiết bị nằm trong `coreiot.ts`. Tài khoản phải thấy được ít nhất một trong các thiết bị trên.

## Chạy

Cần Node 22.18 trở lên (`.nvmrc` ghi 24).

```sh
npm ci
npx expo start --go     # mở bằng Expo Go trên máy ảo hoặc điện thoại
```

Đăng nhập bằng email và mật khẩu CoreIOT. Phiên đăng nhập chỉ giữ trong bộ nhớ, tắt ứng dụng là phải đăng nhập lại.

Để trỏ ứng dụng sang máy chủ ThingsBoard khác (ví dụ máy chủ local của mục N07), đặt biến môi trường trước khi chạy:

```sh
EXPO_PUBLIC_COREIOT_URL=http://127.0.0.1:8090/api npx expo start --go
```

## Kiểm tra

```sh
npm test            # kiểm thử coreiot.ts bằng node --test
npm run typecheck
npm run lint
npx prettier --check .
```

## Cấu trúc

| Đường dẫn             | Nội dung                                                            |
| --------------------- | ------------------------------------------------------------------- |
| `coreiot.ts`          | Đăng nhập, làm mới token, đọc telemetry, lịch sử, cảnh báo, gửi RPC |
| `src/hooks/`          | Trạng thái và tác vụ nền của từng màn hình                          |
| `src/screens/`        | Màn đăng nhập, khung dashboard và ba tab                            |
| `src/components/`     | Thẻ quạt, biểu đồ, bộ chọn node, thẻ phát hiện bất thường           |
| `src/theme/tokens.ts` | Màu, danh sách chỉ số, hàm định dạng                                |
