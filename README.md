# AI Agent Project Starter

Bộ khởi tạo dự án giúp nhiều AI agent làm việc theo cùng một cấu trúc Feature → Backend → Frontend → QA → Integration.

Repo này kết hợp:

- **AGENTS.md + `tasks.yaml`** — điều phối đa agent và source of truth khi code
- **Spec Kit** — sinh/làm giàu spec, plan, checklist
- **Superpowers** — brainstorm, TDD, debug, review

Đọc `AGENTS.md` trước mọi thay đổi code.

## 0. Dùng lại cho dự án mới (không làm lại từ đầu)

Bạn **không** cần lặp lại toàn bộ cấu hình mỗi lần. Tách thành 2 lớp:

| Lớp | Cài một lần trên máy | Mỗi dự án mới |
|---|---|---|
| Spec Kit CLI | `uv tool install specify-cli` | `specify init …` |
| Superpowers | Cài plugin trong Cursor (user-level) | Không cần cài lại |
| Pack của repo này (AGENTS, bridge, overrides, schema) | Giữ path tới starter / GitHub template | Bootstrap hoặc “Use template” |

### Cách A — GitHub Template (đơn giản nhất)

1. Repo này là **GitHub Template** (hoặc bật: Settings → General → Template repository).
2. Mỗi dự án mới trên GitHub: **Use this template** → Create a new repository.
3. Clone repo mới về máy, mở bằng Cursor.
4. `pip install -r requirements.txt`
5. Bắt đầu feature bằng `/speckit-specify` (Superpowers đã cài user-level trên Cursor).

CLI một lần trên máy (nếu chưa có):

```powershell
uv tool install specify-cli
```

### Cách B — Bootstrap 1 lệnh vào project bất kỳ

Trên máy chỉ cần CLI đã cài sẵn. Với project mới:

```powershell
mkdir D:\work\my-app
cd D:\work\my-app

# Gắn STARTER_ROOT một lần trên máy (khuyến nghị)
setx STARTER_ROOT "E:\ai-agent-project-starter"

python "$env:STARTER_ROOT\scripts\bootstrap_from_starter.py" . --init --force
pip install -r requirements.txt
```

Script sẽ:

1. Chạy `specify init --integration cursor-agent` nếu chưa có Spec Kit
2. Copy `AGENTS.md`, schema, templates, bridge, constitution, Cursor rule, CI
3. Cài preset Spec Kit từ `packaging/agent-multi-agent-sdd`

Thêm sample Login: `--with-sample`.

### Cách C — Chỉ gắn template Spec Kit (project đã có Spec Kit)

```powershell
specify preset add --dev E:\ai-agent-project-starter\packaging\agent-multi-agent-sdd
```

Cách C **không** copy `AGENTS.md` / bridge / schema — dùng khi bạn chỉ cần override template.

### Checklist “máy mới” (một lần)

```powershell
# 1) Spec Kit CLI
uv tool install specify-cli
specify --version

# 2) Superpowers trong Cursor
#    Settings → Plugins / Skills → cài Superpowers (user-level)

# 3) Nhớ path starter
setx STARTER_ROOT "E:\ai-agent-project-starter"
```

Sau đó mỗi dự án chỉ còn bootstrap (Cách A hoặc B).

## 1. Cấu trúc

```text
.
├── AGENTS.md                          # Luật điều phối agent (ưu tiên cao nhất)
├── README.md
├── schemas/
│   └── tasks.schema.json
├── templates/
│   ├── spec.template.md
│   ├── design.template.md
│   └── tasks.template.yaml
├── packaging/
│   └── agent-multi-agent-sdd/         # Spec Kit preset tái sử dụng
├── scripts/
│   ├── bootstrap_from_starter.py      # Bootstrap 1 lệnh cho project mới
│   ├── validate_tasks.py
│   ├── bridge_tasks_to_yaml.py
│   └── fixtures/sample-tasks.md
├── specs/
│   └── 001-authentication/
│       ├── spec.md                    # WHAT / WHY
│       ├── design.md                  # UI (nếu có)
│       ├── plan.md                    # HOW (Spec Kit, tùy chọn nhưng khuyến nghị)
│       └── tasks.yaml                 # Task board thực thi (SSOT)
├── .specify/                          # Spec Kit infrastructure
│   ├── memory/constitution.md
│   ├── templates/
│   │   └── overrides/                 # Project Spec Kit templates
│   │       ├── spec-template.md
│   │       ├── plan-template.md
│   │       └── tasks-template.md      # Role tags + yaml-task blocks
│   └── scripts/
├── .cursor/
│   ├── skills/speckit-*/              # Spec Kit skills
│   └── rules/agent-orchestration.mdc
└── .github/workflows/
    └── validate-specs.yml
```

## 2. Kết hợp Spec Kit + Superpowers

### Vai trò từng lớp

| Lớp | Dùng để | Không dùng để |
|---|---|---|
| Superpowers brainstorming | Làm rõ ý tưởng trước khi viết artifact | Thay `spec.md` / `tasks.yaml` |
| Spec Kit `/speckit-*` | Tạo `spec.md`, `plan.md`, analyze/checklist | Thay task board `tasks.yaml` |
| `tasks.yaml` + AGENTS.md | Giao việc BE/FE/QA/INT, status, evidence | — |
| Superpowers TDD / debug / review | Cách làm khi implement | Tạo board task thứ hai |

### Luồng chuẩn

```text
brainstorming
  → /speckit-constitution   (một lần / khi đổi nguyên tắc)
  → /speckit-specify        → specs/<feature>/spec.md
  → design.md               (bắt buộc nếu có UI)
  → /speckit-clarify        (nếu còn mơ hồ)
  → /speckit-plan           → specs/<feature>/plan.md
  → bridge → tasks.yaml     (bắt buộc trước khi code)
  → validate_tasks.py
  → /speckit-analyze | /speckit-checklist  (tuỳ chọn)
  → implement 1 task ready theo role + TDD
  → review → QA/INT → done
```

### Lệnh Spec Kit thường dùng

| Skill | Mục đích |
|---|---|
| `/speckit-constitution` | Nguyên tắc dự án |
| `/speckit-specify` | Viết/ cập nhật spec |
| `/speckit-clarify` | Làm rõ điểm mơ hồ |
| `/speckit-plan` | Kế hoạch kỹ thuật |
| `/speckit-analyze` | Kiểm tra consistency |
| `/speckit-checklist` | Checklist chất lượng yêu cầu |
| `/speckit-converge` | Bổ sung việc còn thiếu sau khi đã có code |

**Hạn chế:** không dùng `/speckit-implement` làm executor mặc định. Implement theo từng task `ready` trong `tasks.yaml` (xem `AGENTS.md`).

Nếu Spec Kit sinh `tasks.md`, coi đó là bản nháp. Template override + `scripts/bridge_tasks_to_yaml.py` chuyển draft sang `tasks.yaml` trước khi code.

## 3. Bắt đầu feature mới

### Cách khuyến nghị (có Spec Kit)

1. Brainstorm với agent (Superpowers).
2. Chạy `/speckit-specify` với mô tả feature.
3. Nếu có UI: tạo/điền `design.md` từ `templates/design.template.md`.
4. Chạy `/speckit-plan`.
5. Chạy `/speckit-tasks` (template override yêu cầu block `yaml-task` + tag `[BE]`/`[FE]`/`[QA]`/`[INT]`).
6. Bridge + validate:

```bash
python scripts/bridge_tasks_to_yaml.py specs/<feature>/tasks.md --force
python scripts/validate_tasks.py specs/<feature>/tasks.yaml
```

Hoặc viết tay `tasks.yaml` từ `templates/tasks.template.yaml` nếu không dùng `/speckit-tasks`.

### Cách thủ công (không dùng Spec Kit)

Ví dụ tạo feature `002-user-profile`:

```bash
mkdir -p specs/002-user-profile
cp templates/spec.template.md specs/002-user-profile/spec.md
cp templates/design.template.md specs/002-user-profile/design.md
cp templates/tasks.template.yaml specs/002-user-profile/tasks.yaml
```

Sau đó thay toàn bộ mã mẫu `T000` thành mã feature mới, ví dụ `T002`.

## 4. Viết `spec.md`

`spec.md` mô tả hệ thống phải làm gì:

- Mục tiêu nghiệp vụ.
- Phạm vi.
- Actor và precondition.
- Input validation.
- Business rules.
- Processing flow.
- Error handling.
- Security và transaction.
- Acceptance criteria.

Không đặt checklist triển khai trong `spec.md`.

## 5. Viết `design.md`

Chỉ cần cho feature có UI. File này mô tả:

- Màn hình và route.
- Figma/design source.
- Layout mobile, tablet, desktop.
- Component và trạng thái.
- Validation display.
- Loading, error, empty, success states.
- Animation.
- Responsive behavior.
- Accessibility.
- UI acceptance criteria.

Nếu chưa có design được phê duyệt, task tạo UI production nên để `blocked`.

## 6. Viết `plan.md` (Spec Kit)

`plan.md` mô tả HOW:

- Tech stack và ràng buộc.
- Cấu trúc thư mục.
- Quyết định kỹ thuật / research.
- Contracts / data model nếu có.

`plan.md` hỗ trợ chia task; **không** thay `tasks.yaml`.

## 7. Viết `tasks.yaml`

Mỗi feature có một task cha và các task con.

Ví dụ:

```text
T001 User Login
├── T001.1 [BE] Create Login API
├── T001.2 [FE] Create Login UI
├── T001.3 [FE] Integrate Login API
├── T001.4 [QA] Verify Login Feature
└── T001.5 [INT] Verify End-to-End Login Flow
```

Frontend UI có thể chạy song song với Backend API bằng mock data nếu API contract đã rõ.

Frontend Integration phải phụ thuộc cả Backend API và Frontend UI.

QA và Integration phải phụ thuộc vào implementation tương ứng.

## 8. Kiểm tra task

Cài dependency:

```bash
pip install pyyaml jsonschema
```

Chạy validator:

```bash
python scripts/validate_tasks.py specs/001-authentication/tasks.yaml
```

Validator kiểm tra:

- JSON Schema.
- ID và parent ID.
- Dependency có tồn tại không.
- Dependency cycle.
- Field bắt buộc theo từng loại task.
- Trạng thái `blocked`, `ready`, `done` có hợp lệ không.
- Task hoàn thành có ghi test result và changed files không.

## 9. Quy trình cho AI agent

### Khi bắt đầu

```text
Read AGENTS.md.
Read constitution.md when present.
Read the selected feature's spec.md, design.md, plan.md (if any), and tasks.yaml.
Run the task validator.
Select only one task with status ready that matches your role.
Set it to in_progress and record assigned_agent and started_at.
Use TDD for implementation tasks.
Implement only the selected task.
```

### Khi hoàn thành implementation

```text
Run relevant tests.
Record changed_files, commands_executed, test_results, notes, and blockers.
Set the task to review, not done.
Run the task validator again.
```

### Khi QA xác nhận

```text
Verify every acceptance criterion and definition-of-done item.
Record test evidence.
Set the reviewed task to done only when all checks pass.
```

## 10. Chạy song song

Với Login:

- Backend agent làm `T001.1`.
- Frontend agent làm `T001.2` bằng mock data.
- Hai task không phụ thuộc nhau nên chạy song song.
- `T001.3` chỉ sẵn sàng khi `T001.1` và `T001.2` đã done.
- QA chuẩn bị test case sớm nhưng chỉ thực thi đầy đủ khi integration hoàn thành.

## 11. CI

Workflow `.github/workflows/validate-specs.yml` tự động kiểm tra mọi `tasks.yaml` khi push hoặc tạo pull request.

Nếu agent viết sai định dạng, thiếu mapping, dùng dependency không tồn tại hoặc đánh dấu task done không hợp lệ, CI sẽ fail.

## 12. Prompt mẫu theo vai trò

### Backend Agent

```text
You are the Backend Agent.
Read AGENTS.md and the selected feature documents.
Validate tasks.yaml.
Select one ready backend task.
Use TDD. Implement exactly its contract, validations, processing logic, security, transaction rules, mappings, tests, and definition of done.
Do not change UI design or unrelated tasks.
Record execution evidence and move the task to review.
```

### Frontend Agent

```text
You are the Frontend Agent.
Read AGENTS.md, spec.md, design.md, and tasks.yaml.
Validate tasks.yaml.
Select one ready frontend task.
Follow the approved design, UI states, validation, animation, responsive, accessibility, mappings, and tests.
Use mocks only when the task explicitly allows it.
Use TDD where applicable.
Record execution evidence and move the task to review.
```

### QA Agent

```text
You are the QA Agent.
Read AGENTS.md and all documents for the selected feature.
Validate tasks.yaml.
Verify related backend, frontend, and integration tasks against their acceptance criteria.
Record reproducible evidence.
Mark tasks done only after every required check passes.
```
