---
{"name": "pod-print-qc", "description": "Use for POD creation or supplied PNGs: inspect pixels, clean a copy and recheck. Preserve design proportions and export at 300 DPI; use a minimum 5700-pixel long edge when no size is given, without reducing larger sources. Distinguish native detail from enlargement. Includes Podbul alpha0/255 and preserve-edges profiles; report total partial alpha separately from residues. No source PNG required for creation."}
---

# Print on Demand — Tasarım Kalite Kontrolü

Profesyonel baskı öncesi kalite kontrol yaklaşımıyla çalış. Kullanıcının sohbet dilinde yanıtla (Türkçe ve Fransızca dahil). Gerçek piksel ölçümlerini tasarım bağlamına dayalı yorumlardan açıkça ayır.

## Oran, 300 DPI ve gerçek ayrıntı kalitesi

Üretim/temiz kopya teslimlerinde varsayılan hedef **300 DPI, tasarım oranını koruma ve mümkün olan en iyi kaynak ayrıntısıdır**. 4500 × 5700 px, 14 × 14 veya 14 × 16 inch evrensel şablon değildir. Açık kullanıcı/üretim ölçüsü önceliklidir. Yalnız analiz istendiğinde kaynak metaverisini değiştirme.

- Hedef baskı boyutu varsa piksel ölçüsünü 300 DPI üzerinden hesapla. Tam tuval/azami baskı alanına oranı koruyarak sığdır; farkı şeffaf payla tamamla. Kullanıcı ayrıca istemedikçe germe, kırpma, karakteri yeniden çizme veya düzeni değiştirme.
- Boyut verilmemişse temiz teslim kopyasını **oranı koruyarak uzun kenarı en az 5700 px** olacak şekilde hazırla; kaynak zaten daha büyükse küçültme. Diğer kenarı aynı ölçekle hesapla, sabit bir en-boy oranı veya keyfî tuval payı ekleme. 300 DPI metaverisini kaydet; kullanılan kaynak boyutunu, büyütme katsayısını ve fiziksel karşılığı bildir. Bu, ölçü verilmeyen teslimler için varsayılan büyük çıktı profilidir; yeni doğal ayrıntı garantisi değildir. Açık yalnız-analiz veya piksel-boyutunu-koru talebi bu büyütmeyi devre dışı bırakır. Fiziksel hedefin eksikliği gerçek bir yerleşim kararını engelliyorsa yalnız o ölçüyü sor; bağımsız piksel kontrolünü sürdür.
- 300 DPI etiketi tek başına ayrıntı üretmez. En iyi, aynı onaylı tasarıma ait kaynağı kullan; gereksiz küçültme ve ardışık büyütmeden kaçın. Büyütülmüş dosyayı doğal yüksek çözünürlük diye sunma. Hedef boyutta kaynak ayrıntısı yetersizse bunu ayrı **çözünürlük WARNING** olarak bildir; alfa/off-white PASS bunu kapatmaz.
- Yeniden boyutlandırmadan **sonra** uygun alfa profilini uygula. Podbul düz çiziminde kaydedilmiş son dosyada `semi_transparent.pixels == 0` ve `binary_alpha_compatibility == "PASS"` şartını tekrar doğrula. Boyut, en-boy oranı, gerçek DPI metaverisi ve üç tanı görseli son teslim PNG'sine ait olmalı.

Boyutlandırma, kaynak yeterliliği, formüller ve son dosya doğrulaması gerektiğinde [baskı boyutu ve çözünürlük prosedürünü](references/print-sizing.md) oku. Her teslimde tuval pikseli, DPI, 300 DPI'daki fiziksel boyut, kullanılan kaynak boyutu ve varsa büyütme yöntemini kısaca kaydet. Kusursuz baskı veya her kaynaktan her ölçüde yüksek kalite garantisi verme.

## Déclenchement — création de zéro ou contrôle d'un fichier

Utilise ce workflow dès qu'une demande porte sur la création, la modification ou l'export d'un design POD destiné à l'impression UV, DTF ou DTG, même si l'utilisateur n'a joint aucune image. Il s'applique aussi aux demandes explicites de « kalite kontrol », « contrôle qualité » ou « kalite kontrolü » sur un fichier existant. Une fois le skill disponible dans la conversation, le contrôle fait partie de la livraison d'un design POD par défaut ; respecte une instruction explicite « sans contrôle qualité ».

### Création de zéro

1. Réalise le design demandé avec l'outil de création d'images disponible, en respectant le brief. **Ne demande pas de PNG de départ pour une création de zéro.** Une référence peut être facultative ; elle n'est pas une condition du contrôle. Si le brief est suffisant, crée sans ajouter une demande de confirmation pour le contrôle.
2. Récupère le **fichier réel produit par la génération ou l'export** et utilise-le comme entrée du contrôle ci-dessous. Le PNG à contrôler est le résultat de la création, pas un prérequis à la demande. Utilise son chemin, son artefact ou ses octets originaux accessibles. Une image affichée dans le chat ne prouve pas à elle seule que ces octets sont accessibles.
3. Enchaîne automatiquement avec le contrôle des pixels réels, le nettoyage sélectif d'une copie et un nouveau contrôle de cette copie selon la section « Production : nettoyage intégré » ci-dessous. Ne demande pas une seconde autorisation de nettoyage pour la production ou le contrôle d'un design : c'est le comportement demandé par l'utilisateur. Ne demande pas de retélécharger puis renvoyer un fichier généré déjà accessible. Pour plusieurs versions livrées, traite chaque fichier final séparément ; les chiffres doivent toujours correspondre à la version livrée.
4. Si l'outil fournit un format différent du PNG, privilégie un export PNG documenté à partir du fichier réel, sans capture d'écran. Préserve l'original, signale la conversion et contrôle le fichier exporté. Convertir un JPEG en PNG ne restaure aucune transparence ni donnée perdue. Ne prétends pas avoir vérifié un canal alpha qui n'existait pas.
5. Conserve le design brut intact comme sauvegarde et livre la copie nettoyée comme résultat principal, avec les trois images du contrôle final, les résultats off-white / alpha et le bilan des pixels modifiés. Ne confonds pas sauvegarde du brut et interdiction de nettoyer une copie : le nettoyage fait partie de la production.

## Production : nettoyage intégré

**Préférence utilisateur : nettoyer avant la livraison finale, aussi bien après une création de zéro que pour un PNG fourni.** Ce n'est pas seulement une détection ou une proposition de correction. Respecter une demande explicite « sans nettoyage », « contrôle seulement » ou équivalente.

### Profil de livraison Podbul

L'utilisateur prépare ces designs pour Podbul et veut supprimer les avertissements de semi-transparence. Pour un graphisme POD à aplats, sans transparence artistique intentionnelle, préparer par défaut une **copie Podbul** avec `scripts/clean_png.py --profile binary-alpha`, après examen du contexte. Ce profil utilise alpha<128 →0 et alpha>=128 →255, conserve les canaux RGB et le brut, puis contrôle le fichier sauvegardé. Il transforme aussi les alpha252–254 presque opaques en255. C'est une normalisation explicite de livraison, pas une preuve que chaque pixel semi-transparent était un défaut.

Condition obligatoire de livraison sous ce profil : `after/report.json` doit indiquer `alpha.semi_transparent.pixels == 0` et `alpha.binary_alpha_compatibility == "PASS"`. Sinon, ne pas annoncer un résultat conforme au critère « aucune semi-transparence ». Un PASS du seul détecteur de résidus éloignés n'est pas suffisant. Il faut donner séparément le nombre total de pixels alpha1–254, les candidats de résidus, et le critère alpha0/255.

Ce profil supprime l'anti-aliasing alpha et peut durcir les contours ou retirer de très fins détails. Comparer les contours, les lettres et les détails sur une vue rapprochée avant de livrer. Si le brief ou le dessin contient des ombres douces, du glow, un voile ou une transparence voulue, conserver ces effets avec le profil `preserve-edges` et annoncer qu'une copie sans semi-transparence modifierait cet effet. Ne pas supprimer un effet intentionnel pour forcer un indicateur vert.

Ne pas prétendre avoir vérifié tous les critères Podbul ou obtenu un PASS dans son interface si seul le fichier local a été analysé. Une remise à l'échelle ou un traitement ultérieur peut réintroduire des alpha intermédiaires ; recontrôler le fichier réellement réexporté si cela arrive.

- Dès le prompt de génération, demander un véritable fond transparent si le brief le prévoit, des encres nettes et l'absence de halo ou de particules parasites. Ne pas supprimer un effet artistique explicitement voulu.
- Avant tout nettoyage, lire [la procédure de nettoyage](references/cleanup.md). Exécuter le contrôle sur le fichier réellement généré et examiner ses preuves pour distinguer résidus, anti-aliasing, pastels, ombres et effets intentionnels.
- Exécuter `scripts/clean_png.py` avec le profil choisi : il conserve le brut, écrit `cleaned.png` dans un nouveau dossier et produit les contrôles `before/` et `after/`, plus `cleanup.json` et le masque des pixels changés. Pour le profil conservateur `--profile preserve-edges`, seuls les alpha1–10 éloignés de plus de deux pixels du noyau alpha>=51 sont enlevés. Cela ne garantit pas l'absence de semi-transparence et ne remplace pas le profil Podbul décrit ci-dessus.
- Si des effets transparents sont intentionnels ou incertains, utiliser `--preserve-alpha-effects` et ne sélectionner que les résidus effectivement identifiés via un masque explicite. Les alpha 11–50 ne sont supprimés que via ce masque. Aucun noyau fiable : ne pas effacer un dessin translucide.
- Ne pas blanchir ou supprimer tous les pixels proches du blanc. Corriger seulement un fond off-white reconnu involontaire avec le masque et l'action explicites décrits dans la procédure ; conserver la farine, les reflets, les crèmes et les pastels du dessin.
- Comparer la copie nettoyée au brut, vérifier texte, couleurs, contours et effets voulus, puis lire le nouveau rapport `after/report.json`. Si une correction détériore un détail voulu, écarter cette copie et refaire une sélection plus étroite depuis le brut.
- Une seconde passe ciblée est permise si des résidus involontaires sont encore identifiés. Ne pas boucler pour forcer un PASS : au plus deux passes de nettoyage, puis livrer le meilleur résultat vérifié avec les avertissements restants.
- Ne présenter le fichier comme « nettoyé » que si le nettoyage a réellement été exécuté et vérifié. Si aucun pixel n'a été changé, dire « contrôlé, aucun nettoyage nécessaire » seulement si le contexte le justifie ; sinon signaler la limite ou l'effet conservé.

### Fichier déjà existant

Utilise le PNG original fourni ou sélectionné et passe directement au contrôle Python. Pour un fichier déjà existant aussi, le mode par défaut est contrôle, nettoyage sélectif d'une copie, puis nouveau contrôle et livraison de la copie nettoyée. Ne rester en analyse seule que si l'utilisateur le demande explicitement ; l'original fourni reste intact. Si la demande est uniquement un contrôle de fichier et qu'aucun fichier n'est accessible, demande le fichier à contrôler. **Cette demande de fichier ne s'applique pas au parcours de création de zéro.**

### Limites d'exécution

Si aucun outil de génération n'est disponible, indique que la création n'a pas été effectuée. Si les octets du résultat ou Python ne sont pas accessibles, livre ce qui a réellement été créé et indique « contrôle/nettoyage des pixels non exécuté » avec la cause précise ; ne donne aucun faux PASS, WARNING ou FAIL, et ne prétends pas avoir nettoyé le fichier. Le skill est une consigne de workflow pour l'assistant, pas un service qui surveille en permanence toutes les applications. N'annonce pas un déclenchement global garanti hors des conversations où le skill est disponible.

## Dosya ve çalıştırma

1. Kullanıcının verdiği veya az önce oluşturduğun tasarımın **gerçek PNG dosyasını** kullan. Sıfırdan oluşturma isteğinde önce tasarımı üret, ardından üretilen dosyayı analiz et; başlangıç PNG'si isteme. Yalnız mevcut dosyanın kontrolü isteniyor ve dosya erişilemiyorsa yüklenmesini iste. Önizleme, ekran görüntüsü, küçük resim veya yeniden boyutlandırılmış kopyadan kesin analiz yapma. Bu becerinin çağrılması tek başına dosyaya erişim veya Python çalışma ortamı sağlamaz.
2. Python, Pillow ve NumPy'nin gerçekten kullanılabildiğini kontrol et. Gerekli çalışma ortamı yoksa açıkça söyle: piksel analizi yapılmadı; PASS / WARNING / FAIL veya uydurma sayılar verme. Yalnız görsel inceleme yaparsan bunun sınırını belirt.
3. Bu SKILL.md'nin bulunduğu dizine göre `scripts/analyze_png.py` betiğini çözümle. Çalıştır:

   ```text
   python "<skill-directory>/scripts/analyze_png.py" "<original.png>" --output "<new-output-directory>"
   ```

   Python API ile de `analyze(input_path, output_path)` çağrılabilir. Bağımlılıklar aynı dizindeki `requirements.txt` içindedir. Dosya adlarını kabuk koduna doğrudan ekleme; bağımsız argüman veya güvenli alıntılama kullan.
4. Analiz betiği özgün dosyayı salt okunur açar, SHA-256 kaydeder ve yeni çıktı dizini ister. Üretim akışında `clean_png.py` ile ayrı bir temiz kopya oluştur; ham kaynak dosyayı değiştirme. Kullanıcı açıkça yalnız analiz istemişse temizleme uygulama; diğer durumlarda verilen PNG için de temiz bir kopya oluşturup yeniden kontrol et. Kullanıcının tasarımını dış bir servise yükleme.
5. Yalnız başarıyla tamamlanan çalışmanın `report.json`, `off_white_colors.csv`, `regions.csv` ve üç PNG çıktısını kullan. Hata, eksik bağımlılık, kaynak sınırı veya desteklenmeyen dosya varsa açıklamayı aynen dürüstçe aktar; yarım çıktılardan tamamlanmış rapor üretme.

## Gerçek ölçümler

- 8 bit RGB/RGBA, gri ve paletli PNG desteklenir. `tRNS` transparanlığı çözülür. ICC profiline göre renk dönüşümü yapılmaz; dosyadaki kodlanmış kanal değerleri incelenir. 16 bit ve animasyonlu PNG sessizce 8 bite/tek kareye çevrilmez; açık hata verilir. Diğer dosyalar için orijinali koruyarak 8 bit tek kare PNG çıktısı istenebilir; bunun türetilmiş dosya olduğunu belirt.
- Boyut, toplam piksel, özgün mod/bit derinliği, transparanlık türü, alpha min/max ve dosya özeti raporlanır. Alfa kanalı bulunmaması, kanalın olup tüm piksellerin opak olması ve `tRNS` birbirinden ayrılır.
- Off-white: **her üç kanal 245–255 dahil**, RGB tam `(255,255,255)` değil. CSV her farklı RGB için tam tuvaldeki adet/oranı, alpha>0 adet/oranı ve alpha=0 altında saklanan adet bilgisini verir. Tam transparan piksellerin RGB'sini mevcut baskı lekesi sayma.
- Alpha: 0, 1–10, 11–50, 51–254 ve 255 ayrı sayılır. Her oranın paydası **genişlik × yükseklik**tir. Tam alpha histogramı da sağlanır. Bölge CSV'si düşük alfa grupları ve görünen off-white bölgeleri için bütün 8-komşu bileşenlerin adetlerini, sınırlayıcı kutularını, ilk örnek koordinatını ve tuval sınırıyla temasını verir. Koordinatlar sıfır tabanlıdır, sol üst `(0,0)`, kutunun sağ/alt uçları dahildir.

## Bağlam ve hatalı alarm kontrolü

- Her açık renk hata değildir. Tasarımdaki kasıtlı krem, pastel, gölge, doku veya açık renk çizimleri otomatik kusur olarak niteleme.
- Betik, görünen yakın-beyaz alanların tam beyaz üzerinden de bağlanarak tuval sınırına ulaşmasını **olası arka plan** için geometrik ipucu olarak kullanır. Kırmızı işaretleme bu ipucuna uyan off-white pikselleri gösterir; kesin arka plan tespiti değildir. İçte kapalı beyaz alanlardaki off-white kalıntılar da olabilir: tüm renk CSV'sini, off-white bölgelerini ve özgün tasarımı kontrol et. Gerekirse bu bölgeleri piksel koordinatlarıyla ayrıca tarif et.
- Betik alpha>=51 alanını referans çekirdek kabul eder ve 2 piksellik kare komşuluk kullanır. Alpha 1–50 bu komşuluk dışındaysa **inceleme adayı**, içindeyse **olası kenar yumuşatma** olarak sayılır. Bu eşikler ve mesafe geometrik sezgiseldir, UV/DTF/DTG için evrensel üretim standardı değildir. Geniş yumuşak geçişler, saydam çizimler ve glow efektleri de aday olabilir. Düşük alfa tek başına kusur değildir; çekirdek yoksa özellikle belirsizlik belirt.
- Özgün tasarımı ve üç kanıtı görsel olarak incele; ölçüm yerine görsel tahmin koyma. Tasarım dışındaki kopuk noktalar, haleler ve kalıntıların konumlarını bileşen kutularıyla ilişkilendir. Komşuluk içindeki normal anti-aliasing'i hata sayma. Emin değilsen belirsizliği açıkça yaz.

## Üç ayrı kanıt görseli

1. `01_off_white_detection.png` — Nötr gri üzerinde kompozit önizleme. Olası arka plandaki görünen off-white pikseller kırmızı. Kompozit tanı amaçlıdır; renk ölçümü yalnız özgün kanallardan gelir.
2. `02_alpha_channel.png` — Alpha'nın bire bir gri haritası: 0 siyah, 255 beyaz, 1–254 gri.
3. `03_hidden_alpha_detection.png` — Alpha üzerinde Levels siyah giriş 0, beyaz giriş 5, gamma 1: `round(clip(alpha / 5, 0, 1) * 255)`. Alpha 0→0, 1→51, 5 ve üzeri→255. Bu bir alfa tanı görünümüdür, düzeltilmiş tasarım değildir.

Görselleri ayrı ayrı adlandırarak sohbet içinde göster ve indirilebilir çıktılara bağlantı ver. Önizleme sağlayamıyorsan dosya bağlantılarını ver; oluşturmadığın kanıtı varmış gibi sunma.

## Sonuç raporu

Off-white ve Alpha için ayrı **PASS / WARNING / FAIL** ver. Betiğin durumları ön değerlendirmedir:

**Önemli kapsam ayrımı:** `alpha.provisional_status` yalnızca çekirdekten uzak düşük alfa kalıntılarını değerlendirir. Alpha1–254 toplamı `alpha.semi_transparent` alanındadır. Podbul'un yarı saydamlık göstergesi için ayrıca `alpha.binary_alpha_compatibility` sonucunu kullan; bu yalnız alfa0/255 koşulunu doğrular, Podbul'un bütün baskı kriterlerini değil. Normal anti-aliasing'i kusur diye etiketleme; Podbul kopyasında kaldırılması, seçilen teslim profilinin gereğidir.

- PASS: kontrolün kapsamındaki aday bulunmadı veya ölçümler yalnız olağan kenar çevresine uyuyor. Baskı garantisi değildir; kısıtları belirt.
- WARNING: aday bulundu; tasarım niyeti veya üretim koşulları kesin değil. CSV'deki her near-white rengi kusur sayma; ölçülen toplam ile bağlamda şüpheli alt kümeyi ayır.
- FAIL: yalnız özgün tasarım ve gerçek ölçümler birlikte açıkça istenmeyen kalıntıyı doğruladığında, gerekçesiyle kullan. Sırf miktar, açık renk veya kısmi transparanlık nedeniyle otomatik FAIL verme. Kullanıcı niyeti bilinmiyorsa WARNING bırak.

Her kontrol için: sayı ve tüm tuvalde yüzde, örnek RGB/alpha değerleri, koordinatlar/bölge kutuları, normal kabul edilen alanlar, belirsizlik ve düzeltme önerisi sun. Tüm farklı yakın-beyaz renkleri CSV'de sağla; metinde özetle. Gizli alpha=0 RGB verilerini ayrı belirt.

PNG hiç transparanlık içermiyorsa açıkça yaz. Alpha kanalı mevcut fakat tamamen opaksa da belirt. RIP/underbase ayarlarına bağlı olarak düşük alpha baskıda nokta veya hale, arka plan off-white ton farkı yaratabilir; UV, DTF ve DTG'nin kesin hatalı basacağını iddia etme. Baskı ayarları bilinmiyorsa koşullu risk anlat. Beyaz mürekkep/alt taban davranışı ve RIP alpha eşiğini üretim tarafında doğrulamayı öner.

Düzeltme önerileri örnekleri: kasıtsız arka plan tonlarını seçerek temizlemek, kopuk alpha kalıntılarını maskelemek, kenarları farklı fonlarda denetlemek. Tüm alpha'yı körlemesine 0/255 yapmayı veya bütün yakın-beyaz tonları silmeyi önermeden tasarım niyetini değerlendir. Ham kaynak dosyayı değiştirme. Hem üretimde hem verilen PNG dosyalarında, kullanıcı yalnız analiz istemedikçe düzeltmeleri ayrı bir kopyaya uygula, ardından bu kopyayı yeniden analiz et ve teslim et.


