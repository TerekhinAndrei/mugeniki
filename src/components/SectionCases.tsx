import RevealWrapper from "./RevealWrapper";
import SectionLabel from "./SectionLabel";

const cards = [
  {
    tag: "The collection",
    title: "Named workshops, not trading houses",
    text: "Eight workshops across six places — Arita, Yokkaichi, Wajima, Bizen, Tobe and Seki — stand behind the first collection. Every card names the workshop that makes the piece, in Japanese and in Latin script.",
  },
  {
    tag: "Prices",
    title: "A price that holds at your volume",
    text: "Where a workshop has given us its terms, the price stands on the card and holds at the quantity you choose, from one piece to a thousand. Where it has not, the card says on request rather than quoting a figure we cannot keep.",
  },
  {
    tag: "Case studies",
    title: "None yet — and we will not invent one",
    text: "The first orders are being built now. When a project runs and the client agrees to be named, it will appear here. Until then we show the workshops, the prices and the documents instead of a story.",
  },
];

export default function SectionCases() {
  return (
    <section id="cases" className="py-20 md:py-28 px-6 md:px-16 bg-white">
      <div className="max-w-[1200px] mx-auto">
        <RevealWrapper>
          <SectionLabel>Where we are today</SectionLabel>
          <h2
            style={{
              fontFamily: "var(--font-cormorant), Georgia, serif",
              fontSize: "clamp(2rem, 3.5vw, 3rem)",
              fontWeight: 400,
              lineHeight: 1.2,
            }}
          >
            The first collection, in the open
          </h2>
        </RevealWrapper>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-12 mt-16">
          {cards.map((c, i) => (
            <RevealWrapper key={c.tag} delay={(i * 2) as 0 | 2 | 4}>
              <div className="border-t border-[var(--rule)] pt-8">
                <p
                  className="mb-4"
                  style={{ fontSize: "0.6rem", letterSpacing: "0.18em", textTransform: "uppercase", color: "var(--mid)" }}
                >
                  {c.tag}
                </p>
                <h3
                  className="mb-4"
                  style={{ fontFamily: "var(--font-cormorant), Georgia, serif", fontSize: "1.3rem", fontWeight: 400 }}
                >
                  {c.title}
                </h3>
                <p style={{ fontSize: "0.9rem", color: "var(--mid)", lineHeight: 1.8 }}>{c.text}</p>
              </div>
            </RevealWrapper>
          ))}
        </div>
      </div>
    </section>
  );
}
