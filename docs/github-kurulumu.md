# GitHub kurulumu

Bir kez yapılır. Repoyu açan kişi (yönetici) uygular.

## 1. Repoyu oluştur ve ilk push

1. GitHub'da **New repository** → ad: `radde`. README, .gitignore, lisans **ekleme** (repoda zaten var).
2. Yereldeki repoyu bağla ve gönder:

```bash
cd radde
git remote add origin https://github.com/aysenurkendirci/radde.git
git push -u origin main
```

> İlk push kural setinden **önce** yapılır; kural seti açıldıktan sonra `main`'e doğrudan push engellenir.

## 2. Ekip arkadaşını ekle

**Settings → Collaborators → Add people** → Yağmur'un GitHub kullanıcı adı → rol: **Write**.
(Repo bir organizasyondaysa: organizasyona ekle ve repoya *Write* yetkisi ver.)

## 3. Birleştirme ayarları

**Settings → General → Pull Requests**:

- [x] Allow squash merging (varsayılan mesaj: *Pull request title*)
- [ ] Allow merge commits
- [ ] Allow rebase merging
- [x] Automatically delete head branches

## 4. Dal koruma kural setini içe aktar

**Settings → Rules → Rulesets → New ruleset → Import a ruleset** → [.github/rulesets/main-koruma.json](../.github/rulesets/main-koruma.json) dosyasını seç → **Create**.

Bu kural seti `main` için şunları zorunlu kılar:

| Kural | Etkisi |
|---|---|
| Pull request zorunlu, 1 onay | Doğrudan push yok; ekip arkadaşı onaylamadan birleşmez |
| Son push'u yapan onaylayamaz | Kendi değişikliğini kimse kendisi onaylayamaz |
| Yeni commit eski onayı düşürür | Onaydan sonra eklenen kod tekrar incelenir |
| Yorumlar çözülmeli | Açık tartışma varken birleşmez |
| Yalnızca squash | `main` geçmişi PR başına tek commit |
| `motor (lint + pytest)` yeşil olmalı | Testi kıran kod birleşmez |
| Force push ve dal silme yasak | `main` geçmişi korunur |

> **Önemli:** GitHub Free planında kural setleri **yalnızca herkese açık (public) repolarda** uygulanır. Repo private olacaksa sahibinin GitHub Pro (öğrenciler için GitHub Student Developer Pack ile ücretsiz) ya da organizasyonun Team planı olması gerekir; aksi halde kurallar görünür ama zorlanmaz.

> `motor (lint + pytest)` kontrolü listede görünmüyorsa: önce bir PR açıp CI'ın bir kez çalışmasını bekle, sonra kural setini düzenleyip kontrolü seç.

## 5. Etiketler ve proje panosu (isteğe bağlı)

- **Issues → Labels:** `gorev`, `hata` (şablonlar bunları kullanır), ayrıca `motor`, `demo`, `panel`, `docs`.
- **Issues → Milestones:** README'deki yol haritasına göre `M1 – Temel` … `M7 – Değerlendirme`.
- **Projects → New project → Board:** `Yapılacak / Yapılıyor / İncelemede / Bitti`.

## 6. Denetim

Kurulumun çalıştığını görmek için:

1. `main`'e doğrudan push dene → reddedilmeli.
2. Bir dal açıp PR aç → kendi PR'ında **Approve** seçeneği kapalı olmalı.
3. Ekip arkadaşı onaylayıp CI yeşil olunca **Squash and merge** açılmalı.
