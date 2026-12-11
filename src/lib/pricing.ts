import { pricing } from "@/data/products";

/**
 * Цена считается на сервере: в браузер уходят только цены, не себестоимость.
 * Формула одна и та же здесь, в scripts/pricing_model.py и в дашборде.
 */
export const LADDER = [1, 10, 50, 100, 250, 500, 1000];

export type Base = { exw: number; vol: number };

export function landedFor(base: Base, qty: number): number {
  const q = Math.max(1, qty);
  return (
    (base.exw + base.vol * pricing.freight + pricing.fixed / q + pricing.packaging) *
    (1 + pricing.breakage) *
    (1 + pricing.finance)
  );
}

export function unitFor(base: Base, qty: number): number {
  return landedFor(base, qty) * pricing.margin;
}

export function ladderFor(base: Base): { q: number; unit: number }[] {
  return LADDER.map((q) => ({ q, unit: unitFor(base, q) }));
}
