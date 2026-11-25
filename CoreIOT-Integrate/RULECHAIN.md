# Cấu hình RuleChain và notification cho bài thử CoreIOT

Mục tiêu là chứng minh vòng telemetry → RuleChain → RPC → adapter → phản hồi. Dùng lại Gateway và hai thiết bị con trong README. Ngưỡng thử nghiệm là bật khi nhiệt độ trên 30°C, tắt khi dưới 29°C, giữ trạng thái ở khoảng giữa. Bài đầu xử lý ngay mỗi mẫu hợp lệ. Điều kiện liên tục 15 giây là bước mở rộng cần cấu hình trạng thái/thời gian sau khi vòng lệnh cơ bản chạy được.

Trên tài khoản bài lớn, luồng đang dùng là `BTL Room Environment`. File [room_environment_rule_chain.json](room_environment_rule_chain.json) có cả nhánh lưu telemetry và nhánh điều khiển quạt. Khi dựng lại, import file, tạo Device Profile với **Default rule chain** trỏ đến `BTL Room Environment`, rồi gán profile đó riêng cho `Room-Environment`. Các bước dựng tay dưới đây là tài liệu tham khảo nếu cần sửa từng node.

## 1 Kiểm tra đường đi RPC trước

Chạy broker, service và demo local. Nếu trang chi tiết Room-Fan có chức năng thử RPC, gửi method `setFan` với params `{"on":true}`. Nếu dùng dashboard, chọn widget RPC có thể cấu hình payload này. Đích RPC là **Room-Fan**. Service cần nhận đúng tên đó, demo trả trạng thái và CoreIOT nhận phản hồi cùng request id.

Một số widget Power Button mặc định gửi boolean trần. Với giao thức hiện tại, chỉnh hàm tạo tham số thành `{"on":value}` hoặc dùng RPC button với params JSON cố định cho hai nút Bật/Tắt. Cấu hình readback từ telemetry `fan_on` của Room-Fan.

## 2 Tạo RuleChain riêng và nối luồng telemetry

Tạo RuleChain `Room Fan Automation` để giữ luồng bài lớn rõ ràng. Trong chain, thêm Message Type Switch, chọn nhánh Post telemetry, nối Script Filter dùng nội dung `rulechain/filter_environment.js`. Script lọc đúng Room-Environment và temperature hữu hạn.

Nối nhánh telemetry của root chain đang xử lý Room-Environment đến node Rule Chain trỏ tới chain mới. Giữ luồng Save Timeseries đang có. Nếu dùng device profile chọn chain riêng làm mặc định, chain đó cần có cả nhánh lưu telemetry. Hãy chọn một cách routing để mỗi mẫu đi qua automation đúng một lần. Với Gateway API, xác minh metadata.deviceName của message thực sự là Room-Environment qua chế độ debug của node.

Sau filter môi trường, tạo Script Filter `Hot` dùng `rulechain/filter_hot.js`.

- Hot → True → Script Transformation dùng `command_on.js`.
- Hot → False → Script Filter `Cool` dùng `filter_cool.js`.
- Cool → True → Script Transformation dùng `command_off.js`.
- Cool → False kết thúc nhánh điều khiển, quạt giữ trạng thái.

Từ hai node Transformation, đổi originator về **Room-Fan**, sau đó nối node **RPC Call Request** với timeout khoảng 15 giây. Service chờ adapter tối đa 10 giây theo config.

Tùy phiên bản, Change Originator có thể chọn entity theo tên Room-Fan. Nếu giao diện yêu cầu relation, tạo relation **Room-Environment → Controls → Room-Fan** rồi cấu hình Related entity, hướng From originator, relation Controls, đích loại Device. Xác minh originator đã thành Room-Fan trước RPC Call Request. Lệnh sẽ đi qua Gateway đang gắn với quạt.

Nhánh Success của RPC có thể vẫn chứa `success=false` do adapter trả về lỗi nghiệp vụ. Thêm Script Filter `msg.success === true` để tách thành công và thất bại thật. Theo dõi cả nhánh Failure của node RPC cho lỗi timeout/routing.

Các lệnh bật/tắt trong bài thử được gửi lại theo mỗi mẫu vượt ngưỡng. `setFan` là phép đặt trạng thái, adapter phải xử lý idempotent. Để thử điều khiển bằng tay, tạm ngắt nhánh automation. Trước demo hệ thống hoàn chỉnh, nhóm bổ sung chế độ Auto/Manual vào hợp đồng dữ liệu và rule để lệnh tay cùng lệnh tự động hoạt động nhất quán.

## 3 Tạo cảnh báo và notification

Trên device profile của Room-Environment, cấu hình alarm rule loại `ROOM_OVERHEAT`. Điều kiện tạo là temperature > 30, điều kiện clear là temperature < 29. Bài thử đầu chọn xử lý ngay. Khi muốn kiểm tra quá ngưỡng liên tục 15 giây, sử dụng Duration nếu phiên bản giao diện hỗ trợ và bảo đảm telemetry tiếp tục cập nhật. Khoảng mất dữ liệu cần được thử riêng để tránh hiểu nhầm số đo cũ là tình trạng nóng kéo dài.

Trong Notification Center, tạo notification rule cho alarm mới được tạo, lọc alarm type ROOM_OVERHEAT, chọn đúng người nhận thuộc tài khoản nhóm, dùng Web notification để thử. Kiểm tra cả alarm lẫn thông báo trong biểu tượng chuông. Nếu dùng email/SMS, cần cấu hình dịch vụ gửi tương ứng trên server và quyền tài khoản.

Alarm duration 15 giây và điều kiện gửi RPC là hai luồng riêng. Muốn quạt cũng đợi đủ 15 giây, chuyển nhánh bật quạt sang sự kiện alarm mới tạo hoặc thêm cơ chế kiểm tra thời gian có trạng thái trong automation. Cần kiểm tra message type và originator ở phiên bản CoreIOT thực tế trước khi cấu hình nhánh này.

## 4 Kịch bản xác nhận

| Kịch bản | Mong đợi |
| --- | --- |
| 28°C | Lệnh tắt, fan_on=false, alarm được clear nếu đang có |
| 32°C | Lệnh bật, fan_on=true, alarm mới và một notification theo cấu hình |
| 29,5°C | Không phát lệnh thay trạng thái, giữ trạng thái quạt trước đó |
| Bản tin chỉ có humidity | Không kích hoạt điều khiển nhiệt độ |
| Tắt demo rồi gọi RPC | Trả adapter_timeout sau khoảng 10 giây |
| Lệnh adapter lỗi | UI hiển thị thất bại, giữ/đọc lại trạng thái thiết bị |

Lưu ảnh sơ đồ chain, debug event, log service và Latest telemetry. Khi sửa cấu hình trên CoreIOT, export lại JSON để bàn giao đúng phiên bản nhóm đã kiểm thử.

## Tài liệu đối chiếu

- [CoreIOT Rule Engine](https://coreiot.io/docs/gioi-thieu-rule-engine-2/)
- [CoreIOT điều khiển RPC](https://coreiot.io/docs/dieu-khien-thiet-bi-voi-rpc/)
- [Change Originator](https://thingsboard.io/docs/reference/rule-engine/nodes/transformation/change-originator/)
- [RPC Call Request](https://thingsboard.io/docs/reference/rule-engine/nodes/action/rpc-call-request/)

Tên menu và node có thể khác theo phiên bản CoreIOT. Kiểm tra các tùy chọn xuất hiện trước khi áp dụng lên chain đang dùng.
