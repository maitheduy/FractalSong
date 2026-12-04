# Giáo trình Hình học Fractal — sách sống

Phiên bản web "sống" của **Giáo trình Hình học Fractal** (TS. Vũ Thị Hồng Thanh chủ biên; Chương 3: TS. Trần Anh Nghĩa — Trường Đại học Vinh), chuyển nguyên vẹn từ bản nguồn LaTeX: 3 chương, 34 mục, đánh số định nghĩa – định lý – công thức giữ đúng như bản in.

| Cặp đường dẫn | Dành cho |
|---|---|
| https://maitheduy.github.io/FractalSong/ | **Độc giả**: đọc như sách điện tử (lật trang giấy, mục lục, tìm kiếm, bảng tra định nghĩa – định lý, in/lưu PDF) |
| https://maitheduy.github.io/FractalSong/#tac-gia | **Tác giả**: Bàn viết để sửa nội dung, thêm mục, ví dụ, bài tập, hình |

## Cấu trúc kho
```
index.html   ← ứng dụng (trang đọc + bàn viết), kèm bản dữ liệu dự phòng
book.json    ← toàn bộ nội dung giáo trình (trang đọc luôn tải bản mới nhất của tệp này)
images/      ← hình vẽ (SVG vẽ lại từ đúng hệ hàm lặp trong giáo trình)
cong-cu/     ← bộ chuyển LaTeX → sách sống (tex2book.py, figs.py, build_book.py)
```

## Bật GitHub Pages (làm một lần)
Settings → Pages → Source: *Deploy from a branch*, Branch: `main` / `(root)` → Save. Khoảng 1 phút sau sách có ở https://maitheduy.github.io/FractalSong/

## Sửa và xuất bản
1. Mở `…/#tac-gia`, chọn mục ở thanh bên; mỗi khung (văn bản, Định nghĩa, Định lý, Ví dụ, Chứng minh, Bài tập) sửa bằng Markdown + `$công thức$`, có xem trước ngay.
2. **Xem như độc giả** để kiểm tra dàn trang, rồi **Xuất bản → Đẩy book.json lên GitHub** (cần *fine-grained token* chỉ cấp quyền **Contents: Read and write** cho kho này; chủ kho và tên kho đã điền sẵn).

## Chuyển lại từ bản LaTeX mới
Đặt `main.tex`, `hinhhocfractal.sty`, `references.bib` vào `nguon/`, rồi:
```
python3 cong-cu/tex2book.py nguon conv.json
python3 cong-cu/figs.py images
python3 cong-cu/build_book.py .          # chạy trong thư mục chứa template.html
```

## Cú pháp
`$…$` công thức trong dòng · `$$…$$` công thức riêng dòng · `\tag{1.2}` đánh số · `**đậm**` · `*nghiêng*` · `[@khoá]` trích dẫn · `![chú thích](images/hinh.svg)` chèn hình.
