# docker110bible — Священное Писание в Docker `FROM scratch` на 110 языках

Дорогие братья и сестры!  
Да благословит вас Господь Бог!  
Распространяйте Слово Божие всегда и для всех!

Минималистичные автономные Docker-образы **`FROM scratch`** (**~2 МБ** в сжатом виде в реестре / ~7–10 МБ на диске) со встроенным нативным **C++20** консольным ридером и мгновенным полнотекстовым **BM25-поиском** по всей Библии на **110 языках мира**.

Внутри каждого контейнера — **ровно один статически слинкованный бинарный файл (`/bible`, `musl`)** со вшитым текстом Библии из [mkoldaev/BibleXML](https://github.com/mkoldaev/BibleXML) и движком на базе [mkoldaev/BibleFullSearch](https://github.com/mkoldaev/BibleFullSearch): без ОС, без `/bin/sh`, без `libc`, без `ncurses`, без `sqlite` и без внешних файлов.

---

## Быстрый старт

### 1. Интерактивный консольный ридер с полнотекстовым поиском (TUI)

```bash
docker run --rm -it mkoldaev/bible:ru
```

Сразу открыть конкретную книгу и главу (например, Евангелие от Иоанна — 43-я книга, 1-я глава):

```bash
docker run --rm -it mkoldaev/bible:ru 43 1
```

С сохранением закладки (позиции чтения) между запусками:

```bash
docker run --rm -it -v bible_state:/data mkoldaev/bible:ru
```

### 2. Быстрый вывод главы в консоль (100% совместимость со старым `docker50bible`)

```bash
# Евангелие от Иоанна (книга 43), глава 1
docker run --rm mkoldaev/bible:ru 43 1

# 1-я глава указанной книги (например, Псалтирь, псалом 1)
docker run --rm mkoldaev/bible:ru 19

# Без аргументов и без -it — Бытие, глава 1
docker run --rm mkoldaev/bible:ru
```

### 3. Мгновенный полнотекстовый BM25-поиск из CLI

```bash
docker run --rm mkoldaev/bible:ru --search "возлюбил бог мир"
docker run --rm mkoldaev/bible:ru --search '"да будет свет"' --limit 10
docker run --rm mkoldaev/bible:en --search "for god so loved the world" --limit 5
docker run --rm mkoldaev/bible:ru --books
docker run --rm mkoldaev/bible:ru --lang-info
```

### 4. Зеркало в GitHub Container Registry (GHCR)

Все те же multi-arch образы (`linux/amd64` + `linux/arm64`) доступны в GHCR без rate-лимитов Docker Hub:

```bash
docker run --rm -it ghcr.io/mkoldaev/bible:ru
docker run --rm ghcr.io/mkoldaev/bible:en 43 3
```

---

## Горячие клавиши в интерактивном режиме (`-it`)

| Клавиша | Действие | Резервная клавиша |
|---|---|---|
| `→` / `←` | Глава вперёд / назад | — |
| `Shift + →` / `←` | Книга вперёд / назад | `]` / `[` |
| `↑` / `↓`, `PgUp` / `PgDn`, `Home` / `End` | Прокрутка текста главы | `j` / `k`, `Space`, колесо мыши |
| `Ctrl + Shift + C` | Перейти к номеру главы | `c` |
| `Ctrl + Shift + B` | Выбрать книгу по номеру (`1..66`) или названию | `b` |
| `Ctrl + Shift + F` | Полнотекстовый поиск по всей Библии | `f` или `/` |
| `Enter` (в результатах поиска) | Перейти к найденному стиху с подсветкой | — |
| `n` / `N` | Следующий / предыдущий результат поиска | `r` (вернуться к списку) |
| `Ctrl + +` / `-` / `0` | Масштаб текста (VT100 / OSC 66) | `+` / `-` / `0` |
| `Esc` | Закрыть диалог / снять подсветку | — |
| `q` / `Ctrl + Q` | Выход с сохранением позиции чтения | — |

---

## Локальная сборка любого из 110 языков

Сборка полностью автоматизирована через multi-stage `Dockerfile` (`alpine:3.21` + статический `g++ -static` на `musl` → `FROM scratch`):

```bash
# Собрать один язык (XML скачается автоматически из mkoldaev/BibleXML)
docker build --build-arg LANG_CODE=ru -t mkoldaev/bible:ru .

# Собрать несколько языков через скрипт
./tools/build_local.sh ru en de es tt

# Собрать и запушить multi-arch (amd64 + arm64) для всех 110 языков
PUSH=1 PLATFORMS="linux/amd64,linux/arm64" ./tools/build_local.sh all
```

## Автоматическая публикация через GitHub Actions

В репозитории настроен workflow `.github/workflows/publish-docker.yml`:
1. Зайдите в **Actions → Build & Publish 110-Language FROM scratch Images → Run workflow**.
2. Укажите `langs: all` (или список кодов, например `ru,en,tt`), выберите целевые реестры (`push_dockerhub`, `push_ghcr`).
3. Для публикации на Docker Hub добавьте в **Settings → Secrets and variables → Actions** секреты `DOCKERHUB_USERNAME` (`mkoldaev`) и `DOCKERHUB_TOKEN`. Для публикации в GHCR дополнительные секреты не требуются.

---

## Все 110 языков (`mkoldaev/bible:<код>`)

| № | Тег | Язык | Русский / English | Перевод | Интерфейс | Команда запуска |
|---:|---|---|---|---|---|---|
| 1 | `af` | Afrikaans | Африкаанс / Afrikaans | Afrikaans 1933/1953 | Родной UI | `docker run --rm -it mkoldaev/bible:af` |
| 2 | `am` | አማርኛ | Амхарский / Amharic | Haile Selassie 1962 | Родной UI | `docker run --rm -it mkoldaev/bible:am` |
| 3 | `ara` | العربية | Арабский / Arabic | Smith & Van Dyke | Родной UI | `docker run --rm -it mkoldaev/bible:ara` |
| 4 | `as` | অসমীয়া | Ассамский / Assamese | Assamese OV (BSI) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:as` |
| 5 | `az` | Azərbaycan | Азербайджанский / Azerbaijani | Müqəddəs Kitab | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:az` |
| 6 | `ba` | Башҡортса | Башкирский / Bashkir | Изге Яҙма (2023) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ba` |
| 7 | `be` | Беларуская | Белорусский / Belarusian | Пераклад Васіля Сёмухі | Родной UI | `docker run --rm -it mkoldaev/bible:be` |
| 8 | `bg` | Български | Болгарский / Bulgarian | Българска Библия (1940) | Родной UI | `docker run --rm -it mkoldaev/bible:bg` |
| 9 | `bn` | বাংলা | Бенгальский / Bengali | Bengali ERV | Родной UI | `docker run --rm -it mkoldaev/bible:bn` |
| 10 | `bs` | Bosanski | Боснийский / Bosnian | Biblija (Bosanski) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:bs` |
| 11 | `ca` | Català | Каталанский / Catalan | Bíblia Catalana Interconfessional | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ca` |
| 12 | `ce` | Нохчийн | Чеченский / Chechen | Делан Йозанаш | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ce` |
| 13 | `ceb` | Cebuano | Себуано / Cebuano | Ang Biblia (PBS) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ceb` |
| 14 | `cs` | Čeština | Чешский / Czech | Bible kralická (BKR) | Родной UI | `docker run --rm -it mkoldaev/bible:cs` |
| 15 | `cu` | Словѣ́ньскъ | Церковнославянский / Church Slavonic | Елизаветинская Библия (1757) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:cu` |
| 16 | `cv` | Чӑвашла | Чувашский / Chuvash | Сӑваплӑ Ҫыру | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:cv` |
| 17 | `cy` | Cymraeg | Валлийский / Welsh | Beibl Cymraeg (2015) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:cy` |
| 18 | `da` | Dansk | Датский / Danish | Dansk Bibel (1931/1933) | Родной UI | `docker run --rm -it mkoldaev/bible:da` |
| 19 | `de` | Deutsch | Немецкий / German | Lutherbibel | Родной UI | `docker run --rm -it mkoldaev/bible:de` |
| 20 | `du` | Nederlands | Нидерландский / Dutch | Statenvertaling | Родной UI | `docker run --rm -it mkoldaev/bible:du` |
| 21 | `en` | English | Английский / English | King James Version (KJV) | Родной UI | `docker run --rm -it mkoldaev/bible:en` |
| 22 | `eo` | Esperanto | Эсперанто / Esperanto | Londona Biblio (1926) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:eo` |
| 23 | `es` | Español | Испанский / Spanish | Reina-Valera | Родной UI | `docker run --rm -it mkoldaev/bible:es` |
| 24 | `et` | Eesti | Эстонский / Estonian | Eesti Piibel (1997) | Родной UI | `docker run --rm -it mkoldaev/bible:et` |
| 25 | `eu` | Euskara | Баскский / Basque | Elizen Arteko Biblia (2008) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:eu` |
| 26 | `fa` | فارسی | Персидский / Persian | Tarjumeh-ye Qadim | Родной UI | `docker run --rm -it mkoldaev/bible:fa` |
| 27 | `fi` | Suomi | Финский / Finnish | Pyhä Raamattu (1933/1938) | Родной UI | `docker run --rm -it mkoldaev/bible:fi` |
| 28 | `fr` | Français | Французский / French | Louis Segond (1910) | Родной UI | `docker run --rm -it mkoldaev/bible:fr` |
| 29 | `ga` | Gaeilge | Ирландский / Irish | An Bíobla Naofa (1817) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ga` |
| 30 | `gd` | Gàidhlig | Гэльский / Scottish Gaelic | Am Bìoball Gàidhlig | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:gd` |
| 31 | `gl` | Galego | Галисийский / Galician | A Biblia Galega (SEPT) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:gl` |
| 32 | `gn` | Avañe'ẽ | Гуарани / Guarani | Ñandejára Ñe'ẽ | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:gn` |
| 33 | `gr` | Ελληνικά | Греческий / Greek | Vamvas | Родной UI | `docker run --rm -it mkoldaev/bible:gr` |
| 34 | `gu` | ગુજરાતી | Гуджарати / Gujarati | Gujarati OV (BSI) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:gu` |
| 35 | `ha` | Hausa | Хауса / Hausa | Littafi Mai-tsarki (2013) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ha` |
| 36 | `heb` | עברית | Иврит / Hebrew | Masoretic OT + NT | Родной UI | `docker run --rm -it mkoldaev/bible:heb` |
| 37 | `hin` | हिन्दी | Хинди / Hindi | Hindi OV (BSI) | Родной UI | `docker run --rm -it mkoldaev/bible:hin` |
| 38 | `hr` | Hrvatski | Хорватский / Croatian | Biblija (Hrvatski) | Родной UI | `docker run --rm -it mkoldaev/bible:hr` |
| 39 | `ht` | Kreyòl | Гаитянский / Haitian Creole | Bib La (BSA) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ht` |
| 40 | `hu` | Magyar | Венгерский / Hungarian | Károli Gáspár | Родной UI | `docker run --rm -it mkoldaev/bible:hu` |
| 41 | `hy` | Հայերեն | Армянский / Armenian | Etchmiadzin (1994) | Родной UI | `docker run --rm -it mkoldaev/bible:hy` |
| 42 | `id` | Bahasa Indonesia | Индонезийский / Indonesian | Alkitab Indonesia (TL) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:id` |
| 43 | `ig` | Igbo | Игбо / Igbo | Baịbụl Nsọ (2006) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ig` |
| 44 | `is` | Íslenska | Исландский / Icelandic | Íslenska Biblían (1981) | Родной UI | `docker run --rm -it mkoldaev/bible:is` |
| 45 | `it` | Italiano | Итальянский / Italian | Riveduta / Diodati | Родной UI | `docker run --rm -it mkoldaev/bible:it` |
| 46 | `jap` | 日本語 | Японский / Japanese | 口語訳聖書 (Kougo-yaku) | Родной UI | `docker run --rm -it mkoldaev/bible:jap` |
| 47 | `jv` | Basa Jawa | Яванский / Javanese | Kitab Suci (LAI) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:jv` |
| 48 | `ka` | ქართული | Грузинский / Georgian | Georgian Patriarchate | Родной UI | `docker run --rm -it mkoldaev/bible:ka` |
| 49 | `kk` | Қазақша | Казахский / Kazakh | Киелі Кітап | Родной UI | `docker run --rm -it mkoldaev/bible:kk` |
| 50 | `km` | ភាសាខ្មែរ | Кхмерский / Khmer | Khmer Standard Version (2005) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:km` |
| 51 | `kn` | ಕನ್ನಡ | Каннада / Kannada | Kannada BSI | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:kn` |
| 52 | `ko` | 한국어 | Корейский / Korean | 개역한글판 (KRV 1961) | Родной UI | `docker run --rm -it mkoldaev/bible:ko` |
| 53 | `ku` | Kurdî | Курдский / Kurdish | Kitêba Pîroz | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ku` |
| 54 | `ky` | Кыргызча | Киргизский / Kyrgyz | Ыйык Китеп (2004) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ky` |
| 55 | `la` | Latina | Латинский / Latin | Vulgata | Родной UI | `docker run --rm -it mkoldaev/bible:la` |
| 56 | `ln` | Lingála | Лингала / Lingala | Biblia Lingala (2020) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ln` |
| 57 | `lo` | ພາສາລາວ | Лаосский / Lao | Lao Revised Version (2012) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:lo` |
| 58 | `lt` | Lietuvių | Литовский / Lithuanian | Lietuviška Biblija | Родной UI | `docker run --rm -it mkoldaev/bible:lt` |
| 59 | `lv` | Latviešu | Латышский / Latvian | Latviešu Bībele (1965) | Родной UI | `docker run --rm -it mkoldaev/bible:lv` |
| 60 | `mg` | Malagasy | Малагасийский / Malagasy | Ny Baiboly (1865) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:mg` |
| 61 | `mi` | Te Reo Māori | Маори / Maori | Te Paipera Tapu | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:mi` |
| 62 | `mk` | Македонски | Македонский / Macedonian | Македонска Библија | Родной UI | `docker run --rm -it mkoldaev/bible:mk` |
| 63 | `ml` | മലയാളം | Малаялам / Malayalam | Satyavedapustakam (1910) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ml` |
| 64 | `mn` | Монгол | Монгольский / Mongolian | Ариун Библи (2013) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:mn` |
| 65 | `mr` | मराठी | Маратхи / Marathi | Marathi OV (BSI) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:mr` |
| 66 | `ms` | Bahasa Melayu | Малайский / Malay | Alkitab Berita Baik (1996) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ms` |
| 67 | `mt` | Malti | Мальтийский / Maltese | Il-Bibbja (GBM) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:mt` |
| 68 | `my` | မြန်မာဘာသာ | Бирманский / Burmese | Judson Bible (1928) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:my` |
| 69 | `ne` | नेपाली | Непальский / Nepali | Nepali Bible (NBS) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ne` |
| 70 | `no` | Norsk | Норвежский / Norwegian | Det Norsk Bibelselskap (1930) | Родной UI | `docker run --rm -it mkoldaev/bible:no` |
| 71 | `om` | Afaan Oromoo | Оромо / Oromo | Macaafa Qulqulluu | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:om` |
| 72 | `or` | ଓଡ଼ିଆ | Ория / Odia | Odia OV (BSI) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:or` |
| 73 | `pa` | ਪੰਜਾਬੀ | Панджаби / Punjabi | Punjabi IRV | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:pa` |
| 74 | `pl` | Polski | Польский / Polish | Biblia Gdańska (1881) | Родной UI | `docker run --rm -it mkoldaev/bible:pl` |
| 75 | `ps` | پښتو | Пушту / Pashto | Pashto Bible (2019) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ps` |
| 76 | `pt` | Português | Португальский / Portuguese | João Ferreira de Almeida | Родной UI | `docker run --rm -it mkoldaev/bible:pt` |
| 77 | `qu` | Runasimi | Кечуа / Quechua | Diospa Simin Qellqa (2010) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:qu` |
| 78 | `ro` | Română | Румынский / Romanian | Dumitru Cornilescu | Родной UI | `docker run --rm -it mkoldaev/bible:ro` |
| 79 | `ru` | Русский | Русский / Russian | Синодальный перевод | Родной UI | `docker run --rm -it mkoldaev/bible:ru` |
| 80 | `rw` | Ikinyarwanda | Киньяруанда / Kinyarwanda | Bibiliya Yera (2001) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:rw` |
| 81 | `sd` | سنڌي | Синдхи / Sindhi | Sindhi Bible | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:sd` |
| 82 | `si` | සිංහල | Сингальский / Sinhala | Sinhala NRSV | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:si` |
| 83 | `sk` | Slovenčina | Словацкий / Slovak | Katolícky preklad SSV | Родной UI | `docker run --rm -it mkoldaev/bible:sk` |
| 84 | `sl` | Slovenščina | Словенский / Slovenian | Slovenski standardni prevod | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:sl` |
| 85 | `sn` | chiShona | Шона / Shona | Bhaibheri Dzvene (1949) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:sn` |
| 86 | `so` | Soomaali | Сомали / Somali | Kitaabka Quduuska ah (2018) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:so` |
| 87 | `sq` | Shqip | Албанский / Albanian | Bibla Shqip | Родной UI | `docker run --rm -it mkoldaev/bible:sq` |
| 88 | `sr` | Српски | Сербский / Serbian | Даничић–Караџић | Родной UI | `docker run --rm -it mkoldaev/bible:sr` |
| 89 | `su` | Basa Sunda | Сунданский / Sundanese | Kitab Suci (LAI) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:su` |
| 90 | `sv` | Svenska | Шведский / Swedish | Svenska 1917 | Родной UI | `docker run --rm -it mkoldaev/bible:sv` |
| 91 | `sw` | Kiswahili | Суахили / Swahili | Swahili Union Version (SUV) | Родной UI | `docker run --rm -it mkoldaev/bible:sw` |
| 92 | `syr` | ܣܘܪܝܝܐ | Сирийский / Syriac | Peshitta | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:syr` |
| 93 | `tam` | தமிழ் | Тамильский / Tamil | Tamil OV (BSI) | Родной UI | `docker run --rm -it mkoldaev/bible:tam` |
| 94 | `te` | తెలుగు | Телугу / Telugu | Telugu OV (BSI) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:te` |
| 95 | `tg` | Тоҷикӣ | Таджикский / Tajik | Китоби Муқаддас (1992) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:tg` |
| 96 | `th` | ไทย | Тайский / Thai | Thai KJV | Родной UI | `docker run --rm -it mkoldaev/bible:th` |
| 97 | `ti` | ትግርኛ | Тигринья / Tigrinya | መጽሓፍ ቅዱስ (Tigrinya) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ti` |
| 98 | `tk` | Türkmençe | Туркменский / Turkmen | Mukaddes Kitap (2016) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:tk` |
| 99 | `tl` | Tagalog | Филиппинский / Tagalog | Ang Dating Biblia (1905) | Родной UI | `docker run --rm -it mkoldaev/bible:tl` |
| 100 | `tr` | Türkçe | Турецкий / Turkish | Kutsal Kitap (Yeni Çeviri) | Родной UI | `docker run --rm -it mkoldaev/bible:tr` |
| 101 | `tt` | Татарча | Татарский / Tatar | Изге Язма (2015) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:tt` |
| 102 | `ug` | ئۇيغۇرچە | Уйгурский / Uyghur | Муқәддәс Китап | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:ug` |
| 103 | `uk` | Українська | Украинский / Ukrainian | Переклад Івана Огієнка | Родной UI | `docker run --rm -it mkoldaev/bible:uk` |
| 104 | `ur` | اردو | Урду / Urdu | Urdu Revised Version (OV) | Родной UI | `docker run --rm -it mkoldaev/bible:ur` |
| 105 | `uz` | Oʻzbekcha | Узбекский / Uzbek | Muqaddas Kitob (UZB) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:uz` |
| 106 | `vi` | Tiếng Việt | Вьетнамский / Vietnamese | Bản Truyền Thống (1934) | Родной UI | `docker run --rm -it mkoldaev/bible:vi` |
| 107 | `xh` | isiXhosa | Коса / Xhosa | IBhayibhile (1996) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:xh` |
| 108 | `yo` | Yorùbá | Йоруба / Yoruba | Bíbélì Mímọ́ (2010) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:yo` |
| 109 | `zh` | 中文 | Китайский / Chinese | 和合本 (CUV) | Родной UI | `docker run --rm -it mkoldaev/bible:zh` |
| 110 | `zu` | isiZulu | Зулу / Zulu | IBhayibheli Elingcwele (2020) | EN UI + родные книги | `docker run --rm -it mkoldaev/bible:zu` |
