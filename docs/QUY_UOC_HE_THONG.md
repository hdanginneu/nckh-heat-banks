QUY ƯỚC HỆ THỐNG FILE (chốt 26/11/2026).

## Một quy tắc
- LOCAL = "~/Projects/NCKH NEU /nckh-heat-banks" (git). Nơi làm việc DUY NHẤT: code, kế hoạch phân
  tích (PAP, RULES, hash), tài liệu kỹ thuật, dữ liệu đang dùng (input), kết quả (output), bản xuất
  bản thảo, PDF tham khảo.
- OneDrive ("NCKH - NEU/"): KHÔNG làm việc ở đó nữa. Phần không dùng nằm lại làm kho lưu trữ nguội,
  không sửa; quyết xoá hay chuyển sau khi nộp giải.
- Môi trường chung của nhóm (chỉ nhận bản đã thống nhất, chia sẻ một chiều từ LOCAL):
  GitHub (code, kết quả nhỏ; repo công khai nên KHÔNG đưa dữ liệu gốc lên);
  Google Drive (bản thảo, dữ liệu phát hành kèm MANIFEST).
  Teammate góp ý qua comment hoặc PR; chỉ Hdang gộp ngược vào LOCAL.
- Không file nào có hai bản đang làm việc ở hai nơi.

## Cấu trúc LOCAL (dự kiến)
_claude_pap/      code, PAP, RULES, hash: giữ nguyên (đã đóng băng)
config/paths.py   nơi duy nhất ghi đường dẫn dữ liệu (code mới dùng)
setup_paths.sh    lớp tương thích cho code đóng băng; symlink chỉ trỏ BÊN TRONG repo
docs/             CODE_MAP, FILE_STATUS, DECISIONS, MIGRATION_PLAN, QUY_UOC_HE_THONG
data/input/       dữ liệu gốc (git bỏ qua; MANIFEST được commit)
data/output/      panel, kết quả, jobs, hình (git bỏ qua trừ file nhỏ làm bằng chứng)
manuscript/       bản xuất docx/md (bản sống ở Claude Docs)
references/       PDF tham khảo (git bỏ qua)

## Ràng buộc
- Không sửa code đã đóng băng (55 file có hash). Đường dẫn cũ giữ chạy được qua setup_paths.sh.
- Mỗi bước chuyển kết thúc bằng verify_hashes.py và verify_data.py.
- Không mở file đang dataless trên OneDrive bằng script; Hdang tự bấm "Always Keep on This Device" trước.
- Chỉ Claude Code thực hiện di chuyển file. Mỗi bước phải được Hdang duyệt trước khi làm.
