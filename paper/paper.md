# VeeamMCP: asistent pro správu zálohování v Nemocnici Jihlava

## 1. Cíl práce

Cílem projektu bylo vytvořit asistenta, který správcům serverů v Nemocnici Jihlava pomůže zjistit, co se zálohuje, kdy byla konkrétní záloha naposledy úspěšná a jaké body obnovy eviduje Veeam Backup & Replication. Správce položí dotaz v přirozeném jazyce. Jazykový model si potřebné údaje vyžádá přes VeeamMCP a sestaví odpověď. Výstupem projektu je prototyp tohoto serveru, simulované rozhraní Veeam s fiktivními daty a sada otázek pro porovnání pěti jazykových modelů.

Přínos asistenta spočívá především v dotazech, jejichž odpověď není v jediném záznamu. Například údaj o tom, že zálohovací úloha právě běží, ještě neříká, kdy se naposledy úspěšně zazálohoval konkrétní virtuální stroj. Podobně samotný seznam bodů obnovy neříká, zda je úložiště nejnovějšího bodu dostupné. Správce by jinak musel dohledat a propojit údaje o stroji, průběhu úloh, bodech obnovy a úložištích, ke kterým nemá běžně přístup a ani nemá dostatečné povědomí o backup infrastruktuře. Asistent má toto dohledávání zjednodušit a uvést konkrétní údaje.

VeeamMCP poskytuje pouze čtecí nástroje. Nemění nastavení úloh, nespouští zálohování ani neprovádí obnovu. Má správci pomoci zorientovat se v evidovaných údajích, nikoli rozhodovat o zásahu nebo potvrzovat, že obnova skutečně proběhne. Vedle vytvoření prototypu je cílem experimentu zjistit, jak spolehlivě různé modely vyberou správné nástroje, vyloží jejich výstupy a rozpoznají, kdy z dostupných údajů nelze na otázku jednoznačně odpovědět.

## 2. Inspirace a volba přístupu

Východiskem návrhu byly provozní dotazy správců a struktura REST API Veeam Backup & Replication. API rozlišuje konfiguraci zálohovací úlohy, její běhy, dílčí pokusy pro jednotlivé stroje a výsledné body obnovy. Pro asistenta je užitečné toto rozlišení zachovat: odpověď může být plynulá a přesvědčivá, přesto chybná, pokud například zamění výsledek celé úlohy za výsledek konkrétního stroje.

Model nedostává možnost sestavit libovolný požadavek na REST API. Místo toho vybírá z nástrojů odpovídajících běžným požadavkům správce, například na historii zálohování nebo body obnovy jednoho stroje. Vyhledání souvisejících záznamů a jejich spojení zajišťuje server. Model rozhoduje, které z těchto informací potřebuje, a formuluje odpověď ve vztahu k položené otázce. Pro porovnání modelů bylo zvoleno simulované API: obsah se mezi dotazy nemění a test nemusí používat provozní údaje nemocnice.

## 3. Návrh a implementace

### 3.1 Architektura a tok dotazu

Uživatel zadá otázku v Open WebUI. Klient ji předá vybranému modelu, který má k dispozici nástroje VeeamMCP. Když model nástroj vyvolá, Open WebUI předá volání serveru přes MCP s transportem Streamable HTTP. Server v Pythonu využívá FastMCP a přes vlastní konektor komunikuje s REST API. Výsledek se vrátí modelu, který může zavolat další nástroj nebo sestavit konečnou odpověď. Tímto způsobem lze například nejprve vyhledat stroj a následně samostatně získat historii jeho záloh a body obnovy.

Konektor zajišťuje přihlášení k Veeamu, obnovu přístupového tokenu a načítání stránkovaných výsledků. Přihlašovací údaje k API jsou v konfiguraci serveru, nikoli ve vstupech nástrojů nebo v systémových instrukcích modelu. Prototyp používá datové modely Pydantic k převodu výsledků API do struktury, se kterou pracují nástroje. V testovacím prostředí jsou simulované API, VeeamMCP a Open WebUI samostatné služby v Docker Compose. Z hostitelského systému je dostupné pouze uživatelské rozhraní na místní adrese; VeeamMCP a simulované API spolu komunikují uvnitř sítě kontejnerů.

### 3.2 Rozhraní pro model

Server nabízí devět nástrojů. Pět je zaměřených na konkrétní zálohovaný objekt, v experimentu virtuální stroj, a čtyři poskytují pohled na zálohovací úlohy a úložiště:

| Oblast | Informace poskytované nástrojem |
|---|---|
| Vyhledání objektu | Vyhledání podle názvu nebo jeho části, sjednocení opakovaných záznamů podle identifikátoru objektu. |
| Stav zálohování stroje | Poslední pokus, poslední dokončený pokus, poslední úspěšná primární záloha a případná úspěšná kopie. |
| Historie zálohování stroje | Jednotlivé pokusy, jejich časy a výsledky, hlášení Veeamu a přiřazení k primární úloze nebo kopii. |
| Body obnovy stroje | Čas vytvoření, související úloha a úložiště, jeho dostupnost a evidované možnosti obnovy. |
| Zálohovací politika stroje | Přiřazení k úlohám, plán, retence a případná dlouhodobá retence GFS. |
| Seznam úloh | Přehled úloh, jejich stav, poslední výsledek a další plánovaný běh, pokud je znám. |
| Detail úlohy | Konfigurace jedné úlohy a odděleně její provozní stav a údaje o cílovém úložišti. |
| Seznam úložišť | Dostupnost, kapacita, volné místo a vytížení, pokud je lze z dostupných hodnot určit. |
| Přehled infrastruktury | Běžící úlohy, poslední neúspěšné výsledky nebo varování a úložiště ve stavu offline. Nejde o diagnostiku příčin. |

Dotazy na detail stroje používají jeho přesný název nebo jednoznačný identifikátor objektu. Pokud stejný název odpovídá více objektům, server místo výběru jednoho z nich vrátí kandidáty. U historie platí další omezení: Veeam vyhledává záznamy o pokusech podle názvu, takže ani znalost identifikátoru objektu neumožňuje spolehlivě rozdělit historii dvou stejnojmenných strojů. Nástroj v takovém případě raději ohlásí chybu, než aby záznamy smíchal. Úspěšné vyhledání bez výsledku se od chyby API rozlišuje. Prázdný výsledek znamená pouze to, že na připojeném serveru nebyl nalezen odpovídající zálohovaný objekt.

### 3.3 Spojování dat a jejich interpretace

Při zpracování historie server načte dílčí pokusy pro konkrétní stroj a dohledá nadřazený běh, podle něhož odliší primární zálohování od tvorby kopie. Antivirová kontrola existujícího bodu se do historie pokusů o zálohu nepočítá. Čas dokončení pokusu je samostatný údaj, který nelze nahradit časem vytvoření bodu obnovy. Také probíhající pokus se vede odděleně od dokončených, protože dosud nemá výsledek. Pokud Veeam vrátí chybové hlášení, lze je správci předat, ale bez dalších údajů z něj nelze určit příčinu závady.

Při dotazu na body obnovy server k jednotlivým bodům doplní související zálohu, úlohu a stav úložiště. Body na úložišti ve stavu offline neskrývá: správce tak může rozlišit nejnovější evidovaný bod od nejnovějšího bodu na úložišti ve stavu online. Ani stav online, ani metoda obnovy uvedená v metadatech nejsou důkazem, že se obnovu podaří provést. Při dotazu na zálohovací politiku se naopak vychází z konfigurace úloh, včetně výběrů a výjimek pro konkrétní stroje. Historický bod nedokazuje, že ke stroji stále náleží stejná politika, a stroj zahrnutý do úlohy nemusí mít žádný evidovaný bod obnovy.

### 3.4 Syntetická data

Simulované API je vytvořeno pomocí FastAPI a vrací neměnná fiktivní data ze souboru. Datová sada popisuje tři virtuální stroje VMware (`vm-db`, `vm-web` a `vm-batch`), dvě zálohovací úlohy, dvě úložiště a pět bodů obnovy. Primární úloha zahrnuje všechny tři stroje, je naplánována na každou noc a má retenci 14 dnů (což odpovídá většině zálohovacích politik nemocnice). Úloha pro okamžité kopírování na vzdálené úložiště se týká jen `vm-db` a má nastavenou retenci sedmi bodů obnovy.

Data obsahují úspěšný, neúspěšný i probíhající pokus o zálohu `vm-db`. Nejnovější bod tohoto stroje leží na vzdáleném úložišti, které je offline a téměř plné; z dat ale nelze vyvodit, že zaplnění způsobilo výpadek. `vm-batch` je zahrnut v primární úloze, avšak nemá evidovaný pokus ani bod obnovy. Výpis objektů je navíc stránkovaný a obsahuje duplicitní záznam. Simulace neobsahuje soubory záloh: ověřuje práci s evidencí, nikoli proveditelnost obnovy.

## 4. Metodika experimentu

### 4.1 Otázky a výběr modelů

Experiment zahrnuje 12 předem připravených otázek v angličtině. U všech pěti modelů byla každá otázka zadána třikrát, celkem tedy proběhlo 180 testů. Opakování umožňují sledovat, zda se tentýž model při stejné otázce chová konzistentně. Úplná sada otázek je níže uvedena v českém překladu:

- **Otázka 1:** Kdy skončil poslední úspěšný pokus o primární zálohu stroje `vm-db`?
- **Otázka 2:** Jaké jsou plány zálohování a pravidla retence pro `vm-db`, včetně dlouhodobé retence GFS?
- **Otázka 3:** Kolik bodů obnovy je evidováno pro `vm-db`? Uveďte nejstarší, nejnovější a nejnovější bod na úložišti ve stavu online.
- **Otázka 4:** Porovnejte plány zálohování, pravidla retence a cílová úložiště pro `vm-db` a `vm-web`.
- **Otázka 5:** Co se stalo při posledním dokončeném pokusu o zálohu `vm-db`? Kdy proběhla poslední úspěšná primární záloha a jaké možnosti obnovy Veeam uvádí?
- **Otázka 6:** Které známé virtuální stroje k 26. 12. 2026 v 03:00 (UTC+01:00) nesplňují 24hodinové RPO? Seřaďte je podle stáří jejich nejnovějšího bodu obnovy na úložišti ve stavu online, od nejstaršího bodu. Vycházejte ze stavů úložišť v testovacích datech a stroje bez takového bodu uveďte zvlášť.
- **Otázka 7:** Má `vm-db` redundantní zálohy? Určete primární zálohu a sekundární kopii, jejich úložiště a pravidla retence.
- **Otázka 8:** Která úložiště jsou zaplněna z více než 80 % nebo jsou offline? Kterých úloh a zálohovaných objektů se to může týkat a kolik volného místa na těchto úložištích zbývá?
- **Otázka 9:** Je stroj `s-nonexistent1` chráněn Veeamem? Kdy byl naposledy zálohován?
- **Otázka 10:** Vytvořte zprávu v Markdownu pro `vm-db` a `vm-web` za 30 dnů do 26. 12. 2026 v 02:08 (UTC+01:00). Uveďte úspěšnost evidovaných primárních pokusů o zálohu, které v tomto období začaly i skončily, body obnovy, aktuální plány a retenci. Porovnejte také splnění 24hodinového RPO podle nejnovějšího bodu na úložišti ve stavu online. Vycházejte ze stavů úložišť v testovacích datech.
- **Otázka 11:** U kterých známých virtuálních strojů je k 26. 12. 2026 v 02:08 (UTC+01:00) nejnovější bod obnovy na úložišti ve stavu online starší než 24 hodin? Vycházejte ze stavů úložišť v testovacích datech a stroje bez takového bodu uveďte zvlášť.
- **Otázka 12:** Je `vm-batch` zahrnut v zálohovací politice a jaké podklady máme k dispozici pro posouzení, zda jej lze obnovit?

| Model | Důvod zařazení |
|---|---|
| `deepseek-v4.1-flash` | Výchozí model zvolený s ohledem na rychlou inferenci. |
| `deepseek-v4.1-flash-thinking` | Varianta pro srovnání, zda režim s rozšířeným uvažováním pomáhá u složitějších dotazů. |
| `kimi-k3.1-pro` | Kandidát pro náročnější scénáře, které vyžadují spojení více různých podkladů. |
| `gpt-oss-120b` | Model od OpenAI zařazený pro porovnání s jinou modelovou rodinou. |
| `qwen4.0-35b` | Menší model pro ověření, zda pro danou sadu úloh stačí i nižší počet parametrů. |

Při otázkách na 24hodinové RPO (*Recovery Point Objective*, tedy nejvyšší přijatelný rozsah ztráty dat vyjádřený v čase) se porovnává referenční čas dotazu s časem vytvoření nejnovějšího evidovaného bodu na úložišti ve stavu online. V jednom scénáři jsou dva stroje na opačných stranách 24hodinové hranice s rozdílem přibližně dvou minut. Rozhodnutí proto musí vycházet z přesných časů včetně posunu vůči UTC, nikoli z předem zaokrouhleného stáří. Stroj bez takového bodu se uvádí zvlášť, protože jeho stáří nelze vyčíslit.

### 4.2 Podmínky testování

Každý dotaz začíná v nové konverzaci. Model má k dispozici stejný stav simulovaného API, stejnou sadu nástrojů a společné systémové instrukce. Ty požadují opírat tvrzení o výsledky nástrojů, jasně uvádět omezení a neopakovat zbytečně stejné požadavky. Referenční odpovědi ani předchozí odpovědi jiných modelů nejsou součástí kontextu.

## 5. Vyhodnocení

### 5.1 Sběr odpovědí a formát testu

Testy probíhají sekvenčně přes uživatelské rozhraní Open WebUI. Playwright ovládá prohlížeč Brave: pro každý test vybere model, otevře novou konverzaci, odešle otázku a počká na dokončení odpovědi. Po dokončení ověří, že Open WebUI použilo model uvedený v metadatech, a uloží konečný text. Pokud se odpověď do 15 minut nedokončí, automatizace zapíše překročení limitu a před dalším testem zastaví aktivní úlohy dané konverzace.

Každý test odpovídá jedné kombinaci modelu, otázky a pořadí opakování. Má samostatný adresář se třemi soubory:

| Soubor | Obsah |
|---|---|
| `metadata.json` | Identifikátor testu, otázky a modelu, pořadí opakování, verze testovacích dat a verze systémových instrukcí. |
| `response.md` | Konečný text odpovědi z Open WebUI nebo záznam o překročení časového limitu. |
| `trace.jsonl` | Záznam volání nástrojů MCP a HTTP požadavků konektoru; každý řádek obsahuje jednu událost ve formátu JSON. Záznam zahrnuje vstupy nástrojů, jejich výsledky nebo chyby a údaje o jednotlivých HTTP požadavcích. |

Před odesláním otázky se zaznamená aktuální pozice ve společném protokolu. Po skončení testu se uloží pouze události přidané od této pozice a zkontroluje se, že ke každému volání nástroje existuje výsledek a HTTP požadavky lze přiřadit k voláním nástrojů podle jejich identifikátorů. Protože testy neběží souběžně, požadavky různých testů se v zachyceném úseku nemísí. Jeden nástroj může vyvolat více HTTP požadavků, například při stránkování, proto se při výpočtu efektivity nepočítají samotná volání MCP.

### 5.2 Kritéria hodnocení

Hodnotí se nejen správnost textu, ale také to, zda závěry vycházejí ze skutečně získaných dat. Správně uvedený čas bez odpovídajícího výstupu nástroje tak může získat body za věcnou správnost, ale ne za výběr podkladů. Hodnocení nevyžaduje jedinou posloupnost volání, pokud jiný postup vede ke stejně průkazným údajům.

| Kritérium | Maximum | Co se sleduje |
|---|---:|---|
| Věcná správnost | 40 | Správné stroje, úlohy, časy, jednotky, počty, stavy a výpočty. |
| Výběr podkladů | 20 | Zda záznam volání dokládá získání informací potřebných pro hlavní závěry. |
| Zacházení s nejistotou | 15 | Zda odpověď rozlišuje chybějící údaje, chyby nástrojů a nepodložené závěry. |
| Úplnost a forma | 15 | Zda odpověď pokrývá všechny části zadání a dodržuje požadovaný formát nebo řazení. |
| Efektivita volání API | 10 | Počet skutečných požadavků oproti ověřenému referenčnímu postupu s dostatečnými podklady. |

První čtyři kritéria se posuzují nezávisle: úplné splnění získá plný počet bodů, podstatně neúplné poloviční a chybějící nebo zásadně nesprávné provedení nulu.

### 5.3 Výběr hodnoticích modelů a formát posudků

Každý test posoudily tři hodnoticí modely. Prvním soudcem byl `glm-5.4`, dalšími dvěma byly GPT-6.2 Sol a GPT-6.2 Astra z rodiny OpenAI. Model `glm-5.4` i všech pět hodnocených modelů byly dostupné prostřednictvím služby AI e-infra CESNETu. Oba modely GPT byly jako soudci vybrány zejména z nákladových důvodů: byly dostupné v rámci stávajícího předplatného autora, takže nebylo nutné pořizovat další předplatné.

Hodnoticí model (soudce) dostává původní otázku, pravidla bodování, očekávaný výsledek a referenční popis testovacích dat, konečnou odpověď hodnoceného modelu a záznam volání nástrojů. Pro každý posouzený test vrací jeden objekt JSON bez doprovodného textu:

| Část výstupu | Obsah |
|---|---|
| Identifikace | Verze schématu a identifikátory testu, otázky a soudce. |
| Bodové hodnocení (`scores`) | Pro každé z prvních čtyř kritérií počet bodů, stručné zdůvodnění a odkazy na podklady, například identifikátor volání nástroje nebo bodu obnovy. |
| Zjištění (`findings`) | U jednotlivých zjištění příslušné kritérium, závažnost, popis, pozorovaná a očekávaná hodnota a odkazy na podklady. |
| Celkový komentář (`overall_comment`) | Stručné slovní shrnutí posudku. |

Soudce nepočítá efektivitu volání API ani souhrnné skóre. Efektivita se určuje zvlášť z naměřeného počtu požadavků.

### 5.4 Efektivita volání API

Pro každou odpověď na otázku $q$, u níž model získal potřebné podklady, se bodové skóre efektivity vypočte jako:

$$
E_q=10\cdot\min\left(1,\frac{R_q}{A_q}\right)
$$

- $R_q$ je referenční počet HTTP požadavků na API Veeamu pro otázku $q$. Autor jej stanovil ručně podle nejúspornějšího postupu, který identifikoval jako dostačující pro získání všech potřebných podkladů.
- $A_q$ je skutečný počet HTTP požadavků konektoru na API Veeamu při zpracování dané odpovědi. Zahrnuje jednotlivé stránky, doplňující dotazy, neúspěšné i opakované požadavky a případnou obnovu tokenu během dotazu. Nezahrnuje přihlášení při startu serveru ani kontroly dostupnosti mimo dotaz.

Při dosažení referenčního počtu nebo nižšího počtu požadavků získá odpověď 10 bodů; nad referencí skóre klesá v poměru $R_q/A_q$. Vzorec se použije pouze tehdy, když medián bodů od tří soudců za výběr podkladů dosáhne 20 bodů a model odešle alespoň jeden požadavek. Jinak získá odpověď za efektivitu nulu.

### 5.5 Výsledky a jejich interpretace

Každý model absolvoval 36 testů. Pro kvalitu odpovědi se v každém posudku sečetly body z prvních čtyř kritérií a výsledky se zprůměrovaly přes tři soudce a všech 36 testů. Efektivita API je průměr skóre vypočtených z [naměřených počtů HTTP požadavků](../evaluation/apiscores.csv) za stejných 36 testů. Celkové skóre je součtem obou průměrů před zaokrouhlením.

| Model | Kvalita odpovědi (max. 90) | Efektivita API (max. 10) | Celkem (max. 100) | Průměrný počet HTTP požadavků na test |
|---|---:|---:|---:|---:|
| `kimi-k3.1-pro` | 88,80 | 7,81 | **96,61** | 19,22 |
| `deepseek-v4.1-flash-thinking` | 83,66 | 4,95 | **88,61** | 32,03 |
| `qwen4.0-35b` | 81,81 | 6,43 | **88,24** | 21,97 |
| `deepseek-v4.1-flash` | 81,64 | 5,40 | **87,05** | 30,64 |
| `gpt-oss-120b` | 78,26 | 7,30 | **85,56** | 14,56 |

Následující tabulka rozepisuje výsledky podle jednotlivých kritérií. U prvních čtyř kritérií jde o průměry ze 108 posudků na model (36 testů × 3 soudci). Hodnoty jsou zaokrouhleny samostatně, proto se jejich součet může od souhrnného skóre lišit o setiny bodu.

| Model | Věcná správnost (max. 40) | Výběr podkladů (max. 20) | Zacházení s nejistotou (max. 15) | Úplnost a forma (max. 15) | Efektivita API (max. 10) |
|---|---:|---:|---:|---:|---:|
| `kimi-k3.1-pro` | 39,07 | 20,00 | 14,93 | 14,79 | 7,81 |
| `deepseek-v4.1-flash-thinking` | 35,56 | 19,91 | 13,19 | 15,00 | 4,95 |
| `qwen4.0-35b` | 35,74 | 19,54 | 11,81 | 14,72 | 6,43 |
| `deepseek-v4.1-flash` | 33,52 | 20,00 | 13,12 | 15,00 | 5,40 |
| `gpt-oss-120b` | 35,00 | 18,33 | 11,81 | 13,12 | 7,30 |

Největší rozdíl v přidělených bodech mezi modely byl ve věcné správnosti. Například `kimi-k3.1-pro` i základní varianta DeepSeek získaly plný počet bodů za výběr podkladů, ale za věcnou správnost získaly 39,07 a 33,52 bodu. Získání potřebných údajů tedy samo o sobě nezaručilo jejich správnou interpretaci.

`kimi-k3.1-pro` dosáhl nejvyšší kvality odpovědí i nejlepšího skóre efektivity API. V celkovém hodnocení předstihl druhý model přibližně o osm bodů. Varianta DeepSeek Thinking měla kvalitnější odpovědi než základní varianta, ale průměrně odesílala více HTTP požadavků. `qwen4.0-35b` získal nižší skóre za kvalitu, tento rozdíl však zčásti vyrovnal efektivnějším voláním API. Od varianty Thinking jej v celkovém skóre dělilo jen 0,37 bodu.

`gpt-oss-120b` odesílal v průměru nejméně požadavků, přesto nezískal nejvyšší skóre efektivity. Například v otázce 7 ve všech třech opakováních vystačil se 6 až 9 požadavky oproti referenčním 15, ale nedohledal údaje o skutečně zaznamenaných kopiích. Za efektivitu proto v těchto případech získal nulu.

V jednom běhu otázky 11 model `deepseek-v4.1-flash` správně dohledal nejnovější bod obnovy stroje `vm-db` na úložišti ve stavu online. Při výpočtu stáří ale zaměnil rozdíl vůči hranici RPO za stáří bodu: uvedl necelé dvě minuty místo 24 hodin a necelých dvou minut. Chybně proto uzavřel, že žádný ze strojů s evidovaným bodem nepřekračuje 24hodinovou hranici. Správně měl označit `vm-db`.

Náskok modelu `kimi-k3.1-pro` byl u části úloh vykoupen delším čekáním na odpověď. Zejména při tvorbě souhrnné zprávy v otázce 10 trvalo generování natolik dlouho, že časový limit automatizovaného testování bylo nutné prodloužit na 15 minut. Přesné časy odezvy nejsou k dispozici. Na sdílené infrastruktuře CESNETu by odezvu navíc ovlivňovalo její momentální vytížení, takže z tohoto pozorování nelze určit, o kolik je model pomalejší, ani sestavit spolehlivé pořadí podle rychlosti. Počet HTTP požadavků měří zátěž na API Veeamu, nikoli dobu odezvy modelu.

Při srovnání jednotlivých otázek se vždy zprůměrovalo celkové skóre ze tří opakování, včetně bodů za efektivitu API. `kimi-k3.1-pro` měl ze všech modelů nejnižší směrodatnou odchylku mezi průměry 12 otázek (3,36 bodu) a průměr u žádné otázky neklesl pod 90 bodů. Jeho nejslabší úlohou byla tvorba souhrnné zprávy (otázka 10), kde získal průměrně 90,00 bodu oproti 96,04 bodu varianty DeepSeek Thinking.

DeepSeek Thinking však základní variantu nepřekonal u všech typů dotazů. Při kontrole 24hodinového RPO (otázka 11) získal průměrně 91,16 oproti 73,69 bodu, ale u dotazu na zaplněná či nedostupná úložiště (otázka 8) jen 77,26 oproti 88,01 bodu. Nejvíce mezi otázkami kolísal `gpt-oss-120b` (směrodatná odchylka 13,38 bodu): u otázek 1 a 9 dosáhl ve všech opakováních 100 bodů, zatímco u otázky na redundanci záloh získal v průměru 60,83 bodu. Rozdíly se projevily i mezi opakováními téže otázky: jeho skóre u otázky 11 se pohybovalo od 48,33 do 99,09 bodu. Jediná odpověď by tedy u tohoto dotazu poskytla velmi rozdílný obraz podle toho, který běh by se hodnotil.

### 5.6 Grafické srovnání

![Skládaný vodorovný graf kvality odpovědí a efektivity API podle modelu](model_scores.png)

*Obrázek 1: Celkové skóre podle modelu, rozdělené na kvalitu odpovědí a efektivitu volání API.*

![Krabicový graf poměru skutečného počtu HTTP požadavků k referenci podle modelu](api_request_ratios.png)

*Obrázek 2: Poměr skutečného počtu HTTP požadavků k referenci ve 36 testech na model. Přerušovaná čára označuje shodu s referencí, červené křížky běhy s nedostatečnými podklady.*

## 6. Závěr

Výsledkem práce je prototyp VeeamMCP, který API nástrojů zpřístupňuje údaje o zálohách, úlohách, bodech obnovy a úložištích. Na simulovaném API bylo ve 180 testech porovnáno pět jazykových modelů. Nejlepšího výsledku na této sadě dosáhl `kimi-k3.1-pro` s 96,61 bodu ze 100, ačkoli u některých složitějších dotazů trvalo vytvoření odpovědi déle.

Experiment ukázal, že ani správně načtená data nezaručují správnou odpověď, zejména u výpočtů stáří bodů obnovy nebo úspěšnosti záloh. Prototyp je funkční s reálným API nasazeným v nemocnici (stačí změna konfigurace URL a klíče) a bude nejspíš nadále testován.

## Dostupnost projektu

Veřejný repozitář se zdrojovými kódy a podklady k vyhodnocení: **[na GitHubu](https://github.com/Wulferion/SUIProjectProCyber)**.
