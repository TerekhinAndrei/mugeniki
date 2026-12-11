/** Валюты вывода цен: источник — йена мастерской, остальное — пересчёт по курсу ЕЦБ. */

import type { Rates } from "./rates";

export type Currency = "EUR" | "USD" | "GBP";

export const SYMBOL: Record<Currency, string> = { EUR: "€", USD: "$", GBP: "£" };

export const CURRENCIES: Currency[] = ["EUR", "USD", "GBP"];

/** Йены → валюта витрины по текущему курсу */
export function fromJpy(jpy: number, currency: Currency, rates: Rates): number {
  if (currency === "EUR") return jpy * rates.jpyToEur;
  if (currency === "USD") return jpy * rates.jpyToUsd;
  return jpy * rates.jpyToGbp;
}

/** Евро → валюта витрины: наша цена считается в евро, остальное — тот же курс ЕЦБ */
export function fromEur(eur: number, currency: Currency, rates: Rates): number {
  if (currency === "EUR") return eur;
  if (currency === "USD") return eur * (rates.jpyToUsd / rates.jpyToEur);
  return eur * (rates.jpyToGbp / rates.jpyToEur);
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