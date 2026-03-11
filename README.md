# Maktab kelib-ketish hisoboti (Yuz orqali)

Bu loyiha o'quvchilarning **yuz ma'lumoti** orqali maktabga kelgan va ketgan vaqtini qayd etadi va natijani **Excel jadvalga** yozib boradi.

## Imkoniyatlar
- O'quvchini ism va sinf bilan ro'yxatdan o'tkazish (yuz rasmi bilan)
- Kamera orqali kelganini/ketganini belgilash
- Mos kelgan o'quvchini aniqlash
- `data/attendance.xlsx` fayliga avtomatik yozish
- Web interfeys (Flask)

## Texnologiyalar
- Python + Flask
- `face_recognition` (yuz encoding va taqqoslash)
- OpenCV (`opencv-python`)
- `openpyxl` (Excel yozish)

## O'rnatish
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

## Ishga tushirish
```bash
python app.py
```
So'ng brauzerda oching: `http://127.0.0.1:5000`

## Foydalanish
1. **Ro'yxatdan o'tkazish** bo'limida:
   - Ism
   - Sinf
   - Kameradan olingan rasm
   - “Ro'yxatdan o'tkazish” tugmasi
2. **Davomat** bo'limida:
   - “Keldi” yoki “Ketdi” tanlang
   - Kameradan rasm yuboring
3. Tizim o'quvchini topsa, vaqtni Excelga yozadi.

## Muhim eslatmalar
- Yaxshi yorug'likda ishlating.
- Har bir rasmda bitta yuz bo'lishi kerak.
- `face_recognition` kutubxonasi ba'zi tizimlarda qo'shimcha build paketlar talab qilishi mumkin.

## Saqlanadigan fayllar
- `data/students.json` — ro'yxatdan o'tgan o'quvchilar va yuz encodinglari
- `data/attendance.xlsx` — davomat jurnali
