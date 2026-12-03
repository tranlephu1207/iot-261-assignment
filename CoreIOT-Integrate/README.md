# Service Python kết nối CoreIOT cho Gateway phòng học

Service `cloud_connector.py` chạy trên PC, nối MQTT broker nội bộ với Gateway trên CoreIOT. Dùng lại tài khoản lab cá nhân và Gateway bạn đã tạo. Nhập access token của chính Gateway khi chạy service. Token được đọc qua lời nhắc ẩn hoặc biến môi trường `COREIOT_GATEWAY_TOKEN`.

Luồng dữ liệu là node môi trường → Mosquitto → service Python → CoreIOT. Luồng lệnh là CoreIOT RPC → service Python → Mosquitto → fan-adapter → quạt. Adapter trả kết quả qua bus, service mới trả RPC về CoreIOT.

## Bàn giao cho bên Gateway

Gửi `cloud_connector.py`, `config.example.json`, `requirements.txt`, README này và `demo_local.py` để thử qua broker của nhóm. Thống nhất bốn topic MQTT nội bộ ở mục 4. Chủ Gateway cấp access token qua kênh riêng để nhập lúc chạy hoặc đặt biến môi trường `COREIOT_GATEWAY_TOKEN`.

Trên tài khoản bài lớn, `BTL Room Gateway` đã có cờ **Is gateway** và **Overwrite activity time for connected device**. Thiết bị `Room-Environment` dùng Device Profile `BTL Room Environment`, trỏ đến Rule Chain cùng tên. CoreIOT đã phát RPC bật/tắt thành công khi thử trực tiếp bằng Gateway Monitor. Khi chạy service với cùng token, ngắt Gateway Monitor và các bản demo kết nối trực tiếp để chỉ service xử lý RPC.

Để nghiệm thu tích hợp, kiểm tra đủ ba số đo trong Latest telemetry của `Room-Environment`, rồi gửi 32 °C và 28 °C. Fan-adapter phải nhận lần lượt `setFan` với `on=true` và `on=false`, phản hồi với đúng `request_id`, và báo `fan_on` từ trạng thái quạt. Các bước đó cần chạy lại khi ghép broker và fan-adapter của nhóm.

## Chạy cùng gateway của nhóm

Khi đã có broker và các module trong `gateway/` (cảm biến thật và quạt Xiaomi), làm theo mục **Run everything** trong [gateway/README.md](../gateway/README.md). Mục đó có thứ tự khởi động, lệnh chạy `cloud_connector.py` với mật khẩu broker lấy từ `gateway/.env`, và cách kiểm tra từ CoreIOT xuống quạt.

## Theo dõi Gateway trên trình duyệt

Sau khi cài thư viện theo phần dưới, chạy trong thư mục này.

```sh
.venv/bin/python gateway_ui.py
```

Mở http://127.0.0.1:8765. Chọn **Run the local simulation** để thử mà không cần token. Chọn một mức nhiệt mẫu rồi bấm **Send reading**. Ở 32 °C quạt bật, ở 29,5 °C quạt giữ trạng thái, ở 28 °C quạt tắt. Nhật ký đánh dấu các bản tin mô phỏng. Bấm vào từng dòng để xem topic, thời điểm và nội dung JSON. Dùng bộ lọc để xem riêng bản tin gửi, nhận hoặc sự kiện hệ thống.

Chọn **Connect to CoreIOT** và nhập token Gateway khi muốn thử MQTT thật. Gateway gửi ba số đo cùng lúc và hiển thị RPC nhận được cùng bản tin phản hồi. Dòng **Sent** ở chế độ này ghi bản tin Python đã xếp vào MQTT. Xem **Latest telemetry** trên CoreIOT để kiểm tra số đo đã đến server. Lệnh tự động cần Rule Chain được nối theo [RULECHAIN.md](RULECHAIN.md).

Giao diện chỉ lắng nghe trên loopback và giữ tối đa 200 dòng nhật ký trong bộ nhớ. Dùng `--port` nếu cần đổi cổng giao diện. Dừng server bằng Ctrl+C.

## Chạy nhanh bằng một file Python

`demo_gateway.py` kết nối thẳng đến CoreIOT và mô phỏng cả `Room-Environment` lẫn `Room-Fan`. Bài thử này chạy trên laptop, không cần Mosquitto hay thiết bị vật lý.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python demo_gateway.py
```

Nhập access token của thiết bị đã bật **Is gateway** tại lời nhắc. Dùng Gateway dành cho bài thử và chạy một client Gateway tại một thời điểm để kết quả phản ánh đúng chương trình đang thử. Script mặc định dùng cổng 1883 theo ví dụ CoreIOT. Nếu tài khoản có endpoint MQTT TLS, truyền `--tls --host HOST --port PORT` với thông số của server.

1. Nhập `32 65 42` (nhiệt độ °C, độ ẩm %RH và PM2.5 µg/m³). Trong `Room-Environment → Latest telemetry`, kiểm tra `temperature=32`, `humidity=65`, `pm25=42` và `simulated=true`. Khi chỉ nhập nhiệt độ, chương trình dùng số đo giả lập mặc định 65 %RH và 25 µg/m³.
2. Khi script chạy, gửi RPC hai chiều `setFan` với params `{"on":true}` tới `Room-Fan` để thử thủ công. Terminal sẽ in trạng thái quạt và script trả `fan_on=true`.
3. Sau khi đã nối telemetry vào Rule Chain, nhập lần lượt `32`, `29.5` và `28`, đợi kết quả từng bước. Mong đợi quạt giả lập bật, giữ nguyên, rồi tắt.

Khi tích hợp phần cứng, dùng `cloud_connector.py` để chuyển lệnh qua broker nội bộ theo các phần bên dưới.

## 1 Chuẩn bị tài khoản và thiết bị

1. Vào https://app.coreiot.io bằng tài khoản đã làm lab.
2. Mở thiết bị Gateway đã tạo. Kiểm tra tùy chọn **Is gateway** được bật. Copy access token của Gateway để nhập khi chạy.
3. Dùng tên thiết bị con `Room-Environment` và `Room-Fan`. Gateway sẽ gửi `v1/gateway/connect` để đăng ký chúng. Nếu muốn dùng tên nhóm đã thống nhất, sửa `devices` trong file cấu hình và tên tương ứng trong script RuleChain.
4. Thiết bị dùng cho OTA trực tiếp phải có token riêng và kết nối riêng. Đặt tên `YoloUNO-OTA-Lab`, tạo trước khi làm bài OTA theo [OTA.md](OTA.md).

Các thiết bị con được service đăng ký khi kết nối cloud. Trạng thái kết nối Gateway chưa chứng minh node/quạt vật lý đang online. Kiểm tra thời điểm telemetry gần nhất và trạng thái do adapter đọc được.

## 2 Cài và chạy service

Mở Terminal tại thư mục chứa README này. Cần Python 3.10 trở lên.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp config.example.json config.json
python cloud_connector.py --check-config
```

Nếu đã có Mosquitto của nhóm, cấu hình `local.host`, `local.port` và thông tin xác thực theo broker đó. Bản mặc định dùng `127.0.0.1:1883`. Khi dùng broker có TLS, bật `tls`, chọn đúng cổng của server và dùng chứng chỉ hệ thống. Ví dụ cấu hình cloud hiện theo cổng MQTT 1883 trong tài liệu CoreIOT, truyền không mã hóa. Nếu CoreIOT cấp MQTT TLS, đổi sang endpoint/cổng được nhà cung cấp xác nhận và bật TLS.

Nếu chưa có broker, có thể dùng Mosquitto qua Docker. Tạo file `mosquitto.local.conf` bên cạnh README với nội dung sau. Cấu hình này phục vụ bài thử trên loopback của máy.

```text
listener 1883
allow_anonymous true
persistence false
```

Chạy trong một Terminal riêng, yêu cầu máy đã có Docker đang hoạt động.

```sh
docker run --rm --name coreiot-lab-mqtt -p 127.0.0.1:1883:1883 -v "$PWD/mosquitto.local.conf:/mosquitto/config/mosquitto.conf:ro" eclipse-mosquitto:2
```

Để node ESP32 trong LAN kết nối được, nhóm cần cấu hình broker LAN và thông tin xác thực riêng. Docker ở trên chỉ cho các tiến trình trên PC kết nối. Nếu chạy Mosquitto bằng Homebrew, dùng broker đang hoạt động tương đương.

Khởi động service ở Terminal tiếp theo.

```sh
source .venv/bin/activate
python cloud_connector.py
```

Nhập token Gateway ở lời nhắc ẩn. Chờ log `Local broker connected` và `CoreIOT connected`. Nếu chỉ thấy một trong hai, kiểm tra địa chỉ, cổng, firewall, token và cờ Is gateway. Các client tự thử kết nối lại với thời gian chờ tăng dần.

File config, token môi trường, virtualenv và SQLite đã được đưa vào `.gitignore` của thư mục này. Khi chia sẻ mã, dùng `config.example.json`.

## 3 Chạy thử khi chưa ghép phần cứng

Mở Terminal khác tại cùng thư mục và kích hoạt virtualenv.

```sh
source .venv/bin/activate
python demo_local.py --temperature 28 --humidity 65 --pm25 42
```

Script mô phỏng node môi trường và fan-adapter. Dữ liệu có `simulated=true` để phân biệt khi làm báo cáo. Mỗi 5 giây, nó phát số đo và trạng thái quạt giả lập vào broker local.

Trong CoreIOT, mở **Room-Environment → Latest telemetry** để kiểm tra `temperature` (°C), `humidity` (%RH), `pm25` (µg/m³) và `simulated`. Mở **Room-Fan** để kiểm tra `fan_on`. Tạo dashboard từ template nhóm chọn, ánh xạ các widget về đúng hai thiết bị. Bài T11 cần chứng minh phần sử dụng template và các tùy biến của nhóm.

Sau khi cấu hình [RuleChain](RULECHAIN.md), dừng demo bằng Ctrl+C rồi chạy với nhiệt độ cao.

```sh
python demo_local.py --temperature 32 --humidity 65 --pm25 42
```

Chờ log `Forwarded setFan` trên service và `SIMULATION fan_on=True` trên demo. Kiểm tra `fan_on=true` ở CoreIOT. Chuyển lại 28°C để kiểm tra tắt. Dừng demo để kiểm tra RPC trả `adapter_timeout` thay vì báo điều khiển thành công. Mỗi lần khởi động demo, trạng thái giả lập quạt bắt đầu ở tắt.

Các phép thử này xác nhận giao thức và cấu hình server. Minh chứng chấm điểm cuối cần chạy với cảm biến và quạt thật.

## 4 Giao thức bàn giao cho nhóm

Tất cả topic local dùng QoS 1, `retain=false`. ID local ổn định nằm trong `devices` của cấu hình. JSON chỉ dùng số hữu hạn.

| Topic | Bên gửi | Nội dung ví dụ |
| --- | --- | --- |
| `iot/env-01/telemetry` | Firmware node môi trường hoặc ai-engine | `{"temperature":28,"humidity":65,"pm25":25}` |
| `iot/fan-01/telemetry` | fan-adapter sau khi đọc trạng thái quạt | `{"fan_on":true}` |
| `iot/fan-01/rpc/request` | cloud-connector | `{"request_id":"abc","method":"setFan","params":{"on":true},"expires_at":1900000000000}` |
| `iot/fan-01/rpc/response` | fan-adapter | `{"request_id":"abc","data":{"success":true,"fan_on":true}}` |

`expires_at` là Unix timestamp theo mili giây. Đồng bộ giờ PC bằng hệ điều hành. Adapter bỏ lệnh hết hạn, dùng `request_id` để xử lý gửi lặp và chỉ trả `success=true` sau khi kiểm tra được kết quả từ thiết bị. Khi lỗi, trả ví dụ `{"request_id":"abc","data":{"success":false,"error":"fan_unreachable"}}`. MQTT callback gửi thành công chỉ xác nhận việc chuyển bản tin đến broker.

Bản service đầu tiên nhận RPC `setFan` với `params.on` là boolean. Để thêm mức gió, nhóm cần chốt model Xiaomi, giao thức adapter và miền giá trị trước khi mở rộng schema. Số đo CO2 và ánh sáng có thể thêm dưới dạng scalar trong telemetry khi có cảm biến tương ứng.

Service sử dụng Gateway MQTT API với các topic cloud sau.

| Topic cloud | Chiều | Mục đích |
| --- | --- | --- |
| `v1/gateway/connect` | PC → cloud | Đăng ký thiết bị con |
| `v1/gateway/telemetry` | PC → cloud | Gửi số đo theo tên thiết bị |
| `v1/gateway/rpc` | Hai chiều | Nhận RPC theo thiết bị và trả đúng request id |

Mỗi mẫu telemetry được ghi vào SQLite trước khi gửi cloud. Sau khi broker cloud PUBACK, mẫu được xóa khỏi hàng đợi. PUBACK xác nhận ở tầng MQTT, cần kiểm tra Latest telemetry để biết hệ thống cloud đã xử lý. Bản tin đã gửi có thể lặp khi đứt kết nối đúng lúc PUBACK, cùng timestamp được giữ nguyên.

Dung lượng outbox mặc định là 10.000 mẫu. Khi đầy, service ghi cảnh báo và từ chối mẫu mới. Các bản tin đang trên mạng local trước khi service nhận và ghi SQLite chưa được bảo đảm lưu bền. RPC đang chờ được hủy khỏi bộ nhớ khi cloud ngắt kết nối hoặc service dừng, lệnh đã chuyển đến adapter có thể vẫn thực hiện đến hạn hết hạn. Dùng telemetry từ thiết bị để xác định trạng thái cuối.

## 5 Phạm vi cấu hình và minh chứng

Rule Chain đang chạy trên tài khoản lab là `BTL Room Environment`. Để dựng lại trên tài khoản khác, xem [RULECHAIN.md](RULECHAIN.md) và file import `room_environment_rule_chain.json`. OTA cần firmware hỗ trợ cập nhật trên mạch như [OTA.md](OTA.md).

Khi hoàn thành trên tài khoản thật, export dashboard và RuleChain JSON từ CoreIOT, lưu bản export nhóm đã chạy. Ghi lại phiên bản server, tên thiết bị, cấu hình topic, số lần thử, thời gian lệnh đi và phản hồi, ảnh notification và phiên bản OTA trước/sau. Thời gian chụp màn hình nên khớp với log và timestamp video demo.

## Tài liệu nguồn

- [CoreIOT kết nối và gửi dữ liệu](https://coreiot.io/docs/ket-noi-va-gui-du-lieu/)
- [CoreIOT Rule Engine](https://coreiot.io/docs/gioi-thieu-rule-engine-2/)
- [Gateway MQTT API](https://thingsboard.io/docs/reference/gateway-mqtt-api/)
- [Gateway RPC request và response](https://thingsboard.io/docs/reference/gateway-api/rpc/)
- [Paho MQTT Python](https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html)

Tài liệu ThingsBoard dùng để tham chiếu API nền tảng. Cần xác minh các tính năng khả dụng trên CoreIOT nhóm đang dùng.
