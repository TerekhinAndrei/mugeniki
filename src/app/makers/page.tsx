import type { Metadata } from "next";
import Nav from "@/components/Nav";
import Footer from "@/components/Footer";
import PageHero from "@/components/PageHero";
import PageSection, { Prose, FactGrid } from "@/components/PageSection";
import Related from "@/components/Related";
import SectionContact from "@/components/SectionContact";

export const metadata: Metadata = {
  title: "The Workshops — Arita, Yokkaichi, Kyoto, Wajima, Bizen, Tobe and Seki",
  description:
    "The nine Japanese workshops behind the first collection, in seven places: Arita porcelain, Banko stoneware in Yokkaichi, Kyoto tableware, Wajima lacquer, Bizen ware, Tobe porcelain and Seki blades.",
  alternates: { canonical: "/makers" },
};

const coverage = [
  { region: "Arita, Saga", technique: "Porcelain", count: "1 workshop", makes: "Donburi, plates, mugs, soba cups, gift sets" },
  { region: "Yokkaichi, Mie", technique: "Banko stoneware and rice pots", count: "3 workshops", makes: "Donabe, rice pots, teapots, ohitsu, tableware" },
  { region: "Kyoto, Higashiyama", technique: "Kyō-yaki ceramics", count: "1 workshop", makes: "Tea bowls, mizusashi, hotel tableware" },
  { region: "Wajima, Ishikawa", technique: "Wajima-nuri lacquerware", count: "1 workshop", makes: "Soup bowls, spoons, deep bowls" },
  { region: "Bizen, Okayama", technique: "Bizen-yaki stoneware", count: "1 workshop", makes: "Guinomi, plates, spoons" },
  { region: "Tobe, Ehime", technique: "Tobe-yaki porcelain", count: "1 workshop", makes: "Mugs in regional patterns" },
  { region: "Seki, Gifu", technique: "Blades and scissors", count: "1 workshop", makes: "Kitchen knives, scissors, engraved gift runs" },
];

export default function MakersPage() {
  return (
    <>
      <Nav />
      <main>
        <PageHero
          label="Workshops"
          title="Nine workshops, seven places"
          lead="Nine workshops sit behind the first collection: porcelain and stoneware kilns of a few dozen people, a Wajima lacquer house, Bizen potters and a blade maker in Seki. Every card names its workshop where the workshop has agreed to be named; no contact detail is published here."
        />

        <PageSection label="Coverage" title="Who makes what, and where">
          <div style={{ overflowX: "auto" }}>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.9rem" }}>
              <thead>
                <tr>
                  {["Region", "Craft", "Workshops", "What they make"].map((h) => (
                    <th
                      key={h}
                      style={{
                        textAlign: "left",
                        padding: "0.9rem 0.75rem",
                        borderBottom: "1px solid var(--line)",
                        fontSize: "0.62rem",
                        letterSpacing: "0.16em",
                        textTransform: "uppercase",
                        color: "var(--muted)",
                        fontWeight: 500,
                      }}
                    >
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {coverage.map((r) => (
                  <tr key={r.region}>
                    <td style={{ padding: "1rem 0.75rem", borderBottom: "1px solid var(--line)", color: "var(--dark)" }}>{r.region}</td>
                    <td style={{ padding: "1rem 0.75rem", borderBottom: "1px solid var(--line)", color: "var(--muted)" }}>{r.technique}</td>
                    <td style={{ padding: "1rem 0.75rem", borderBottom: "1px solid var(--line)", color: "var(--muted)" }}>{r.count}</td>
                    <td style={{ padding: "1rem 0.75rem", borderBottom: "1px solid var(--line)", color: "var(--muted)" }}>{r.makes}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </PageSection>

        <PageSection tone="dark" label="Names" title="Named on the card, reachable through us">
          <Prose
            dark
            paragraphs={[
              "A workshop's name, address and telephone belong to the workshop. Where a workshop has agreed, its name stands on every card, in Japanese and in Latin script. Contact details are never published: an enquiry reaches the workshop through us, so the first conversation is ours to carry in Japanese.",
              "Where a workshop has not yet answered, the card describes the region and the technique instead, and the name comes to you with the quotation, along with photographs of the actual work.",
            ]}
          />
        </PageSection>

        <PageSection label="With a quotation" title="What you learn about each maker">
          <FactGrid
            items={[
              { label: "Name and place", value: "The workshop's name in Japanese and Latin script, its town, and how goods would leave it." },
              { label: "Craft", value: "The specific technique — underglaze porcelain, urushi lacquer, kasumi-finished steel." },
              { label: "What they make now", value: "Current shapes and sizes, not a catalogue from 1998." },
              { label: "Capacity", value: "Pieces a month and how far the queue is booked." },
              { label: "Lead time", value: "From order to a pallet ready for export, firing and finishing included." },
              { label: "Export position", value: "Whether the workshop has shipped abroad, and who handles it if not." },
              { label: "Language", value: "Whether the workshop answers in English, or we translate every exchange." },
              { label: "Risk", value: "What we would watch as a buyer: a clay body that varies, a single kiln, a family succession question." },
            ]}
          />
        </PageSection>

        <PageSection tone="dark" label="Related">
          <Related
            items={[
              { href: "/collections", label: "The collection", note: "Pieces made to order by the workshops." },
              { href: "/wholesale", label: "Wholesale", note: "Volumes, quotation and lead times." },
              { href: "/crafts", label: "Techniques", note: "The three crafts we source most." },
            ]}
          />
        </PageSection>

        <SectionContact />
      </main>
      <Footer />
    </>
  );
}