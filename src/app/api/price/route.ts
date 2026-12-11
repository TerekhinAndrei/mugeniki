import { NextResponse } from "next/server";
import { products } from "@/data/products";
import { ladderFor, unitFor } from "@/lib/pricing";

/**
 * Цена за штуку под количество. Отдаёт только публичные числа: цену за штуку,
 * сумму заказа и лестницу объёмов. Себестоимость мастерской на клиент не уходит.
 */
export async function GET(req: Request) {
  const { searchParams } = new URL(req.url);
  const slug = searchParams.get("slug") ?? "";
  const raw = Number(searchParams.get("qty"));
  const qty = Number.isFinite(raw) ? Math.min(20000, Math.max(1, Math.round(raw))) : 0;

  if (!qty) {
    return NextResponse.json({ error: "qty must be a number between 1 and 20000" }, { status: 400 });
  }

  const p = products.find((x) => x.slug === slug);
  if (!p || p.exwEur == null || p.vol == null || !p.confirmed) {
    return NextResponse.json({ error: "no quoted price for this piece" }, { status: 404 });
  }

  const base = { exw: p.exwEur, vol: p.vol };
  const unit = unitFor(base, qty);

  return NextResponse.json(
    { slug, qty, unit, total: unit * qty, ladder: ladderFor(base) },
    { headers: { "cache-control": "public, max-age=3600, stale-while-revalidate=86400" } },
  );
}
