# NovaSign

Publiczne wydania NovaSign dla iPhone’a i iPada z iOS lub iPadOS 16.0+.

- [Strona katalogu](https://torvinek.github.io/NovaSign-Source/)
- [Adres źródła dla AltStore Classic i Feather](https://torvinek.github.io/NovaSign-Source/apps.json)
- [IPA, sumy SHA-256 oraz kod źródłowy odpowiadający wydaniom](https://github.com/Torvinek/NovaSign-Source/releases)

W AltStore Classic otwórz Browse → Sources → +. W Feather otwórz Sources → +. Wklej adres źródła. IPA można też pobrać i zaimportować ręcznie do instalatora, aby podpisać go własnym certyfikatem i profilem.

## Aktualizacja katalogu

Zbuduj i przetestuj aplikację, po czym opublikuj niepodpisany plik według wzoru `NovaSign-<wersja>-unsigned.ipa` w wydaniu `v<wersja>`. Dołącz sumę SHA-256 oraz kod źródłowy odpowiadający pakietowi. Wygeneruj JSON poleceniem `python scripts/catalog.py ścieżka-do-ipa --notes "Opis zmian"` i zatwierdź zmianę `apps.json` na `main`. GitHub Pages opublikuje katalog. Generator wyciąga wersję, rozmiar i minimalny iOS z IPA oraz zachowuje historię.
