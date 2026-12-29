# satstudent-lab

Mô hình đồ chơi chính xác (exact toy models) quanh các con số headline
của SAT: SOM-Attention Transformer cho dự đoán định hướng học sinh.

**English summary:** Exact, standard-library-only toy models around the
headline numbers of arXiv:2612.41157: 485 records, five orientation
classes, a 5x5 prototype grid, nested 5-fold CV with two seeds, SAT
macro-F1 0.818/0.820 with population topographic error 0.014/0.010 vs
0.058/0.062 for a post-hoc SOM, while Random Forest / XGBoost reach
macro-F1 0.855–0.895. No model, data or measurement from the paper is
reproduced.

## Nguồn số liệu

Chỉ đọc abstract của arXiv:2612.41157, "SAT: A SOM-Attention
Transformer for Topology-Preserving and Interpretable Student
Orientation Prediction" (Mohammed Amine El Mrabet, Morad Badrani,
Hicham El Mrabet, Khalid El Makkaoui, Ibrahim Ouahbi, nộp 24/12/2026):
Kohonen SOM khả vi gắn vào multi-head attention, attention logits được
điều chuẩn bằng độ gần tô-pô từ soft Best Matching Unit, population
head ánh xạ mỗi học sinh lên lưới prototype **5x5**. Dữ liệu tự dựng
**485** hồ sơ học sinh đầu bậc sau trung học ở Maroc (tự đánh giá học
tập, sở thích Holland RIASEC, mười kỹ năng tự báo, ba biến ngữ cảnh
phân loại, một trong **năm** nhãn định hướng). Nested 5-fold CV, hai
seed: SAT tham chiếu đạt macro-F1 **0,818** và **0,820**, population
topographic error **0,014** và **0,010**, so với **0,058** và **0,062**
của SOM hậu kỳ gắn trên Vanilla Transformer. Macro-F1 của SAT ngang
MLP và Vanilla Transformer, trong khi Random Forest và XGBoost cao hơn
(**0,855–0,895**). Ablation: số hạng tô-pô dân số chịu trách nhiệm tổ
chức bản đồ; attention bias và soft assignment đều làm tăng attention
TE của bản tham chiếu mà không thấy hiệu ứng lên độ chính xác hay bản
đồ dân số. Abstract không nêu định nghĩa chính xác của topographic
error, phân phối năm lớp, hay macro-F1 từng baseline — mọi thứ ngoài
headline là hình thức hoá tự dựng và ghi rõ như vậy.

## Phát hiện chính (kiểm chứng bằng test + benchmark)

- **TE trung bình giảm đúng 5 lần.** SAT (0,014+0,010)/2 = 0,012 so
  post-hoc (0,058+0,062)/2 = 0,060: tỉ lệ đúng 5, giảm 80%. Theo seed
  tỉ lệ là 29/7 ≈ 4,14 và 31/5 = 6,2 — seed 2 đẹp hơn hẳn seed 1.
- **Đồ chơi đếm TE: làm tròn khoá duy nhất số đếm.** Nếu TE là tỉ lệ
  trên 485 hồ sơ (đồ chơi, abstract không định nghĩa), bốn số báo cáo
  chỉ tương thích với đúng một số đếm mỗi số: 7, 5, 28, 30. Gộp hai
  seed: 12 vs 58, tỉ lệ 29/6 ≈ 4,83.
- **Ý nghĩa thống kê đồ chơi không phụ thuộc ghép cặp.** Từ marginal
  ghép cặp 28 vs 7 trên 485, McNemar χ² ∈ [12,6; 21]; 30 vs 5 cho
  χ² ∈ [17,86; 25] — p < 0,001 với mọi cách ghép cặp tương thích.
  Wilson95 gộp đồ chơi (12/970 vs 58/970, hai seed tương quan nên chỉ
  minh hoạ): [0,0071; 0,0215] vs [0,0465; 0,0765], không chồng nhau.
- **Cái giá của bản đồ đọc được là 0,036–0,076 macro-F1.** Ensemble
  0,855–0,895 hơn SAT trung bình 0,819 đúng 9/250 tới 19/250, đóng
  19,9–42,0% headroom còn lại của SAT. Abstract không cho TE của
  ensemble nên không so tô-pô trực tiếp được.
- **Định giá tô-pô đồ chơi U = F1 − λ·TE.** SAT thắng ensemble nếu TE
  của ensemble vượt ngưỡng hoà vốn: λ=1 cần TE > 0,048 (F1 0,855) hay
  > 0,088 (0,895); λ=5 chỉ cần > 0,0192 hay > 0,0272; λ=20 cần
  > 0,0138 hay > 0,0158 — tức nếu người dùng định giá một điểm TE
  bằng năm điểm F1, ensemble gần như chắc thua trừ khi bản đồ của nó
  cũng rất sạch.
- **Macro-F1 0,819 ép mọi lớp phải sống.** Một lớp F1 = 0 trần macro
  là 4/5 = 0,800 < 0,818, nên cả năm lớp đều có F1 > 0; lớp tệ nhất
  bị chặn dưới 19/200 = 0,095. Census lưới (bốn lớp x%, lớp thứ năm
  y%, bước 5%): chỉ 55/441 ô chạm macro ≥ 0,819.
- **Baseline tầm thường ở rất xa.** Đoán một lớp duy nhất: macro-F1
  1/15 ≈ 0,067 (prevalence 1/5) tới 2/15 ≈ 0,133 (prevalence 1/2);
  đoán ngẫu nhiên đều trên lớp cân bằng cho 0,2 — headline gấp hơn
  bốn lần.
- **Số học thiết kế khớp tròn.** 485 = 5×97: mỗi fold test 97, train
  388; lưới 25 prototype trung bình 97/5 = 19,4 hồ sơ/ô, nếu gán đều
  ngẫu nhiên số ô trống kỳ vọng ~6,3e-8 — ô trống quan sát được (nếu
  có) là tín hiệu cấu trúc, không phải nhiễu chiếm chỗ.
- **Hai seed cho độ ổn định mỏng.** Chênh F1 giữa seed 0,002 (SD mẫu
  hai điểm ≈ 0,0014), chênh TE 0,004 (SD ≈ 0,0028, bằng 23,6% TE
  trung bình của SAT) — TE dao động tương đối mạnh hơn F1 nhiều.

## Chạy

```bash
python3 -m unittest discover -s tests -v   # 23 test
python3 benchmarks/bench.py                # 8 bảng số liệu
```

Thư viện chuẩn thuần, số học chính xác bằng `fractions.Fraction` ở mọi
chỗ có thể. Giấy phép MIT.
