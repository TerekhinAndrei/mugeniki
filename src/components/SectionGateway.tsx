import RevealWrapper from "./RevealWrapper";
import SectionLabel from "./SectionLabel";

const items = [
  { label: "Language", text: "Letters, calls and negotiations in Japanese" },
  { label: "Standards", text: "Manufacturing quality and regional specialties" },
  { label: "Networks", text: "The workshops we name, priced and written to" },
  { label: "Longevity", text: "Long-term partnership and relationship management" },
];

export default function SectionGateway() {
  return (
    <section id="gateway" className="py-20 md:py-28 px-6 md:px-16" style={{ background: "var(--black)" }}>
      <div className="max-w-[1200px] mx-auto grid grid-cols-1 md:grid-cols-2 gap-24 items-center">
        <RevealWrapper>
          <SectionLabel light>Local Expertise</SectionLabel>
          <h2
            className="text-white mb-6"
            style={{
              fontFamily: "var(--font-cormorant), Georgia, serif",
              fontSize: "clamp(2rem, 3.5vw, 3rem)",
              fontWeight: 400,
              lineHeight: 1.2,
            }}
          >
            Your Gateway to Japanese Manufacturing
          </h2>
          <p style={{ color: "rgba(255,255,255,.6)", fontSize: "0.95rem", lineHeight: 1.9, marginBottom: "1.25rem" }}>
            Working with Japanese suppliers takes more than translation. It takes the letter in the right
            register, patience with a kiln&apos;s firing schedule, and documents your auditor will accept.
          </p>
          <p style={{ color: "rgba(255,255,255,.6)", fontSize: "0.95rem", lineHeight: 1.9 }}>
            Mugeniki does that work and reports it: the workshop&apos;s own price, the lead time it will hold,
            what it can still make in five years.
          </p>
        </RevealWrapper>

        <RevealWrapper delay={2}>
          <div
            className="grid grid-cols-1 sm:grid-cols-2"
            style={{ gap: "1px", background: "var(--offblack)", border: "1px solid var(--offblack)" }}
          >
            {items.map((item) => (
              <div key={item.label} className="p-6 sm:p-8" style={{ background: "var(--black)" }}>
                <p
                  className="mb-2"
                  style={{ fontSize: "0.62rem", letterSpacing: "0.16em", textTransform: "uppercase", color: "var(--light)" }}
                >
                  {item.label}
                </p>
                <p
                  style={{
                    fontFamily: "var(--font-cormorant), Georgia, serif",
                    fontSize: "1.1rem",
                    fontStyle: "italic",
                    fontWeight: 300,
                    color: "rgba(255,255,255,.75)",
                    lineHeight: 1.5,
                  }}
                >
                  {item.text}
                </p>
              </div>
            ))}
          </div>
        </RevealWrapper>
      </div>
    </section>
  );
}
