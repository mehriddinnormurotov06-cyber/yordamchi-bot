[02.08.2026 15:48] NORMUROTOV MEHRIDDIN: # -*- coding: utf-8 -*-
"""
Yordamchi Telegram Bot — Zarmed universiteti "Qabul nizomi" bo'yicha
- Bilim bazasi shu fayl ICHIDA joylashgan (alohida bilim.txt kerak emas)
- BM25 algoritmi bilan eng mos javobni topadi
- Oʻzbekcha harflarni (oʻ/o', gʻ/g' va h.k.) normallashtiradi
- "Eslab qol:" desangiz yangi ma'lumotni DOIMIY saqlaydi (hotira.json)
- To'liq bepul — hech qanday pullik AI/API ishlatilmaydi

FAQAT 2 TA FAYL KERAK: shu bot.py va requirements.txt
"""

import json
import math
import os
import re
from collections import Counter

from flask import Flask, request
import telebot

# ============ SOZLAMALAR ============
BOT_TOKEN = os.environ.get("BOT_TOKEN", "BU_YERGA_TOKENINGIZNI_YOZING")
MEMORY_FILE = "hotira.json"
JAVOB_TOPILMASA = (
    "Kechirasiz, bu haqida ma'lumotim yo'q \U0001F914\n"
    "Boshqacharoq so'rab ko'ring yoki menga o'rgating:\nEslab qol: <ma'lumot>"
)

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# ============ BILIM BAZASI (Qabul nizomidan) ============
BILIM_MATNI = """[1-bob. Umumiy qoidalar] 1. Ushbu Nizom Oʻzbekiston Respublikasining "Taʼlim toʻgʻrisida"gi Qonuniga muvofiq Zarmed universitetining bakalavriat ta'lim yoʻnalishlariga talabalarni oʻqishga qabul qilish tartibini belgilaydi.

[1-bob. Umumiy qoidalar] 2. Ushbu Nizomda quyidagi asosiy tushunchalar qoʻllaniladi:

[1-bob. Umumiy qoidalar] Zarmed universiteti (keyingi oʻrinlarda --- universitet) --- belgilangan tartibda tashkil etilgan, davlat taʼlim standartlari, davlat taʼlim talablari va oʻquv dasturlariga muvofiq taʼlim xizmatlari koʻrsatish faoliyatini amalga oshirish huquqini beradigan litsenziya asosida taʼlim xizmatlari koʻrsatuvchi hamda belgilangan miqdordagi kreditlarni tan olishni hisobga olgan holda taʼlim va malaka toʻgʻrisidagi hujjat beruvchi, oliy taʼlim va oliy taʼlimdan keyingi taʼlim boʻyicha kadrlar tayyorlovchi, kadrlarni qayta tayyorlash va ularning malakasini oshirish hamda ilmiy-tadqiqot faoliyati bilan shugʻullanuvchi nodavlat oliy taʼlim tashkiloti;

[1-bob. Umumiy qoidalar] Institut (keyingi oʻrinlarda --- institut) --- Zarmed universitetining bakalavriat taʼlim yoʻnalishlari va magistratura mutaxassisliklari bo'yicha talaba va magistrlarni tayyorlovchi, oʻzi birlashtirgan kafedralarning ilmiy tadqiqot ishlariga rahbarlik qiluvchi, ilmiy-tadqiqot faoliyati bilan shugʻullanuvchi universitetning oʻquv-ilmiy, maʼmuriy-tashkiliy va tarkibiy boʻlinmasi.

[1-bob. Umumiy qoidalar] Zarmed universitetining amaldagi tashkiliy tuzilmasida quyidagi institutlar faoliyat yuritadi:
- Muhandislik, iqtisodiyot va gumanitar fanlar instituti;
- Tibbiyot va bioinjeneriya instituti.

[1-bob. Umumiy qoidalar] Zarmed universitetining qabul komissiyasi (keyingi oʻrinlarda --- qabul komissiyasi) --- Zarmed universiteti direktorining buyrugʻi bilan tasdiqlanadigan, belgilangan vazifalar boʻyicha taʼlim yoʻnalishlariga abituriyentlar hujjatlarini qabul qiluvchi, ularga test sinovlari jarayoni boʻyicha maslahatlar, koʻrsatmalar beruvchi, test sinovlarini oʻtkazishning tashkiliy masalalarida ishtirok etuvchi organ;

[1-bob. Umumiy qoidalar] Abituriyent - umumiy oʻrta taʼlim (oʻn bir yillik taʼlim) yoki oʻrta maxsus taʼlim (toʻqqiz yillik tayanch oʻrta va ikki yillik oʻrta maxsus taʼlim) yoki boshlangʻich kasbiy taʼlim (toʻqqiz yillik tayanch oʻrta va ikki yillik boshlangʻich kasbiy taʼlim) tashkilotini tugatgan, hamda Oʻzbekiston Respublikasining "Taʼlim toʻgʻrisida"gi Qonuni kuchga kirguniga (2020-yil 24-sentabr) qadar oʻrta maxsus, kasb-hunar taʼlimi (toʻqqiz yillik umumiy oʻrta va uch yillik oʻrta maxsus, kasb-hunar taʼlimi) tashkilotini tugatgan va bu haqidagi tegishli hujjatga ega boʻlgan shaxs;

[1-bob. Umumiy qoidalar] Abituriyent ruxsatnomasi --- pasport (u boʻlmagan holda shaxsni tasdiqlovchi boshqa hujjat) bilan birgalikda abituriyentning belgilangan sana va vaqtda test sinovlarida ishtirok etishga ruxsat beradigan ushbu Nizomga 1-ilovada keltirilgan shakldagi hujjat.

[1-bob.
[02.08.2026 15:48] NORMUROTOV MEHRIDDIN: Umumiy qoidalar] Qabul komissiyasi --- universitetning mavjud ta'lim yoʻnalishlariga oʻqishga qabul qilish uchun test sinovlarini oʻtkazish, abituriyentlardan hujjatlarni qabul qilish va ularga maslahatlar berish hamda boshqa tashkiliy masalalarni hal etish uchun har yili universitet direktorining buyrugʻi bilan kamida 9 nafar aʼzodan iborat tarkibda tuziladigan komissiya;

[1-bob. Umumiy qoidalar] Qabul komissiyasi raisi --- universitet direktorining buyrugʻi bilan tayinlanadigan, belgilangan vazifa va majburiyatlar boʻyicha qabul jarayoniga mas'ul bo'lgan qabul komissiyasi oʻrinbosarlari va qabul komissiyasi kotibi harakatlariga umumiy rahbarlikni bajaruvchi, nazorat qiluvchi va amaliy yordam koʻrsatuvchi xodim;

[1-bob. Umumiy qoidalar] Qabul menejeri --- universitetning qabul jarayonlarini tashkil etishda ishtirok etuvchi, abituriyentlar va ularning ota-onalariga maslahat hamda axborot xizmati ko'rsatuvchi, ularning hujjatlarini qabul qiluvchi, tegishli axborot tizimlarida amaldagi normativ-huquqiy hujjatlar talablariga muvofiq ro'yxatdan o'tkazuvchi hamda talabalikka tavsiya etilgan abituriyentlar bilan ta'lim xizmatlarini ko'rsatish bo'yicha shartnomalarni rasmiylashtirish uchun mas'ul qabul komissiyasi a'zosi;

[1-bob. Umumiy qoidalar] Test markazi nazoratchisi --- universitet direktorining tegishli buyrug'i asosida belgilangan vazifa va majburiyat boʻyicha test sinovlarida abituriyentlar harakatiga umumiy rahbarlikni amalga oshirish, test sinovining belgilangan tartib boʻyicha oʻtishini qatʼiy nazorat qilishga masʼul boʻlgan va abituriyentlarga test sinovini topshirish tartibi boʻyicha amaliy yordam koʻrsatish uchun jalb qilingan mas'ul qabul komissiyasi a'zosi;

[1-bob. Umumiy qoidalar] Qabul granti --- kirish imtihonlari natijalariga ko'ra abituriyentga Universitet mablag'lari hisobidan bir semestrlik o'qish xarajatlarini to'liq yoki qisman qoplash maqsadida ajratiladigan moliyaviy qo'llab-quvvatlash shakli. Qabul granti quyidagi ikki bosqichdan iborat boʻladi:

[1-bob. Umumiy qoidalar] birinchi bosqich - abituriyent tanlagan bakalavriat taʼlim yoʻnalishiga mos ikkita fandan test sinovlari;

[1-bob. Umumiy qoidalar] ikkinchi bosqich - abituriyent tanlagan bakalavriat ta'lim yo'nalishiga mos ikkita fan bo'yicha fanlar xususiyatidan kelib chiqqan holda amaliy, yozma, ogʻzaki imtihonlar. Universitetning umumiy qabul parametrlariga nisbatan Qabul grantining bakalavriat ta'lim yo'nalishlari kesimidagi ulushini taqsimlash har yili qabul jarayoni boshlanishidan oldin [Universitet Kengashi] qarori asosida amalga oshiriladi.

[1-bob. Umumiy qoidalar] 3. Universitetning mavjud taʼlim shakllariga abituriyentlar Universitet kengashi tomonidan tasdiqlangan qabul parametrlariga muvofiq kirish imtihonlari (test sinovlari, kasbiy (ijodiy) imtihon) natijalariga koʻra toʻplangan ballarning reyting tizimi boʻyicha Qabul granti va (yoki) toʻlov-kontrakt asosida oʻqishga qabul qilinadi.

[2-bob. Qabul komissiyalari faoliyatini tashkil etish va qabul jarayonlariga tayyorgarlik koʻrish] 4. Universitetda oʻqishga qabul jarayonlarini tashkil etish, kirish imtihonlarini (test sinovlari, kasbiy (ijodiy) imtihon) oʻtkazish uchun zarur shart-sharoitlar yaratilishini taʼminlash boʻyicha kamida 9 nafar malakali mutaxassislardan iborat tarkibda qabul komissiyasi (keyingi oʻrinlarda --- qabul komissiyasi) tuziladi.

[2-bob. Qabul komissiyalari faoliyatini tashkil etish va qabul jarayonlariga tayyorgarlik koʻrish] 5. Qabul komissiyasi raisi, uning oʻrinbosarlari va qabul komissiyasi kotibi universitet direktori tomonidan tayinlanadi.

[2-bob. Qabul komissiyalari faoliyatini tashkil etish va qabul jarayonlariga tayyorgarlik koʻrish] 6. Qabul komissiyasi aʼzolarining vazifalari qabul komissiyasi raisi tomonidan belgilanadi.

[3-bob. Abituriyentlarni roʻyxatdan oʻtkazish] 7. Universitetning bakalavriat taʼlim yoʻnalishlariga quyidagilar abituriyent sifatida roʻyxatdan oʻtishi mumkin:
- umumiy oʻrta taʼlim (oʻn bir yillik taʼlim) tashkilotini tugatgan;
[02.08.2026 15:48] NORMUROTOV MEHRIDDIN: - oʻrta maxsus taʼlim (toʻqqiz yillik tayanch oʻrta va ikki yillik  > oʻrta maxsus taʼlim) tashkilotini tugatgan;
- boshlangʻich kasbiy taʼlim (toʻqqiz yillik tayanch oʻrta va ikki  > yillik boshlangʻich kasbiy taʼlim) tashkilotini tugatgan;
- Oʻzbekiston Respublikasining "Taʼlim toʻgʻrisida"gi Qonuni kuchga  > kirguniga (2020-yil 24-sentabr) qadar oʻrta maxsus, kasb-hunar  > taʼlimi (toʻqqiz yillik umumiy oʻrta va uch yillik oʻrta maxsus,  > kasb-hunar taʼlimi) tashkilotini tugatgan va bu haqidagi tegishli  > hujjatga ega boʻlgan shaxslar.

[3-bob. Abituriyentlarni roʻyxatdan oʻtkazish] 8. Universitetga qabul jarayonida abituriyentlarni onlayn tarzda ro'yxatdan o'tkazish, test sinovlarini tashkil etish, yakuniy natijalarni shakllantirish Universitetning qabul platformasi orqali amalga oshiriladi.

[3-bob. Abituriyentlarni roʻyxatdan oʻtkazish] 9. Test sinovlarida ishtirok etishi uchun abituriyentlardan Universitet tomonidan belgilangan miqdorida toʻlov undirilishi mumkin.

[3-bob. Abituriyentlarni roʻyxatdan oʻtkazish] 10. Bunda toʻlovni amalga oshirmagan abituriyentlarga test sinovlari imtihonlarida ishtirok etish uchun ruxsatnoma shakllantirilmaydi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 11. Taʼlim yoʻnalishlari roʻyxati, ularga mos keluvchi fanlar majmuasi, test topshiriqlari soni, baholash mezonlari va test sinovlari oʻtkaziladigan joylar har yili universitet direktorining tegishli buyrug'i bilan tasdiqlanadi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 12. Test sinovlari har yili may --- sentabr oylarida, qoida tariqasida, kuniga ikki yoki uch smenada oʻtkaziladi. Qabul komissiyasi tomonidan test sinovlarini oʻtkazishning aniq muddatlari belgilanadi. Test sinovlarini o'tkazish grafigi Universitetning rasmiy veb-sayti va ijtimoiy tarmoq sahifalarida e'lon qilinadi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 13. Abituriyent umumtaʼlim tashkilotida qaysi tilda tahsil olganidan qatʼi nazar, test sinovlari va kasbiy (ijodiy) imtihonni universitetda oʻqiydigan tilda topshiradi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 14. Abituriyentlarni test sinovlari oʻtkaziladigan test markazida nazorat xizmati postlari (KPP) orqali kiritish, test sinovlari jarayonida jamoat tartibini saqlash va jamoat xavfsizligini taʼminlash universitetning Qabul komissiyasining tegishliligi bo'yicha a'zolari tomonidan amalga oshiriladi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 15. Binoga tegishli hududda va binoga kirish joylarida abituriyentlarning to'g'ri harakatlanishini ta'minlash maqsadida yo'naltiruvchi ko'rsatkichlar o'rnatilgan bo'lishi shart.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 16. Test sinovlari oʻtkaziladigan xonada test jarayoni uchun zarur axborot, texnik, tibbiy va maishiy sharoitlar yaratilgan boʻlishi lozim.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 17. Test sinovlarini adolatli va xolisona oʻtkazish mazkur Nizom talablariga qatʼiy rioya etgan holda, Nizomda belgilangan talablarga muvofiq test sinovlarini oʻtkazish boʻyicha tashkiliy ishlar universitetning Qabul komissiyasi raisi boshchiligida komissiya tarkibi va aʼzolari tomonidan taʼminlanadi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 18. Test topshiriqlari umumiy oʻrta va oʻrta maxsus, kasb-hunar taʼlimining umumtaʼlim fanlari oʻquv dasturlariga muvofiq tuziladi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 19. Roʻyxatdan oʻtishda test topshirish tili sifatida oʻzbek tilini tanlagan abituriyentlar uchun test topshiriqlari lotin alifbosida shakllantiriladi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 20. Test topshiriqlarini bajarish uchun har 60 ta test topshirigʻiga 1 soat vaqt belgilanadi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 21.
[02.08.2026 15:48] NORMUROTOV MEHRIDDIN: Test sinovlari oʻtkaziladigan kunda qabul menejeri tomonidan taqdim qilinadigan ushbu Nizomga 1-ilovada keltirilgan shakldagi ruxsatnomaga ega boʻlmagan shaxslarning test sinovlari oʻtkazilishi belgilangan hududga kirishi taqiqlanadi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 22. Abituriyent qabul menejeri belgilab bergan sana va vaqtda test sinovlarida ishtirok etadi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 23. Abituriyent uchun mazkur sana va vaqt qatʼiy hisoblanib, unga boshqa sana va vaqtda test sinovlarida ishtirok etish uchun ruxsat berilmaydi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 24. Abituriyent oʻzi tanlagan kampusda (Samarqand yoki Buxoro) tashkil etiladigan test sinovlarida ishtirok etish huquqiga ega.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 25. Kunlik test sinovlari natijalari qabul komissiyasining masʼul kotibi va raqamli ta'lim texnologiyalari markazi mas'ul xodimlari tomonidan imzolanadigan qaydnomada aks ettiriladi hamda qabul komissiyasining tegishli qarori bilan tasdiqlanadi va belgilangan tartibda universitetning rasmiy veb-sayti va ijtimoiy tarmoq sahifalarida e'lon qilinadi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 2-§. Test sinovlarini oʻtkazishda Qabul komissiyasi, Test markazi nazoratchisi, Qabul menejeri va Abituriyentlarning vazifalari, huquqlari va majburiyatlari

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 26. Quyidagilar test sinovlariga tayyorgarlik koʻrish va ularni oʻtkazishda [Qabul komissiyasi raisining] vazifalari hisoblanadi:
- Har yili test sinovlari boshlangunga qadar test sinovlari  > oʻtkaziladigan xonalarni tayyor holatga keltirish hamda bu haqda  > universitet rahbariyatiga maʼlumot berish;
- Test sinovi boʻlib oʻtadigan binolarni zaxira energiya manbai bilan  > taʼminlash;
- Test sinovlarini oʻtkazish jarayonida qoʻllaniladigan materiallarni  > sifatli va nuqsonsiz ishlab chiqishini nazorat qilish;
- Qabul jarayoniga jalb etilgan qabul komissiyasi a'zolari hamda  > barcha mas'ullarga umumiy rahbarlik qilish va ularga  > amaliy-uslubiy yordam ko'rsatish;
- Test sinovlarining boshlanishi va tugashini qatʼiy nazorat qilish,  > test sinovlarini adolatli, xolisona va mazkur Nizomda belgilangan  > talablar asosida oʻtishini taʼminlash;
- Test sinovlari uchun belgilangan vaqt tugagandan soʻng 10 daqiqa  > ichida nazoratchilardan test natijalarini qabul qilib olish;
- Kunlik test sinovlari yakunlangandan so'ng, test sinovlari  > natijalari asosida Qabul komissiyasining tegishli qarorini qabul  > qilish hamda talabalikka tavsiya etilgan va tavsiya etilmagan  > abituriyentlar ro'yxatini e'lon qilish jarayonini nazorat qilish.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 27. Quyidagilar test sinovlariga tayyorgarlik koʻrish va ularni oʻtkazishda [Test markazi nazoratchisining] (keyingi oʻrinlarda --- nazoratchi) vazifalari hisoblanadi:
- Har yili test sinovlari boshlangunga qadar test sinovlari  > oʻtkaziladigan xonalarni tayyor holatga keltirish hamda bu haqda  > universitet rahbariyatiga maʼlumot berish;
- Test sinovlari boshlanishidan kamida 1 (bir) kun oldin tijorat  > direktori tomonidan taqdim etilgan abituriyentlarning guruhlar  > kesimidagi roʻyxatini qabul qilib olish;
- Belgilangan sanalarda test sinovlari o'tkazilishi rejalashtirilgan  > markazga ertalab soat 08:00 dan kechikmasdan yetib kelish hamda  > test jarayonlariga puxta tayyorgarlik ko'rish;
- Abituriyentlarni test sinovlari oʻtkaziladigan xonaga ruxsatnomasi  > va pasporti (haydovchilik guvohnomasi, ID karta) asosida tekshirib  > shaxsni identifikatsiyalash orqali guruh roʻyxati boʻyicha  > tartibli kiritilishini taʼminlash;
- Test sinovlarining boshlanishi va tugashini qatʼiy nazorat qilish,  > adolatli, xolisona va mazkur Nizomda belgilangan talablar asosida  > oʻtishini taʼminlash;
[02.08.2026 15:48] NORMUROTOV MEHRIDDIN: - Abituriyent test topshiriqlarida xatolik borligi haqida murojaat  > qilsa, bu haqda zudlik bilan raqamli ta'lim texnologiyalari  > markazi mas'ul xodimini xabardor qilish, taʼlim yoʻnalishi va  > tiliga mos test materiallarini abituriyentga berish va xatolik  > borligi haqida bayonnoma rasmiylashtirish;
- Kunlik test sinovlari yakunlangandan so'ng ro'yxatdan o'tgan va test  > sinovlarida ishtirok etgan abituriyentlar ro'yxatini belgilangan  > tartibda tasdiqlash hamda kun yakunida Qabul komissiyasi raisiga  > taqdim etish;
- Test sinovlari jarayoniga jalb etilgan xodimlarga umumiy rahbarlik  > qilish va ularga amaliy-uslubiy yordam ko'rsatish hamda xodimlarga  > abituriyent tomonidan test sinovlari qoidalari buzilganda, uni  > test sinovlaridan chetlashtirish toʻgʻrisida koʻrsatma berish;
- Test sinovlari yakunlangandan so'ng test markazi hududida qolgan  > abituriyentlarni belgilangan tartibda tashqariga chiqarish va  > ularni Tijorat bo'limining mas'ul xodimiga topshirish.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 28. Nazoratchi bino hududiga yoki test markaziga abituriyentlar va boshqa shaxslar tomonidan mikrokalkulyator, lugʻat, jadval, kitob, uyali telefon, kompyuter, telekommunikatsiya vositalari, shpargalkalar va shu kabilarni olib kirishlariga ruxsat bersa yoki oʻzlari tashkillashtirsa, mazkur holat ularni belgilangan tartibda javobgarlikka tortish uchun asos boʻladi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 29. Nazoratchi test sinovi oʻtkazilayotgan xonada tekshiruv vaqtida abituriyent va boshqa shaxslarda mikrokalkulyator, lugʻat, jadval, kitob, uyali telefon, kompyuter, telekommunikatsiya vositalari, shpargalkalar mavjudligi, shuningdek, ruxsatnoma va pasport (haydovchilik guvohnomasi, ID karta) asosida shaxsni identifikatsiyalash orqali tekshirilgan vaqtda shaxsi tasdiqlanmaganligi aniqlangan taqdirda, bu haqida Qabul komissiyasi raisini xabardor qilib, ularni test sinovlariga kiritmaslik toʻgʻrisida dalolatnoma rasmiylashtiradi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 30. Nazoratchi oʻziga yuklangan vazifalarni samarali amalga oshirish uchun Qabul komissiyasi raisidan amaliy yordam olishi, mazkur Nizom talablariga amal qilmagan xodimlarni, abituriyentni test sinovlari jarayonidan chetlashtirish hamda Qabul komissiyasi raisining ruxsati asosida test sinovlari jarayoniga universitetning boshqa xodimlarini tayinlash huquqiga ega.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 31. Test sinovi oʻtkazilayotgan xonada mazkur Nizom talablariga qatʼiy rioya qilish va adolatli oʻtkazilishini taʼminlash nazoratchining vazifasi hisoblanadi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 32. Nazoratchi mazkur Nizom va qonun hujjatlarida belgilangan boshqa vazifalarni ham amalga oshirishi mumkin.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 33. Quyidagilar test sinovlariga tayyorgarlik koʻrish va ularni oʻtkazishda [qabul menejerining] vazifalari hisoblanadi:
- Mustaqil ravishda ro'yxatdan o'tgan abituriyentlarga test  > sinovlarida ishtirok etish uchun ushbu Nizomga 1-ilovada  > keltirilgan shakldagi abituriyent ruxsatnomalarini belgilangan  > tartibda tarqatish;
- Mustaqil ravishda ro'yxatdan o'tmagan abituriyentlarni, ularning  > murojaatlariga asosan, tanlagan ta'lim yo'nalishlari va taqdim  > etgan ma'lumotlaridan kelib chiqib, tegishli axborot tizimlarida  > ro'yxatdan o'tkazish, shu asosda ularni smenalar kesimida  > guruhlarini shakllantirish, abituriyent ruxsatnomalarini  > rasmiylashtirish va tarqatish, test sinovlari o'tkaziladigan  > xonalarga kuzatib borish, shuningdek, test jarayoni yakunlangach,  > qabul ofisigacha kuzatib qo'yish;
[02.08.2026 15:48] NORMUROTOV MEHRIDDIN: - Test sinovlaridan muvaffaqiyatli o'tib talabalikka tavsiya etilgan  > abituriyentlar bilan tegishli axborot tizimlari orqali belgilangan  > tartibda to'lov-kontrakt asosida oliy ta'lim xizmatlarini  > ko'rsatish bo'yicha shartnoma tuzish hamda ularga shartnoma  > shartlari haqida zarur tushuntirish ishlarini olib borish;
- Abituriyentlarning ota-onalari va keng jamoatchilik uchun binoga  > tegishli hudud tashqarisida oʻtirish joylarini belgilash hamda  > kutish joylarini tashkil etish.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 35. Abituriyent test sinovlari o'tkaziladigan kuni test sinovlari boshlanishidan kamida 30 daqiqa oldin Universitetning test markaziga abituriyent ruxsatnomasi hamda shaxsini tasdiqlovchi hujjat (pasport, ID yoki haydovchilik guvohnomasi) asosida identifikatsiyadan o'tgan holda tartibli ravishda kirishi, test axborot tizimida belgilangan maydonlarni to'g'ri rasmiylashtirishi hamda test javoblarini belgilangan tartibda qayd etishi lozim.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 36. Test sinovlari davomida abituriyentning sog'lig'i yomonlashganligi sababli tez tibbiy yordam xodimlari tomonidan test sinovi o'tkazilayotgan hududdan olib chiqib ketilgan taqdirda yoki abituriyent o'z ixtiyori bilan ushbu hududni tark etsa, uning test sinovi natijasi sog'lig'i yomonlashgan vaqtga qadar test axborot tizimida belgilangan javoblari asosida hisoblanadi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 37. Abituriyentga test sinovini boshqa vaqtda qayta topshirish imkoniyati Qabul komissiyasining tegishli ruxsati asosida berilishi mumkin.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 38. Har bir test topshirigʻiga 4 tadan ("a", "b", "c", "d") muqobil javoblar beriladi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 39. Abituriyent tomonidan har bir test topshirigʻiga faqat bitta javob belgilanishi shart boʻlib, test topshiriqlarida toʻgʻri deb hisoblangan javoblarni muqobil javoblar ichidan bittasini belgilaydi. Agar bitta test topshirigʻiga tegishli javob belgilanmasa yoki ikki va undan ortiq muqobil javoblar belgilansa ushbu test topshirigʻiga ball berilmaydi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 33. Abituriyentning test sinovlarini topshirish vaqtida test sinovlari o'tkazilayotgan xonadan chiqishi taqiqlanadi, chiqqan abituriyentlar qaytadan test sinovlariga qoʻyilmaydi.

[1-§. Test sinovlari oʻtkaziladigan joylarga qoʻyiladigan umumiy talablar] 40. Quyidagi hollarda abituriyent test sinovlari jarayonidan chetlashtiriladi va natijalari chiqarilmasligiga asos boʻladi:
- Test sinovlari oʻtkaziladigan hududga yoki binoga kirishda  > mikrokalkulyator, lugʻat, jadval, kitob, uyali telefon, kompyuter,  > telekommunikatsiya qurilmalari va boshqa vositalar, shpargalkalar  > olib kirishga harakat qilsa, olib kirgan boʻlsa yoki ulardan test  > sinovlari davomida foydalansa;
- Test materiallarini boshqa abituriyentga uzatsa yoki ularga yordam  > bersa;
- Test sinovlari jarayonida bir-biri bilan gaplashsa;
- Test materiallarini binodan tashqariga olib chiqsa yoki olib  > chiqishga urinsa, test materiallarini tarqatsa;
- Test sinovlari jarayonida videokuzatuvlar orqali abituriyentning  > tartib va qoidalarga amal qilmaganligi aniqlansa.

[5-bob. Test sinovlari natijasi boʻyicha berilgan apellyatsiya shikoyatlarini koʻrib chiqish] 41. Test sinovlari natijasidan norozi boʻlgan abituriyentlar yakuniy tanlov natijalari eʼlon qilingan kunning ertasidan boshlab oʻn kun muddatda Qabul komissiyasi tomonidan tasdiqlangan apellyatsiya komissiyasiga yozma ariza bilan murojaat qilish orqali apellyatsiya shikoyati berish huquqiga ega.

[5-bob. Test sinovlari natijasi boʻyicha berilgan apellyatsiya shikoyatlarini koʻrib chiqish] 42. Apellyatsiya komissiyasi apellyatsiya shikoyatini koʻrib chiqish jarayonida Qabul komissiyasi aʼzolarini hamda test markazi nazoratchilarini ularga tegishli masalalar boʻyicha jalb qilishga haqli.

[5-bob.
[02.08.2026 15:48] NORMUROTOV MEHRIDDIN: Test sinovlari natijasi boʻyicha berilgan apellyatsiya shikoyatlarini koʻrib chiqish] 43. Apellyatsiya shikoyatini bergan abituriyent xabarnomada belgilangan kunda oʻzining shaxsni tasdiqlovchi hujjati (pasport, ID yoki haydovchilik guvohnomasi) bilan kelishi shart.

[5-bob. Test sinovlari natijasi boʻyicha berilgan apellyatsiya shikoyatlarini koʻrib chiqish] 44. Apellyatsiya shikoyati koʻrilayotgan abituriyentga test topshiriqlari notoʻgʻri belgilangan javoblar roʻyxati beriladi.

[5-bob. Test sinovlari natijasi boʻyicha berilgan apellyatsiya shikoyatlarini koʻrib chiqish] 45. Taqdim etilgan hujjatlar asosida abituriyent oʻzining har bir notoʻgʻri deb hisoblangan test topshirigʻiga javoblarini yozma ravishda bayon qiladi va qabul qilib olgan barcha test materiallari bilan birga apellyatsiya komissiyasiga taqdim etadi.

[5-bob. Test sinovlari natijasi boʻyicha berilgan apellyatsiya shikoyatlarini koʻrib chiqish] 46. Apellyatsiya shikoyati apellyatsiya komissiyasi tomonidan faqat abituriyent ishtirokida, uning test sinovi jarayonida belgilagan javoblari toʻgʻriligini asoslovchi yozma ravishdagi bayoni asosida koʻrib chiqiladi. Abituriyentning yozma ravishdagi bayoni oʻz tasdigʻini topmagan boʻlsa, apellyatsiya komissiyasi test sinovlari natijalarini oʻzgarishsiz qoldirish va apellyatsiya shikoyatini qanoatlantirishni rad etish toʻgʻrisida qaror qabul qiladi.

[5-bob. Test sinovlari natijasi boʻyicha berilgan apellyatsiya shikoyatlarini koʻrib chiqish] 47. Abituriyent murojaat qilganda unga apellyatsiya shikoyati boʻyicha qabul qilingan qarordan koʻchirma beriladi.

[5-bob. Test sinovlari natijasi boʻyicha berilgan apellyatsiya shikoyatlarini koʻrib chiqish] 48. Abituriyent test sinovlaridan chetlashtirilgan yoki oʻzining javoblarini yozma ravishda bayon qilmagan taqdirda uning apellyatsiya shikoyati koʻrib chiqilmaydi.

[5-bob. Test sinovlari natijasi boʻyicha berilgan apellyatsiya shikoyatlarini koʻrib chiqish] 49. Apellyatsiya jarayonida quyidagilarga yoʻl qoʻyilmaydi:
- Apellyatsiya oʻtkazilayotgan xonaga uyali telefon, kompyuter,  > telekommunikatsiya vositalari va shpargalkalar (lugʻat, jadvallar  > bundan mustasno) olib kirishga harakat qilish yoki olib kirish;
- Apellyatsiya jarayonida test materiallarini boshqa abituriyentga  > uzatish, ularga yordam berish yoki yordam olish;

[5-bob. Test sinovlari natijasi boʻyicha berilgan apellyatsiya shikoyatlarini koʻrib chiqish] 50. Apellyatsiya komissiyasining qarori boʻyicha maʼlumot universitetga oʻqishga qabul qilish boʻyicha Qabul komissiyasiga apellyatsiya jarayoni toʻliq tugaganidan soʻng besh ish kuni ichida taqdim etiladi.

[5-bob. Test sinovlari natijasi boʻyicha berilgan apellyatsiya shikoyatlarini koʻrib chiqish] 51. Abituriyent apellyatsiya komissiyasining apellyatsiya shikoyatini koʻrib chiqish natijalari boʻyicha qabul qilgan qarori yuzasidan qonun hujjatlarida belgilangan tartibda sudga shikoyat qilishi mumkin.

[6-bob. Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 52. Maktabgacha va maktab taʼlimi vazirligi tomonidan oʻtkaziladigan tegishlicha «Tarbiyachi» respublika tanlovlari gʻoliblari Pedagogika, Psixologiya, Boshlang'ich ta'lim, Maktabgacha ta'lim bakalavriat taʼlim yoʻnalishlari boʻyicha universitetga kirish imtihonlari (test sinovlari)siz [toʻlov-kontrakt asosida oʻqishga qabul qilinadi] hamda Qabul grantining ikkinchi bosqichida ishtirok etish huquqiga ega bo'ladi;

[6-bob. Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 53. «Zulfiya» nomidagi Davlat mukofotlari sohibalari universitetga kirish imtihonlari (test sinovlari)siz [toʻlov-kontrakt asosida oʻqishga qabul qilinadi] hamda Qabul grantining ikkinchi bosqichida ishtirok etish huquqiga ega bo'ladi;

[6-bob. Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 54. «Mard o'g'lon» davlat mukofoti sohiblari universitetga kirish imtihonlari (test sinovlari)siz [toʻlov-kontrakt asosida oʻqishga qabul qilinadi] hamda Qabul grantining ikkinchi bosqichida ishtirok etish huquqiga ega bo'ladi;

[6-bob.
[02.08.2026 15:48] NORMUROTOV MEHRIDDIN: Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 55. Sogʻliqni saqlash vazirligi tomonidan oʻtkaziladigan tegishlicha «Hamshira» respublika tanlovlari gʻoliblari Davolash ishi, Stomatologiya, Farmatsiya, Oliy hamshiralik ishi bakalavriat taʼlim yoʻnalishlari boʻyicha universitetga kirish imtihonlari (test sinovlari)siz [toʻlov-kontrakt asosida oʻqishga qabul qilinadi] hamda Qabul grantining ikkinchi bosqichida ishtirok etish huquqiga ega bo'ladi;

[6-bob. Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 56. Xalqaro va respublika olimpiadalari, tanlovlari va musobaqalari g'oliblari universitetga kirish imtihonlari (test sinovlari)siz [toʻlov-kontrakt asosida oʻqishga qabul qilinadi] hamda Qabul grantining ikkinchi bosqichida ishtirok etish huquqiga ega bo'ladi;

[6-bob. Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 57. Umumiy oʻrta taʼlim muassasalari va akademik litseylarning oltin va kumush medallar bilan taqdirlangan iqtidorli bitiruvchilari universitetga kirish imtihonlari (test sinovlari)siz [toʻlov-kontrakt asosida oʻqishga qabul qilinadi] hamda Qabul grantining ikkinchi bosqichida ishtirok etish huquqiga ega bo'ladi;

[6-bob. Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 58. Oʻzbekiston Respublikasi Oliy taʼlim, fan va innovatsiyalar vazirligi huzuridagi Bilim va malakalarni baholash agentligi tomonidan elektron shakldagi B+, B, C+, C darajali milliy sertifikatga ega abituriyentlar sertifikat berilgan fan kirish imtihonlari tarkibida mavjud bakalavriat taʼlim yoʻnalishlari boʻyicha universitetga kirish imtihonlari (test sinovlari)siz [toʻlov-kontrakt asosida oʻqishga qabul qilinadi] hamda Qabul grantining ikkinchi bosqichida ishtirok etish huquqiga ega bo'ladi;

[6-bob. Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 59. Filologiya va tillarni o'qitish (ingliz tili) bakalavriat taʼlim yoʻnalishiga hujjat topshirgan va quyidagi milliy yoki xalqaro sertifikatning xalqaro imtihon tizimlari boʻyicha tilni bilish darajalari B2 va undan yuqori darajalariga ega boʻlgan abituriyentlar [toʻlov-kontrakt asosida oʻqishga qabul qilinadi] hamda Qabul grantining ikkinchi bosqichida ishtirok etish huquqiga ega bo'ladi:
- B2 darajadagi milliy sertifikat;
- International English Language Testing System (academic IELTS 5,5);
- Test of English as a Foreign Language (TOEFL IBT 72);
- Cambridge English Qualifications (B2 First, C1 Advanced, C2  > Proficiency).

[6-bob. Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 60. Quyidagi sertifikatga ega abituriyentlar Qabul komissiyasining qarori bilan sertifikat berilgan fan kirish imtihonlari tarkibida mavjud bakalavriat taʼlim yoʻnalishlari boʻyicha universitetga kirish imtihonlari (test sinovlari)siz [Qabul granti] asosida oʻqishga qabul qilinadi:
- "B" va undan yuqori darajadagi "A level" hamda 32 va undan yuqori  > ballga teng "International Baccalaureate" sertifikati;
- "College Board" tashkiloti tomonidan oʻtkaziladigan "Scholastic  > Aptitude Test --- SAT" xalqaro imtihonida toʻplash mumkin boʻlgan  > eng yuqori ballning 75 foizi --- 1200 ball va undan yuqori  > natijadagi sertifikat;
- Oʻzbekiston Respublikasi Oliy taʼlim, fan va innovatsiyalar  > vazirligi huzuridagi Bilim va malakalarni baholash agentligi  > tomonidan elektron shakldagi A+, A darajali milliy sertifikat;

[6-bob. Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 61. "Zarmed universiteti" MCHJ, "Zarmed Pratiksha Hospital Group" MCHJ QK va uning hududiy bo'limlari, "Xursheda Nasimova" MCHJ va "Oazis Garden" MCHJda asosiy shtat birligi asosida faoliyat yuritib kelayotgan xodimlarning farzandlari (nabiralari) Zarmed universitetiga talabalikka tavsiya etilsa ularga tabaqalashtirilgan tartibda imtiyozlar beriladi.
[02.08.2026 15:48] NORMUROTOV MEHRIDDIN: Bunda, yuqorida keltirgan tashkilotlarda 5-yilgacha ish stajiga ega bo'lgan xodimlarning farzandlariga to'lov-shartnoma summasining 5%-foizi, 5-yildan 10-yilgacha ish stajiga ega bo'lgan xodimlarning farzandlari (nabiralari)ga to'lov-shartnoma summasining 10%-foizi, 10-yildan ortiq ish stajiga ega bo'lgan xodimlarning farzandlari (nabiralari)ga to'lov-shartnoma summasining 15%-foizi miqdorida chegirma beriladi.

[6-bob. Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 62. Agar bir oilaning (ota, ona, farzandlari hamda ularning turmush o'rtoqlari) kamida 2 (ikki) nafar a'zosi universitetga talabalikka tavsiya etilgan bo'lsa, ushbu oilaning talabalikka tavsiya etilgan har bir a'zosiga "Katta oila" granti asosida har bir o'quv yili uchun belgilangan to'lov-shartnoma summasining 10%-foizi miqdorida chegirma taqdim etiladi.

[6-bob. Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 63. Talabalikka tavsiya etilgan abituriyent ushbu nizomning 40 va 41-bandlarida ko'rsatilgan chegirmalarning barchasiga mos kelgan taqdirda mazkur bandlarning bittasi bo'yicha 10%-foiz, qolgan barcha holatlarda 5%-foiz chegirma taqdim etiladi.

[6-bob. Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 64. Abituriyentlarda bir toifadagi ikki yoki undan ortiq imtiyoz mavjud boʻlsa, imtiyozlarning qoʻllash ketma-ketligi qabul komissiyasi tomonidan belgilanadi.

[6-bob. Bakalavriat taʼlim yoʻnalishlariga kirish uchun belgilangan imtiyozlarni qoʻllash] 65. Abituriyentlarga, ularning tashabbusi bilan, talabalikka tavsiya etilgan sanadan boshlab 10 (o'n) kun muddat ichida test sinovi topshiriladigan fanlar majmuasi va ketma-ketligi bir xil boʻlgan bakalavriat taʼlim yoʻnalishlarini o'zgartirish huquqi beriladi.

[7-bob. Abituriyentlarni toʻlov-kontrakt asosida oʻqishga qabul qilish, oʻqish uchun toʻlov tartibi va miqdori] 66. Abituriyentlarni universitetga toʻlov-kontrakt asosida oʻqishga qabul qilish belgilangan tartibda tasdiqlangan qabul parametrlari doirasida yagona qabul qoidalari asosida kirish imtihonlari test sinovlarining ballar reytingi boʻyicha qabul komissiyasining qarori asosida amalga oshiriladi.

[7-bob. Abituriyentlarni toʻlov-kontrakt asosida oʻqishga qabul qilish, oʻqish uchun toʻlov tartibi va miqdori] 67. Talabalikka tavsiya etilgan abituriyentlar universitet qabul komissiyasiga quyidagi hujjatlarni taqdim etadi:
- Pasport (yoki ID karta) kopiyasi;
- ushbu Nizomning 3-bob 9-bandida qayd etilgan hujjatlardan birining  > aslini (ilovasi bilan birga);
- ushbu Nizomning 6-bobida qayd etilgan imtiyozlarga ega boʻlgan  > abituriyentlar imtiyoz huquqini tasdiqlovchi hujjatning aslini.

[7-bob. Abituriyentlarni toʻlov-kontrakt asosida oʻqishga qabul qilish, oʻqish uchun toʻlov tartibi va miqdori] 68. Abituriyent tomonidan taqdim etilgan (topshirilgan) hujjatlarning qalbakiligi aniqlansa, abituriyent kirish imtihonlaridan (talabalikka qabul qilingan boʻlsa universitet talabalari safidan) chetlashtiriladi hamda bu haqda belgilangan tartibda huquqni muhofaza qilish organlariga xabar qilinadi.

[7-bob. Abituriyentlarni toʻlov-kontrakt asosida oʻqishga qabul qilish, oʻqish uchun toʻlov tartibi va miqdori] 69. Qabul komissiyasi tomonidan abituriyentlarni toʻlov-kontrakt asosida talabalikka tavsiya etish toʻgʻrisida qaror qabul qilingandan soʻng universitet bilan yuridik yoki jismoniy shaxslar oʻrtasida belgilangan tartibda shartnoma (kontrakt) rasmiylashtiriladi.

[7-bob. Abituriyentlarni toʻlov-kontrakt asosida oʻqishga qabul qilish, oʻqish uchun toʻlov tartibi va miqdori] 70. Belgilangan namunadagi shartnoma blankalari HEMIS axborot tizimi va/yoki Oliy taʼlim, fan va innovatsiyalar vazirligining "shartnoma.edu.uz" elektron platformasi orqali universitetning qabul menejerlari yoki aloqa markazi xodimlari tomonidan abituriyentlarning talabalikka tavsiya etilgani eʼlon qilingan kundan boshlab beriladi.

[7-bob. Abituriyentlarni toʻlov-kontrakt asosida oʻqishga qabul qilish, oʻqish uchun toʻlov tartibi va miqdori] 71.
[02.08.2026 15:48] NORMUROTOV MEHRIDDIN: Shartnoma shartlari va tomonlarning majburiyatlari, ularning amalga oshirilishi tartibi universitet bilan yuridik yoki jismoniy shaxslar oʻrtasida belgilangan tartibda "To'lov-shartnoma asosida oliy ta'lim xizmatlarini ko'rsatish bo'yicha shartnoma"ga muvofiq belgilanadi.

[7-bob. Abituriyentlarni toʻlov-kontrakt asosida oʻqishga qabul qilish, oʻqish uchun toʻlov tartibi va miqdori] 72. Kunduzgi ta'lim shakliga toʻlov-kontrakt asosida oʻqishga tavsiya etilgan abituriyentlar uchun belgilangan toʻlov miqdorining kamida 25 foizi har yili 15-sentabrdan yoki Universitet kengashi tomonidan belgilangan muddatdan kechiktirilmasdan toʻlanishi lozim.

[8-bob. Oʻqishga qabul qilish tartibi] 73. Qabul komissiyasining abituriyentlarni universitetga oʻqishga qabul qilish toʻgʻrisidagi qarori hamda oʻqish uchun shartnomada belgilangan mablagʻ miqdori kechiktirilmay, belgilangan tartibda oʻtkazilgandan soʻng, universitet qoshidagi institut direktori tomonidan HEMIS axborot tizimida bir hafta muddatda abituriyentlarning darslarga qatnashishiga ruxsat berish toʻgʻrisidagi buyruq (farmoyish) rasmiylashtiriladi.

[8-bob. Oʻqishga qabul qilish tartibi] 74. Abituriyent tomonidan ushbu Nizomning 3-bobida qayd etilgan hujjatlar qabul komissiyasiga taqdim etilmasligi institut direktorining ushbu abituriyentni oʻqishga qabul qilmasligiga asos boʻladi.

[9-bob. Xorijiy fuqarolarni oʻqishga qabul qilish] 75. Xorijiy fuqarolar universitet tomonidan oʻtkaziladigan suhbat natijasiga koʻra toʻlov-kontrakt asosida oʻqishga qabul qilinadi.

[9-bob. Xorijiy fuqarolarni oʻqishga qabul qilish] 76. Xorijiy fuqarolar universitet tomonidan bir oʻquv yilida, qoida tariqasida, ikki marotaba oʻqishga qabul qilinishi mumkin.

[9-bob. Xorijiy fuqarolarni oʻqishga qabul qilish] 77. Universitetga umumiy oʻrta yoki oʻrta maxsus, kasbiy taʼlim, kasb-hunar taʼlimi maʼlumotiga yoki unga tenglashtirilgan maʼlumotga ega xorijiy fuqarolar qabul qilinadi.

[9-bob. Xorijiy fuqarolarni oʻqishga qabul qilish] 78. Xorijiy fuqarolarni toʻlov-kontrakt asosida oʻqitish qiymati tegishli bakalavriat taʼlim yoʻnalishi va mutaxassislik uchun Oʻzbekiston Respublikasi fuqarolariga nisbatan belgilangan bazaviy toʻlov-kontrakt miqdoridan kam boʻlmagan miqdorda universitet tomonidan mustaqil belgilanadi.

[9-bob. Xorijiy fuqarolarni oʻqishga qabul qilish] 79. Universitetga oʻqishga qabul qilingan xorijiy fuqarolarni oʻqitish taʼlim dasturlarida nazarda tutilgan tillarda olib boriladi.

[9-bob. Xorijiy fuqarolarni oʻqishga qabul qilish] 80. Oʻqishni muvaffaqiyatli tugatgan xorijiy fuqaroga belgilangan namunadagi oliy maʼlumot toʻgʻrisidagi tegishli hujjat (diplom) beriladi.

[10-bob. Yakunlovchi qoida] 81. Ushbu Nizom talablari buzilishida aybdor boʻlgan shaxslar qonunchilik hujjatlarida belgilangan tartibda javob beradi.

[10-bob. Yakunlovchi qoida] Universitetning bakalavriat ta'lim yoʻnalishlariga\\ oʻqishga qabul qilish tartibi toʻgʻrisidagi nizomga

[10-bob. Yakunlovchi qoida] 1-ILOVA!{width="3.7604166666666665in" height="3.1439818460192477in"}"""

# ============ MATNNI NORMALLASHTIRISH ============
_APOSTROF_RE = re.compile(r"[\u02bb\u02bc\u02bd`\u00b4\u2018\u2019]")

def normallashtir(matn):
    matn = matn.lower()
    matn = _APOSTROF_RE.sub("", matn)
    matn = matn.replace("'", "")
    return matn


def tokenlashtir(matn):
    matn = normallashtir(matn)
    return re.findall(r"[a-zа-яА-Я0-9]+", matn)


TUTASH_SOZLAR = {
    "va", "yoki", "ham", "bu", "shu", "uchun", "bilan", "kabi", "boyicha",
    "haqida", "keyin", "oldin", "esa", "ga", "ni", "da", "dan",
    "lekin", "biroq", "necha", "qaysi", "kim",
}


# ============ MA'LUMOTLARNI YUKLASH ============

def bilimlarni_oquv():
    bloklar = [b.strip() for b in re.split(r"\n\s*\n", BILIM_MATNI) if b.strip()]
    return bloklar


def hotirani_oquv():
    if not os.path.exists(MEMORY_FILE):
        return []
    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def hotiraga_yoz(gap):
    hotira = hotirani_oquv()
    hotira.
[02.08.2026 15:48] NORMUROTOV MEHRIDDIN: append(gap)
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(hotira, f, ensure_ascii=False, indent=2)


# ============ BM25 QIDIRUV DVIGATELI ============

class BM25Qidiruv:
    def __init__(self, bloklar):
        self.bloklar = bloklar
        self.tokenlangan = [
            [t for t in tokenlashtir(b) if t not in TUTASH_SOZLAR]
            for b in bloklar
        ]
        self.N = len(bloklar)
        self.avg_len = (
            sum(len(t) for t in self.tokenlangan) / self.N if self.N else 0
        )
        self.df = Counter()
        for toks in self.tokenlangan:
            for soz in set(toks):
                self.df[soz] += 1
        self.k1 = 1.5
        self.b = 0.75

    def _idf(self, soz):
        n_qatnashgan = self.df.get(soz, 0)
        return math.log(1 + (self.N - n_qatnashgan + 0.5) / (n_qatnashgan + 0.5))

    def qidir(self, savol, top_n=1):
        savol_toklari = [
            t for t in tokenlashtir(savol) if t not in TUTASH_SOZLAR
        ]
        if not savol_toklari or self.N == 0:
            return []

        ballar = []
        for i, toks in enumerate(self.tokenlangan):
            if not toks:
                ballar.append((0.0, i))
                continue
            hisob = Counter(toks)
            uzunlik = len(toks)
            ball = 0.0
            for soz in savol_toklari:
                if soz not in hisob:
                    continue
                idf = self._idf(soz)
                f = hisob[soz]
                surat = f * (self.k1 + 1)
                mahraj = f + self.k1 * (
                    1 - self.b + self.b * uzunlik / (self.avg_len or 1)
                )
                ball += idf * (surat / mahraj)
            ballar.append((ball, i))

        ballar.sort(key=lambda x: x[0], reverse=True)
        natijalar = [
            (self.bloklar[i], ball) for ball, i in ballar[:top_n] if ball > 0.35
        ]
        return natijalar


_DVIGATEL_KESH = {"obj": None, "hotira_soni": -1}

def qidiruv_tayyorla():
    hotira = hotirani_oquv()
    if _DVIGATEL_KESH["obj"] is None or _DVIGATEL_KESH["hotira_soni"] != len(hotira):
        bloklar = bilimlarni_oquv() + hotira
        _DVIGATEL_KESH["obj"] = BM25Qidiruv(bloklar)
        _DVIGATEL_KESH["hotira_soni"] = len(hotira)
    return _DVIGATEL_KESH["obj"]


# ============ BOT BUYRUQLARI ============

@bot.message_handler(commands=["start"])
def start_handler(message):
    bot.reply_to(
        message,
        "Assalomu alaykum! Men yordamchi botman \U0001F60A\n\n"
        "Menga istalgan savolingizni yozing \u2014 bilim bazamdan javob topib beraman.\n"
        "Agar menga yangi ma'lumot o'rgatmoqchi bo'lsangiz, shunday yozing:\n"
        "\u27a1\ufe0f Eslab qol: <ma'lumot matni>"
    )


@bot.message_handler(func=lambda m: True, content_types=["text"])
def har_qanday_xabar(message):
    matn = message.text.strip()

    if normallashtir(matn).startswith("eslab qol"):
        malumot = re.sub(r"(?i)^eslab qol[:\-]?\s*", "", matn).strip()
        if malumot:
            hotiraga_yoz(malumot)
            bot.reply_to(message, "\u2705 Xo'p, buni eslab qoldim!")
        else:
            bot.reply_to(
                message,
                "Nimani eslab qolishim kerakligini yozing, masalan:\n"
                "Eslab qol: Ish vaqtimiz 9:00-18:00",
            )
        return

    dvigatel = qidiruv_tayyorla()
    natijalar = dvigatel.qidir(matn, top_n=1)

    if natijalar:
        javob, _ = natijalar[0]
        bot.reply_to(message, javob)
    else:
        bot.reply_to(message, JAVOB_TOPILMASA)


# ============ WEBHOOK (Render / PythonAnywhere uchun) ============

@app.route(f"/{BOT_TOKEN}", methods=["POST"])
def webhook():
    json_str = request.get_data().decode("utf-8")
    update = telebot.types.Update.de_json(json_str)
    bot.process_new_updates([update])
    return "OK", 200


@app.route("/")
def index():
    return "Bot ishlayapti!", 200


# ============ LOKAL TEST UCHUN (polling) ============
if name == "__main__":
    print("Bot polling rejimida ishga tushdi...")
    bot.
[02.08.2026 15:48] NORMUROTOV MEHRIDDIN: remove_webhook()
    bot.infinity_polling()
