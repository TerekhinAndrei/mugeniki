"use client";

import { useSyncExternalStore } from "react";
import { CURRENCIES, Currency, formatJpy, formatMoney, fromEur, fromJpy } from "@/lib/currency";
import { FALLBACK_RATES, type Rates } from "@/lib/rates";

const KEY = "mugeniki-currency";
let current: Currency = "EUR";
const listeners = new Set<() => void>();

function read(): Currency {
  if (typeof window === "undefined") return "EUR";
  const saved = window.localStorage.getItem(KEY);
  return saved === "USD" || saved === "GBP" || saved === "EUR" ? saved : "EUR";
}

export function setCurrency(next: Currency) {
  current = next;
  if (typeof window !== "undefined") window.localStorage.setItem(KEY, next);
  listeners.forEach((l) => l());
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  const onStorage = () => {
    current = read();
    listener();
  };
  window.addEventListener("storage", onStorage);
  return () => {
    listeners.delete(listener);
    window.removeEventListener("storage", onStorage);
  };
}

export function useCurrency(): Currency {
  return useSyncExternalStore(
    subscribe,
    () => {
      if (current === "EUR") current = read();
      return current;
    },
    () => "EUR" as Currency,
  );
}

/** Цена в валюте витрины и рядом — йена мастерской, из которой она пересчитана */
export function Price({
  jpy,
  rates = FALLBACK_RATES,
  size = "1.05rem",
  mutedColor = "rgba(255,255,255,.55)",
}: {
  jpy: number | null;
  rates?: Rates;
  size?: string;
  mutedColor?: string;
}) {
  const currency = useCurrency();
  if (jpy === null) {
    return <span style={{ fontSize: size }}>Price on request</span>;
  }
  return (
    <span style={{ display: "inline-flex", alignItems: "baseline", gap: ".5rem", flexWrap: "wrap" }}>
      <span style={{ fontSize: size }}>{formatMoney(fromJpy(jpy, currency, rates), currency)}</span>
      <span style={{ fontSize: "0.68rem", color: mutedColor }}>{formatJpy(jpy)}</span>
    </span>
  );
}

/** Наша цена в валюте витрины: считается в евро, пересчёт по курсу ЕЦБ */
export function OurPrice({
  eur,
  rates = FALLBACK_RATES,
  size = "1.05rem",
  mutedColor = "rgba(255,255,255,.55)",
}: {
  eur: number;
  rates?: Rates;
  size?: string;
  mutedColor?: string;
}) {
  const currency = useCurrency();
  const shown = formatMoney(fromEur(eur, currency, rates), currency);
  return (
    <span style={{ display: "inline-flex", alignItems: "baseline", gap: ".5rem", flexWrap: "wrap" }}>
      <span style={{ fontSize: size }}>{shown}</span>
      {currency !== "EUR" && (
        <span style={{ fontSize: "0.68rem", color: mutedColor }}>{formatMoney(eur, "EUR")}</span>
      )}
    </span>
  );
}

/** Переключатель валюты витрины */
export function CurrencySwitch({ dark = false, rates = FALLBACK_RATES }: { dark?: boolean; rates?: Rates }) {
  const currency = useCurrency();
  const base = dark ? "rgba(255,255,255,.55)" : "var(--muted)";
  const active = dark ? "#fff" : "var(--dark)";
  return (
    <div style={{ display: "flex", alignItems: "center", gap: ".35rem" }}>
      {CURRENCIES.map((c) => (
        <button
          key={c}
          type="button"
          onClick={() => setCurrency(c)}
          aria-pressed={currency === c}
          title={`Prices shown in ${c}, converted from euro at the European Central Bank rate of ${rates.date}`}
          style={{
            fontFamily: "var(--font-archivo), system-ui, sans-serif",
            fontSize: "0.62rem",
            letterSpacing: "0.12em",
            padding: ".35rem .5rem",
            border: `1px solid ${currency === c ? active : "transparent"}`,
            background: "transparent",
            color: currency === c ? active : base,
            cursor: "pointer",
            lineHeight: 1,
          }}
        >
          {c}
        </button>
      ))}
    </div>
  );
}