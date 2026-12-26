// Rapor okuma, temel doğrulama ve özet. Tam şema doğrulaması motorda (radde/rapor.py) yapılır;
// panel, yanlış dosyada anlaşılır bir hata verecek kadar denetler.

import type { Bulgu, Hucre, Rapor, Sinif } from "./tipler";

/** Şema hatası: message Türkçe, en İngilizce; ikisi de hatalı alanın yolunu içerir. */
export class RaporHatasi extends Error {
  constructor(
    message: string,
    readonly en: string = message,
  ) {
    super(message);
  }
}

const SINIFLAR = new Set(["BOLA", "BFLA", "DURUM"]);
const SONUCLAR = new Set(["uyumlu", "ihlal", "kisitli", "belirsiz", "denenemedi"]);
const SONUC_LISTESI = "uyumlu | ihlal | kisitli | belirsiz | denenemedi";

function nesne(d: unknown): d is Record<string, unknown> {
  return typeof d === "object" && d !== null && !Array.isArray(d);
}

const eksik = (yol: string, ek = "", ekEn = ek) =>
  new RaporHatasi(`${yol}: zorunlu alan eksik${ek}.`, `${yol}: required field missing${ekEn}.`);

export function raporuDogrula(veri: unknown): Rapor {
  if (!nesne(veri)) throw new RaporHatasi("Dosya bir JSON nesnesi değil.", "The file is not a JSON object.");
  if (veri.sema_surumu !== 1) {
    const g = JSON.stringify(veri.sema_surumu);
    throw new RaporHatasi(`sema_surumu: 1 bekleniyordu, ${g} geldi.`, `sema_surumu: expected 1, got ${g}.`);
  }
  if (!nesne(veri.tarama)) throw eksik("tarama");
  for (const alan of ["hedef", "baslangic", "motor_surumu", "karsilastirma_yontemi"]) {
    if (typeof veri.tarama[alan] !== "string") throw eksik(`tarama.${alan}`);
  }
  if (!Array.isArray(veri.harita)) throw new RaporHatasi("harita: liste olmalı.", "harita: must be a list.");
  if (!Array.isArray(veri.bulgular)) throw new RaporHatasi("bulgular: liste olmalı.", "bulgular: must be a list.");
  veri.harita.forEach((h, i) => {
    if (!nesne(h) || !SONUCLAR.has(h.sonuc as string))
      throw new RaporHatasi(`harita[${i}].sonuc: ${SONUC_LISTESI} olmalı.`, `harita[${i}].sonuc: must be ${SONUC_LISTESI}.`);
    for (const alan of ["kural", "rol", "sahip", "durum"]) {
      if (typeof h[alan] !== "string") throw eksik(`harita[${i}].${alan}`);
    }
  });
  veri.bulgular.forEach((b, i) => {
    if (!nesne(b) || typeof b.parmak_izi !== "string") throw eksik(`bulgular[${i}].parmak_izi`);
    if (!SINIFLAR.has(b.sinif as string))
      throw eksik(`bulgular[${i}].sinif`, " (beklenen: BOLA | BFLA | DURUM)", " (expected: BOLA | BFLA | DURUM)");
    if (!nesne(b.kanit) || !nesne(b.kanit.istek) || !nesne(b.kanit.yanit)) throw eksik(`bulgular[${i}].kanit`);
    if (!Array.isArray(b.en_kisa_yol)) throw eksik(`bulgular[${i}].en_kisa_yol`);
  });
  return veri as unknown as Rapor;
}

export function raporuAyristir(metin: string): Rapor {
  let veri: unknown;
  try {
    veri = JSON.parse(metin);
  } catch (e) {
    const m = (e as Error).message;
    throw new RaporHatasi(`JSON okunamadı: ${m}`, `Could not parse JSON: ${m}`);
  }
  return raporuDogrula(veri);
}

export const acikBulgular = (r: Rapor): Bulgu[] => r.bulgular.filter((b) => !b.yok_sayildi);

export function say<T extends string>(liste: T[]): Record<T, number> {
  return liste.reduce((s, x) => ({ ...s, [x]: (s[x] ?? 0) + 1 }), {} as Record<T, number>);
}

export function ozet(r: Rapor) {
  const acik = acikBulgular(r);
  const kurallar = [...new Set(r.harita.map((h) => h.kural))];
  return {
    bulgu: acik.length,
    yokSayilan: r.bulgular.length - acik.length,
    sinif: say(acik.map((b) => b.sinif)) as Partial<Record<Sinif, number>>,
    risk: say(acik.map((b) => b.risk)),
    kuralSayisi: kurallar.length,
    ihlalliKural: new Set(acik.map((b) => b.kural)).size,
    roller: [...new Set(Object.values(r.tarama.kullanicilar))],
    kuralBasina: say(acik.map((b) => b.kural)),
  };
}

/** Kural listesi: ihlal içerenler önce (ihlal sayısına göre), sonra diğerleri; rapordaki sırayla. */
export function kuralListesi(r: Rapor): { kural: string; ihlal: number; yokSayilan: number }[] {
  const sira = [...new Set(r.harita.map((h) => h.kural))];
  const acik = say(acikBulgular(r).map((b) => b.kural));
  const yok = say(r.bulgular.filter((b) => b.yok_sayildi).map((b) => b.kural));
  return sira
    .map((kural) => ({ kural, ihlal: acik[kural] ?? 0, yokSayilan: yok[kural] ?? 0 }))
    .sort((a, b) => b.ihlal - a.ihlal);
}

export function roller(r: Rapor): string[] {
  return [...new Set(r.harita.map((h) => h.rol))];
}

/** Durumsuz kaynağın tek, örtük durumu (docs/sozlesmeler.md, "Durumsuz kaynak"). */
export const DURUMSUZ = "-";

/** Kaynaksız işlemin (koleksiyon) tek, örtük sahipliği (docs/sozlesmeler.md, "Kaynaksız işlem"). */
export const SAHIPSIZ = "-";
export const TEST_SAHIPLIKLERI = ["kendisi", "baskasi"] as const;

/** Aşamanın ekranda gösterilen adı: "-" yerine açıklama (kaynaksız işlemde sahip de "-"). */
export const asamaAdi = (durum: string, sahip?: string) =>
  durum !== DURUMSUZ ? durum : sahip === SAHIPSIZ ? "kaynaksız işlem" : "durumsuz kaynak";

const SAHIP_ADLARI: Record<string, string> = {
  kendisi: "kendi kaydı",
  baskasi: "başkasının kaydı",
  [SAHIPSIZ]: "koleksiyon",
};
/** Sahipliğin ekranda gösterilen adı (küçük harfle; başlıkta ilk harfi büyütülür). */
export const sahipAdi = (s: string) => SAHIP_ADLARI[s] ?? s;
export const sahipBasligi = (s: string) => {
  const ad = sahipAdi(s);
  return ad.charAt(0).toLocaleUpperCase("tr-TR") + ad.slice(1);
};

/** Bir hücre grubunun sahiplik sütunları: kaynaksız işlemde tek sütun ("-"), diğerlerinde kendisi ve baskasi. */
export const sahiplikler = (sahipler: string[]): string[] =>
  sahipler.length > 0 && sahipler.every((s) => s === SAHIPSIZ) ? [SAHIPSIZ] : [...TEST_SAHIPLIKLERI];

/** Bir kural ve rol için harita: aşamalar (rapordaki sırayla) × sahiplik. */
export function haritaTablosu(r: Rapor, kural: string, rol: string) {
  const hucreler = r.harita.filter((h) => h.kural === kural && h.rol === rol);
  const durumlar = [...new Set(hucreler.map((h) => h.durum))];
  const durumsuz = durumlar.length === 1 && durumlar[0] === DURUMSUZ;
  const sutunlar = sahiplikler(hucreler.map((h) => h.sahip));
  const kaynaksiz = sutunlar.length === 1 && sutunlar[0] === SAHIPSIZ;
  const bul = (durum: string, sahip: string): Hucre | undefined =>
    hucreler.find((h) => h.durum === durum && h.sahip === sahip);
  // Durumsuz kaynakta ve kaynaksız işlemde tek aşama var; "ilk kırılma" anlamsız.
  const ilkKirilma = durumsuz
    ? undefined
    : durumlar.find((d) => sutunlar.some((s) => bul(d, s)?.sonuc === "ihlal"));
  return { durumlar, bul, ilkKirilma, durumsuz, sahiplikler: sutunlar, kaynaksiz };
}

export const parmakIzi = (h: Pick<Hucre, "kural" | "rol" | "sahip" | "durum">) =>
  `${h.kural}/${h.rol}/${h.sahip}/${h.durum}`;

export const RISK_ADI: Record<string, string> = { yuksek: "Yüksek", orta: "Orta", dusuk: "Düşük" };
export const KARAR_ADI: Record<string, string> = { izinli: "İzinli", yasak: "Yasak" };

/** Delil numaraları: açık bulgular rapordaki sırayla 1'den numaralanır; aynı rapor içinde her ekranda aynıdır. */
export function delilNumaralari(r: Rapor): Map<string, number> {
  return new Map(acikBulgular(r).map((b, i) => [b.parmak_izi, i + 1]));
}

/** Bir kuralın tüm rolleri tek matriste: aşamalar (rapordaki sırayla) × rol × sahiplik. */
export function kuralMatrisi(r: Rapor, kural: string) {
  const hucreler = r.harita.filter((h) => h.kural === kural);
  const roller = [...new Set(hucreler.map((h) => h.rol))];
  const durumlar = [...new Set(hucreler.map((h) => h.durum))];
  const durumsuz = durumlar.length === 1 && durumlar[0] === DURUMSUZ;
  const sutunlar = sahiplikler(hucreler.map((h) => h.sahip));
  const kaynaksiz = sutunlar.length === 1 && sutunlar[0] === SAHIPSIZ;
  const bul = (rol: string, durum: string, sahip: string): Hucre | undefined =>
    hucreler.find((h) => h.rol === rol && h.durum === durum && h.sahip === sahip);
  const ihlalVar = (d: string, rl?: string) =>
    (rl ? [rl] : roller).some((x) => sutunlar.some((s) => bul(x, d, s)?.sonuc === "ihlal"));
  // Tek aşamalı kaynakta (durumsuz ya da kaynaksız) "ilk kırılma" anlamsız.
  const ilkKirilma = durumsuz ? undefined : durumlar.find((d) => ihlalVar(d));
  const rolIlkKirilma = (rl: string) => (durumsuz ? undefined : durumlar.find((d) => ihlalVar(d, rl)));
  const ihlalSayisi = hucreler.filter((h) => h.sonuc === "ihlal").length;
  return { roller, durumlar, sahiplikler: sutunlar, bul, ilkKirilma, rolIlkKirilma, durumsuz, kaynaksiz, ihlalSayisi };
}

export const SINIF_ACIKLAMA: Record<Sinif, string> = {
  BOLA: "sahiplik",
  BFLA: "rol yetkisi",
  DURUM: "iş akışı aşaması",
};

export const SONUC_METNI: Record<string, string> = {
  uyumlu: "Uyumlu",
  ihlal: "İhlal",
  kisitli: "Kısıtlı",
  belirsiz: "Belirsiz",
  denenemedi: "Denenemedi",
};

/** Yüklenebilecek en büyük rapor (MB). Büyük taramalarda bile rapor birkaç MB'ı geçmez. */
export const EN_BUYUK_MB = 50;

/** Dosya okunmadan önceki denetim: uzantı, boş dosya, boyut. Hata yoksa null. */
export function dosyaDenetle(ad: string, boyut: number): { anahtar: "yukle.hataUzanti" | "yukle.hataBos" | "yukle.hataBoyut"; degisken: Record<string, string | number> } | null {
  if (!/\.json$/i.test(ad)) return { anahtar: "yukle.hataUzanti", degisken: { ad } };
  if (boyut === 0) return { anahtar: "yukle.hataBos", degisken: {} };
  if (boyut > EN_BUYUK_MB * 1024 * 1024)
    return { anahtar: "yukle.hataBoyut", degisken: { boyut: (boyut / 1024 / 1024).toFixed(1), mb: EN_BUYUK_MB } };
  return null;
}
