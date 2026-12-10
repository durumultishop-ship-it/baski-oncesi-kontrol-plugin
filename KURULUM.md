# Kurulum ve kullanım

## Yalnız GitHub repo bağlantısıyla kurulum

Codex'e şu bağlantıyı verip “Bu repodaki Baskı Öncesi Kontrol eklentisini skill ve bağımlılıklarıyla kur” yazabilirsiniz:

https://github.com/durumultishop-ship-it/baski-oncesi-kontrol-plugin

Bu repo `.agents/plugins/marketplace.json` içerir. Kurulum yapan ajan, aşağıdaki desteklenen komutlarla repo'yu eklenti kaynağı olarak ekleyip eklentiyi kurmalıdır. Kullanıcının ZIP indirmesi veya göndermesi gerekmez.

```text
codex plugin marketplace add https://github.com/durumultishop-ship-it/baski-oncesi-kontrol-plugin --ref main
codex plugin add pod-print-qc@baski-oncesi-kontrol
```

Kurulumu kontrol etmek için:

```text
codex plugin list --marketplace baski-oncesi-kontrol --json
```

Masaüstü arayüzünde **Add plugin marketplace** bölümüne aynı GitHub repo adresi eklenebilir; ardından **Baskı Öncesi Kontrol** seçilerek kurulur. Kurulum tamamlandıktan sonra yeni sohbet başlatın. Menü adları istemci sürümüne göre değişebilir.

PNG işleme ortamında bağımlılıkları kurmak için, kurulmuş eklentinin veya klonlanan repo'nun kökünden:

```text
python -m pip install -r skills/pod-print-qc/requirements.txt
```

Örnek kullanım: “Bu PNG'ye baskı öncesi kalite kontrolü yap. Orijinali koru; uygun profille ayrı temiz kopya oluştur ve yeniden kontrol et.” Yalnız ölçüm için açıkça “sadece analiz, temizleme ve yeniden boyutlandırma yapma” yazın.

## İsteğe bağlı ZIP kurulumu

Repo üzerinden kurulum ana yöntemdir. ZIP içe aktarmayı destekleyen başka bir istemci kullanılacaksa `downloads/pod-print-qc-1.4.1.zip` alternatif olarak mevcuttur.

Kullandığınız hesabın eklenti yüklemeyi, Python yürütmeyi ve gerçek dosyaya erişimi desteklemesi gerekir. Aynı paket bu yetenekleri kendisi sağlayamaz. Yerel bir istemcide destekleniyorsa, kökteki `.codex-plugin/plugin.json` uyumluluk tanımı ve `skills/` klasörü de korunmuştur.

## Betikleri doğrudan çalıştırma

Python bulunan bir ortamda repo kökünden:

```text
python -m pip install -r skills/pod-print-qc/requirements.txt
python skills/pod-print-qc/scripts/analyze_png.py input.png --output analysis-output
python skills/pod-print-qc/scripts/clean_png.py input.png --output cleanup-output --profile preserve-edges
```

Uygun düz çizimler için Podbul alfa0/255 kopyası:

```text
python skills/pod-print-qc/scripts/clean_png.py input.png --output binary-output --profile binary-alpha
```

Her çalıştırmada yeni bir çıktı klasörü kullanın. `binary-alpha`, kasıtlı yarı saydamlık ve kenar yumuşatmayı da kaldırabilir; sonucu görsel olarak inceleyin. Kasıtlı yumuşak geçişlerde `preserve-edges` profilini kullanın.

## Korunan çalışma davranışı

- Eklenti kimliği `pod-print-qc`, sürümü `1.4.1` ve varsayılan istem aynı kaldı.
- Skill, analiz/temizleme betikleri, bağımlılık listesi ve iki başvuru belgesi değiştirilmedi.
- Orijinal PNG korunur; temizleme ayrı bir kopyaya uygulanır ve kaydedilmiş sonuç tekrar incelenir.
- Skill teslim talimatları 300 DPI ve tasarım oranını koruma davranışını içerir. CLI betikleri tek başına bu sohbet iş akışının tamamını veya yeniden boyutlandırma adımını yürütmez.
- Desteklenen dosya biçimleri, kaynak sınırları ve tanı çıktıları için README ve skill belgelerine bakın.

## Paylaşım kapsamı

Bu repo yalnız eklenti kaynaklarını ve kimlik alanları çıkarılmış kurulum ZIP’ini içerir. Kullanıcı resimleri, test çıktıları, sohbet geçmişi, yerel ayarlar ve kurulum önbelleği paylaşılmamıştır. GitHub repo sahibinin kullanıcı adı ve GitHub profilindeki herkese açık bilgiler GitHub tarafından görünür olmaya devam eder.
