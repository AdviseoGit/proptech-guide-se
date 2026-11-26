"""Delade sidbyggstenar för proptechguiden.se.

Sajten har vuxit som lösa HTML-filer där nav och footer klistrats in för hand,
vilket gjort att menyerna glidit isär mellan sidorna. Allt som genereras går
härifrån istället, så navigering och struktur är samma överallt.
"""

GA_ID = "G-7028BLJBRF"
BASE_URL = "https://proptechguiden.se"

# Målgrupperna sajten ska sortera besökare på. Ordningen styr menyn.
SEGMENTS = {
    "fastighetsagare": {
        "label": "Fastighetsägare",
        "title": "Proptech för fastighetsägare",
        "tagline": "Sänk driftnettots kostnadssida och höj fastighetsvärdet.",
        "pains": [
            ("Energikostnaderna äter driftnettot",
             "Värme, kyla och el står för merparten av driftkostnaden. Rätt styrning "
             "kapar 15–25 % utan att röra stammarna."),
            ("EU-krav och ESG-rapportering",
             "CSRD, EU-taxonomin och energideklarationer kräver data ni troligen inte "
             "samlar in systematiskt idag."),
            ("Fastighetsdata sitter fast i olika system",
             "Ekonomi, drift och teknik pratar inte med varandra, vilket gör "
             "investeringsbeslut till gissningar."),
            ("Grön finansiering kräver bevis",
             "Gröna lån och obligationer prissätts på verifierad prestanda, inte på "
             "ambitioner."),
        ],
        "needs": ["energi", "analys", "plattform", "forvaltning"],
        "tools": ["roi-kalkylator"],
    },
    "forvaltare": {
        "label": "Kommersiella förvaltare",
        "title": "Proptech för kommersiella förvaltare",
        "tagline": "Fler kvadratmeter per förvaltare, utan att servicenivån faller.",
        "pains": [
            ("Ärendehanteringen är manuell",
             "Felanmälningar via telefon och mejl gör att inget går att mäta, "
             "prioritera eller följa upp."),
            ("Ingen överblick över beståndet",
             "Utan gemensam driftbild upptäcks fel när hyresgästen ringer, inte när "
             "de uppstår."),
            ("Hyresgästupplevelsen avgör omförhandlingar",
             "I kommersiella lägen är service och tillgänglighet det som håller kvar "
             "hyresgäster."),
            ("Passage och bokning löses per fastighet",
             "Varje objekt får sitt eget system, vilket gör förvaltningen dyrare för "
             "varje nytt uppdrag."),
        ],
        "needs": ["forvaltning", "boende", "access", "iot"],
        "tools": ["digital-trapphustavla-kalkylator", "roi-kalkylator"],
    },
    "brf": {
        "label": "BRF-styrelser",
        "title": "Proptech för BRF-styrelser",
        "tagline": "Lägre månadsavgift och mindre styrelsearbete.",
        "pains": [
            ("Avgiftshöjningar på grund av energipriser",
             "Föreningens största rörliga kostnad går att styra ner utan att medlemmarna "
             "märker skillnad i komforten."),
            ("Styrelsearbetet tar för mycket tid",
             "Bokningar, felanmälan, nyckelhantering och information sköts ideellt på "
             "kvällar och helger."),
            ("Nyckelhanteringen är ett säkerhetshål",
             "Borttappade nycklar innebär i praktiken låsbyte för hela föreningen."),
            ("Svårt att jämföra offerter",
             "Styrelsen är inte upphandlare och saknar referenspriser att bedöma "
             "förslagen mot."),
        ],
        "needs": ["energi", "access", "boende", "forvaltning"],
        "tools": ["digital-trapphustavla-kalkylator"],
    },
}

CATEGORY_LABELS = {
    "forvaltning": "Digital Förvaltning & Drift",
    "energi": "Energi & Hållbarhet",
    "iot": "IoT & Hårdvara",
    "access": "Lås & Passagesystem",
    "uthyrning": "Uthyrning & Marknad",
    "boende": "Boendeapp & Hyresgäst",
    "analys": "Analys & AI",
    "plattform": "Öppen Plattform",
}

# Indexerbara kategorisidor under /kategori/<slug>. Katalogens filter
# (/directory?kategori=…) renderas i webbläsaren och ger Google en enda URL för
# alla 117 bolag. Varje kategori behöver en egen sida för att kunna ranka på
# sökningar som "passersystem brf" eller "bästa fastighetssystemet".
#
# Inga profilsidor per bolag här: de är en betald produkt (se STRUKTUR.md).
# Kategorier med färre än CATEGORY_PAGE_MIN bolag får ingen sida – en tunn
# sida hjälper inte indexeringen, den drar ner den.
CATEGORY_PAGE_MIN = 5

CATEGORY_PAGES = {
    "energi": {
        "slug": "energioptimering",
        "title": "Energioptimering för fastigheter – leverantörer",
        "h1": "Energioptimering och hållbarhet för fastigheter",
        "intro": "Värme, kyla och el är den största påverkbara driftkostnaden i de flesta "
                 "fastigheter. Leverantörerna här styr värmesystem efter prognos och "
                 "inomhusklimat, mäter förbrukning per lägenhet eller lokal, och tar fram "
                 "underlaget som ESG-rapportering och gröna lån kräver.",
        "consider": [
            ("Vad styrs, och vad mäts bara?",
             "En del lösningar styr värmen aktivt, andra visualiserar förbrukningen. "
             "Mätning utan styrning ger insikt men sänker inte kostnaden av sig själv."),
            ("Fungerar det med er befintliga undercentral?",
             "Fråga vilka styrsystem och fjärrvärmeleverantörer lösningen är testad mot, "
             "och vad som måste bytas innan den kan installeras."),
            ("Hur räknas besparingen?",
             "Be om normalårskorrigerad besparing mot ett referensår, inte en jämförelse "
             "med förra vintern. Annars mäter ni vädret."),
            ("Vem äger datan?",
             "Kontrollera att mätdata går att exportera i ett öppet format, så att ni kan "
             "byta leverantör utan att tappa historiken."),
        ],
        "faq": [
            ("Vad är skillnaden mellan energioptimering och energiuppföljning?",
             "Energioptimering styr aktivt värme, ventilation eller kyla för att sänka "
             "förbrukningen. Energiuppföljning mäter och visualiserar förbrukningen men "
             "ändrar inget i driften. Många leverantörer gör båda."),
            ("Passar energioptimering för en BRF?",
             "Ja, ofta. Värme är vanligtvis föreningens största rörliga kostnad, och flera "
             "leverantörer i listan säljer specifikt till bostadsrättsföreningar."),
            ("Hur jämför vi offerter?",
             "Jämför vad som ingår i installationen, vilken löpande avgift som gäller och "
             "hur besparingen verifieras. Vår ROI-kalkylator ger en första uppskattning "
             "utifrån er yta och energikostnad."),
        ],
    },
    "forvaltning": {
        "slug": "fastighetssystem",
        "title": "Fastighetssystem: leverantörer i Sverige",
        "h1": "Fastighetssystem och digital förvaltning",
        "intro": "Fastighetssystem samlar det förvaltningen gör varje dag: felanmälan, "
                 "ronderingar, avtal, hyresavisering och ekonomisk uppföljning. Här finns "
                 "både heltäckande affärssystem för stora bestånd och smalare verktyg för "
                 "en enskild del av förvaltningen.",
        "consider": [
            ("Heltäckande system eller specialverktyg?",
             "Ett affärssystem täcker mycket men är tungt att byta. Specialverktyg är "
             "snabbare att införa men kräver integrationer för att inte bli egna öar."),
            ("Integrationer mot ekonomi och teknik",
             "Fråga vilka ekonomisystem, passersystem och mätsystem som har färdiga "
             "integrationer, och vad en ny integration kostar."),
            ("Hur ser det ut för hyresgästen?",
             "Felanmälan och ärendestatus syns för hyresgästerna. Be om att få testa "
             "deras vy, inte bara förvaltarens."),
            ("Migrering från nuvarande system",
             "Kontrollera vad som följer med vid flytt: objektsdata, avtal, "
             "ärendehistorik. Det är där införanden oftast drar ut på tiden."),
        ],
        "faq": [
            ("Vilket fastighetssystem är bäst?",
             "Det beror på beståndets storlek och vem som förvaltar. Stora bestånd med "
             "egen förvaltning behöver ofta ett heltäckande affärssystem, medan mindre "
             "ägare och BRF:er klarar sig med enklare verktyg för felanmälan och ekonomi."),
            ("Passar fastighetssystem för kommuner och allmännyttan?",
             "Ja. Flera av leverantörerna i listan säljer till kommunala bostadsbolag. "
             "Offentlig upphandling ställer dock egna krav på avtal och "
             "dataskydd, så fråga efter referenser från offentlig sektor."),
            ("Hur lång tid tar ett byte av fastighetssystem?",
             "Det styrs mest av datamigreringen och antalet integrationer. Be leverantören "
             "om en tidplan för ett bestånd av er storlek, med referenskund."),
        ],
    },
    "plattform": {
        "slug": "fastighetsplattform",
        "title": "Fastighetsplattformar och integration",
        "h1": "Öppna plattformar för fastighetsdata",
        "intro": "När en fastighet har system för energi, passage, ventilation och "
                 "felanmälan från olika leverantörer behövs något som binder ihop dem. "
                 "Plattformarna här samlar data från flera system på ett ställe och gör "
                 "den tillgänglig via öppna gränssnitt.",
        "consider": [
            ("Vilka system finns det färdiga kopplingar till?",
             "Värdet av en plattform är kopplingarna. Begär listan över system som redan "
             "är integrerade och jämför den med det ni har i dag."),
            ("Öppet API och dataexport",
             "Kontrollera att ni själva kan hämta ut data via API, utan att gå via "
             "leverantören för varje ny användning."),
            ("Vem driver plattformen efter installation?",
             "Plattformar kräver förvaltning när nya system ansluts. Klargör vad som "
             "ingår i avgiften och vad som debiteras per timme."),
            ("Säkerhet i uppkopplade system",
             "En plattform som når styrsystemen är också en angreppsyta. Fråga om "
             "segmentering, behörigheter och hur uppdateringar hanteras."),
        ],
        "faq": [
            ("Behöver vi en plattform om vi bara har några få system?",
             "Inte nödvändigtvis. Med två eller tre system räcker ofta direkta "
             "integrationer. En plattform lönar sig när antalet system och fastigheter "
             "växer."),
            ("Vad är ett \"operativsystem för byggnader\"?",
             "Det är ett annat namn på samma idé: ett gemensamt lager som samlar data "
             "från byggnadens tekniska system och gör den användbar för andra "
             "tillämpningar."),
            ("Hur hänger plattformar ihop med digitala tvillingar?",
             "En digital tvilling bygger ofta på samma datainsamling. Plattformen är "
             "grunden, tvillingen är en av sakerna man kan bygga ovanpå."),
        ],
    },
    "iot": {
        "slug": "iot-sensorer",
        "title": "IoT och sensorer för fastigheter",
        "h1": "IoT, sensorer och hårdvara för fastigheter",
        "intro": "Sensorer för temperatur, fukt, vattenläckage, närvaro och luftkvalitet "
                 "är grunden för det mesta annat i en smart byggnad. Leverantörerna här "
                 "säljer hårdvaran, nätverket som bär datan, eller båda.",
        "consider": [
            ("Vilket nätverk använder sensorerna?",
             "LoRaWAN, NB-IoT, Wi-Fi och trådbundet har olika räckvidd, batteritid och "
             "löpande kostnad. Fråga vem som äger och driver nätet."),
            ("Batteribyte och livslängd",
             "Hundratals batteridrivna sensorer blir ett underhållsjobb. Be om förväntad "
             "batteritid i er miljö, inte i labb."),
            ("Låser hårdvaran fast er?",
             "Kontrollera att sensordatan går att läsa av med andra system än "
             "leverantörens egen app."),
            ("Vad händer med datan?",
             "Närvarosensorer i bostäder kan röra personuppgifter. Klargör vad som "
             "lagras, var, och hur länge."),
        ],
        "faq": [
            ("Vilka sensorer ger mest nytta först?",
             "Vattenläckage- och fuktsensorer i riskutrymmen, och temperaturgivare som "
             "underlag för värmestyrning, är vanliga första steg eftersom nyttan är "
             "lätt att mäta."),
            ("Kan vi installera sensorer själva?",
             "Batteridrivna trådlösa sensorer går ofta att montera utan elektriker. "
             "Nätverket och kopplingen till övriga system kräver däremot oftast "
             "leverantörens hjälp."),
            ("Hur hänger IoT ihop med energioptimering?",
             "Temperatur- och närvarodata är det som gör att värmen kan styras efter "
             "verkligt behov. Många energitjänster bygger på samma sensorer."),
        ],
    },
    "boende": {
        "slug": "boendeapp",
        "title": "Boendeappar för BRF och hyresgäster",
        "h1": "Boendeappar och kommunikation med hyresgäster",
        "intro": "Boendeappar samlar felanmälan, bokning av tvättstuga och lokaler, "
                 "information från styrelse eller förvaltare och ibland digitala nycklar "
                 "på ett ställe. De ersätter anslagstavlan, mejlutskicken och en del av "
                 "telefonsamtalen.",
        "consider": [
            ("Vad ska appen ersätta?",
             "Lista vad som sköts manuellt i dag: bokningar, felanmälan, nyheter. Välj "
             "efter det, inte efter längden på funktionslistan."),
            ("Hur många kommer att använda den?",
             "En app som bara halva huset laddar ner ger dubbelt arbete. Fråga hur "
             "leverantören hjälper till att få igång användningen."),
            ("Koppling till lås och bokning",
             "Om bokningen ska styra låset till tvättstugan krävs integration mot "
             "passersystemet. Kontrollera att just ert system stöds."),
            ("Kostnad per lägenhet eller per fastighet",
             "Prismodellerna skiljer sig. Räkna på hela avtalstiden för er storlek."),
        ],
        "faq": [
            ("Behöver en BRF en boendeapp?",
             "Inte alltid. För en mindre förening kan en digital trapphustavla och en "
             "enkel bokningstjänst räcka. Appen blir intressant när flera tjänster ska "
             "samlas på ett ställe."),
            ("Vad är skillnaden mot en digital trapphustavla?",
             "Trapphustavlan visar information i entrén. En boendeapp når de boende i "
             "telefonen och kan också hantera bokningar och felanmälan."),
            ("Kan äldre boende använda en boendeapp?",
             "Det är en vanlig invändning. Fråga om appen kan kompletteras med "
             "tavla i entrén eller information på papper för den som inte vill använda "
             "telefonen."),
        ],
    },
    "access": {
        "slug": "passersystem",
        "title": "Passersystem och passagesystem för BRF: jämför leverantörer, pris och funktioner",
        "h1": "Passersystem och passagesystem för BRF – jämför leverantörer",
        "date_modified": "2026-11-26",
        "description": "Passersystem, passagesystem och låssystem för BRF och flerbostadshus: vad som styr kostnaden per dörr, mekaniskt eller elektroniskt, och 7 leverantörer i Sverige.",
        "segment_titles": {"brf": "Passersystem för BRF"},
        "intro": "Ett passersystem, även kallat passagesystem eller accesssystem, styr vem som kommer in "
                 "genom vilka dörrar och när, med taggar, kort eller mobil i stället för "
                 "mekaniska nycklar. En BRF bör jämföra antal dörrar och läsare, om "
                 "befintliga elslutbleck och kablage kan behållas, och den totala "
                 "löpande kostnaden över avtalstiden.",
        "sections": [
            ("Vad kostar ett passersystem för en BRF?", [
                "Det finns inget rimligt pris att utgå från utan att veta vad föreningen "
                "har i dag. Kostnaden styrs av några få faktorer:",
                "<ul class=\"list-disc pl-6 space-y-1\">"
                "<li><strong>Antal dörrar och läsare.</strong> Varje dörr som ska "
                "styras behöver en läsare och ett lås eller slutbleck.</li>"
                "<li><strong>Befintlig utrustning.</strong> Om elslutbleck och kablage "
                "går att behålla blir installationen enklare än när dörrar och kablage "
                "måste bytas.</li>"
                "<li><strong>Köp eller hyra.</strong> Vissa system köps och andra hyrs, "
                "ofta med licens per lägenhet eller per dörr.</li>"
                "<li><strong>Installation och taggar.</strong> Arbetet på plats och "
                "taggar eller kort till alla boende är oftast separata poster.</li>"
                "<li><strong>Service- och molnavgift.</strong> Många system har en "
                "löpande avgift för drift, support och uppdateringar.</li>"
                "<li><strong>Avtalstid.</strong> Bindningstid och villkor för "
                "uppsägning påverkar totalkostnaden lika mycket som startpriset.</li>"
                "</ul>",
                "Begär offert per dörr och be om den totala löpande kostnaden över hela "
                "avtalstiden. Jämför minst tre leverantörer på samma underlag, så att "
                "offerterna omfattar samma dörrar och samma tjänster.",
            ]),
            ("Låssystem för BRF och flerbostadshus – vad är skillnaden mot passersystem?", [
                "Ett låssystem är helheten av lås, cylindrar och nycklar i en fastighet: "
                "vilka nycklar som går till vilka dörrar. I ett flerbostadshus är det "
                "traditionellt ett mekaniskt system med en huvudnyckelserie, där en nyckel "
                "kan gå till entré, källare och soprum men inte till grannens förråd. Ett "
                "passersystem, eller inpasseringssystem, är den elektroniska varianten: "
                "dörrarna styrs av läsare och elslutbleck, och behörigheten ligger i ett "
                "system i stället för i nyckelns form.",
                "Skillnaden märks främst när något förändras:",
                "<ul class=\"list-disc pl-6 space-y-1\">"
                "<li><strong>Borttappad nyckel.</strong> I ett mekaniskt låssystem kan en "
                "förlorad nyckel innebära att cylindrar måste bytas eller kodas om. I ett "
                "passersystem spärras taggen och en ny läggs upp.</li>"
                "<li><strong>Flytt.</strong> I ett passersystem tas den gamla ägarens "
                "behörighet bort och den nya läggs upp utan att samla in nycklar. Med "
                "mekaniska nycklar måste föreningen lita på att alla nycklar lämnats över.</li>"
                "<li><strong>Behörigheter.</strong> Ett passersystem kan ge olika tillgång "
                "per dörr och tid, till exempel tvättstugan bara under bokad tid. Ett "
                "mekaniskt system styrs av hur nycklarna är kodade.</li>"
                "<li><strong>Drift.</strong> Ett mekaniskt låssystem behöver ingen ström och "
                "har ingen löpande licensavgift. Ett passersystem behöver ström, nätverk och "
                "ofta en service- eller molnavgift.</li>"
                "</ul>",
                "Många föreningar kombinerar: elektroniskt passersystem på entréer och "
                "gemensamma utrymmen, mekaniska lås på lägenhetsdörrarna som ofta är "
                "medlemmens eget ansvar. Tillfället att byta brukar vara när nycklarna har "
                "spridits för långt, när huvudnyckelserien eller patentet på nyckelprofilen "
                "löper ut, eller när entrédörrarna ändå ska bytas.",
                "Vad ett nytt låssystem kostar per lägenhet beror på antalet dörrar och "
                "läsare, om befintliga dörrar och kablage kan behållas, och om systemet köps "
                "eller hyrs. Vi anger inga schablonpriser. Begär offert per dörr från flera "
                "leverantörer på samma underlag och jämför den löpande kostnaden över "
                "avtalstiden. <a href=\"#leverantorer\" class=\"text-sky-600 hover:underline\">"
                "Leverantörerna längre ned på sidan</a> säljer passer- och låssystem till "
                "BRF:er och fastighetsägare.",
            ]),
            ("Nyckelfri BRF – hur fungerar det?", [
                "I en nyckelfri förening ersätts de mekaniska nycklarna till "
                "gemensamma utrymmen av taggar, kort eller mobilen. Behörigheterna läggs "
                "in per person och per dörr: ett hushåll kan till exempel ha tillgång "
                "till entré, tvättstuga och det egna förrådet men inte till garaget "
                "eller soprummet.",
                "Går en tagg förlorad spärras den i systemet och en ny läggs upp, utan "
                "att något lås behöver bytas. De flesta system sparar dessutom en logg "
                "över vilka dörrar som öppnats, vilket underlättar vid skadegörelse "
                "eller stölder. Loggen innehåller personuppgifter, så fråga hur länge "
                "den sparas och vem som kan se den.",
                "Systemet kan ofta kopplas till bokningen av tvättstuga eller lokal, så "
                "att dörren bara öppnas under den bokade tiden. Det varierar mellan "
                "leverantörer, så fråga efter just den kopplingen.",
                "Lägenhetsdörren är ofta medlemmens eget ansvar. Kontrollera i "
                "föreningens stadgar och med en jurist eller förvaltare vad som gäller "
                "hos er innan lägenhetsdörrarna ingår i en offert.",
            ]),
            ("Mobil som nyckel eller tagg?", [
                "<strong>Mobil (Bluetooth, NFC eller app).</strong> Inga taggar att "
                "dela ut eller samla in, och nya boende kan få behörighet på distans. "
                "Nackdelarna är att den boende måste ha en smartphone, att batteriet "
                "måste räcka och att appen behöver uppdateras och installeras.",
                "<strong>Tagg eller kort.</strong> Enkelt, fungerar för alla oavsett "
                "telefon och kräver inget batteri hos användaren. Taggar kan tappas "
                "bort eller delas vidare, och de kostar per styck.",
                "Många föreningar kör en kombination: mobilnyckel för dem som vill ha "
                "det och tagg för övriga. Kontrollera att systemet stöder båda från "
                "start och vad varje typ av nyckel kostar.",
            ]),
            ("Accesssystem för företag och fastighetsägare", [
                "Den som söker efter bästa passersystem för företag har delvis andra "
                "behov än en BRF. I kommersiella fastigheter finns ofta många "
                "hyresgäster med egna behörighetsgrupper, besökare och leverantörer som "
                "behöver tillfällig tillgång, och krav på att systemet samverkar med "
                "larm, bokning av lokaler och ibland receptionens besöksregistrering. "
                "Fråga därför hur flera hyresgäster administreras i samma system, om "
                "hyresgästerna kan sköta sina egna användare och vilka integrationer som "
                "finns. Använd målgruppsfilter i katalogen för att se vilka leverantörer som säljer till kommersiella fastigheter.",
            ]),
        ],
"consider": [
            ("Öppet eller slutet system?",
             "Vissa system kräver att alla lås och läsare kommer från samma tillverkare. "
             "Ett öppet system gör det möjligt att byta eller bygga ut med andra "
             "komponenter."),
            ("Hur hanteras behörigheterna i vardagen?",
             "Någon ska lägga upp nya boende och spärra taggar. Kontrollera att det går "
             "att göra utan att ringa leverantören."),
            ("Integration med bokning och boendeapp",
             "Fråga om bokningen av tvättstuga eller lokal kan styra låset direkt."),
            ("Strömavbrott och reservläge",
             "Kontrollera hur dörrar beter sig vid strömavbrott och nätverksfel, och "
             "vilka krav räddningstjänsten har på utrymningsvägar."),
        ],
        "faq": [
            ("Vad kostar ett passersystem för en BRF?",
             "Det beror på antalet dörrar, om befintliga dörrar och elektriska slutbleck "
             "kan behållas, och om systemet köps eller hyrs. Be om offert per dörr och "
             "jämför den löpande avgiften över hela avtalstiden."),
            ("Vad kostar ett nytt låssystem för en BRF?",
             "Det finns inget schablonpris. Kostnaden styrs av antalet dörrar och läsare, "
             "om dörrar, slutbleck och kablage kan behållas, och om systemet köps eller "
             "hyrs med en löpande avgift. Be flera leverantörer om offert per dörr på "
             "samma underlag och jämför totalkostnaden över hela avtalstiden."),
            ("Låssystem eller passersystem – vad ska en BRF välja?",
             "Ett mekaniskt låssystem är enkelt och saknar löpande avgifter, men "
             "borttappade nycklar och flyttar kan kräva omkodning eller nya cylindrar. Ett "
             "elektroniskt passersystem gör det enkelt att spärra taggar och styra "
             "behörigheter per dörr och tid, men kräver ström och oftast en serviceavgift. "
             "Många BRF:er väljer passersystem på entréer och gemensamma utrymmen och "
             "behåller mekaniska lås på lägenhetsdörrarna."),
            ("Vad är skillnaden på passersystem och accesssystem?",
             "Ingen praktisk skillnad: båda orden används om system som styr vem som "
             "får passera vilka dörrar. Passersystem är det vanligaste ordet i Sverige "
             "och accesssystem det som många leverantörer använder. Jämför funktioner "
             "och villkor i stället för benämningen."),
            ("Behöver styrelsen ett stämmobeslut för passersystem?",
             "Det beror på föreningens stadgar och på om åtgärden räknas som underhåll, "
             "förbättring eller ändring av den gemensamma egendomen. Kontrollera stadgarna "
             "och fråga er förvaltare eller jurist innan ni skriver under ett avtal."),
            ("Kan passersystemet kopplas till tvättstugebokningen?",
             "Ja, vissa system gör det: dörren till tvättstugan eller lokalen öppnas "
             "bara för den som har bokat tiden. Det varierar mellan leverantörer, så "
             "fråga efter just den integrationen och vilket bokningssystem den gäller."),
            ("Kan mobilen användas som nyckel?",
             "Ja, flera system stöder mobilnyckel via app eller Bluetooth. De flesta "
             "föreningar behåller ändå taggar för de boende som inte vill använda "
             "telefonen."),
            ("Vad händer om en tagg tappas bort?",
             "Taggen spärras i systemet och en ny läggs upp. Inga lås behöver bytas, "
             "vilket är den största skillnaden mot mekaniska nycklar."),
        ],
    },
    "uthyrning": {
        "slug": "digital-uthyrning",
        "title": "Digital uthyrning av bostäder och lokaler",
        "h1": "Digital uthyrning av bostäder och lokaler",
        "intro": "Verktygen här hanterar uthyrningsprocessen: annonsering av lediga "
                 "lokaler och lägenheter, intresseanmälan, kreditprövning, visningar och "
                 "digitala avtal. Målet är kortare vakanser och mindre manuellt arbete per "
                 "kontrakt.",
        "consider": [
            ("Bostäder eller lokaler?",
             "Processerna skiljer sig mycket. Kontrollera att verktyget är byggt för den "
             "typ av objekt ni hyr ut."),
            ("Koppling till fastighetssystemet",
             "Ett nytt kontrakt ska hamna i hyresaviseringen utan att knappas in igen. "
             "Fråga vilka fastighetssystem som stöds."),
            ("Kreditprövning och dokument",
             "Klargör hur kreditupplysning, ID-kontroll och signering går till och vem "
             "som är personuppgiftsansvarig."),
            ("Vad mäts?",
             "Be om att få se vilka siffror ni får ut: tid till uthyrning, antal "
             "intresseanmälningar och var de kommer ifrån."),
        ],
        "faq": [
            ("Vad är digital uthyrning?",
             "Att hela kedjan från annons till signerat kontrakt sköts digitalt, med "
             "intresseanmälan, kreditprövning och e-signering i samma flöde."),
            ("Passar det för mindre fastighetsägare?",
             "Ja, särskilt de verktyg som tar betalt per uthyrning i stället för en fast "
             "licens. Räkna på hur många kontrakt ni skriver per år."),
            ("Kan digital uthyrning kopplas till fastighetssystemet?",
             "Ofta, men inte alltid. Fråga efter färdiga integrationer mot just ert "
             "system innan ni väljer."),
        ],
    },
}

# Katalognivåer. Ordningen är också sorteringsordningen i katalogen.
TIERS = {
    "partner": {
        "rank": 0,
        "label": "Partner (betald placering)",
        "badge": "bg-amber-100 text-amber-800 border-amber-200",
        "dofollow": True,
    },
    "verifierad": {
        "rank": 1,
        "label": "Verifierad",
        "badge": "bg-sky-100 text-sky-800 border-sky-200",
        "dofollow": True,
    },
    "free": {
        "rank": 2,
        "label": "",
        "badge": "",
        "dofollow": False,
    },
}

TOOLS = {
    "roi-kalkylator": {
        "title": "ROI-kalkylator för proptech",
        "desc": "Räkna på återbetalningstid och besparing för en energi- eller "
                "driftinvestering utifrån er yta och energikostnad.",
    },
    "digital-trapphustavla-kalkylator": {
        "title": "Digital trapphustavla: jämförelse och kalkylator",
        "desc": "Jämför Notiz, Delas och Signcast SOLID och räkna på kostnaden "
                "för tryckt information mot en digital lösning.",
    },
}


def head(title, description, canonical, extra_head=""):
    return f"""<!DOCTYPE html>
<html lang="sv">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{BASE_URL}{canonical}">
<meta name="robots" content="index, follow">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE_URL}{canonical}">
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{GA_ID}');
</script>
<script src="https://cdn.tailwindcss.com"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">
<link rel="icon" type="image/svg+xml" href="/static/favicon.svg">
<style>
  body {{ font-family: 'Plus Jakarta Sans', sans-serif; }}
  .gradient-text {{
    background: linear-gradient(90deg, #0284c7, #06b6d4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }}
</style>
{extra_head}
<script src="/cookie-banner.min.js"></script>
</head>
<body class="bg-slate-50 text-slate-900 flex flex-col min-h-screen">
"""


def nav(active=""):
    """Global navigering: målgrupp först, sedan katalog, verktyg, guider, säljsida."""
    def cls(key, base):
        return f"{base} text-sky-600 font-bold" if key == active else f"{base} hover:text-sky-600"

    segment_links = "".join(
        f'<a href="/{slug}" class="block px-4 py-2.5 hover:bg-slate-50 {"text-sky-600 font-bold" if slug == active else ""}">'
        f'<span class="font-semibold block">{s["label"]}</span>'
        f'<span class="text-xs text-slate-500">{s["tagline"]}</span></a>'
        for slug, s in SEGMENTS.items()
    )
    mobile_segments = "".join(
        f'<a href="/{slug}" class="{cls(slug, "block pl-4 text-sm")}">{s["label"]}</a>'
        for slug, s in SEGMENTS.items()
    )

    return f"""<nav class="bg-white border-b border-slate-200 sticky top-0 z-50">
<div class="p-5 max-w-7xl mx-auto w-full flex justify-between items-center">
<a href="/" class="text-2xl font-extrabold tracking-tight">PROPTECH<span class="text-sky-600">GUIDE</span></a>
<div class="hidden lg:flex items-center space-x-7 font-medium text-slate-600">
  <div class="relative group">
    <button class="{cls('segment', 'flex items-center gap-1 py-2')}">För dig som är
      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
    </button>
    <div class="absolute left-0 top-full w-72 bg-white border border-slate-200 rounded-xl shadow-lg py-2 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition">
      {segment_links}
    </div>
  </div>
  <a href="/directory" class="{cls('directory', '')}">Leverantörer</a>
  <a href="/verktyg" class="{cls('verktyg', '')}">Verktyg</a>
  <a href="/guider" class="{cls('guider', '')}">Guider</a>
  <a href="/for-leverantorer" class="bg-slate-900 text-white px-4 py-2.5 rounded-xl font-bold hover:bg-slate-800 transition">För leverantörer</a>
</div>
<button class="lg:hidden text-slate-600" aria-label="Meny" aria-expanded="false" aria-controls="mobile-menu"
  onclick="var m=document.getElementById('mobile-menu');m.classList.toggle('hidden');this.setAttribute('aria-expanded',m.classList.contains('hidden')?'false':'true');">
  <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"/></svg>
</button>
</div>
<div id="mobile-menu" class="hidden lg:hidden border-t border-slate-200 px-6 py-4">
<div class="flex flex-col space-y-3 font-medium text-slate-600">
  <span class="text-xs uppercase tracking-wide text-slate-400 font-bold">För dig som är</span>
  {mobile_segments}
  <a href="/directory" class="{cls('directory', 'block pt-2 border-t border-slate-100')}">Leverantörer</a>
  <a href="/verktyg" class="{cls('verktyg', 'block')}">Verktyg</a>
  <a href="/guider" class="{cls('guider', 'block')}">Guider</a>
  <a href="/for-leverantorer" class="{cls('for-leverantorer', 'block')}">För leverantörer</a>
</div>
</div>
</nav>
"""


def footer():
    segment_links = "".join(
        f'<li><a href="/{slug}" class="hover:text-sky-600">{s["label"]}</a></li>'
        for slug, s in SEGMENTS.items()
    )
    return f"""<footer class="bg-white border-t border-slate-200 mt-auto">
<div class="max-w-7xl mx-auto px-6 py-12 grid grid-cols-2 md:grid-cols-4 gap-8 text-sm">
  <div>
    <div class="text-lg font-extrabold tracking-tight mb-3">PROPTECH<span class="text-sky-600">GUIDE</span></div>
    <p class="text-slate-500">Oberoende guide till fastighetsteknik i Sverige.</p>
  </div>
  <div>
    <h3 class="font-bold mb-3">Målgrupper</h3>
    <ul class="space-y-2 text-slate-500">{segment_links}</ul>
  </div>
  <div>
    <h3 class="font-bold mb-3">Innehåll</h3>
    <ul class="space-y-2 text-slate-500">
      <li><a href="/directory" class="hover:text-sky-600">Leverantörskatalog</a></li>
      <li><a href="/verktyg" class="hover:text-sky-600">Kalkylatorer</a></li>
      <li><a href="/guider" class="hover:text-sky-600">Guider</a></li>
      <li><a href="/kategorier" class="hover:text-sky-600">Kategorier</a></li>
    </ul>
  </div>
  <div>
    <h3 class="font-bold mb-3">Om</h3>
    <ul class="space-y-2 text-slate-500">
      <li><a href="/for-leverantorer" class="hover:text-sky-600">Bli partner</a></li>
      <li><a href="/om-sajten" class="hover:text-sky-600">Om sajten</a></li>
      <li><a href="/privacy-policy" class="hover:text-sky-600">Integritetspolicy</a></li>
      <li><a href="mailto:info@proptechguiden.se" class="hover:text-sky-600">info@proptechguiden.se</a></li>
    </ul>
  </div>
</div>
<div class="border-t border-slate-100 py-6 text-center text-slate-400 text-sm">
  <p>Denna sajt skapas och drivs med hjälp av AI &middot; <a href="/om-sajten" class="hover:text-sky-600">Om sajten</a></p>
  <p class="mt-1">© 2026 Proptech Guide Sverige | Utvecklad av Adviseo</p>
</div>
</div>
<div class="max-w-7xl mx-auto px-6 py-4 border-t border-slate-100 text-xs text-slate-400 text-center">
  Denna sajt skapas och drivs helt av AI &middot; <a href="/om-sajten" class="hover:text-sky-600 underline">Om sajten</a>
</div>
</footer>
</body>
</html>
"""


def lead_form(source, segment="", need="", title="", intro=""):
    """Bädda in den delade leadwidgeten."""
    attrs = f'data-lead-form data-source="{source}"'
    if segment:
        attrs += f' data-segment="{segment}"'
    if need:
        attrs += f' data-need="{need}"'
    if title:
        attrs += f' data-title="{title}"'
    if intro:
        attrs += f' data-intro="{intro}"'
    return f'<div {attrs}></div>\n<script src="/lead-engine.js"></script>'


def breadcrumbs(items):
    """items = [(label, href), ...]. Sista posten renderas utan länk."""
    parts = []
    for i, (label, href) in enumerate(items):
        if i == len(items) - 1:
            parts.append(f'<span class="text-slate-900 font-medium">{label}</span>')
        else:
            parts.append(f'<a href="{href}" class="hover:text-sky-600">{label}</a>')
    return ('<nav class="text-sm text-slate-500 mb-6 flex gap-2 flex-wrap">'
            + '<span class="text-slate-300">/</span>'.join(parts) + "</nav>")
