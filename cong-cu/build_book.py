import json, sys
c = json.load(open('conv.json'))
WIDE = {'cantor','cantordust','tamgiac','VonKoch','Dragon1','Sierpinsky','btchuong3','btchuong31','h0','phanphoi','dimHaus','khoangcachHau','kcHausdorff'}
for s in c['sessions']:
    for t in s['steps']:
        if t['type'] == 'figure':
            base = t['src'].split('/')[-1][:-4]
            t['width'] = 100 if base in WIDE else 72
            t.pop('orig', None)
meta = {
 "title": "Giáo trình Hình học Fractal", "kicker": "Giáo trình", "mode": "textbook",
 "subtitle": "Dùng cho đào tạo thạc sĩ Toán Giải tích",
 "author": "TS. Vũ Thị Hồng Thanh", "year": "2026",
 "partLabel": "Chương", "partArabic": True, "sessLabel": "Mục",
 "preface": c['preface'], "prefaceSign": c['prefaceSign'] or "Các tác giả",
 "howto": "Giáo trình gồm **3 chương**; mỗi mục mở trên một trang mới, như một chương nhỏ của sách.\n\n- Khung **xanh lam**: Định nghĩa. Khung **tím**: Định lí, Mệnh đề, Bổ đề, Hệ quả. Khung **xanh lá**: Ví dụ. Khung **vàng**: Nhận xét, Chú ý. Khung **đỏ**: Bài tập.\n- *Chứng minh* được viết sau một vạch dọc mảnh, kết thúc bằng □.\n- Số hiệu định nghĩa, định lí, công thức giữ đúng như bản in, nên có thể đối chiếu với giáo trình giấy.\n- **Bản đồ giáo trình** ở đầu sách và **Bảng tra định nghĩa – định lí** ở cuối sách: bấm vào một dòng để lật đến đúng trang.\n- Các hình fractal trong bản sống được **vẽ lại bằng máy** từ đúng hệ hàm lặp mô tả trong bài; ảnh chụp sẽ được tác giả bổ sung.\n\nLật trang bằng phím ← →, vuốt trên điện thoại, hoặc nắm mép trang kéo như sách thật. Nút **Aa** để chỉnh cỡ chữ, nền và hiệu ứng lật trang; nút tìm kiếm để tra một khái niệm.",
 "mapIntro": "Ba chương đi từ nền tảng đến ứng dụng: khoảng cách Hausdorff, tập fractal và độ đo Hausdorff; chiều tôpô và chiều Hausdorff (trọng tâm của giáo trình); chiều hộp, chiều hộp mở rộng và chiều gói.",
 "colophon": "*Giáo trình Hình học Fractal* — sách sống.\nChủ biên: TS. Vũ Thị Hồng Thanh. Chương 3: TS. Trần Anh Nghĩa.\nViện Sư phạm Tự nhiên — Trường Đại học Vinh.\nCông thức hiển thị bằng KaTeX từ bản nguồn LaTeX của giáo trình.",
 "rcIntro": "", "ledgerIntro": "", "roadmap": "", "preludeAudio": "", "preludeText": "",
 "repoUrl": "https://github.com/maitheduy/FractalSong", "updated": "2026-12-04T11:00:00.000Z",
 "macros": c['macros']
}
data = {"meta": meta, "parts": c['parts'], "sessions": c['sessions'], "refs": c['refs']}
out = sys.argv[1]
open(out + '/book.json', 'w').write(json.dumps(data, ensure_ascii=False))
tpl = open('template.html').read()
open(out + '/index.html', 'w').write(tpl.replace('/*BOOK_DATA*/', json.dumps(data, ensure_ascii=False).replace('</', '<\\/')))
print('ok', round(len(json.dumps(data, ensure_ascii=False))/1024), 'KB')
