"use client";

import { useState } from "react";
import RevealWrapper from "./RevealWrapper";
import SectionLabel from "./SectionLabel";

const interests = [
  { value: "product-sourcing", label: "Product sourcing" },
  { value: "custom-manufacturing", label: "Custom manufacturing" },
  { value: "supplier-search", label: "Japanese supplier search" },
  { value: "market-entry", label: "Market entry support" },
  { value: "partnership", label: "Partnership opportunities" },
];

const compliance = [
  { value: "food-contact", label: "Food contact" },
  { value: "gifting", label: "Corporate gifting" },
  { value: "retail-packaging", label: "Retail packaging" },
  { value: "none-yet", label: "Not sure yet" },
];

const inputStyle: React.CSSProperties = {
  fontFamily: "inherit",
  fontSize: "0.9rem",
  fontWeight: 300,
  padding: "0.85rem 1rem",
  background: "var(--white)",
  border: "1px solid var(--rule)",
  color: "var(--black)",
  outline: "none",
  width: "100%",
  transition: "border-color 0.2s",
};

const labelStyle: React.CSSProperties = {
  fontSize: "0.65rem",
  letterSpacing: "0.16em",
  textTransform: "uppercase",
  color: "var(--mid)",
  marginBottom: "0.5rem",
  display: "block",
};

export default function SectionContact() {
  const [submitted, setSubmitted] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setLoading(true);
    setError(null);

    const form = e.currentTarget;
    const data = new FormData(form);
    const interests = data.getAll("interest") as string[];
    const compliance = data.getAll("compliance") as string[];

    try {
      const res = await fetch("/api/contact", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          company: data.get("company"),
          name: data.get("name"),
          email: data.get("email"),
          industry: data.get("industry"),
          interests,
          quantity: data.get("quantity"),
          market: data.get("market"),
          deadline: data.get("deadline"),
          compliance,
          message: data.get("message"),
          page: typeof window !== "undefined" ? window.location.pathname : "",
          website: data.get("website"),
        }),
      });

      if (!res.ok) {
        const detail = await res.json().catch(() => null);
        throw new Error(detail?.error || "Failed to send");
      }
      setSubmitted(true);
    } catch (err) {
      setError(
        err instanceof Error && err.message && err.message !== "Failed to send"
          ? `${err.message} Or write to info@terekhindt.com.`
          : "Something went wrong. Please try again or email us directly at info@terekhindt.com.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <section id="contact" className="py-20 md:py-28 px-6 md:px-16" style={{ background: "var(--bg)" }}>
      <div className="max-w-[1200px] mx-auto grid grid-cols-1 md:grid-cols-[1fr_1.4fr] gap-28 items-start">
        <RevealWrapper>
          <SectionLabel>Get in Touch</SectionLabel>
          <h2
            className="mb-5"
            style={{
              fontFamily: "var(--font-cormorant), Georgia, serif",
              fontSize: "clamp(2rem, 3.5vw, 3rem)",
              fontWeight: 400,
              lineHeight: 1.2,
            }}
          >
            Become a Mugeniki Partner
          </h2>
          <p className="mb-4" style={{ fontSize: "0.9rem", color: "var(--mid)", lineHeight: 1.8 }}>
            Whether you are looking for Japanese products, manufacturing partners, or unique
            collaborations, we can help.
          </p>
          <p style={{ fontSize: "0.9rem", color: "var(--mid)", lineHeight: 1.8 }}>
            Tell us about your project and we will be in touch within two business days.
          </p>
        </RevealWrapper>

        <RevealWrapper delay={1}>
          <form onSubmit={handleSubmit} className="flex flex-col gap-6">
            <div style={{ position: "absolute", left: "-9999px", width: 1, height: 1, overflow: "hidden" }} aria-hidden="true">
              <label htmlFor="website">Website</label>
              <input id="website" name="website" type="text" tabIndex={-1} autoComplete="off" />
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <div>
                <label style={labelStyle} htmlFor="company">Company Name</label>
                <input id="company" name="company" type="text" placeholder="Your company" required style={inputStyle} />
              </div>
              <div>
                <label style={labelStyle} htmlFor="fname">Your Name</label>
                <input id="fname" name="name" type="text" placeholder="Full name" required style={inputStyle} />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <div>
                <label style={labelStyle} htmlFor="email">Email</label>
                <input id="email" name="email" type="email" placeholder="you@company.com" required style={inputStyle} />
              </div>
              <div>
                <label style={labelStyle} htmlFor="industry">Industry</label>
                <select
                  id="industry"
                  name="industry"
                  required
                  style={{ ...inputStyle, paddingRight: "2.5rem", cursor: "pointer" }}
                  defaultValue=""
                >
                  <option value="" disabled>Select industry</option>
                  <option>Hospitality</option>
                  <option>Retail</option>
                  <option>Design</option>
                  <option>Corporate Services</option>
                  <option>Other</option>
                </select>
              </div>
            </div>

            <div>
              <span style={labelStyle}>What are you looking for?</span>
              <div className="flex flex-col gap-2">
                {interests.map((interest) => (
                  <label key={interest.value} className="flex items-center gap-3 cursor-pointer">
                    <input
                      type="checkbox"
                      name="interest"
                      value={interest.value}
                      style={{ width: 16, height: 16, cursor: "pointer", accentColor: "var(--black)", flexShrink: 0 }}
                    />
                    <span style={{ fontSize: "0.85rem", color: "var(--dark)" }}>{interest.label}</span>
                  </label>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
              <div>
                <label style={labelStyle} htmlFor="quantity">Quantity</label>
                <select
                  id="quantity"
                  name="quantity"
                  style={{ ...inputStyle, paddingRight: "2.5rem", cursor: "pointer" }}
                  defaultValue=""
                >
                  <option value="">Select volume</option>
                  <option>Under 300 pieces</option>
                  <option>300–600 pieces</option>
                  <option>600–1,000 pieces</option>
                  <option>1,000–3,000 pieces</option>
                  <option>Above 3,000 pieces</option>
                  <option>Not decided yet</option>
                </select>
              </div>
              <div>
                <label style={labelStyle} htmlFor="market">Target market</label>
                <select
                  id="market"
                  name="market"
                  style={{ ...inputStyle, paddingRight: "2.5rem", cursor: "pointer" }}
                  defaultValue=""
                >
                  <option value="">Select market</option>
                  <option>EU</option>
                  <option>United Kingdom</option>
                  <option>United States</option>
                  <option>UAE and Gulf</option>
                  <option>Other / multiple</option>
                </select>
              </div>
              <div>
                <label style={labelStyle} htmlFor="deadline">Deadline</label>
                <input id="deadline" name="deadline" type="month" style={inputStyle} />
              </div>
            </div>

            <div>
              <span style={labelStyle}>Compliance needed</span>
              <div className="flex flex-wrap gap-x-6 gap-y-2">
                {compliance.map((item) => (
                  <label key={item.value} className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      name="compliance"
                      value={item.value}
                      style={{ width: 16, height: 16, cursor: "pointer", accentColor: "var(--black)", flexShrink: 0 }}
                    />
                    <span style={{ fontSize: "0.85rem", color: "var(--dark)" }}>{item.label}</span>
                  </label>
                ))}
              </div>
            </div>

            <div>
              <label style={labelStyle} htmlFor="message">Message</label>
              <textarea
                id="message"
                name="message"
                placeholder="Tell us about your project, timeline, and any specific requirements."
                rows={5}
                style={{ ...inputStyle, resize: "vertical", minHeight: 120 }}
              />
            </div>

            <div>
              {submitted ? (
                <p style={{ fontSize: "0.85rem", color: "var(--mid)" }}>
                  Thank you — we will be in touch shortly.
                </p>
              ) : (
                <>
                  <button
                    type="submit"
                    disabled={loading}
                    className="inline-block bg-[var(--black)] text-white no-underline transition-colors hover:bg-[var(--dark)] cursor-pointer disabled:opacity-50"
                    style={{
                      padding: "0.85rem 2.2rem",
                      fontSize: "0.7rem",
                      letterSpacing: "0.16em",
                      textTransform: "uppercase",
                      border: "none",
                    }}
                  >
                    {loading ? "Sending…" : "Submit Inquiry"}
                  </button>
                  {error && (
                    <p style={{ fontSize: "0.82rem", color: "#c0392b", marginTop: "0.75rem" }}>
                      {error}
                    </p>
                  )}
                </>
              )}
            </div>
          </form>
        </RevealWrapper>
      </div>
    </section>
  );
}
