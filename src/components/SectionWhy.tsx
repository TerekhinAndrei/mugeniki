import RevealWrapper from "./RevealWrapper";
import SectionLabel from "./SectionLabel";

const items = [
  {
    title: "Direct Access",
    desc: "We deal with the workshop itself — the kiln in Arita, the lacquer house in Wajima, the blade maker in Seki. No trading house sits between you and the maker.",
  },
  {
    title: "Working in Japanese",
    desc: "We write, call and negotiate in Japanese, and put every exchange in front of you in your own language, so you decide on the same information we do.",
  },
  {
    title: "Long-Term Relationships",
    desc: "Before a piece goes on your shelf we ask the workshop what it can still make in five years. A collection that cannot be reordered is not a collection.",
  },
  {
    title: "Quality Without Compromise",
    desc: "The workshop's name stands on the card, the price is one we can hold, and the test documents come with the sample where the workshop has them.",
  },
];

export default function SectionWhy() {
  return (
    <section id="why" className="py-20 md:py-28 px-6 md:px-16" style={{ background: "var(--bg)" }}>
      <div className="max-w-[1200px] mx-auto">
        <RevealWrapper>
          <SectionLabel>Our Commitment</SectionLabel>
          <h2
            style={{
              fontFamily: "var(--font-cormorant), Georgia, serif",
              fontSize: "clamp(2rem, 3.5vw, 3rem)",
              fontWeight: 400,
              lineHeight: 1.2,
            }}
          >
            Why Mugeniki
          </h2>
        </RevealWrapper>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-16 mt-16">
          {items.map((item, i) => (
            <RevealWrapper key={item.title} delay={(i % 4) as 0 | 1 | 2 | 3 | 4}>
              <div style={{ paddingBottom: "2.5rem", borderBottom: i < 2 ? "1px solid var(--rule)" : "none" }}>
                <h3
                  className="mb-3"
                  style={{ fontFamily: "var(--font-cormorant), Georgia, serif", fontSize: "1.3rem", fontWeight: 400 }}
                >
                  {item.title}
                </h3>
                <p style={{ fontSize: "0.95rem", color: "var(--dark)", lineHeight: 1.8 }}>{item.desc}</p>
              </div>
            </RevealWrapper>
          ))}
        </div>
      </div>
    </section>
  );
}
