# Feature: User Login

## 1. Goal

Cho phép người dùng đăng nhập bằng email và mật khẩu, nhận phiên xác thực hợp lệ và chuyển đến Dashboard.

## 2. Scope

### In scope

- Đăng nhập bằng email và mật khẩu.
- Validation ở Frontend và Backend.
- Access token và refresh token.
- Hiển thị lỗi nghiệp vụ trên Login screen.
- Điều hướng đến Dashboard.

### Out of scope

- Social login.
- Forgot password.
- Multi-factor authentication.

## 3. Actors

- Anonymous user.
- Authentication service.
- User database.

## 4. Preconditions

- Người dùng chưa đăng nhập.
- Login screen có thể truy cập công khai.
- Tài khoản test đã tồn tại.

## 5. Related screens

| Screen | Route | Purpose |
|---|---|---|
| Login | `/login` | Nhập thông tin đăng nhập |
| Dashboard | `/dashboard` | Trang đích sau đăng nhập |

## 6. Input validation

### Email

- Bắt buộc.
- Không được blank.
- Tối đa 255 ký tự.
- Đúng định dạng email.
- Frontend trim trước khi gửi.
- Backend trim và chuyển lowercase trước khi query.

### Password

- Bắt buộc.
- Từ 8 đến 72 ký tự.
- Không trim vì khoảng trắng có thể là một phần mật khẩu.

## 7. Business rules

1. Backend chuẩn hóa email trước khi tìm user.
2. Email không tồn tại và sai password trả cùng lỗi `INVALID_CREDENTIALS`.
3. User `INACTIVE` không được cấp token.
4. Đăng nhập thành công tạo access token và refresh token.
5. Refresh token chỉ được lưu dạng hash.
6. Cập nhật `last_login_at` khi đăng nhập thành công.
7. Không cho phép hai request login đồng thời từ cùng form.

## 8. Processing flow

```text
Validate request
  ↓
Normalize email
  ↓
Find user
  ↓
Verify password
  ↓
Check account status
  ↓
Generate tokens
  ↓
Persist refresh-token hash
  ↓
Update last_login_at
  ↓
Return user and token data
  ↓
Frontend redirects to Dashboard
```

## 9. Error handling

| Code | HTTP | Condition | UI behavior |
|---|---:|---|---|
| `VALIDATION_ERROR` | 400 | Request field không hợp lệ | Hiển thị lỗi dưới field |
| `INVALID_CREDENTIALS` | 401 | Email không tồn tại hoặc password sai | Alert phía trên form |
| `ACCOUNT_INACTIVE` | 403 | Tài khoản inactive | Alert hướng dẫn liên hệ quản trị viên |
| `RATE_LIMIT_EXCEEDED` | 429 | Quá nhiều lần thử | Disable submit tạm thời |
| `INTERNAL_ERROR` | 500 | Lỗi không mong đợi | Thông báo lỗi chung |

## 10. Security requirements

- Không log password hoặc token.
- Không tiết lộ email có tồn tại hay không.
- Refresh token lưu dạng hash.
- Áp dụng rate limit theo chính sách hệ thống.

## 11. Transaction requirements

Lưu refresh token và cập nhật `last_login_at` phải cùng transaction. Nếu một thao tác thất bại, toàn bộ transaction rollback và không trả token cho client.

## 12. Acceptance criteria

- User hợp lệ đăng nhập thành công.
- User sai credentials nhận lỗi thống nhất.
- User inactive không nhận token.
- Login screen hiển thị đúng validation và API errors.
- Không submit trùng request.
- Dashboard nhận và hiển thị đúng thông tin user.
