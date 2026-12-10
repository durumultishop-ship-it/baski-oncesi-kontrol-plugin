# Baskı Öncesi Kontrol — Plugin ve Skill

PNG baskı kalite kontrolü ve ayrı bir temiz kopya üretimi için `pod-print-qc` 1.4.1.

**[GitHub repo bağlantısından kurulum](KURULUM.md)** · **[Doğrulama](VERIFICATION.json)**

Codex'e bu repo bağlantısını verip **“Bu repodaki Baskı Öncesi Kontrol eklentisini skill ve bağımlılıklarıyla kur”** yazın:

https://github.com/durumultishop-ship-it/baski-oncesi-kontrol-plugin

ZIP göndermeden doğrudan kurulum:

```text
codex plugin marketplace add https://github.com/durumultishop-ship-it/baski-oncesi-kontrol-plugin --ref main
codex plugin add pod-print-qc@baski-oncesi-kontrol
```

Repo, Codex'in tanıdığı `.agents/plugins/marketplace.json` kataloğunu içerir. Kurulumdan sonra yeni sohbet başlatın. PNG işleme bağımlılıkları ve ayrıntılar için [KURULUM.md](KURULUM.md) belgesini izleyin.

Bu paylaşım sürümünde kişisel yazar adı ve e-posta alanları çıkarılmıştır. `skills/` içindeki altı dosya, çalışan 1.4.1 kaynaklarıyla SHA-256 düzeyinde aynıdır. Paket; hesap bağlantısı, API anahtarı, yerel kullanıcı yolu veya kullanıcı tasarımı içermez. Analiz ve her iki temizleme profilinin sentetik PNG üzerindeki çıktıları kaynak sürümle karşılaştırılmıştır.

Bu paket Python, Pillow ve NumPy çalıştırabilen ve gerçek PNG dosyasına erişebilen bir ortam gerektirir. Eklenti yüklemek tek başına bu çalışma ortamını sağlamaz. Bir bulut MCP sunucusu içermez. Buradaki kaynak eşitliği ve örnek kontroller, farklı bir hesabın tüm yeteneklerini veya fiziksel baskı sonucunu garanti etmez.

## Teknik açıklama

# POD Print QC

Print sizing: delivery copies default to 300 DPI metadata while preserving each accepted design's proportions. Derive pixel dimensions from an explicit physical print area instead of imposing 4500×5700 or another fixed ratio. Without a target size, enlarge proportionally to a minimum 5700-pixel long edge; retain larger originals without downsizing. This default does not apply to analysis-only or explicit no-resize requests. Report the resulting physical size at 300 DPI and distinguish interpolated enlargement from native detail. Report insufficient source detail separately from alpha/off-white checks. Perform final binary-alpha normalization and actual-file QC after the last resize. See `skills/pod-print-qc/references/print-sizing.md`.

Private plugin with one reusable skill and an included Python analyzer. No remote MCP server or external image-processing service is required or provided.

Select the plugin in chat and ask to **create a POD design from scratch**, or attach an original PNG for an existing-file check. No initial image is required for creation: the skill instructs the assistant to create the requested design first, then automatically inspect, selectively clean a separate copy and recheck the actual generated/exported file before delivery, unless the user explicitly opts out. The host must provide Python execution and access to both the skill's supporting files and the actual generated/exported file or the original user-provided PNG. Installation alone does not provide a Python runtime. If execution is unavailable, the skill must disclose that no pixel analysis took place.

The analyzer supports single-frame PNG with 1/2/4/8-bit source samples (expanded losslessly to 8-bit RGBA for comparison), including palette transparency and tRNS. It rejects 16-bit and animated PNG rather than silently changing the samples. The analyzer performs no ICC conversion or source edits. The cleanup script writes a new RGBA copy and retains the original.

It creates three diagnostic PNGs, a JSON report, a complete per-color CSV and a connected-region CSV. Counts use the full canvas as denominator; pixels under alpha 0 are inventoried separately. Geometric masks are review aids, not judgments about artistic intent. The chat assistant contextualizes the provisional result. FAIL requires documented evidence of unintended content.

Command line, from an environment with the dependencies in `skills/pod-print-qc/requirements.txt`:

```text
python skills/pod-print-qc/scripts/analyze_png.py original.png --output new-review-folder
```

Output folders must be new. Original bytes are hashed and preserved. Images over 40 million pixels or masks with more than 500,000 horizontal runs fail explicitly to bound resource use. Large valid designs may therefore require a more capable analysis environment. These are implementation limits, not print-quality limits.

During new design production, the included `clean_png.py` removes unintended faint residues conservatively after context review, saves before/after QC and a change mask, and preserves normal anti-aliasing and intentional pale colors. Explicit binary masks allow targeted alpha or off-white corrections. Supplied PNGs also receive selective cleanup to a new copy by default; analysis-only mode applies when explicitly requested. See `skills/pod-print-qc/references/cleanup.md`. No cleanup is claimed without actual execution; remaining warnings are reported.

Podbul flat-artwork delivery: `clean_png.py input.png --output new-podbul-folder --profile binary-alpha` creates an alpha0/255 copy using threshold128, without RGB changes unless explicitly masked. It removes normal alpha antialiasing and may harden edges; compare the result before delivery. The optional profile rejects conflicting alpha-preservation flags. Always read `alpha.semi_transparent` and `alpha.binary_alpha_compatibility` separately from the narrowly scoped low-alpha ghost status. Zero ghosts is not zero partial alpha. Local validation of this criterion is not a claim that all Podbul rules or the actual platform UI passed. Conservative CLI default remains `preserve-edges` for general workflows.


