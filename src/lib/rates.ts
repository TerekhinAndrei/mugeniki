/**
 * Курсы для витрины: живые, из ежедневной публикации Европейского центрального банка.
 *
 * ECB отдаёт XML со курсами к евро; мы пересчитываем в «сколько стоит один йен».
 * Ответ кэшируется на 6 часов средствами Next.js, страницы пересобираются
 * с новым курсом сами — руками ничего править не нужно. Если ECB недоступен,
 * работает последний известный курс с датой, чтобы витрина не осталась без цен.
 */
export type Rates = {
  date: string;
  jpyToEur: number;
  jpyToUsd: number;
  jpyToGbp: number;
  source: "ECB" | "fallback";
};

/** Последний известный курс: 1 JPY = 0,005731 EUR (ECB, 30.11.2026) */
export const FALLBACK_RATES: Rates = {
  date: "30.11.2026",
  jpyToEur: 0.005731,
  jpyToUsd: 0.006268,
  jpyToGbp: 0.004785,
  source: "fallback",
};

const ECB_DAILY = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml";

function pickRate(xml: string, currency: string): number | null {
  const re = new RegExp(`currency=["']${currency}["']\\s+rate=["']([\\d.]+)`, "i");
  const m = re.exec(xml);
  return m ? Number(m[1]) : null;
}

function isoToHuman(iso: string): string {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso);
  return m ? `${m[3]}.${m[2]}.${m[1]}` : iso;
}

export async function getRates(): Promise<Rates> {
  try {
    const res = await fetch(ECB_DAILY, {
      next: { revalidate: 21600 }, // 6 часов
      headers: { "user-agent": "Mugeniki price widget (mugeneki.com)" },
    });
    if (!res.ok) return FALLBACK_RATES;
    const xml = await res.text();

    const time = /time=["']([\d-]+)["']/.exec(xml)?.[1] ?? "";
    const jpy = pickRate(xml, "JPY");
    const usd = pickRate(xml, "USD");
    const gbp = pickRate(xml, "GBP");
    if (!jpy || !usd || !gbp) return FALLBACK_RATES;

    return {
      date: time ? isoToHuman(time) : FALLBACK_RATES.date,
      jpyToEur: 1 / jpy,
      jpyToUsd: usd / jpy,
      jpyToGbp: gbp / jpy,
      source: "ECB",
    };
  } catch {
    return FALLBACK_RATES;
  }
}