# MUTARA-like Dynamic News Website (Flask)

## 1. Ibisabwa
- Python 3.10 cyangwa nshya
- Internet si ngombwa kugira ngo ukore local

## 2. Gushyiraho
```bash
python -m venv venv
# Windows:
venv\\Scripts\\activate
# Linux / macOS:
source venv/bin/activate

pip install -r requirements.txt
python app.py
```
Fungura `http://127.0.0.1:5000`.

## 3. Admin
- URL: `http://127.0.0.1:5000/login`
- Username: `admin`
- Password ya mbere: `ChangeMe123!`

Hindura password mbere yo gushyira website kuri internet. Ushobora gushyiraho environment variable `ADMIN_PASSWORD` mbere yo gutangiza app bwa mbere. `SECRET_KEY` nayo igomba guhindurwa.

## 4. Ibyo ikora
- Kureba inkuru nshya kuri homepage
- Gushakisha inkuru
- Gufungura inkuru yose
- Gutoranya inkuru hakurikijwe category
- Admin login
- Kongeraho, guhindura no gusiba inkuru
- Gushyiraho amafoto
- Kubika amakuru muri SQLite (`news.db`)

## 5. Icyitonderwa
Iyi ni starter project yigenga, ikoresha design ihumekewe n'imiterere rusange y'ifoto watanze. Ntabwo ari kopi y'urubuga rwa MUTARA, kandi nta makuru cyangwa amafoto bya MUTARA byakuwemo. Shyiraho logo, amafoto n'amakuru ufitiye uburenganzira.
