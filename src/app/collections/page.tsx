import type { Metadata } from "next";
import Nav from "@/components/Nav";
import Footer from "@/components/Footer";
import PageHero from "@/components/PageHero";
import PageSection, { Prose } from "@/components/PageSection";
import Related from "@/components/Related";
import SectionContact from "@/components/SectionContact";
import CatalogueGrid from "@/components/CatalogueGrid";
import { products } from "@/data/products";
import { getRates } from "@/lib/rates";

export const revalidate = 3600; // курс ЕЦБ обновляется сам, раз в час

const makerCount = new Set(products.map((p) => p.maker)).size;
const placeCount = new Set(products.map((p) => p.region)).size;

export const metadata: Metadata = {
  title: "Catalogue — Japanese Ceramics, Tea Wares, Lacquer and Blades",
  description:
    `${products.length} pieces from ${makerCount} workshops — ceramics, tea wares, lacquerware and blades, priced as the workshops publish them. Wholesale terms quoted per order.`,
  alternates: { canonical: "/collections" },
};

export default async function CollectionsPage() {
  const rates = await getRates();

  return (
    <>
      <Nav />
      <main>
        <PageHero
          label="Catalogue"
          title={`Pieces from ${makerCount} workshops, priced as the workshops price them`}
          lead={`${products.length} pieces from ${makerCount} workshops across ${placeCount} places — donburi, plates, mugs, tea bowls, lacquerware and blades, with the price in yen shown on each card.`}
        />

        <PageSection label="Prices" title="Prices in yen, as the workshops publish them">
          <Prose
            paragraphs={[
              "Most cards show what a customer pays in the workshop's own shop in Japan, consumption tax included. Where a workshop has given us its own trade sheet, the card shows that ex-works price instead, and says so — Seki cutlery is the case here.",
              "Wholesale is a separate conversation: ex-works price, minimum order, packing and lead time are quoted for your design, your volume and your market. Pieces marked “price on request” are made to order at a level the workshop prices per commission rather than per item.",
              "Most of the tableware is made to order rather than pulled from a shelf. Allow four to eight weeks from confirmation to a fired batch, longer for a new mould or a new glaze.",
              "Cards that carry a photograph show a museum piece from the same tradition: it demonstrates the technique, not the exact item. The workshops' own product photography belongs to them, so it reaches you with the first quotation rather than before it — carrying the credit the workshop asks for, such as “(c)SAJITOUKI Co.,Ltd.” where Saji Tōki allows its images in business-to-business material only.",
            ]}
          />
        </PageSection>

        <PageSection label="The collection" title="Filter by what you need" tone="dark">
          <CatalogueGrid products={products} rates={rates} />
        </PageSection>

        <PageSection label="Next step" title="From a page to a purchase order">
          <Prose
            paragraphs={[
              "Choose the pieces you want to see and we come back with the workshop's own answers: whether the design can be made at your volume, what it costs ex-works, and how long from order to a pallet ready for export.",
              "Samples come before a purchase order, always. For ceramics that means a fired piece from the same mould and glaze batch, not a photograph.",
            ]}
          />
          <Related
            items={[
              { href: "/wholesale", label: "Wholesale terms", note: "Volumes, quotation and lead times." },
              { href: "/hospitality", label: "For hospitality", note: "Tableware built for daily service." },
              { href: "/makers", label: "The workshops", note: "Where they work and what they make." },
            ]}
          />
        </PageSection>
      </main>
      <SectionContact />
      <Footer />
    </>
  );
}