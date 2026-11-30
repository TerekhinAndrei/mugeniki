/** Валюты вывода цен: источник — йена мастерской, остальное — пересчёт по курсу ЕЦБ. */

export const JPY_PER_EUR = 1 / 0.005731; // 0.005731 EUR за 1 JPY, open.er-api (ECB), 30.11.2026
export const RATE_DATE = "30.11.2026";

export type Currency = "EUR" | "USD" | "GBP";

/** Сколько единиц валюты в одном евро */
export const PER_EUR: Record<Currency, number> = {
  EUR: 1,
  USD: 1.0937, // 0.006268 / 0.005731
  GBP: 0.83498, // 0.004785 / 0.005731
};

export const SYMBOL: Record<Currency, string> = { EUR: "€", USD: "$", GBP: "£" };

export const CURRENCIES: Currency[] = ["EUR", "USD", "GBP"];

/** Йены → валюта витрины (в евро, затем в нужную) */
export function fromJpy(jpy: number, currency: Currency): number {
  const eur = jpy / JPY_PER_EUR;
  return eur * PER_EUR[currency];
}

/** Цена как её печатают в каталоге: крупные суммы без копеек, мелкие — с двумя знаками */
export function formatMoney(value: number, currency: Currency): string {
  const digits = value >= 100 ? 0 : 2;
  const rounded = Number(value.toFixed(digits));
  return `${SYMBOL[currency]}${rounded.toLocaleString("en-GB", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })}`;
}

export function formatJpy(jpy: number): string {
  return `¥${jpy.toLocaleString("en-US")}`;
}