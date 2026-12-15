from pathlib import Path

from fpdf import FPDF

from app.schemas.plan import ActionPlanResponse

FONTS_DIR = Path(__file__).resolve().parents[1] / "assets" / "fonts"

LABELS = {
    "en": {
        "title": "SevaMitra AI - Personalised Citizen Action Plan",
        "advisory": (
            "Advisory Only: SevaMitra AI provides guidance and never submits applications."
        ),
        "schemes": "1. Matching Schemes & Eligibility",
        "documents": "2. Personalised Document Checklist",
        "permissions": "3. Applicable Rules, NOCs & Permissions",
        "steps": "4. Recommended Steps to Apply",
        "status": "Status",
        "source": "Source",
        "verified": "Last verified",
        "sample": "[Sample data]",
        "authority": "Issuing authority",
        "none": "None applicable.",
    },
    "te": {
        "title": "సేవామిత్ర AI - వ్యక్తిగత కార్యాచరణ ప్రణాళిక",
        "advisory": (
            "సలహా మాత్రమే: సేవామిత్ర AI మార్గదర్శనం మాత్రమే అందిస్తుంది; దరఖాస్తులను సమర్పించదు."
        ),
        "schemes": "1. సరిపోయే పథకాలు & అర్హత స్థితి",
        "documents": "2. వ్యక్తిగత పత్రాల జాబితా",
        "permissions": "3. వర్తించే స్థానిక నియమాలు & అనుమతులు",
        "steps": "4. దరఖాస్తు చేయడానికి దశలు",
        "status": "స్థితి",
        "source": "మూలం",
        "verified": "చివరిగా ధృవీకరించిన తేదీ",
        "sample": "[నమూనా డేటా]",
        "authority": "జారీ చేసే అధికారి",
        "none": "ఏవీ లేవు.",
    },
    "hi": {
        "title": "सेवामित्र AI - व्यक्तिगत नागरिक कार्य योजना",
        "advisory": (
            "केवल सलाह: सेवामित्र AI केवल मार्गदर्शन प्रदान करता है; यह आवेदन जमा नहीं करता।"
        ),
        "schemes": "1. उपयुक्त योजनाएँ और पात्रता स्थिति",
        "documents": "2. व्यक्तिगत दस्तावेज़ सूची",
        "permissions": "3. लागू नियम, NOC और अनुमतियाँ",
        "steps": "4. आवेदन करने के चरण",
        "status": "स्थिति",
        "source": "स्रोत",
        "verified": "अंतिम सत्यापन",
        "sample": "[नमूना डेटा]",
        "authority": "जारी करने वाला प्राधिकरण",
        "none": "कोई लागू नहीं।",
    },
}


def _configure_fonts(pdf: FPDF, language: str) -> str:
    """Register Noto fonts and set fallback order for script-safe shaping."""
    pdf.add_font("NotoSans", fname=str(FONTS_DIR / "NotoSans-Regular.ttf"))
    pdf.add_font("NotoTelugu", fname=str(FONTS_DIR / "NotoSansTelugu-Regular.ttf"))
    pdf.add_font("NotoHindi", fname=str(FONTS_DIR / "NotoSansDevanagari-Regular.ttf"))

    if language == "te":
        pdf.set_fallback_fonts(["NotoSans", "NotoHindi"])
        return "NotoTelugu"
    if language == "hi":
        pdf.set_fallback_fonts(["NotoSans", "NotoTelugu"])
        return "NotoHindi"
    pdf.set_fallback_fonts(["NotoTelugu", "NotoHindi"])
    return "NotoSans"


def render_action_plan_pdf(plan: ActionPlanResponse) -> bytes:
    """Render an ActionPlanResponse to UTF-8 shaped PDF bytes using fpdf2 + uharfbuzz."""
    lang = plan.language if plan.language in LABELS else "en"
    text_labels = LABELS[lang]

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_text_shaping(True)
    pdf.add_page()

    primary_font = _configure_fonts(pdf, lang)

    def write_heading(text: str, size: int = 13) -> None:
        pdf.set_font(primary_font, size=size)
        pdf.multi_cell(pdf.epw, 8, text, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)

    def write_body(text: str, size: int = 10) -> None:
        pdf.set_font(primary_font, size=size)
        pdf.multi_cell(pdf.epw, 6, text, new_x="LMARGIN", new_y="NEXT")

    write_heading(text_labels["title"], size=15)
    write_body(text_labels["advisory"], size=10)
    pdf.ln(3)

    write_heading(text_labels["schemes"])
    if not plan.schemes:
        write_body(text_labels["none"])
    for scheme in plan.schemes:
        sample_tag = f" {text_labels['sample']}" if scheme.is_sample else ""
        write_body(f"- {scheme.name}{sample_tag} ({scheme.level})", size=11)
        write_body(
            f"  {text_labels['status']}: {scheme.eligibility.overall_status} | "
            f"{text_labels['verified']}: {scheme.last_verified}"
        )
        write_body(f"  {text_labels['source']}: {scheme.source_url}")
        write_body(f"  {scheme.benefit}")
        pdf.ln(1)

    pdf.ln(2)
    write_heading(text_labels["documents"])
    if not plan.documents:
        write_body(text_labels["none"])
    for idx, doc in enumerate(plan.documents, start=1):
        write_body(f"{idx}. [ ] {doc.document} ({', '.join(doc.required_by)})")
        if doc.note:
            write_body(f"   - {doc.note}")

    pdf.ln(2)
    write_heading(text_labels["permissions"])
    if not plan.permissions:
        write_body(text_labels["none"])
    for perm in plan.permissions:
        sample_tag = f" {text_labels['sample']}" if perm.is_sample else ""
        write_body(f"- {perm.name}{sample_tag} [{perm.status}]")
        write_body(f"  {text_labels['authority']}: {perm.issuing_authority}")
        write_body(
            f"  {text_labels['source']}: {perm.source_url} ({perm.last_verified})"
        )

    pdf.ln(2)
    write_heading(text_labels["steps"])
    if not plan.steps:
        write_body(text_labels["none"])
    for idx, step in enumerate(plan.steps, start=1):
        write_body(f"{idx}. {step}")

    return bytes(pdf.output())
