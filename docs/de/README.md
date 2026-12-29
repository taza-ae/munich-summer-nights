# Wie oft liegen München-Stadt und Flughafen morgens mindestens drei Grad auseinander?

**Taza Research · München-Stadt und München-Flughafen · Juni bis August · 2015–2025**

[Interaktiver Vergleich](https://taza.ae/research/satellite/munich-summer-nights/) · [Stundenwerte als CSV](../../public/nights.csv) · [Daten zur Bodenbedeckung](../../public/landcover.csv) · [Methodik und Code](../../README.md)

Am Sonntag, dem 22. Juni 2025, meldete der Deutsche Wetterdienst um 16 Uhr für München-Stadt 30,8 °C und für München-Flughafen 30,1 °C. Am nächsten Morgen um sechs zeigte das Thermometer an der Stadtstation 22,1 °C, am Flughafen 14,3 °C. Aus 0,7 Grad Abstand waren 7,8 Grad geworden. Um acht betrug der Unterschied nur noch 1,8 Grad.

Das war der größte Abstand um sechs Uhr in den elf untersuchten Sommern. Wie oft lagen die beiden Stationen nach ähnlich warmen Nachmittagen mindestens drei Grad auseinander?

![Lufttemperaturen vom 22. auf den 23. Juni 2025 und Häufigkeit eines Abstands von mindestens drei Grad am Morgen](main.png)

## Bei derselben Auswahl macht die Uhrzeit einen Unterschied

An **226 Nachmittagen** meldeten beide Stationen um 16 Uhr **mindestens 25 °C**. Die beiden Messwerte lagen dabei **höchstens ein Grad auseinander**. Für jede dieser Nächte haben wir verglichen, wie viel wärmer oder kälter es an der Stadtstation war. Alle Uhrzeiten sind in mitteleuropäischer Sommerzeit (MESZ) angegeben.

| Uhrzeit | München-Stadt mindestens 3 Grad wärmer | Flughafen wärmer, unabhängig vom Abstand | Median der Differenz Stadt minus Flughafen |
|---|---:|---:|---:|
| 02 Uhr | 104 | 23 | +2,8 Grad |
| 05 Uhr | 97 | 16 | +2,6 Grad |
| 06 Uhr | 86 | 21 | +2,4 Grad |
| 07 Uhr | 31 | 30 | +1,4 Grad |
| 08 Uhr | 4 | 43 | +0,7 Grad |

An **21 der 226 Morgen** war es um sechs am Flughafen wärmer. Am deutlichsten war das am 11. Juni 2019 mit 15,7 °C am Flughafen und 13,7 °C an der Stadtstation. Viermal waren die Messwerte gleich. An den übrigen 201 Morgen war es um sechs an der Stadtstation wärmer, davon 86 Mal um mindestens drei Grad.

Wie schnell sich das Bild ändern kann, zeigt der 1. August 2018. Um sechs Uhr war es an der Stadtstation 3,2 Grad wärmer als am Flughafen. Um sieben waren es 2,5 Grad, um acht wieder 3,2 Grad. Auch am 1. September 2019 fiel die Differenz um sieben unter die Schwelle und lag um acht wieder darüber.

Von den vier Morgen, an denen der Abstand um acht Uhr mindestens drei Grad zugunsten der Stadtstation betrug, erreichten nur zwei die Schwelle zu allen drei Messzeitpunkten. An fünf weiteren Tagen traf das von den drei Messungen nur auf die um sieben Uhr zu. Die Stundenwerte zeigen einzelne Zeitpunkte.

![Anzahl der Fälle in jeder Stunde der 226 ausgewählten Nächte und die sechs beobachteten Kombinationen am Morgen](hours.png)

## Was passiert bei einer anderen Auswahl?

Die Schwelle von drei Grad haben wir für diesen Vergleich gewählt. Entscheidend ist der Abstand zum jeweiligen Messzeitpunkt. Die Frage, wie oft der Unterschied zwischen Stadt und Flughafen von 16 bis 6 Uhr **um mindestens drei Grad zunahm**, hat eine andere Antwort. Das geschah 67 Mal.

Verengen wir die erlaubte Differenz um 16 Uhr auf ein halbes Grad, bleiben 123 Nächte übrig. In 40 davon war es um sechs an der Stadtstation mindestens drei Grad wärmer. Lassen wir zwei Grad am Nachmittag zu, sind es 148 von 378 Nächten. Die Mindesttemperatur von 25 °C bleibt dabei gleich.

[720 Varianten](../sensitivity.csv) · [Alle 19 Stunden](../hours.csv) · [Kombinationen am Morgen](../patterns.csv) · [Einzelne Jahre](../annual.csv)

### Welcher Tag zählt?

Die Untersuchung beginnt mit jedem Nachmittag vom 1. Juni bis zum 31. August. Dazu gehört der Morgen des 1. September. Wer dagegen alle Morgen von Juni bis August auswertet, bezieht den 1. Juni ein und lässt den 1. September weg. Ohne die Temperaturbedingungen am Nachmittag ergibt das um sechs **311 von 1.007** gegenüber **310 von 1.007** Fällen mit mindestens drei Grad höheren Messwerten in München-Stadt. In vier Jahren erreichte der Abstand am 1. September diese Schwelle, in drei Jahren am 1. Juni. Die [22 Wertepaare an den Kalendergrenzen](../boundaries.csv) zeigen die betroffenen Jahre.

## Zwei Messstationen in 28,7 Kilometern Abstand

Der DWD stellt das Stationspaar bereits im [Steckbrief München](https://www.dwd.de/DE/klimaumwelt/klimaforschung/klimawirk/stadtpl/projekt_waermeinseln/viewer/steckbrief_muenchen.pdf?__blob=publicationFile&v=7) vor. Der Flughafenstandort liegt laut DWD in Freising/Erding. Die [Übersicht zum Datenabruf](https://www.dwd.de/DE/klimaumwelt/klimaforschung/klimawirk/stadtpl/projekt_waermeinseln/cdc_beschreibung.pdf?__blob=publicationFile&v=6) nennt beide Stationsnummern. Taza Research vergleicht dieselben ausgewählten Nächte zu verschiedenen Uhrzeiten und dokumentiert, wie die Wahl der Grenzwerte das Ergebnis beeinflusst.

* **München-Stadt 03379** liegt auf 515,37 m Höhe. Die in der DWD-Datei angegebenen Koordinaten gelten seit dem 8. Juli 1997.
* **München-Flughafen 01262** liegt auf 445,50 m Höhe. Die Koordinaten gelten seit dem 21. September 2011.
* Der DWD nennt für beide Stationen einen Lufttemperaturfühler vom Typ PT 100 in zwei Metern Höhe über dem Boden. Die Messwerte wurden nicht um den Höhenunterschied von 69,87 m korrigiert.
* Für 1.012 Nachmittage prüften wir je 19 Stundenwerte von 14 Uhr bis um 8 Uhr am Folgetag. An fünf Nächten mit Beginn vom 12. bis 16. Juli 2025 fehlten am Flughafen insgesamt 89 Temperaturwerte. Diese Nächte sind in der Tabelle gekennzeichnet und bleiben bei der Auswertung außen vor.
* Die Archivzeiten in UTC wurden in MESZ umgerechnet. 16 Uhr entspricht 14 Uhr UTC, 6 Uhr am nächsten Tag entspricht 4 Uhr UTC am nächsten Tag. Wir rechneten die Messwerte aus dem Feld TT_TU in Zehntelgrad um. Die Qualitätsstufe 3 steht für automatisierte Prüfung und Korrektur.

## Die Satellitenkarte zeigt das Umfeld

![Bodenbedeckung 2021 im Umfeld der beiden Stationen mit Markierung des 500-Meter-Radius](stations.png)

Im Umkreis von 250 Metern um den Flughafenmesspunkt entfallen 95,2 % der erfassten Rasterzellen auf die Klasse Grasland und 2,8 % auf bebaute Flächen. Bei einem Radius von zwei Kilometern steigt der Anteil der bebauten Zellen auf 28,0 %. An der Stadtstation liegen die entsprechenden Anteile bebauter Zellen bei 69,5 % und 58,0 %.

Die Karte beruht auf ESA WorldCover für 2021. Gezählt wurden alle Zellen, deren Mittelpunkt innerhalb des gewählten Radius um die veröffentlichten Stationskoordinaten oder genau auf dessen Grenze liegt. Die Lufttemperatur stammt aus Messungen am Boden. Zwei Messpunkte und eine Karte für ein einzelnes Jahr erklären weder die Ursache einer bestimmten Temperaturdifferenz noch erlauben sie eine Aussage zur Wärmebelastung ganzer Stadtviertel oder zu einem Klimatrend.

## Grafiken und Quellen

* [Messwerte als PNG](main.png) oder [als SVG](main.svg)
* [Stundenvergleich als PNG](hours.png) oder [als SVG](hours.svg)
* [Bodenbedeckung als PNG](stations.png) oder [als SVG](stations.svg)

Bei Übernahme bitte [Taza Research](https://taza.ae/research/satellite/munich-summer-nights/) und den Deutschen Wetterdienst (DWD) nennen. Für die Satellitenkarte zusätzlich den folgenden Quellenhinweis beibehalten. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) verlinken und Änderungen kenntlich machen. [Originalquellen und Bearbeitung](../../NOTICE.md)

© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium

Zanaga et al. (2022). [ESA WorldCover 10 m 2021 v200](https://doi.org/10.5281/zenodo.7254221).
