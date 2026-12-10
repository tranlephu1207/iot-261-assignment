# ThingsBoard local (N07)

Máy chủ ThingsBoard Community Edition chạy bằng Docker trên máy gateway, nhận cùng số đo với CoreIOT. Giao diện web ở http://127.0.0.1:8090, MQTT ở `127.0.0.1:1884`. Cả hai cổng chỉ mở trên loopback.

## Dựng lần đầu

```sh
cd thingsboard
docker compose up -d          # lần đầu mất khoảng một phút để tạo cơ sở dữ liệu
python3 provision.py          # tạo rule chain, profile, thiết bị, gateway, dashboard
```

`provision.py` đọc `../CoreIOT-Integrate/room_environment_rule_chain.json` và `dashboard_room_monitor.json`, chạy lại được nhiều lần. Nó đăng nhập bằng `TB_USERNAME` và `TB_PASSWORD`; khi không đặt hai biến này thì dùng tài khoản tenant mặc định của ThingsBoard (`tenant@thingsboard.org` / `tenant`).

Sau lần chạy đầu, đổi mật khẩu của `tenant@thingsboard.org` và `sysadmin@thingsboard.org` trong giao diện web, rồi ghi vào `thingsboard/.env` (file này không đưa lên git):

```sh
export TB_USERNAME=tenant@thingsboard.org
export TB_PASSWORD=...
export TB_LOCAL_GATEWAY_TOKEN=...   # lấy bằng: python3 provision.py --show-token
```

## Chạy connector thứ hai

Chạy song song với connector đang gửi lên CoreIOT, sau khi broker và các module trong `gateway/` đã chạy:

```sh
cd CoreIOT-Integrate
set -a; . ../gateway/.env; . ../thingsboard/.env; set +a
../gateway/.venv/bin/python cloud_connector.py --config config.thingsboard-local.json
```

Log ghi "CoreIOT connected" vì dùng chung mã với connector CoreIOT; máy chủ thật sự là địa chỉ trong file config.

## Lưu ý

- Rule chain local cũng gửi lệnh `setFan` khi vượt ngưỡng, nên quạt nhận lệnh từ cả CoreIOT lẫn bản local. Hai lệnh giống nhau, lệnh thứ hai không đổi trạng thái.
- Notification rule không nằm trong file xuất rule chain, nên chưa có trên bản local.
- Dừng: `docker compose down`. Xóa cả dữ liệu: `docker compose down -v`.
