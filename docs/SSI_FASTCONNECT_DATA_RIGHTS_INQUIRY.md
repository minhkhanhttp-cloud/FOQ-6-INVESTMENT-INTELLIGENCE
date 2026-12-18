# SSI FastConnect v3 — Market Data Access & Rights Inquiry

**Document status:** Draft template — not sent  
**FOQ-6 phase:** Provider Qualification 0.2B-1A  
**Requested scope:** Read-only market data only; no order placement or trading permissions.

## Vietnamese inquiry draft

**Tiêu đề:** Đề nghị xác nhận phạm vi sử dụng dữ liệu Market Data qua SSI FastConnect v3

Kính gửi SSI,

Tôi đang tìm hiểu đăng ký trải nghiệm SSI FastConnect v3 để phục vụ nghiên cứu và xây dựng hệ thống phân tích dữ liệu chứng khoán cá nhân FOQ-6. Nhu cầu của tôi chỉ giới hạn ở **Market Data API theo quyền chỉ đọc (read-only)**; không có nhu cầu gửi lệnh, đặt lệnh hoặc sử dụng API giao dịch.

Kính đề nghị SSI xác nhận bằng văn bản các nội dung sau:

1. **Điều kiện đăng ký và entitlement**
   - Khách hàng cá nhân có tài khoản SSI thông thường có đủ điều kiện sử dụng FastConnect v3 không?
   - Cần đăng ký/gói dịch vụ, phê duyệt, mức phí hoặc điều kiện số dư nào?
   - Có thể cấp quyền Market Data-only, không cấp quyền giao dịch hay không?

2. **Phạm vi dữ liệu**
   - Các kênh HOSE/HNX hiện được cung cấp gồm những loại nào: khớp lệnh, thỏa thuận, bảng giá/quotes, chỉ số, room nước ngoài, lô lẻ, trạng thái phiên và dữ liệu EOD?
   - Mỗi kênh là realtime, delayed, snapshot hay cập nhật định kỳ? Chu kỳ/cadence và giới hạn tốc độ cụ thể?
   - Các trường timestamp phản ánh thời điểm khớp tại sở, thời điểm SSI phát hành hay thời điểm máy chủ tạo thông điệp?
   - Có event ID/sequence number, heartbeat, cơ chế replay hoặc khôi phục dữ liệu bị mất sau reconnect không?

3. **Quyền sử dụng, lưu trữ và backtest**
   - Tôi có được lưu dữ liệu thô và dữ liệu đã chuẩn hóa trong hệ thống cá nhân không? Thời hạn lưu trữ tối đa?
   - Tôi có được dùng dữ liệu cho nghiên cứu đầu tư nội bộ, tính chỉ báo, phân tích lịch sử và backtest không?
   - Có được lưu trữ trong máy chủ/cloud cá nhân hoặc hạ tầng cloud riêng phục vụ chính tôi không? Có yêu cầu phê duyệt nhà cung cấp cloud/sub-processor không?
   - Báo cáo, cảnh báo hoặc chỉ báo phái sinh chỉ hiển thị cho chính tôi có bị xem là phân phối lại dữ liệu không?
   - Những hành vi nào bị cấm: chia sẻ dữ liệu thô, cấp quyền cho bên thứ ba, công bố ảnh chụp bảng giá, phân phối dữ liệu phái sinh?

4. **Chất lượng dữ liệu và vận hành**
   - SSI công bố SLA hoặc mục tiêu độ trễ theo từng kênh không?
   - Có tài liệu mô tả rate limit, giới hạn kết nối, heartbeat, reconnect, subscription renewal và xử lý sequence gap không?
   - Dữ liệu lịch sử có thể tải lại để đối chiếu/backtest không? Có tính phí riêng không?
   - SSI thông báo và cung cấp dữ liệu hiệu chỉnh khi có sai sót hoặc điều chỉnh dữ liệu lịch sử như thế nào?

5. **Chi phí và hồ sơ**
   - Vui lòng cung cấp bảng phí, điều khoản dịch vụ hiện hành, tài liệu API và quy trình đăng ký.
   - Nếu có thể, vui lòng xác nhận riêng bằng văn bản quyền sử dụng dữ liệu cho các mục đích tại mục 3, thay vì chỉ xác nhận khả năng kỹ thuật của API.

Tôi sẵn sàng cung cấp mô tả kỹ thuật ở mức cần thiết để SSI đánh giá. Tôi không yêu cầu SSI cấp quyền giao dịch hoặc xử lý lệnh.

Trân trọng.

## Qualification evidence checklist

Do not mark a gate as passed based on a verbal assurance or a general statement that the API is “real-time”.

| Gate | Evidence to retain | Current state |
|---|---|---|
| G0 — Eligibility / entitlement | Account eligibility, approval, Market Data-only scope, current terms | UNKNOWN / BLOCKED until confirmed |
| G1 — Rights | Written permission for internal analysis, raw/normalized storage, retention, backtesting and private cloud processing | BLOCKED until confirmed |
| G2 — Technical contract | Field/channel catalogue, timestamp semantics, cadence, rate limits, heartbeat, reconnect, replay and sequence behavior | UNKNOWN |
| G3 — Pilot measurement | Authorized read-only sample with raw timestamps and repeatable p50/p95/p99, completeness and gap metrics | UNKNOWN |
| G4 — Reconciliation | Comparison with official exchange/issuer evidence and a second independent source where available | UNKNOWN |
| G5 — Production approval | G0–G4 evidence, approved policy, security review and explicit user acceptance | BLOCKED |

## Internal FOQ-6 restrictions

- Never put API keys, API secrets, OTPs, tokens, passwords or private keys in GitHub, issues, pull requests or this document.
- Do not enable trading/order scopes for a market-data pilot.
- Do not scrape provider websites or bypass access controls.
- Do not persist provider payloads until storage and retention rights are explicitly confirmed.
- A technically accessible API is not proof of a right to retain or backtest its data.
- If SSI does not confirm a requested right, record it as UNKNOWN or BLOCKED; do not infer permission from silence.
- Keep provider-specific terms, product version, approval date and written evidence reference in the qualification log.
