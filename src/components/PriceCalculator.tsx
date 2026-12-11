"use client";

import { useMemo, useState } from "react";
import { pricing } from "@/data/products";

type Single = { status: string; minQty: number | null; note: string } | null;

const QUICK = [1, 10, 50, 100, 250, 500, 1000];
const LADDER = [1, 10, 50, 100, 250, 500, 1000];

const singleLine = (single: Single, minOrder: number | null): string => {
  const s = single?.status;
  if (s === "no" && minOrder) return `The workshop takes orders from ${minOrder} pieces.`;
  if (s === "sample") return "A single piece is available as a paid sample at the price shown.";
  if (s === "yes") return "The workshop supplies single pieces.";
  if (s === "fee") return "Small quantities are accepted; below the workshop's packing threshold a packing fee is added.";
  if (s === "shop") return "Sold piece by piece in the workshop's own shop in Japan; the wholesale condition is not yet confirmed.";
  return "Single-piece terms are not confirmed yet.";
};

export default function PriceCalculator({
  exw,
  vol,
  minOrder,
  single,
}: {
  exw: number;
  vol: number;
  minOrder: number | null;
  single: Single;
}) {
  const [qty, setQty] = useState(250);

  const calc = useMemo(() => {
    const landedAt = (q: number) =>
      (exw + vol * pricing.freight + pricing.fixed / q + pricing.packaging) *
      (1 + pricing.breakage) *
      (1 + pricing.finance);
    const unit = landedAt(qty) * pricing.margin;
    return {
      unit,
      total: unit * qty,
      landed: landedAt(qty),
      ladder: LADDER.map((q) => ({
        q,
        unit: landedAt(q) * pricing.margin,
      })),
    };
  }, [exw, vol, qty]);

  const belowMin = !!minOrder && minOrder > 1 && qty < minOrder;
  const eur = (v: number) => `€${v.toFixed(2)}`;

  return (
    <div style={{ marginTop: "1.25rem", borderTop: "1px solid var(--line)", paddingTop: "1.1rem" }}>
      <p
        style={{
          fontSize: "0.62rem",
          letterSpacing: "0.16em",
          textTransform: "uppercase",
          color: "var(--muted)",
          marginBottom: ".55rem",
        }}
      >
        Our price at your quantity
      </p>

      <p style={{ fontFamily: "var(--font-cormorant), Georgia, serif", fontSize: "1.9rem", margin: 0, lineHeight: 1.15 }}>
        {eur(calc.unit)}
        <span style={{ fontSize: "0.85rem", color: "var(--muted)", fontFamily: "inherit" }}> per piece</span>
      </p>
      <p style={{ fontSize: "0.85rem", color: "var(--muted)", margin: ".2rem 0 0" }}>
        {qty.toLocaleString("en-US")} {qty === 1 ? "piece" : "pieces"} — {eur(calc.total)} in total, delivered ex-works Japan
      </p>

      <div style={{ marginTop: "1rem" }}>
        <input
          type="range"
          min={1}
          max={2000}
          value={Math.min(qty, 2000)}
          onChange={(e) => setQty(Math.max(1, Number(e.target.value)))}
          aria-label="Quantity"
          style={{ width: "100%" }}
        />
        <div style={{ display: "flex", gap: ".4rem", flexWrap: "wrap", marginTop: ".5rem" }}>
          {QUICK.map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => setQty(q)}
              style={{
                border: "1px solid var(--line)",
                background: qty === q ? "var(--dark)" : "#fff",
                color: qty === q ? "#fff" : "var(--dark)",
                borderRadius: 999,
                padding: ".35rem .7rem",
                fontSize: ".78rem",
                cursor: "pointer",
              }}
            >
              {q}
            </button>
          ))}
          <input
            type="number"
            min={1}
            value={qty}
            onChange={(e) => setQty(Math.max(1, Number(e.target.value) || 1))}
            aria-label="Quantity, pieces"
            style={{
              width: "5.5rem",
              border: "1px solid var(--line)",
              borderRadius: 2,
              padding: ".35rem .5rem",
              fontSize: ".85rem",
            }}
          />
        </div>
      </div>

      <p style={{ fontSize: "0.8rem", color: belowMin ? "#a8622a" : "var(--muted)", marginTop: ".75rem", lineHeight: 1.7 }}>
        {singleLine(single, minOrder)} {belowMin ? `Below ${minOrder} pieces we quote the piece as a sample.` : ""}
      </p>

      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.8rem", marginTop: ".9rem" }}>
        <thead>
          <tr>
            <th style={{ textAlign: "left", fontWeight: 500, color: "var(--muted)", padding: "0 0 .4rem", borderBottom: "1px solid var(--line)" }}>
              Quantity
            </th>
            <th style={{ textAlign: "right", fontWeight: 500, color: "var(--muted)", padding: "0 0 .4rem", borderBottom: "1px solid var(--line)" }}>
              Per piece
            </th>
            <th style={{ textAlign: "right", fontWeight: 500, color: "var(--muted)", padding: "0 0 .4rem", borderBottom: "1px solid var(--line)" }}>
              Order
            </th>
          </tr>
        </thead>
        <tbody>
          {calc.ladder.map((row) => (
            <tr key={row.q} style={{ background: row.q === qty ? "#fbf7f0" : "transparent" }}>
              <td style={{ padding: ".3rem 0", borderBottom: "1px solid var(--line)" }}>{row.q.toLocaleString("en-US")}</td>
              <td style={{ padding: ".3rem 0", textAlign: "right", borderBottom: "1px solid var(--line)" }}>{eur(row.unit)}</td>
              <td style={{ padding: ".3rem 0", textAlign: "right", borderBottom: "1px solid var(--line)" }}>
                {eur(row.unit * row.q)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <p style={{ fontSize: "0.78rem", color: "var(--muted)", marginTop: ".7rem", lineHeight: 1.7 }}>
        Price in euro, ex-works Japan, at the yen rate of {pricing.fx} ¥/€ (ECB, {pricing.fxDate}). It covers the
        workshop&apos;s own price, sea freight, packing, breakage and finance. Duty is 0 % under the EU–Japan
        agreement with a statement of origin on the invoice. Payment in advance, 2–3 months from order; the buyer is
        the importer of record in the EU. Freight falls with volume: at one piece the whole batch cost sits on that
        one piece.
      </p>
    </div>
  );
}
