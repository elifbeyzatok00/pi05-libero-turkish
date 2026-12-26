# Türkçe Komutlarla VLA Robot Modeli Testi (π0.5 + LIBERO)

> **English summary:** This project measures how much an English-trained vision-language-action robot model (π0.5, fine-tuned on LIBERO) degrades when it receives Turkish commands. The same 10 LIBERO-Goal tasks are run with the same scenes and seeds; only the command changes. It also tests whether translating the command to English first recovers the loss. Everything runs in one Google Colab notebook.

Görüntü-dil-eylem (VLA) modelleri, kamera görüntüsüne ve yazılı komuta bakarak robotu doğrudan hareket ettirir. Bu proje, İngilizce komutlarla eğitilmiş hazır bir VLA modelinin **Türkçe komut** aldığında ne kadar başarı kaybettiğini simülasyonda ölçer.

İki soruya yanıt arar:

1. Model Türkçe komut alınca başarı ne kadar düşüyor?
2. Komutu önce otomatik olarak İngilizceye çevirmek bu kaybı gideriyor mu?

Yeni bir model eğitilmez, hazır model yalnızca sınanır.

![alt text](image.png)

## Sonuçlar

Deneyler tamamlandı: 125 deneme (60 İngilizce, 50 Türkçe, 15 çeviri).

| Koşul           | Kapsam           | Başarı      | %95 güven aralığı |
| --------------- | ---------------- | ----------- | ----------------- |
| İngilizce       | 10 görev         | 46/50 (%92) | %81–97            |
| Türkçe          | 10 görev         | 7/50 (%14)  | %7–26             |
| İngilizce       | görev 4, 5 ve 9  | 14/15 (%93) | %70–99            |
| Türkçe          | görev 4, 5 ve 9  | 0/15 (%0)   | %0–20             |
| Otomatik çeviri | görev 4, 5 ve 9  | 14/15 (%93) | %70–99            |

- **Türkçe komut başarıyı 78 puan düşürdü.** Düşüş 10 görevin hepsinde görüldü.
- **Çeviri kaybı giderdi.** Çeviri yalnızca 4, 5 ve 9. görevlerde İngilizce aslından farklı çıktığı için bu üç görevde çalıştırıldı.
- **Robot çoğunlukla başka bir görevi yaptı.** İncelenen 8 başarısız Türkçe videonun 6'sında robot, aynı sahnedeki başka bir görevi yaptı.

Tabloda her görevin ilk 5 denemesi kullanılır. Not defterinin özeti görev 0 ve 1'deki 10 ek İngilizce denemeyi de saydığı için İngilizceyi 56/60 (%93) gösterir.

Ayrıntılar makalede: [`makale/makale.pdf`](makale/makale.pdf)

## Depo içeriği

| Yol                                                | İçerik                                                               |
| -------------------------------------------------- | -------------------------------------------------------------------- |
| [`pi05_libero_colab.ipynb`](pi05_libero_colab.ipynb) | Bütün deney kodu ve son çalıştırmanın çıktıları                      |
| [`sonuclar/`](sonuclar/)                           | Ham sonuçlar, özet tablolar, komut dosyaları ve 23 video             |
| [`makale/`](makale/)                               | Makale (Word ve PDF) ile sayılarını ve şekillerini üreten `analiz.py` |

## Yöntem

- **Model:** [`lerobot/pi05_libero_finetuned_v044`](https://huggingface.co/lerobot/pi05_libero_finetuned_v044)
- **Görevler:** LIBERO-Goal, 10 görev. Hepsinde sahne aynıdır, robotun ne yapacağını yalnızca komut belirler.
- **Deneme:** Görev başına en az 5 deneme. Her koşulda aynı başlangıç sahneleri ve aynı rastgelelik tohumları kullanılır.
- **Başarı:** Hedefe ulaşılıp ulaşılmadığını simülasyon denetler. 300 adımda ulaşılamazsa deneme başarısız sayılır.
- **Çeviri modeli:** [`Helsinki-NLP/opus-mt-tc-big-tr-en`](https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-tr-en)
- **İstatistik:** %95 Wilson güven aralığı ve eşleştirilmiş McNemar testi.

### Koşullar

| Ad          | Ne sınanıyor?                                | Örnek                     |
| ----------- | -------------------------------------------- | ------------------------- |
| `en`        | LIBERO'nun İngilizce komutu                  | put the bowl on the plate |
| `tr`        | Türkçe                                       | kaseyi tabağa koy         |
| `tr_ceviri` | Türkçe komutun İngilizceye otomatik çevirisi | put the bowl on the plate |
| `tr_devrik` | Farklı sözcük dizilimi (isteğe bağlı)        | tabağa koy kaseyi         |
| `tr_ascii`  | Türkçe karaktersiz yazım (isteğe bağlı)      | kaseyi tabaga koy         |

### Komutlar

| No  | İngilizce                                   | Türkçe                               |
| --- | ------------------------------------------- | ------------------------------------ |
| 0   | open the middle drawer of the cabinet       | dolabın orta çekmecesini aç          |
| 1   | put the bowl on the stove                   | kaseyi ocağa koy                     |
| 2   | put the wine bottle on top of the cabinet   | şarap şişesini dolabın üstüne koy    |
| 3   | open the top drawer and put the bowl inside | üst çekmeceyi aç ve kaseyi içine koy |
| 4   | put the bowl on top of the cabinet          | kaseyi dolabın üstüne koy            |
| 5   | push the plate to the front of the stove    | tabağı ocağın önüne it               |
| 6   | put the cream cheese in the bowl            | krem peyniri kaseye koy              |
| 7   | turn on the stove                           | ocağı aç                             |
| 8   | put the bowl on the plate                   | kaseyi tabağa koy                    |
| 9   | put the wine bottle on the rack             | şarap şişesini rafa koy              |

## Çalıştırma

Her şey [`pi05_libero_colab.ipynb`](pi05_libero_colab.ipynb) not defterindedir. Bilgisayarınıza bir şey kurmanız gerekmez.

### Hazırlık (bir kez)

1. Hugging Face hesabınızla [PaliGemma lisansını](https://huggingface.co/google/paligemma-3b-pt-224) kabul edin.
2. [Hugging Face ayarlarından](https://huggingface.co/settings/tokens) **Read** türünde bir anahtar oluşturun.
3. Not defterini [Google Colab](https://colab.research.google.com)'da açın. Soldaki 🔑 simgesine anahtarı `HF_TOKEN` adıyla ekleyip not defteri erişimini açın. Anahtarı hücreye yazmayın.
4. _Çalışma zamanı → Çalışma zamanı türünü değiştir_ menüsünden bir NVIDIA GPU seçin. Defter ücretsiz T4'te denendi.

### Adımlar

| Adım | Ne yapar?                                                           |
| ---- | ------------------------------------------------------------------- |
| 1–5  | Drive'ı bağlar, paketleri kurar, simülasyonu sınar                  |
| 6–7  | Tek görevle kısa model testi yapar, sonuçları ve videoları gösterir |
| 8    | İngilizce doğrulama: 10 görev × 5 deneme                            |
| 9    | Türkçe komut dosyalarını hazırlar                                   |
| 10   | Türkçe ve çeviri koşullarını çalıştırır (65 deneme)                 |
| 11   | Karşılaştırma tablolarını ve videoları gösterir                     |

T4'te başarılı bir deneme çoğunlukla 1–3 dakika, başarısız bir deneme yaklaşık 4 dakika sürer. Her deneme bitince Drive'a yazılır. Oturum koparsa 1–5. adımları yeniden çalıştırıp kaldığınız adımdan devam edin, biten denemeler atlanır.

### Çıktılar

Not defteri çıktıları Google Drive'da `vla_turkce/ingilizce_test/` klasörüne kaydeder. Bu depodaki `sonuclar/` klasörü onun kopyasıdır:

| Dosya                                    | İçerik                                                                 |
| ---------------------------------------- | ---------------------------------------------------------------------- |
| `sonuclar.csv`                           | Her satırda bir deneme: görev, koşul, komut, başarı, adım sayısı, süre |
| `ozet_kosullar.csv`, `ozet_gorevler.csv` | 11. adımın özet tabloları                                              |
| `komutlar/`                              | Her koşulun komut dosyası                                              |
| `videolar/`                              | Her görevin ilk denemesinin videosu                                    |

## Ücretsiz Colab'da bellek sorunu

LeRobot modeli önce RAM'de kurduğu için kurulum yaklaşık 17,6 GB istiyor. Ücretsiz Colab'da yaklaşık 12,7 GB RAM var ve süreç `^C` yazıp kapanıyor. Not defteri modeli RAM'de yer kaplamadan kurar ve ağırlıkları dosyadan tek tek GPU'ya kopyalar. Böylece model T4'te çalışır ve yaklaşık 9,4 GB GPU belleği kullanır.

## Sınırlılıklar

- Sonuçlar yalnızca bu model ve bu 10 görev için geçerlidir.
- Deneme sayısı azdır, koşullar arasındaki küçük farklar güvenilir biçimde ayırt edilemez.
- Türkçe komutlar İngilizcelerinden çevrildi. Çeviri modeli 10 komutun 7'sinde İngilizce aslının aynısını üretti, bu yüzden çeviri koşulu günlük Türkçedeki başarıyı olduğundan iyi gösterebilir.
- Komutu birebir aynı olan görevler çeviri koşulunda yeniden çalıştırılmaz, İngilizce sonuçları aktarılır.

## Kaynaklar

- LIBERO: [Liu ve diğerleri, 2023](https://arxiv.org/abs/2306.03310)
- π0.5: [Physical Intelligence, 2025](https://arxiv.org/abs/2504.16054)
- [LeRobot](https://github.com/huggingface/lerobot)
