# Design: User Login

## 1. Design source

- Figma URL: chưa cấu hình
- Frames: `Login / Mobile`, `Login / Desktop`
- Design system: sử dụng design system của dự án; không tự tạo token màu mới nếu chưa được duyệt.

## 2. Screens

| Screen | Route | Primary purpose |
|---|---|---|
| Login | `/login` | Nhập email và password |
| Dashboard header | `/dashboard` | Hiển thị displayName và avatar sau đăng nhập |

## 3. Responsive layout

### Mobile

- Mobile-first.
- Padding ngang 20px.
- Form full width.
- Button full width.
- Không hiển thị illustration.

### Tablet

- Form tối đa 420px, căn giữa.

### Desktop

- Layout hai cột.
- Cột trái là illustration.
- Cột phải chứa form tối đa 420px.

## 4. Components

### EmailInput

- Label: `Email`.
- Placeholder: `name@example.com`.
- Validate khi blur và submit.
- Error nằm dưới input.

### PasswordInput

- Label: `Mật khẩu`.
- Có nút show/hide.
- Enter submit.
- Không trim.

### LoginButton

- Text: `Đăng nhập`.
- States: default, hover, focus, pressed, disabled, loading.
- Loading hiển thị spinner nhưng không đổi chiều rộng.

### FormAlert

- Hiển thị API/business error phía trên form.
- Không dùng toast cho field validation.

## 5. Field validation display

| Field | Rule | Message | Display location |
|---|---|---|---|
| Email | Required | `Vui lòng nhập email` | Dưới EmailInput |
| Email | Invalid format | `Email không đúng định dạng` | Dưới EmailInput |
| Password | Required | `Vui lòng nhập mật khẩu` | Dưới PasswordInput |
| Password | Too short | `Mật khẩu phải có ít nhất 8 ký tự` | Dưới PasswordInput |

Sau submit, focus vào field lỗi đầu tiên.

## 6. UI states

- Initial.
- Field validation error.
- Submitting/loading.
- Invalid credentials.
- Inactive account.
- Rate limited.
- Network error.
- Success and redirect.

## 7. Animation

| Trigger | Animation | Duration | Reduced motion |
|---|---|---:|---|
| Form xuất hiện | Fade + translate nhẹ | 180ms | Chỉ fade hoặc không animation |
| Error alert xuất hiện | Fade in | 150ms | Không translate |
| Login button loading | Spinner | Liên tục | Spinner tối giản |

Không dùng shake animation cho lỗi.

## 8. API data rendering

| API field | Frontend model | Component | Display rule |
|---|---|---|---|
| `accessToken` | `auth.accessToken` | Không render | Dùng cho authenticated requests |
| `refreshToken` | Secure storage | Không render | Dùng refresh session |
| `user.id` | `auth.currentUser.id` | Không render trực tiếp | User identity |
| `user.displayName` | `auth.currentUser.displayName` | DashboardHeader | Hiển thị tên user |
| `user.avatarUrl` | `auth.currentUser.avatarUrl` | DashboardAvatar | Fallback initials nếu null |
| `user.roles` | `auth.roles` | Sidebar/router | Điều khiển quyền truy cập |

## 9. Accessibility

- Input có label thật.
- Error dùng `aria-describedby`.
- Icon show/hide password có accessible name.
- Focus state nhìn thấy rõ.
- Tab order đúng.
- Enter submit.
- Hỗ trợ reduced motion.
- Màu đạt WCAG AA.

## 10. UI acceptance criteria

- UI đúng layout mobile và desktop.
- Có đầy đủ loading, disabled, validation và API error states.
- Không submit hai lần.
- Dữ liệu user fill đúng Dashboard header.
- Hoạt động hoàn toàn bằng bàn phím.
