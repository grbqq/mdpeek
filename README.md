# mdpeek

**Sıfırdan Markdown → HTML dönüştürücü — sıfır bağımlılık.**

Başlıklar, paragraflar, listeler, alıntılar, fenced kod blokları ve satır içi
biçimler (kalın, italik, kod, bağlantı) desteklenir. Kullanıcı içeriği asla
ham HTML olarak geçmez; her şey kaçırılır.

## Kurulum

```bash
pip install .
# veya kurmadan:
python3 -m mdpeek --help
```

## Kullanım

```bash
# Markdown dosyasını tam HTML belgesine çevir (stdout)
mdpeek notlar.md

# dosyaya yaz
mdpeek notlar.md -o notlar.html

# sadece HTML parçası (şablonun içine gömmek için)
mdpeek notlar.md --fragment

# belge başlığını değiştir
mdpeek notlar.md --title "Notlarım"
```

### Örnek

Girdi (`/tmp/demo.md`):

```markdown
# mdpeek

**Markdown** → HTML, sıfır bağımlılık.

- başlıklar
- listeler
- `kod`

> alıntı burada

```python
print("merhaba")
```
```

`mdpeek /tmp/demo.md --fragment` çıktısı:

```html
<h1>mdpeek</h1>
<p><strong>Markdown</strong> → HTML, sıfır bağımlılık.</p>
<ul><li>başlıklar</li><li>listeler</li><li><code>kod</code></li></ul>
<blockquote><p>alıntı burada</p></blockquote>
<pre><code class="language-python">print(&quot;merhaba&quot;)</code></pre>
```

## Desteklenen sözdizimi

| Öğe | Yazım | Çıktı |
|---|---|---|
| Başlık | `#` .. `######` | `<h1>` .. `<h6>` |
| Paragraf | boş satırla ayrılan metin | `<p>` |
| Kalın | `**metin**` | `<strong>` |
| İtalik | `*metin*` | `<em>` |
| Satır içi kod | `` `kod` `` | `<code>` |
| Bağlantı | `[ad](url)` | `<a href>` |
| Kod bloğu | ```` ```dil ```` | `<pre><code class="language-dil">` |
| Listeler | `-` / `1.` | `<ul>` / `<ol>` |
| Alıntı | `>` | `<blockquote>` (iç içe desteklenir) |
| Yatay çizgi | `---`, `***`, `___` | `<hr>` |

### Güvenlik

- Tüm metin önce `html.escape` ile kaçırılır: `<script>` gibi girdiler
  metin olarak görünür, çalışmaz.
- Satır içi kodlar yer tutucuyla korunur; içindeki `*` işaretleri italik
  sanılmaz.
- Ham HTML geçişi (raw HTML) yoktur — bilinçli tercih.

## Test

```bash
python3 -m unittest discover -s tests -t . -v
```

26 test: satır içi biçimler, başlık seviyeleri, paragraf birleştirme, kod
blokları, listeler, alıntı, yatay çizgi, HTML kaçışı, belge başlığı ve CLI
seçenekleri/çıkış kodları.

## Sınırlar

- Tablolar, görev listeleri (`- [ ]`), dipnotlar ve iç içe listeler yok.
- Referans bağlantıları (`[ad][1]`) desteklenmez.
- Görsel (`![alt](src)`) özel olarak işlenmez; bağlantı gibi ele alınır.

## Lisans

MIT — [LICENSE](LICENSE)
