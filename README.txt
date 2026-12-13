Elektron darslik
================
Ochish: index.html faylini brauzerda oching (Internet shart emas).

tools/ papkasida .doc fayldan veb-sahifani yigish skriptlari bor:
  soffice --headless --convert-to html kitob.doc
  python3 convert.py kitob.html out
  python3 build.py out
  python3 pack.py out natija
