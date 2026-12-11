import type { Metadata } from "next";
import Nav from "@/components/Nav";
import Footer from "@/components/Footer";
import PageHero from "@/components/PageHero";
import PageSection, { Prose, FactGrid, NumberedList, Callout } from "@/components/PageSection";
import Related from "@/components/Related";
import SectionContact from "@/components/SectionContact";

export const metadata: Metadata = {
  title: "Japanese Tableware Wholesale — Ceramics, Lacquerware, Blades",
  description:
    "Wholesale Japanese tableware from named workshops in Arita, Yokkaichi, Wajima, Bizen, Tobe and Seki. Production written down, the papers each workshop holds, and export handled with the maker.",
  alternates: { canonical: "/wholesale" },
};

export default function WholesalePage() {
  return (
    <>
      <Nav />
      <main>
        <PageHero
          label="Wholesale"
          title="Japanese tableware, wholesale, from workshops we can name"
          lead="Ceramics, lacquerware and blades sourced directly from manufacturers in Arita, Yokkaichi, Wajima, Bizen, Tobe and Seki — with production, compliance and export handled with the workshops themselves."
        />

        <PageSection label="The problem" title="Three or four layers between you and the kiln">
          <Prose
            paragraphs={[
              "Most Japanese tableware sold in Europe arrives through trading houses. By the time a plate reaches a hotel in Berlin, nobody in the chain can answer two questions that matter: who made it, and what happens if you need six hundred more of the same in April.",
              "We work the other way. Mugeniki deals with the workshop directly — the kiln in Arita, the lacquer house in Wajima, the blade smith in Seki — and coordinates the parts a small maker cannot do alone: documentation, testing, packing, and the conversation with your buying team.",
              "Not every workshop exports. Most of these have never shipped abroad, and a few prefer not to. You hear which is which before you build a collection on one.",
            ]}
          />
        </PageSection>

        <PageSection
          tone="dark"
          label="What a quotation contains"
          title="Every quote names the workshop"
        >
          <div style={{ color: "rgba(255,255,255,.7)" }}>
            <Prose
              dark
              paragraphs={[
                "Every quotation we send carries the same six points, because they decide whether an order is possible at all.",
              ]}
            />
          </div>
          <FactGrid
            items={[
              { label: "Workshop", value: "Name, city and technique — the maker behind the price, not a trading company." },
              { label: "Capacity", value: "How many pieces a month the workshop can produce, and what is already in its queue." },
              { label: "Price at three volumes", value: "Ex-works price at 300, 600 and 1,000 pieces of one design." },
              { label: "Lead time", value: "From confirmed order to goods ready for export, in weeks, including the firing schedule." },
              { label: "Food contact", value: "Test documentation for EU 1935/2004 and LFGB, and FDA for the United States, where the workshop has it." },
              { label: "Packing and export", value: "Branded box, Japanese paper, palletisation, HS code and the export route we would use." },
            ]}
          />
        </PageSection>

        <PageSection
          tone="dark"
          label="Why buy through us"
          title="What you cannot buy from the workshop directly"
        >
          <Prose
            dark
            paragraphs={[
              "You can find a kiln's name. The work is what stands between the name and a delivered order.",
            ]}
          />
          <FactGrid
            items={[
              { label: "Small runs", value: "A pilot of a few hundred pieces, grouped from several lines so the workshop takes one order — not four separate small ones. Ask us whether it works for the piece you want." },
              { label: "One invoice", value: "One company in Europe, one invoice in euro, one shipping document and one person who answers — not a maker, a forwarder and a bank in three languages." },
              { label: "The Japanese side", value: "Quotations, drawings, packing specs and every change are handled in Japanese with the workshop, on its own paper and its own terms." },
              { label: "The papers", value: "The tariff code, the export route and the test papers the workshop has, assembled for your market before you commit — and a plain answer where a paper does not exist." },
              { label: "The maker's name", value: "Your collection carries the workshop's name where the workshop allows it, from its own firing — not a trading house's stock of unknown origin." },
            ]}
          />
          <Prose
            dark
            paragraphs={[
              "Two limits, said plainly: the importer into the EU is you, not us — we hold no responsible person under GPSR and we do not sell DDP; and we quote a figure only where a workshop has given us one.",
            ]}
          />
        </PageSection>

        <PageSection label="Landed cost" title="How a landed price is built">
          <Prose
            paragraphs={[
              "An ex-works price in Japan is not the price you pay. Between the workshop's door and your warehouse sit five costs. We name them on every quotation and build them on the maker's own carton and terms — no rule of thumb, no padded line.",
            ]}
          />
          <FactGrid
            items={[
              { label: "Ex-works", value: "The workshop's own price per piece, packing materials included." },
              { label: "Freight", value: "Sea freight by volume on the routes we use, about 45 days door to door, quoted from the maker's own carton." },
              { label: "Handling", value: "Origin and destination charges per shipment, spread across the pieces in it." },
              { label: "Packing", value: "Branded box and Japanese paper, quoted per piece; pallets separately." },
              { label: "Risk and money", value: "A breakage allowance on ceramics and a financing line — both shown on the quotation." },
              { label: "Duty", value: "Zero today for ceramics and cutlery entering the EU; we verify the tariff code before the first shipment." },
            ]}
          />
          <Prose
            paragraphs={[
              "The build for your order goes out with the quotation, line by line: the maker's ex-works figure, the freight for your volume, the packing you choose and the duty. We do not publish a worked example with a maker's own trade price in it — that price belongs to the workshop, and it is not ours to put on the internet.",
              "A few of the workshops in the catalogue have given us trade terms. The rest price per design, and we say so on the quotation instead of estimating a number for you.",
            ]}
          />
        </PageSection>

        <PageSection label="Volumes" title="What this is built for">
          <NumberedList
            items={[
              { title: "Pilot: 300–600 pieces", text: "One design, one workshop, enough to test a market and a shelf without committing a season's budget." },
              { title: "Annual: 1,000–3,000 pieces", text: "Repeat production across a small collection, with the same workshop or a pair of workshops on one technique." },
              { title: "Custom: private collections", text: "Your shape, your glaze, your box. Development time depends on the workshop and is quoted before anything starts." },
              { title: "Below 300 pieces", text: "Possible with several of these workshops. Tell us the quantity and the date, and we will say whether it can be done." },
            ]}
          />
          <Callout>
            Below three hundred pieces we work case by case — a private label, a single restaurant or a
            corporate gift run can make sense at that size.
          </Callout>
        </PageSection>

        <PageSection tone="dark" label="Where next">
          <Related
            items={[
              { href: "/crafts/arita-porcelain", label: "Arita porcelain", note: "Blue-and-white, celadon and everyday porcelain from kilns in Saga." },
              { href: "/crafts/yamanaka-lacquer", label: "Yamanaka lacquerware", note: "Turned wood and urushi for bowls, trays and bento." },
              { href: "/crafts/seki-blades", label: "Seki blades", note: "Kitchen knives forged and finished in Gifu." },
              { href: "/hospitality", label: "For hospitality", note: "Tableware and in-room objects for hotels and restaurants." },
              { href: "/engraving", label: "Engraved gifts", note: "Knives with a name on them, made in Seki." },
              { href: "/restoration", label: "Restoration", note: "Repair and re-lacquering by the workshops themselves." },
            ]}
          />
        </PageSection>

        <SectionContact />
      </main>
      <Footer />
    </>
  );
}