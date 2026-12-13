Elektron darslik
================
Ochish: index.html faylini brauzerda oching (Internet shart emas).

tools/ papkasida .doc fayldan veb-sahifani yigish skriptlari bor:
  soffice --headless --convert-to html kitob.doc
  python3 convert.py kitob.html out
  (css/ va js/ papkalarini out/ ga nusxalang)
  python3 build.py out        # steam_data.py dagi STEAM mazmuni shu yerda qo`shiladi
  python3 finalize.py out
  python3 pack.py out natija
