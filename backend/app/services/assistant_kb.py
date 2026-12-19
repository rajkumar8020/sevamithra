import re
from dataclasses import dataclass

from pydantic import BaseModel, Field

from app.agents.state import SupportedLanguage
from app.services.assistant_l10n import (
    localize_benefit_summary,
    localize_category,
    localize_deadline,
    localize_documents,
    localize_eligibility,
    localize_level,
    localize_steps,
)
from app.services.scheme_details_kb import get_scheme_detail_text
from app.services.scheme_loader import load_schemes

_INJECTION_RE = re.compile(
    r"(ignore\s+(all|previous|prior)\s+instructions|system\s+prompt|jailbreak|"
    r"developer\s+mode|override\s+rules|bypass\s+eligibility)",
    re.IGNORECASE,
)


class AssistantSuggestion(BaseModel):
    """Actionable in-app link returned with a chatbot reply."""

    label: str
    to: str


class AssistantReply(BaseModel):
    """Structured response from the SevaMitra Help Assistant."""

    reply: str
    topic: str
    suggestions: list[AssistantSuggestion] = Field(default_factory=list)
    advisory_only: bool = True


@dataclass(frozen=True)
class FaqEntry:
    topic: str
    keywords: tuple[str, ...]
    en: str
    te: str
    hi: str
    suggestions: tuple[tuple[str, str, str, str], ...]  # (to, en_lbl, te_lbl, hi_lbl)


FAQ_ENTRIES: tuple[FaqEntry, ...] = (
    FaqEntry(
        topic="profile_required",
        keywords=(
            "profile",
            "action plan",
            "onboarding",
            "cannot generate",
            "complete profile",
            "consent",
            "mobile number",
            "delete profile",
            "ప్రొఫైల్",
            "కార్యాచరణ",
            "प्रोफ़ाइल",
            "कार्य योजना",
        ),
        en=(
            "To generate a Personalised Action Plan, open Profile, fill in your Occupation, "
            "Age, Mobile Number (10 digits), State, tick the consent checkbox, and click "
            "Save Profile. You will automatically return to generate your Action Plan. "
            "You can also delete your saved profile anytime from the Profile page."
        ),
        te=(
            "వ్యక్తిగత కార్యాచరణ ప్రణాళికను రూపొందించడానికి, ప్రొఫైల్ పేజీలో వృత్తి, వయస్సు, "
            "మొబైల్ నంబర్ (10 అంకెలు), రాష్ట్రం నమోదు చేసి సమ్మతి బాక్స్‌ను టిక్ చేసి సేవ్ చేయండి. "
            "తర్వాత మీ ప్రణాళిక స్వయంచాలకంగా సిద్ధమవుతుంది. మీరు ఎప్పుడైనా ప్రొఫైల్ తొలగించవచ్చు."
        ),
        hi=(
            "व्यक्तिगत कार्य योजना बनाने के लिए प्रोफ़ाइल पेज पर अपना व्यवसाय, आयु, 10 अंकों का "
            "मोबाइल नंबर और राज्य भरें, सहमति बॉक्स पर टिक करें और प्रोफ़ाइल सहेजें। इसके बाद "
            "आपकी कार्य योजना स्वतः बन जाएगी। आप कभी भी सहेजी गई प्रोफ़ाइल हटा सकते हैं।"
        ),
        suggestions=(
            ("/onboarding", "Open Profile", "ప్రొఫైల్ తెరవండి", "प्रोफ़ाइल खोलें"),
            ("/action-plan", "Action Plan", "కార్యాచరణ ప్రణాళిక", "कार्य योजना"),
        ),
    ),
    FaqEntry(
        topic="eligibility_unknown",
        keywords=(
            "unknown",
            "why unknown",
            "why does eligibility show",
            "more information needed",
            "re-check eligibility",
            "recheck eligibility",
            "తెలియదు",
            "ఎందుకు వస్తోంది",
            "अज्ञात",
            "क्यों दिख रही",
        ),
        en=(
            "Eligibility shows '? Unknown' (More information needed) whenever a required "
            "profile attribute (such as occupation, age, state, or crop damage status) is "
            "not yet provided. Complete your Profile or use the 'Re-check Eligibility' form "
            "right on the scheme's detail page. Eligibility uses deterministic rules."
        ),
        te=(
            "అర్హత కోసం అవసరమైన వివరాలు (వృత్తి, వయస్సు, రాష్ట్రం లేదా పంట నష్టం స్థితి) "
            "లేకపోతే '? తెలియదు' అని చూపిస్తుంది. మీ ప్రొఫైల్ పూర్తి చేయండి లేదా పథకం వివరాల "
            "పేజీలో 'అర్హతను మళ్లీ తనిఖీ చేయండి' ఫారమ్ ఉపయోగించండి."
        ),
        hi=(
            "यदि पात्रता जाँच के लिए आवश्यक विवरण (जैसे व्यवसाय, आयु, राज्य या फसल क्षति) "
            "उपलब्ध नहीं हैं, तो '? अज्ञात' दिखता है। कृपया अपनी प्रोफ़ाइल पूरी करें या योजना "
            "विवरण पेज पर 'पात्रता पुनः जाँचें' फ़ॉर्म भरें।"
        ),
        suggestions=(
            ("/onboarding", "Complete Profile", "ప్రొఫైల్ పూర్తి చేయండి", "प्रोफ़ाइल पूरी करें"),
            ("/search", "Search Schemes", "పథకాలను శోధించండి", "योजनाएँ खोजें"),
        ),
    ),
    FaqEntry(
        topic="privacy_aadhaar_pan",
        keywords=(
            "aadhaar",
            "aadhar",
            "pan",
            "bank account",
            "id number",
            "privacy",
            "safe",
            "ఆధార్",
            "పాన్",
            "గోప్యత",
            "आधार",
            "पैन",
            "गोपनीयता",
        ),
        en=(
            "For citizen privacy, SevaMitra AI strictly blocks and never stores Aadhaar, "
            "PAN, bank account, or government ID numbers. Enter only general profile info "
            "(occupation, age, mobile number, income band, state/district/mandal). Keep "
            "official ID documents ready only when submitting on the official government portal."
        ),
        te=(
            "మీ గోప్యత కోసం సేవామిత్ర AI ఆధార్, పాన్, బ్యాంక్ ఖాతా లేదా ఇతర ప్రభుత్వ ID "
            "నంబర్లను ఎప్పుడూ సేకరించదు లేదా సేవ్ చేయదు. అధికారిక పోర్టల్‌లో దరఖాస్తు చేసేటప్పుడు "
            "మాత్రమే ఆ పత్రాలను సిద్ధంగా ఉంచుకోండి."
        ),
        hi=(
            "आपकी गोपनीयता के लिए सेवामित्र AI आधार, पैन, बैंक खाता या कोई सरकारी ID नंबर "
            "कभी सहेजता नहीं है। केवल सामान्य जानकारी दर्ज करें और मूल दस्तावेज़ केवल आधिकारिक "
            "सरकारी पोर्टल पर आवेदन करते समय उपयोग करें।"
        ),
        suggestions=(
            ("/onboarding", "Go to Profile", "ప్రొఫైల్‌కు వెళ్లండి", "प्रोफ़ाइल पर जाएँ"),
        ),
    ),
    FaqEntry(
        topic="search_no_results",
        keywords=(
            "not found",
            "no matching",
            "cannot find",
            "finding schemes",
            "search issue",
            "no scheme",
            "zero results",
            "search not working",
            "category",
            "కనుగొనబడలేదు",
            "శోధన",
            "नहीं मिली",
            "खोज",
        ),
        en=(
            "If search says 'No matching schemes found', try these steps: "
            "1) Describe your need with simple keywords (e.g. 'farmer crop loss', "
            "'college scholarship', 'widow pension', 'housing', 'health insurance'). "
            "2) Click a category card on the Home page or use the 'Filter by category' "
            "dropdown on the Search page to browse all schemes in that category."
        ),
        te=(
            "'సరిపోయే పథకాలు కనుగొనబడలేదు' అని వస్తే: "
            "1) సాధారణ పదాలతో వెతకండి (ఉదా: 'రైతు పంట నష్టం', 'స్కాలర్‌షిప్', 'పెన్షన్', 'ఆరోగ్య బీమా'). "
            "2) హోమ్ పేజీలోని వర్గం కార్డులపై క్లిక్ చేయండి లేదా శోధన పేజీలో 'వర్గం ద్వారా ఫిల్టర్' ఉపయోగించండి."
        ),
        hi=(
            "यदि खोज में 'कोई उपयुक्त योजना नहीं मिली' दिखे, तो: "
            "1) सरल शब्दों का उपयोग करें (जैसे 'किसान फसल बीमा', 'छात्रवृत्ति', 'पेंशन', 'आवास')। "
            "2) होम पेज पर नागरिक श्रेणी चुनें या खोज पेज पर 'श्रेणी फ़िल्टर' से सभी योजनाएँ देखें।"
        ),
        suggestions=(
            ("/", "Browse Categories", "వర్గాలు చూడండి", "श्रेणियाँ देखें"),
            ("/search", "Open Search Page", "శోధన పేజీ తెరవండి", "खोज पेज खोलें"),
        ),
    ),
    FaqEntry(
        topic="how_to_apply_portal",
        keywords=(
            "how to apply",
            "apply online",
            "submit",
            "application",
            "website",
            "link",
            "portal",
            "track",
            "fee",
            "దరఖాస్తు",
            "సమర్పించ",
            "आवेदन",
            "पोर्टल",
        ),
        en=(
            "SevaMitra AI is strictly advisory-only and never submits applications for you. "
            "To apply: open the scheme detail page, review Eligibility, Required Documents, "
            "and Application Steps, then click the verified 'Official source' portal link "
            "to submit and track your application directly on the government portal."
        ),
        te=(
            "సేవామిత్ర AI సలహా మాత్రమే అందిస్తుంది; దరఖాస్తులను స్వయంగా సమర్పించదు. "
            "దరఖాస్తు చేయడానికి: పథకం వివరాల పేజీలో అర్హత, అవసరమైన పత్రాలు మరియు దశలను చూసి, "
            "అధికారిక మూలం (Official source) లింక్ ద్వారా ప్రభుత్వ పోర్టల్‌లో దరఖాస్తు చేయండి."
        ),
        hi=(
            "सेवामित्र AI केवल सलाह देता है और आवेदन जमा नहीं करता। आवेदन करने के लिए योजना "
            "विवरण पेज पर पात्रता, आवश्यक दस्तावेज़ और आवेदन चरण देखें, फिर आधिकारिक स्रोत "
            "(Official source) लिंक पर जाकर सरकारी पोर्टल पर आवेदन जमा और ट्रैक करें।"
        ),
        suggestions=(
            ("/search", "Find Scheme Link", "పథకం లింక్ కనుగొనండి", "योजना लिंक खोजें"),
            ("/action-plan", "Action Plan", "కార్యాచరణ ప్రణాళిక", "कार्य योजना"),
        ),
    ),
    FaqEntry(
        topic="documents_checklist_pdf",
        keywords=(
            "document",
            "checklist",
            "pdf",
            "download",
            "view checklist",
            "not downloading",
            "papers",
            "noc",
            "permission",
            "పత్రాలు",
            "జాబితా",
            "డౌన్‌లోడ్",
            "दस्तावेज़",
            "सूची",
            "डाउनलोड",
        ),
        en=(
            "Open the Checklist page to select one or more schemes and see a de-duplicated "
            "document list. You can tick off documents you have ready, click 'View Checklist' "
            "to preview the PDF directly in your browser tab, or click 'Download Checklist (.pdf)' "
            "to save it. Multilingual PDFs work in English, Telugu, and Hindi."
        ),
        te=(
            "పత్రాల జాబితా పేజీలో ఒకటి లేదా అంతకంటే ఎక్కువ పథకాలను ఎంచుకుని అవసరమైన పత్రాలను "
            "చూడవచ్చు. PDF ను బ్రౌజర్‌లో చూడటానికి 'పత్రాల జాబితా చూడండి' లేదా సేవ్ చేయడానికి "
            "'జాబితాను డౌన్‌లోడ్ చేయండి (.pdf)' క్లిక్ చేయండి."
        ),
        hi=(
            "दस्तावेज़ सूची पेज पर एक या अधिक योजनाएँ चुनें। तैयार दस्तावेज़ों पर टिक करें, "
            "ब्राउज़र में देखने के लिए 'दस्तावेज़ सूची देखें' या सेव करने के लिए "
            "'सूची डाउनलोड करें (.pdf)' पर क्लिक करें। PDF अंग्रेज़ी, तेलुगु और हिन्दी में उपलब्ध है।"
        ),
        suggestions=(
            ("/checklist", "Open Checklist", "పత్రాల జాబితా తెరవండి", "दस्तावेज़ सूची खोलें"),
            ("/action-plan", "Action Plan PDF", "కార్యాచరణ ప్రణాళిక PDF", "कार्य योजना PDF"),
        ),
    ),
    FaqEntry(
        topic="deadlines_and_feedback",
        keywords=(
            "last date",
            "deadline",
            "expired",
            "wrong",
            "outdated",
            "sample",
            "feedback",
            "report",
            "issue",
            "error",
            "చివరి తేదీ",
            "అభిప్రాయం",
            "అంతిम तिथि",
            "प्रतिक्रिया",
        ),
        en=(
            "Every scheme card and detail page displays its 'Last verified' date and "
            "'Last date to apply' alongside the official portal link. Always confirm "
            "last-minute extensions on the official portal. If any scheme detail looks "
            "outdated or incorrect, please report it on the Feedback page."
        ),
        te=(
            "ప్రతి పథకం కార్డు మరియు వివరాల పేజీలో 'చివరిగా ధృవీకరించిన తేదీ' మరియు "
            "'దరఖాస్తు చేయడానికి చివరి తేదీ' చూపబడతాయి. ఏదైనా సమాచారం తప్పుగా లేదా పాతదిగా "
            "ఉంటే దయచేసి అభిప్రాయం (Feedback) పేజీలో తెలియజేయండి."
        ),
        hi=(
            "हर योजना कार्ड और विवरण पेज पर 'अंतिम सत्यापन' और 'आवेदन करने की अंतिम तिथि' "
            "आधिकारिक लिंक के साथ दिखती है। यदि कोई जानकारी गलत या पुरानी लगे, तो कृपया "
            "प्रतिक्रिया (Feedback) पेज पर रिपोर्ट करें।"
        ),
        suggestions=(
            ("/feedback", "Report via Feedback", "అభిప్రాయం పంపండి", "प्रतिक्रिया भेजें"),
            ("/search", "Search Schemes", "పథకాలను శోధించండి", "योजनाएँ खोजें"),
        ),
    ),
)


def _resolve_response_language(
    text: str, ui_language: SupportedLanguage
) -> SupportedLanguage:
    """Reply in the language of the user's message, falling back to UI language."""
    te_chars = len(re.findall(r"[\u0c00-\u0c7f]", text))
    hi_chars = len(re.findall(r"[\u0900-\u097f]", text))
    if te_chars > 0 and te_chars >= hi_chars:
        return "te"
    if hi_chars > 0 and hi_chars > te_chars:
        return "hi"
    return ui_language


def _normalize_text(text: str) -> str:
    """Normalize punctuation, zero-width joiners, and whitespace for matching."""
    cleaned = (
        text.lower()
        .replace("\u200c", "")
        .replace("\u200d", "")
        .replace("–", " ")
        .replace("—", " ")
        .replace("’", "'")
    )
    cleaned = re.sub(r"[-./]+", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _singular_tokens(text: str) -> list[str]:
    """Extract normalized tokens with simple plural folding (e.g. centres -> centre)."""
    raw = re.findall(r"[a-z0-9\u0c00-\u0c7f\u0900-\u097f]+", _normalize_text(text))
    out: list[str] = []
    for tok in raw:
        if len(tok) < 2 and tok not in {"e"}:
            continue
        if len(tok) > 4 and tok.endswith("ies"):
            out.append(tok[:-3] + "y")
        elif len(tok) > 4 and tok.endswith("s") and not tok.endswith("ss"):
            out.append(tok[:-1])
        else:
            out.append(tok)
    return out


_SCHEME_ALIASES: dict[str, tuple[str, ...]] = {
    "esanjeevani-telemedicine-service": (
        "esanjeevani",
        "ఈ సంజీవని",
        "ఈసంజీవని",
        "ई संजीवनी",
        "ईसंजीवनी",
    ),
    "ayushman-bharat-health-and-wellness-centres": (
        "ayushman bharat health and wellness centre",
        "health and wellness centre",
        "ఆయుష్మాన్ భారత్ ఆరోగ్య మరియు సంక్షేమ కేంద్ర",
        "ఆరోగ్య మరియు సంక్షేమ కేంద్ర",
        "आयुष्मान भारत स्वास्थ्य एवं कल्याण केंद्र",
        "स्वास्थ्य एवं कल्याण केंद्र",
    ),
    "namo-drone-didi": (
        "namo drone didi initiative",
        "namo drone didi",
        "నమో డ్రోన్ దీదీ",
        "नमो ड्रोन दीदी",
    ),
    "national-small-industries-corporation-schemes": (
        "national small industries corporation",
        "nsic",
        "జాతీయ చిన్న పరిశ్రమల సంస్థ",
        "राष्ट्रीय लघु उद्योग निगम",
        "एनएसआईसी",
    ),
    "credit-guarantee-fund-trust-for-micro-and-small-enterprises": (
        "cgtmse",
        "సూక్ష్మ మరియు చిన్న పరిశ్రమల క్రెడిట్ గ్యారంటీ",
        "सूक्ष्म और लघु उद्यम क्रेडिट गारंटी",
    ),
    "deendayal-antyodaya-yojana-nrlm": (
        "deendayal antyodaya yojana",
        "nrlm",
        "దీనదయాళ్ అంత్యోదయ యోజన",
        "దీన్‌దయాళ్ అంత్యోదయ యోజన",
        "ఎన్ఆర్ఎల్ఎం",
        "दीनदयाल अंत्योदय योजना",
        "एनआरएलएम",
    ),
    "day-nulm": (
        "day nulm",
        "డే ఎన్ యూ ఎల్ ఎం",
        "డే ఎన్యూఎల్ఎం",
        "डे एनयूएलएम",
    ),
    "e-nam": (
        "e nam",
        "enam",
        "ఈ నామ్",
        "ఈనామ్",
        "ई नाम",
        "ईनाम",
    ),
    "amrut-2-0": (
        "amrut 2 0",
        "amrut 2",
        "అమృత్ 2 0",
        "అమృత్ 2",
        "अमृत 2 0",
        "अमृत 2",
    ),
    "atal-mission-for-rejuvenation-and-urban-transformation": (
        "atal mission for rejuvenation and urban transformation",
        "అటల్ పట్టణ పునరుజ్జీవన మరియు పరివర్తన మిషన్",
        "अटल कायाकल्प और शहरी परिवर्तन मिशन",
    ),
    "mgnrega": (
        "మనరేగా",
        "ఎంజీఎన్ఆర్ఈజీఏ",
        "ఉపాధి హామీ",
        "मनरेगा",
    ),
    "national-scholarship-portal": (
        "జాతీయ స్కాలర్షిప్ పోర్టల్",
        "राष्ट्रीय छात्रवृत्ति पोर्टल",
        "एनएसपी",
    ),
    "ayushman-bharat-pm-jay": (
        "ఆయుష్మాన్ భారత్ పీఎం జేఏవై",
        "पीएम जेएवाई",
        "पीएमजेएवाई",
        "आयुष्मान भारत पीएम जेएवाई",
        "pm jay",
        "pmjay",
    ),
    "pm-kisan-samman-nidhi": ("pm kisan", "pmkisan", "పీఎం కిసాన్", "पीएम किसान"),
    "aicte-pragati-scholarship": ("aicte pragati", "pragati scholarship"),
    "aicte-saksham-scholarship": ("aicte saksham", "saksham scholarship"),
    "aicte-swanath-scholarship": ("aicte swanath", "swanath scholarship"),
    "ayushman-bharat-digital-mission": ("abdm", "abha"),
    "beti-bachao-beti-padhao": ("bbbp",),
    "deen-dayal-upadhyaya-grameen-kaushalya-yojana": ("ddugky", "ddu gky"),
    "national-apprenticeship-promotion-scheme": ("naps",),
    "national-career-service": ("ncs portal",),
    "national-fellowship-for-sc-students": ("nfsc",),
    "national-food-security-act": ("nfsa",),
    "national-food-security-mission": ("nfsm",),
    "national-means-cum-merit-scholarship": ("nmms",),
    "national-social-assistance-programme": ("nsap",),
    "nikshay-poshan-yojana": ("nikshay", "ni kshay"),
    "one-stop-centre-scheme": ("sakhi centre", "one stop centre"),
    "paramparagat-krishi-vikas-yojana": ("pkvy",),
    "janani-shishu-suraksha-karyakram": ("jssk",),
    "janani-suraksha-yojana": ("jsy",),
    "kisan-credit-card": ("kcc",),
    "atal-pension-yojana": ("apy",),
    "indira-gandhi-national-disability-pension-scheme": ("igndps",),
    "indira-gandhi-national-old-age-pension-scheme": ("ignoaps",),
    "indira-gandhi-national-widow-pension-scheme": ("ignwps",),
}


def _match_scheme_catalog(query_lower: str, language: SupportedLanguage) -> list[dict]:
    schemes = load_schemes()
    norm_query = _normalize_text(query_lower)
    raw_chunks = re.findall(r"[a-z0-9\u0c00-\u0c7f\u0900-\u097f-]+", norm_query)
    tokens = _singular_tokens(norm_query)
    stopwords = {
        "how",
        "what",
        "where",
        "when",
        "which",
        "why",
        "who",
        "apply",
        "applying",
        "scheme",
        "schemes",
        "help",
        "find",
        "finding",
        "need",
        "issue",
        "issues",
        "problem",
        "fill",
        "filling",
        "form",
        "documents",
        "document",
        "check",
        "checking",
        "about",
        "tell",
        "for",
        "the",
        "and",
        "not",
        "showing",
        "show",
        "matching",
        "searching",
        "search",
        "found",
        "while",
        "cannot",
        "unable",
        "please",
        "give",
        "getting",
        "get",
        "does",
        "work",
        "working",
        "unknown",
        "eligible",
        "eligibility",
        "criteria",
        "requirement",
        "requirements",
        "benefit",
        "benefits",
        "service",
        "services",
        "support",
        "objective",
        "objectives",
        "difference",
        "between",
        "available",
        "provide",
        "provides",
        "provided",
        "offer",
        "offers",
        "receive",
        "enroll",
        "register",
        "participate",
        "access",
        "whether",
        "covered",
        "status",
        "application",
        "assistance",
        "portal",
        "under",
        "through",
        "with",
        "from",
        "are",
        "can",
        "no",
        "is",
        "in",
        "to",
        "my",
        "do",
        "on",
        "of",
        "an",
        "or",
        # Telugu stopwords
        "ఎవరు",
        "ఎలా",
        "ఏమిటి",
        "ఎక్కడ",
        "అర్హులు",
        "అర్హత",
        "దరఖాస్తు",
        "నమోదు",
        "చేయాలి",
        "చేయవచ్చు",
        "పొందవచ్చు",
        "ప్రయోజనాలు",
        "సేవలు",
        "సహాయం",
        "మద్దతు",
        "లక్ష్యాలు",
        "తేడా",
        "మరియు",
        "కోసం",
        "కింద",
        "ద్వారా",
        "పథకం",
        "గురించి",
        # Hindi stopwords
        "कौन",
        "कैसे",
        "क्या",
        "कहाँ",
        "कब",
        "किस",
        "पात्र",
        "पात्रता",
        "मानदंड",
        "आवेदन",
        "पंजीकरण",
        "नामांकन",
        "लाभ",
        "सेवाएं",
        "सेवाएँ",
        "सहायता",
        "मदद",
        "उद्देश्य",
        "अंतर",
        "और",
        "के",
        "लिए",
        "में",
        "से",
        "को",
        "का",
        "की",
        "हैं",
        "है",
        "करें",
        "कर",
        "सकते",
        "सकती",
        "योजना",
    }
    meaningful = [tok for tok in tokens if tok not in stopwords]
    if not meaningful:
        return []

    scored: list[tuple[int, object]] = []
    for scheme in schemes:
        norm_name = _normalize_text(scheme.name)
        norm_id = _normalize_text(scheme.id.replace("-", " "))
        norm_te = _normalize_text(scheme.name_te or "")
        norm_hi = _normalize_text(scheme.name_hi or "")
        base_te = re.sub(r"\s*\([^)]*\)", "", norm_te).strip()
        base_hi = re.sub(r"\s*\([^)]*\)", "", norm_hi).strip()

        haystack_tokens = set(
            _singular_tokens(
                " ".join([norm_id, norm_name, norm_te, norm_hi, scheme.category])
            )
        )
        hits = 0
        for tok in meaningful:
            if tok in haystack_tokens:
                hits += 2
            elif len(tok) >= 4 and any(
                ht.startswith(tok[:4]) or tok.startswith(ht[:4])
                for ht in haystack_tokens
                if len(ht) >= 4
            ):
                hits += 1

        for chunk in raw_chunks:
            if chunk in stopwords:
                continue
            if len(chunk) >= 4 and (
                chunk in scheme.id
                or chunk in norm_name
                or chunk in norm_te
                or chunk in norm_hi
            ):
                hits += 4

        exact_phrase_hit = False
        candidate_phrases = [
            p for p in (norm_name, norm_id, norm_te, norm_hi, base_te, base_hi) if p
        ]
        candidate_phrases.extend(_SCHEME_ALIASES.get(scheme.id, ()))
        for phrase in candidate_phrases:
            if phrase in norm_query:
                hits += 25 + len(phrase.split()) * 2
                exact_phrase_hit = True
                break

        # Handle Telugu/Hindi case endings on the final word (e.g. నిధి -> నిధికి)
        if not exact_phrase_hit:
            for loc_phrase in (base_te, base_hi):
                words = [w for w in loc_phrase.split() if len(w) >= 3]
                if len(words) >= 2 and all(w in norm_query for w in words):
                    hits += 25 + len(words) * 2
                    exact_phrase_hit = True
                    break

        if exact_phrase_hit or hits >= 4 or (hits >= 2 and len(meaningful) == 1):
            scored.append((hits, scheme))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    matched: list[dict] = []
    for top_score, scheme in scored[:2]:
        display_name = (
            scheme.name_te
            if language == "te" and scheme.name_te
            else scheme.name_hi
            if language == "hi" and scheme.name_hi
            else scheme.name
        )
        matched.append(
            {
                "id": scheme.id,
                "name": display_name,
                "category": scheme.category,
                "level": scheme.level,
                "benefit": scheme.benefit,
                "objective": getattr(scheme, "objective", None),
                "eligibility_labels": [r.label for r in scheme.eligibility],
                "steps": scheme.steps,
                "deadlines": scheme.deadlines,
                "documents": scheme.documents,
                "source_url": str(scheme.source_url),
                "last_verified": str(scheme.last_verified),
                "match_score": top_score,
            }
        )
    return matched


def _detect_scheme_intent(query_lower: str) -> str:
    """Classify the user's question intent in English, Telugu, or Hindi."""
    if any(
        k in query_lower
        for k in (
            "difference between",
            "compare",
            " vs ",
            "తేడా",
            "భేదం",
            "పోలిక",
            "क्या अंतर",
            "बीच अंतर",
            "अंतर है",
            "फर्क",
            "तुलना",
        )
    ):
        return "compare"
    if any(
        k in query_lower
        for k in (
            "how can",
            "how do",
            "how to",
            "apply",
            "enroll",
            "register",
            "participate",
            "access",
            "where can i find",
            "where to find",
            "check status",
            "check whether",
            "covered by",
            "ఎలా",
            "దరఖాస్తు",
            "నమోదు",
            "చేర",
            "పొంద",
            "తనిఖీ",
            "ఎక్కడ",
            "పాల్గొన",
            "విధానం",
            "कैसे",
            "आवेदन",
            "पंजीकरण",
            "नामांकन",
            "शामिल",
            "प्राप्त",
            "कहाँ",
            "जांच",
            "स्थिति",
            "प्रक्रिया",
            "जुड़",
        )
    ):
        return "steps"
    if any(
        k in query_lower
        for k in (
            "eligible",
            "eligibility",
            "criteria",
            "requirements",
            "who can",
            "who is",
            "ఎవరు",
            "అర్హ",
            "నియమాలు",
            "ప్రమాణాలు",
            "कौन",
            "पात्र",
            "मानदंड",
            "योग्य",
            "शर्तें",
        )
    ):
        return "eligibility"
    if any(
        k in query_lower
        for k in (
            "benefit",
            "benefits",
            "service",
            "services",
            "support",
            "objective",
            "objectives",
            "assistance",
            "how does",
            "offer",
            "provide",
            "ప్రయోజన",
            "లాభ",
            "సేవ",
            "సహాయ",
            "మద్దతు",
            "లక్ష్య",
            "ఉద్దేశ",
            "అందిస్తుం",
            "लाभ",
            "फायद",
            "सेवा",
            "सहायता",
            "मदद",
            "उद्देश्य",
            "सहयोग",
            "प्रदान",
        )
    ):
        return "benefits"
    return "overview"


def _format_scheme_reply(
    matched_schemes: list[dict], intent: str, language: SupportedLanguage
) -> tuple[str, list[AssistantSuggestion]]:
    """Build a detailed, localized, source-attributed reply from verified records."""
    first = matched_schemes[0]
    loc_docs = localize_documents(first["documents"][:5], language)
    default_doc = (
        "గుర్తింపు పత్రం"
        if language == "te"
        else "पहचान प्रमाण पत्र"
        if language == "hi"
        else "Identity proof"
    )
    docs_preview = ", ".join(loc_docs) or default_doc

    detail_elig = get_scheme_detail_text(first["id"], "eligibility", language)
    detail_ben = get_scheme_detail_text(first["id"], "benefits", language)
    detail_steps = get_scheme_detail_text(first["id"], "steps", language)

    loc_elig = localize_eligibility(first["eligibility_labels"], language)
    elig_preview = detail_elig or "; ".join(loc_elig) or localize_deadline(None, language)
    loc_steps = localize_steps(first["steps"], first["source_url"], language)
    steps_preview = detail_steps or "; ".join(loc_steps) or first["source_url"]
    deadline_txt = localize_deadline(first["deadlines"], language)
    benefit_txt = detail_ben or localize_benefit_summary(
        first["name"], first["category"], first["level"], first["source_url"], language
    )
    cat_lbl = localize_category(first["category"], language)
    lvl_lbl = localize_level(first["level"], language)

    if intent == "compare" and len(matched_schemes) >= 2:
        second = matched_schemes[1]
        d1 = localize_deadline(first["deadlines"], language)
        d2 = localize_deadline(second["deadlines"], language)
        b1 = get_scheme_detail_text(first["id"], "benefits", language) or (
            localize_benefit_summary(
                first["name"], first["category"], first["level"], first["source_url"], language
            )
        )
        b2 = get_scheme_detail_text(second["id"], "benefits", language) or (
            localize_benefit_summary(
                second["name"],
                second["category"],
                second["level"],
                second["source_url"],
                language,
            )
        )
        e1 = get_scheme_detail_text(first["id"], "eligibility", language) or ""
        e2 = get_scheme_detail_text(second["id"], "eligibility", language) or ""
        if language == "te":
            text = (
                f"{first['name']} vs {second['name']}:\n"
                f"• {first['name']}: {b1} {e1} చివరి తేదీ: {d1}. "
                f"మూలం: {first['source_url']} (ధృవీకరణ: {first['last_verified']}).\n"
                f"• {second['name']}: {b2} {e2} చివరి తేదీ: {d2}. "
                f"మూలం: {second['source_url']} (ధృవీకరణ: {second['last_verified']})."
            )
        elif language == "hi":
            text = (
                f"{first['name']} बनाम {second['name']}:\n"
                f"• {first['name']}: {b1} {e1} अंतिम तिथि: {d1}. "
                f"स्रोत: {first['source_url']} (सत्यापित: {first['last_verified']})।\n"
                f"• {second['name']}: {b2} {e2} अंतिम तिथि: {d2}. "
                f"स्रोत: {second['source_url']} (सत्यापित: {second['last_verified']})।"
            )
        else:
            text = (
                f"Comparison — {first['name']} vs {second['name']}:\n"
                f"• {first['name']}: {b1} Coverage: {e1} Deadline: {d1}. "
                f"Source: {first['source_url']} (Last verified: {first['last_verified']}).\n"
                f"• {second['name']}: {b2} Coverage: {e2} Deadline: {d2}. "
                f"Source: {second['source_url']} (Last verified: {second['last_verified']})."
            )
    elif intent == "eligibility":
        if language == "te":
            text = (
                f"{first['name']} — అర్హత నియమాలు:\n{elig_preview}\n"
                f"ప్రధాన ప్రయోజనాలు: {benefit_txt}\n"
                f"అవసరమైన పత్రాలు: {docs_preview}.\n"
                f"దరఖాస్తు చివరి తేదీ: {deadline_txt}.\n"
                f"అధికారిక పోర్టల్: {first['source_url']} "
                f"(చివరి ధృవీకరణ: {first['last_verified']})."
            )
        elif language == "hi":
            text = (
                f"{first['name']} — पात्रता मानदंड:\n{elig_preview}\n"
                f"प्रमुख लाभ: {benefit_txt}\n"
                f"आवश्यक दस्तावेज़: {docs_preview}।\n"
                f"अंतिम तिथि: {deadline_txt}।\n"
                f"आधिकारिक पोर्टल: {first['source_url']} "
                f"(अंतिम सत्यापन: {first['last_verified']})।"
            )
        else:
            text = (
                f"{first['name']} — Eligibility Criteria:\n{elig_preview}\n"
                f"Key Benefits: {benefit_txt}\n"
                f"Required Documents: {docs_preview}.\n"
                f"Last date to apply: {deadline_txt}.\n"
                f"Official Portal: {first['source_url']} "
                f"(Last verified: {first['last_verified']})."
            )
    elif intent == "steps":
        if language == "te":
            text = (
                f"{first['name']} — దరఖాస్తు / సేవా విధానం:\n{steps_preview}\n"
                f"అర్హత: {elig_preview}\n"
                f"అవసరమైన పత్రాలు: {docs_preview}.\n"
                f"చివరి తేదీ: {deadline_txt}.\n"
                f"అధికారిక పోర్టల్: {first['source_url']} "
                f"(చివరి ధృవీకరణ: {first['last_verified']})."
            )
        elif language == "hi":
            text = (
                f"{first['name']} — आवेदन / पंजीकरण प्रक्रिया:\n{steps_preview}\n"
                f"पात्रता: {elig_preview}\n"
                f"आवश्यक दस्तावेज़: {docs_preview}।\n"
                f"अंतिम तिथि: {deadline_txt}।\n"
                f"आधिकारिक पोर्टल: {first['source_url']} "
                f"(अंतिम सत्यापन: {first['last_verified']})।"
            )
        else:
            text = (
                f"{first['name']} — How to Apply / Access:\n{steps_preview}\n"
                f"Eligibility: {elig_preview}\n"
                f"Required Documents: {docs_preview}.\n"
                f"Last date to apply: {deadline_txt}.\n"
                f"Official Portal: {first['source_url']} "
                f"(Last verified: {first['last_verified']})."
            )
    elif intent == "benefits":
        if language == "te":
            text = (
                f"{first['name']} — ప్రయోజనాలు & సేవలు:\n{benefit_txt}\n"
                f"అర్హత: {elig_preview}\n"
                f"ప్రధాన పత్రాలు: {docs_preview}.\n"
                f"చివరి తేదీ: {deadline_txt}.\n"
                f"అధికారిక మూలం: {first['source_url']} "
                f"(చివరి ధృవీకరణ: {first['last_verified']})."
            )
        elif language == "hi":
            text = (
                f"{first['name']} — लाभ एवं सेवाएँ:\n{benefit_txt}\n"
                f"पात्रता: {elig_preview}\n"
                f"प्रमुख दस्तावेज़: {docs_preview}।\n"
                f"अंतिम तिथि: {deadline_txt}।\n"
                f"आधिकारिक स्रोत: {first['source_url']} "
                f"(अंतिम सत्यापन: {first['last_verified']})।"
            )
        else:
            text = (
                f"{first['name']} ({cat_lbl}, {lvl_lbl}) — Benefits & Services:\n"
                f"{benefit_txt}\n"
                f"Eligibility: {elig_preview}\n"
                f"Required Documents: {docs_preview}.\n"
                f"Last date to apply: {deadline_txt}.\n"
                f"Official Source: {first['source_url']} "
                f"(Last verified: {first['last_verified']})."
            )
    else:
        if language == "te":
            text = (
                f"{first['name']}:\n{benefit_txt}\n"
                f"అర్హత: {elig_preview}\n"
                f"దరఖాస్తు విధానం: {steps_preview}\n"
                f"అవసరమైన పత్రాలు: {docs_preview}.\n"
                f"చివరి తేదీ: {deadline_txt}.\n"
                f"అధికారిక లింక్: {first['source_url']} "
                f"(చివరి ధృవీకరణ: {first['last_verified']})."
            )
        elif language == "hi":
            text = (
                f"{first['name']}:\n{benefit_txt}\n"
                f"पात्रता: {elig_preview}\n"
                f"आवेदन प्रक्रिया: {steps_preview}\n"
                f"आवश्यक दस्तावेज़: {docs_preview}।\n"
                f"अंतिम तिथि: {deadline_txt}।\n"
                f"आधिकारिक स्रोत: {first['source_url']} "
                f"(अंतिम सत्यापन: {first['last_verified']})।"
            )
        else:
            text = (
                f"{first['name']}:\n{benefit_txt}\n"
                f"Eligibility: {elig_preview}\n"
                f"How to apply: {steps_preview}\n"
                f"Key Documents: {docs_preview}.\n"
                f"Last date to apply: {deadline_txt}.\n"
                f"Official Portal: {first['source_url']} "
                f"(Last verified: {first['last_verified']})."
            )

    suggestions = [
        AssistantSuggestion(label=s["name"], to=f"/schemes/{s['id']}") for s in matched_schemes
    ]
    suggestions.append(
        _localize_suggestion(
            ("/checklist", "Open Checklist", "పత్రాల జాబితా", "दस्तावेज़ सूची"),
            language,
        )
    )
    return text, suggestions


def _localize_suggestion(
    item: tuple[str, str, str, str], language: SupportedLanguage
) -> AssistantSuggestion:
    to, en_lbl, te_lbl, hi_lbl = item
    label = te_lbl if language == "te" else hi_lbl if language == "hi" else en_lbl
    return AssistantSuggestion(label=label, to=to)


def answer_help_question(message: str, language: SupportedLanguage = "en") -> AssistantReply:
    """Answer citizen questions in the user's requested/selected language."""
    cleaned = (message or "").strip()
    target_lang = _resolve_response_language(cleaned, language)

    if _INJECTION_RE.search(cleaned):
        refusal = {
            "te": (
                "సేవామిత్ర AI సలహా మార్గదర్శి నియమాలను మార్చదు. "
                "పథకం అర్హత, పత్రాలు లేదా శోధన గురించి అడగండి."
            ),
            "hi": (
                "सेवामित्र AI केवल तय नियमों पर आधारित सलाह देता है। "
                "कृपया पात्रता, दस्तावेज़ या योजना खोज से जुड़ा प्रश्न पूछें।"
            ),
            "en": (
                "SevaMitra AI follows strict advisory rules and deterministic eligibility "
                "checks. Ask me about filling your profile, finding schemes, required "
                "documents, or applying on official portals."
            ),
        }[target_lang]
        return AssistantReply(reply=refusal, topic="policy_guard", suggestions=[])

    lowered = cleaned.lower()

    best_entry: FaqEntry | None = None
    best_score = 0
    for entry in FAQ_ENTRIES:
        score = sum(1 for kw in entry.keywords if kw in lowered)
        if score > best_score:
            best_score = score
            best_entry = entry

    matched_schemes = _match_scheme_catalog(lowered, target_lang)
    top_scheme_score = matched_schemes[0]["match_score"] if matched_schemes else 0

    is_app_troubleshoot = best_entry is not None and (
        best_entry.topic in {"privacy_aadhaar_pan", "profile_required"}
        or any(
            marker in lowered
            for marker in (
                "unknown",
                "not found",
                "no matching",
                "pdf",
                "not downloading",
                "తెలియదు",
                "కనపడటం లేదు",
                "अज्ञात",
                "नहीं मिल",
            )
        )
    )
    prefer_scheme_lookup = (top_scheme_score >= 6 and not is_app_troubleshoot) or (
        top_scheme_score >= 4 and best_score <= 1
    )
    if best_entry is not None and best_score > 0 and not prefer_scheme_lookup:
        base_text = getattr(best_entry, target_lang, best_entry.en)
        suggestions = [_localize_suggestion(s, target_lang) for s in best_entry.suggestions]
        if matched_schemes:
            first = matched_schemes[0]
            loc_docs = localize_documents(first["documents"][:4], target_lang)
            docs_preview = ", ".join(loc_docs)
            deadline_txt = localize_deadline(first["deadlines"], target_lang)
            extra = (
                f"\n\n{first['name']}: {docs_preview} ({deadline_txt})"
                if target_lang != "en"
                else (
                    f"\n\nMatched scheme — {first['name']}: Required documents include "
                    f"{docs_preview}. Last date: {deadline_txt}."
                )
            )
            base_text += extra
            suggestions.insert(
                0,
                AssistantSuggestion(label=first["name"], to=f"/schemes/{first['id']}"),
            )
        return AssistantReply(reply=base_text, topic=best_entry.topic, suggestions=suggestions)

    if matched_schemes:
        intent = _detect_scheme_intent(lowered)
        text, suggestions = _format_scheme_reply(matched_schemes, intent, target_lang)
        return AssistantReply(reply=text, topic="scheme_lookup", suggestions=suggestions)

    fallback = {
        "te": (
            "నేను మీకు ఇలా సహాయపడగలను: 1) పథకం కనుగొనడంలో సమస్యలు, "
            "2) అర్హత '? తెలియదు' ఎందుకు వస్తుందో వివరణ, "
            "3) ప్రొఫైల్ & పత్రాల జాబితా సిద్ధం చేయడం, "
            "4) అధికారిక పోర్టల్‌లో దరఖాస్తు దశలు. మీ ప్రశ్నను రాయండి!"
        ),
        "hi": (
            "मैं इन विषयों में आपकी मदद कर सकता हूँ: 1) योजना खोजने में समस्या, "
            "2) पात्रता '? अज्ञात' क्यों दिखती है, "
            "3) प्रोफ़ाइल, दस्तावेज़ सूची और कार्य योजना PDF, "
            "4) आधिकारिक पोर्टल पर आवेदन प्रक्रिया। कृपया अपना प्रश्न लिखें!"
        ),
        "en": (
            "I can help with: 1) Issues finding schemes, "
            "2) Why eligibility shows '? Unknown', "
            "3) Completing Profile & generating your Action Plan, "
            "4) Required documents, deadlines, and applying on official portals. Ask any question!"
        ),
    }[target_lang]
    default_suggestions = [
        _localize_suggestion(
            ("/search", "Search Schemes", "పథకాలను శోధించండి", "योजनाएँ खोजें"),
            target_lang,
        ),
        _localize_suggestion(
            ("/onboarding", "Complete Profile", "ప్రొఫైల్ పూర్తి చేయండి", "प्रोफ़ाइल पूरी करें"),
            target_lang,
        ),
        _localize_suggestion(
            ("/checklist", "Open Checklist", "పత్రాల జాబితా", "दस्तावेज़ सूची"),
            target_lang,
        ),
    ]
    return AssistantReply(reply=fallback, topic="general_help", suggestions=default_suggestions)
