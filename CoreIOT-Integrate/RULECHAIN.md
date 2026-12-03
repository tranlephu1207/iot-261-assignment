# Cấu hình RuleChain và notification cho bài thử CoreIOT

Mục tiêu là chứng minh vòng telemetry → RuleChain → RPC → adapter → phản hồi. Dùng lại Gateway và hai thiết bị con trong README. Ngưỡng thử nghiệm là bật khi nhiệt độ trên 30°C, tắt khi dưới 29°C, giữ trạng thái ở khoảng giữa. Bài đầu xử lý ngay mỗi mẫu hợp lệ. Điều kiện liên tục 15 giây là bước mở rộng cần cấu hình trạng thái/thời gian sau khi vòng lệnh cơ bản chạy được.

Trên tài khoản bài lớn, luồng đang dùng là `BTL Room Environment`. File [room_environment_rule_chain.json](room_environment_rule_chain.json) có nhánh lưu telemetry, nhánh điều khiển quạt và nhánh alarm quá nóng. Khi dựng lại, import file, tạo Device Profile với **Default rule chain** trỏ đến `BTL Room Environment`, rồi gán profile đó riêng cho `Room-Environment`. Các bước dựng tay dưới đây là tài liệu tham khảo nếu cần sửa từng node.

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

Trong chain `BTL Room Environment`, hai node Transformation không nối thẳng từ hai bộ lọc ngưỡng mà nối sau hai node alarm ở mục 3: `Raise ROOM_OVERHEAT` → `Created` → `Build fan ON command`, và `Clear ROOM_OVERHEAT` → `Cleared` → `Build fan OFF command`. Lệnh vì vậy chỉ phát một lần khi nhiệt độ vượt qua ngưỡng, không lặp ở mỗi mẫu, và lệnh tay giữ nguyên cho tới lần vượt ngưỡng kế tiếp. Hệ quả: nếu lệnh ở lần vượt ngưỡng bị lỗi, chain không gửi lại. Trước demo hệ thống hoàn chỉnh, nhóm bổ sung chế độ Auto/Manual vào hợp đồng dữ liệu và rule để lệnh tay cùng lệnh tự động hoạt động nhất quán.

## 3 Tạo cảnh báo và notification

Alarm `ROOM_OVERHEAT` được tạo ngay trong chain `BTL Room Environment`, dùng chung hai bộ lọc ngưỡng với nhánh quạt. File `room_environment_rule_chain.json` đã có sẵn hai node này.

- `Temperature above 30 C` → True → node **Create Alarm** tên `Raise ROOM_OVERHEAT`: alarm type `ROOM_OVERHEAT`, severity Critical, script chi tiết `rulechain/alarm_raise_details.js`, bật Overwrite alarm details để chi tiết luôn là số đo mới nhất.
- `Temperature below 29 C` → True → node **Clear Alarm** tên `Clear ROOM_OVERHEAT`: alarm type `ROOM_OVERHEAT`, script chi tiết `rulechain/alarm_clear_details.js`.

Hai node nối song song với nhánh dựng lệnh quạt, trước node Change Originator, nên alarm thuộc về `Room-Environment`. Từ 29 đến 30 °C không node nào chạy, alarm giữ nguyên trạng thái.

Không đặt alarm rule trên device profile cho chain này. Alarm rule của profile chỉ được xét ở node **Device Profile**, mà chain riêng gán làm Default rule chain không có node đó, nên rule sẽ không bao giờ chạy. Nếu sau này thêm node Device Profile vào chain, bỏ một trong hai cách để alarm không bị tạo hai lần.

Khi còn quá nóng, mỗi mẫu (2 giây một lần) đi qua Create Alarm theo nhánh `Updated`, chỉ mẫu đầu tiên đi nhánh `Created`. Notification rule bên dưới chỉ bắt sự kiện tạo mới, nên mỗi đợt nóng cho đúng một thông báo.

Trong Notification Center, tạo notification rule với trigger **Alarm**, chỉ chọn sự kiện alarm được tạo, lọc alarm type `ROOM_OVERHEAT`, chọn đúng người nhận thuộc tài khoản nhóm, dùng Web notification để thử. Kiểm tra cả alarm (tab Alarms của `Room-Environment`, bảng `Alarms · Node 1` trên dashboard) lẫn thông báo trong biểu tượng chuông. Nếu dùng email/SMS, cần cấu hình dịch vụ gửi tương ứng trên server và quyền tài khoản. Notification rule không nằm trong file xuất rule chain, nên phải chụp ảnh cấu hình để làm minh chứng.

Chain này xử lý ngay từng mẫu, chưa có điều kiện "quá ngưỡng liên tục 15 giây". Khoảng mất dữ liệu cũng không tạo hay xóa alarm, vì không có bản tin nào đi qua chain.

## 4 Kịch bản xác nhận

| Kịch bản | Mong đợi |
| --- | --- |
| 28°C | Lệnh tắt, fan_on=false, alarm được clear nếu đang có |
| 32°C | Lệnh bật, fan_on=true, alarm mới và một notification theo cấu hình |
| 32°C lần nữa | Alarm vẫn là alarm cũ (chi tiết cập nhật), không có notification thứ hai |
| 29,5°C | Không phát lệnh thay trạng thái, giữ trạng thái quạt và alarm trước đó |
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
