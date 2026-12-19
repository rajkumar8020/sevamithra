from dataclasses import dataclass

from app.agents.state import SupportedLanguage


@dataclass(frozen=True)
class SchemeDetailedEntry:
    """Verified, scheme-specific detailed answers in English, Telugu, and Hindi."""

    eligibility_en: str
    eligibility_te: str
    eligibility_hi: str
    benefits_en: str
    benefits_te: str
    benefits_hi: str
    steps_en: str
    steps_te: str
    steps_hi: str


DETAILED_SCHEME_KB: dict[str, SchemeDetailedEntry] = {
    "agriculture-infrastructure-fund": SchemeDetailedEntry(
        eligibility_en=(
            "Farmers, Farmer Producer Organizations (FPOs), Primary Agricultural Credit "
            "Societies (PACS), Marketing/Multipurpose Cooperative Societies, Self-Help Groups "
            "(SHGs), Joint Liability Groups (JLGs), Agri-entrepreneurs, Start-ups, APMCs, "
            "and Central/State PPP agencies are eligible."
        ),
        eligibility_te=(
            "రైతులు, రైతు ఉత్పత్తిదారుల సంఘాలు (FPOలు), ప్రాథమిక వ్యవసాయ సహకార సంఘాలు "
            "(PACS), మార్కెటింగ్ సహకార సంఘాలు, స్వయం సహాయక సంఘాలు (SHGలు), JLGలు, "
            "అగ్రి-వ్యాపారవేత్తలు, స్టార్టప్‌లు మరియు APMCలు అర్హులు."
        ),
        eligibility_hi=(
            "किसान, किसान उत्पादक संगठन (FPO), प्राथमिक कृषि ऋण समितियाँ (PACS), "
            "विपणन सहकारी समितियाँ, स्वयं सहायता समूह (SHG), JLG, कृषि उद्यमी, स्टार्टअप, "
            "APMC तथा राज्य/केंद्रीय एजेंसियाँ पात्र हैं।"
        ),
        benefits_en=(
            "Mobilizes ₹1 Lakh Crore financing with 3% per annum interest subvention for up "
            "to 7 years on loans up to ₹2 Crore per project, plus CGTMSE credit guarantee "
            "for post-harvest assets (cold storage, warehouses, silos, pack houses) and "
            "community farming assets (CHCs, drones, polyhouses)."
        ),
        benefits_te=(
            "₹1 లక్ష కోట్ల రుణ సదుపాయం కింద ప్రాజెక్టుకు గరిష్టంగా ₹2 కోట్ల రుణంపై 7 ఏళ్ల "
            "వరకు ఏడాదికి 3% వడ్డీ రాయితీ మరియు CGTMSE క్రెడిట్ గ్యారంటీ లభిస్తుంది. కోల్డ్ "
            "స్టోరేజీలు, గిడ్డంగులు, ప్యాక్ హౌస్‌లు, కస్టమ్ హైరింగ్ కేంద్రాలు నిర్మించవచ్చు."
        ),
        benefits_hi=(
            "₹1 लाख करोड़ की वित्त सुविधा के तहत प्रति परियोजना ₹2 करोड़ तक के ऋण पर 7 "
            "वर्ष तक 3% वार्षिक ब्याज अनुदान और CGTMSE क्रेडिट गारंटी मिलती है। इससे कोल्ड "
            "स्टोरेज, गोदाम, पैक हाउस व कस्टम हायरिंग केंद्र बनाए जा सकते हैं।"
        ),
        steps_en=(
            "Register as a beneficiary on https://agriinfra.dac.gov.in/, upload your "
            "Detailed Project Report (DPR) and land/entity records, choose a participating "
            "bank/NBFC/RRB for single-window appraisal, and track sanction online."
        ),
        steps_te=(
            "https://agriinfra.dac.gov.in/ పోర్టల్‌లో నమోదు చేసి, ప్రాజెక్ట్ నివేదిక (DPR) "
            "మరియు భూమి/సంస్థ పత్రాలు అప్‌లోడ్ చేసి భాగస్వామ్య బ్యాంకును ఎంచుకుని "
            "దరఖాస్తు స్థితిని ఆన్‌లైన్‌లో ట్రాక్ చేయండి."
        ),
        steps_hi=(
            "https://agriinfra.dac.gov.in/ पोर्टल पर पंजीकरण करें, विस्तृत परियोजना "
            "रिपोर्ट (DPR) व भूमि दस्तावेज़ अपलोड करें, सहभागी बैंक चुनें और ऑनलाइन "
            "स्वीकृति की स्थिति ट्रैक करें।"
        ),
    ),
    "aicte-pragati-scholarship": SchemeDetailedEntry(
        eligibility_en=(
            "Meritorious girl students admitted to 1st year (or 2nd year lateral entry) of "
            "AICTE-approved regular Degree or Diploma technical courses (maximum two girl "
            "children per family); must hold an Aadhaar-seeded bank account and not draw "
            "another central/state scholarship."
        ),
        eligibility_te=(
            "AICTE ఆమోదిత సాంకేతిక డిగ్రీ లేదా డిప్లొమా కోర్సులలో (మొదటి ఏడాది లేదా లేటరల్ "
            "ఎంట్రీ) చేరిన ప్రతిభావంతులైన బాలికలు (కుటుంబానికి గరిష్టంగా ఇద్దరు) అర్హులు. "
            "ఆధార్-లింక్డ్ బ్యాంకు ఖాతా ఉండాలి; ఇతర స్కాలర్‌షిప్‌లు తీసుకోరాదు."
        ),
        eligibility_hi=(
            "AICTE से मान्यता प्राप्त तकनीकी डिग्री या डिप्लोमा पाठ्यक्रम (प्रथम वर्ष या "
            "लेटरल एंट्री) में प्रवेशित मेधावी छात्राएँ (प्रति परिवार अधिकतम 2) पात्र हैं। "
            "आधार-लिंक्ड बैंक खाता आवश्यक है व अन्य छात्रवृत्ति न ले रही हों।"
        ),
        benefits_en=(
            "₹50,000 per annum lump sum for every year of regular study via Direct Benefit "
            "Transfer (DBT) to cover tuition fees, books, laptop/computer, and software."
        ),
        benefits_te=(
            "ప్రతి విద్యా సంవత్సరానికి ₹50,000 ఏకమొత్తం DBT ద్వారా బ్యాంకు ఖాతాలో జమ "
            "చేయబడుతుంది (ఫీజులు, పుస్తకాలు, ల్యాప్‌టాప్ మరియు సాఫ్ట్‌వేర్ ఖర్చుల కోసం)."
        ),
        benefits_hi=(
            "नियमित अध्ययन के प्रत्येक वर्ष के लिए ₹50,000 प्रति वर्ष DBT द्वारा बैंक खाते "
            "में दिए जाते हैं (कॉलेज शुल्क, पुस्तकें, लैपटॉप आदि के लिए)।"
        ),
        steps_en=(
            "Complete One-Time Registration (OTR) at https://scholarships.gov.in/ (NSP), "
            "select AICTE Pragati Scholarship, upload admission letter, fee receipt, "
            "qualifying marksheet, and bank details, then get college/AICTE verification."
        ),
        steps_te=(
            "https://scholarships.gov.in/ (NSP) లో వన్-టైమ్ రిజిస్ట్రేషన్ (OTR) పూర్తి చేసి "
            "AICTE ప్రగతి స్కాలర్‌షిప్ ఎంచుకోండి; ప్రవేశ లేఖ, మార్కుల జాబితా, బ్యాంకు వివరాలు "
            "అప్‌లోడ్ చేసి కళాశాల ధృవీకరణ పూర్తి చేయండి."
        ),
        steps_hi=(
            "https://scholarships.gov.in/ (NSP) पर वन-टाइम रजिस्ट्रेशन (OTR) करें, AICTE "
            "प्रगति छात्रवृत्ति चुनें, प्रवेश पत्र, अंकतालिका व बैंक पासबुक अपलोड करें और "
            "संस्थान से सत्यापन कराएँ।"
        ),
    ),
    "aicte-saksham-scholarship": SchemeDetailedEntry(
        eligibility_en=(
            "Specially-abled students with at least 40% certified disability admitted to "
            "regular AICTE-approved technical Degree or Diploma courses; must hold an "
            "Aadhaar-seeded savings account and not receive any other scholarship."
        ),
        eligibility_te=(
            "కనీసం 40% దివ్యాంగత్వ ధృవీకరణ కలిగి ఉండి AICTE ఆమోదిత సాంకేతిక డిగ్రీ లేదా "
            "డిప్లొమా చదువుతున్న విద్యార్థులు అర్హులు. ఆధార్-లింక్డ్ ఖాతా తప్పనిసరి."
        ),
        eligibility_hi=(
            "न्यूनतम 40% प्रमाणित दिव्यांगता वाले छात्र जो AICTE-अनुमोदित नियमित तकनीकी "
            "डिग्री या डिप्लोमा में अध्ययनरत हैं, पात्र हैं (अन्य छात्रवृत्ति न ले रहे हों)।"
        ),
        benefits_en=(
            "₹50,000 per annum for every year of study via DBT to support college fees, "
            "books, equipment, and assistive learning expenses."
        ),
        benefits_te=(
            "చదువుకునే ప్రతి సంవత్సరం ₹50,000 చొప్పున ఫీజులు, పుస్తకాలు మరియు సహాయక "
            "పరికరాల కోసం DBT ద్వారా అందించబడుతుంది."
        ),
        benefits_hi=(
            "अध्ययन के प्रत्येक वर्ष के लिए ₹50,000 प्रति वर्ष DBT से कॉलेज शुल्क, पुस्तकों "
            "व सहायक उपकरणों हेतु प्रदान किए जाते हैं।"
        ),
        steps_en=(
            "Register via OTR at https://scholarships.gov.in/, select AICTE Saksham "
            "Scholarship, upload your medical disability certificate (>=40%), institution "
            "admission proof, marksheet, and bank passbook for institute verification."
        ),
        steps_te=(
            "https://scholarships.gov.in/ లో OTR ద్వారా లాగిన్ అయ్యి 40%+ దివ్యాంగత్వ "
            "సర్టిఫికేట్, ప్రవేశ పత్రం మరియు మార్కుల జాబితాను అప్‌లోడ్ చేసి సమర్పించండి."
        ),
        steps_hi=(
            "https://scholarships.gov.in/ पर OTR द्वारा आवेदन करें तथा 40%+ दिव्यांगता "
            "प्रमाण पत्र, प्रवेश प्रमाण व अंकतालिका अपलोड कर संस्थान से सत्यापित कराएँ।"
        ),
    ),
    "aicte-swanath-scholarship": SchemeDetailedEntry(
        eligibility_en=(
            "Orphans, wards whose parent(s) died due to COVID-19, wards of Armed Forces / "
            "Central Paramilitary Forces martyrs (Shaheed), or wards of parents disabled or "
            "critically ill, pursuing AICTE-approved Degree/Diploma courses with annual "
            "family income not exceeding ₹8 Lakh and no concurrent scholarship."
        ),
        eligibility_te=(
            "అనాథలు, కోవిడ్-19 వల్ల తల్లిదండ్రులను కోల్పోయినవారు, అమర సైనికుల పిల్లలు లేదా "
            "తీవ్ర అనారోగ్యం/వైకల్యం ఉన్న తల్లిదండ్రుల పిల్లలు (కుటుంబ వార్షికాదాయం ₹8 లక్షల "
            "లోపు) AICTE డిగ్రీ/డిప్లొమా కోర్సులలో చదువుతుంటే అర్హులు."
        ),
        eligibility_hi=(
            "अनाथ छात्र, कोविड-19 से माता-पिता खो चुके छात्र, शहीद सशस्त्र/अर्धसैनिक बल "
            "कर्मियों के आश्रित या गंभीर रूप से बीमार/दिव्यांग अभिभावकों के बच्चे जिनकी "
            "पारिवारिक वार्षिक आय ₹8 लाख से अधिक न हो, AICTE कोर्स हेतु पात्र हैं।"
        ),
        benefits_en=(
            "₹50,000 per annum lump sum for every year of regular Degree/Diploma study via "
            "Direct Benefit Transfer (DBT)."
        ),
        benefits_te=(
            "డిగ్రీ/డిప్లొమా కోర్సు పూర్తి అయ్యే వరకు ప్రతి ఏటా ₹50,000 DBT ద్వారా నేరుగా "
            "విద్యార్థి ఖాతాలో జమ చేయబడుతుంది."
        ),
        benefits_hi=(
            "नियमित डिग्री/डिप्लोमा पाठ्यक्रम के प्रत्येक वर्ष के लिए ₹50,000 प्रति वर्ष "
            "DBT के माध्यम से दिए जाते हैं।"
        ),
        steps_en=(
            "Apply via OTR on https://scholarships.gov.in/ with income certificate, "
            "AICTE admission proof, marksheet, and supporting orphan/COVID/martyr record "
            "(also check notifications at https://www.aicte-india.org/)."
        ),
        steps_te=(
            "https://scholarships.gov.in/ లో ఆదాయ ధృవీకరణ, కోర్సు ప్రవేశ పత్రం మరియు "
            "అర్హత ధృవీకరణ పత్రాలతో దరఖాస్తు చేయండి (సమాచారం: https://www.aicte-india.org/)."
        ),
        steps_hi=(
            "https://scholarships.gov.in/ पर आय प्रमाण पत्र, प्रवेश पत्र व पात्रता प्रमाण "
            "(मृत्यु/अनाथ/शहीद प्रमाण) अपलोड कर आवेदन करें (https://www.aicte-india.org/)।"
        ),
    ),
    "amrut-2-0": SchemeDetailedEntry(
        eligibility_en=(
            "Covers all ~4,800+ statutory towns and Urban Local Bodies (ULBs) across India, "
            "delivering household piped water connections and urban water-security services "
            "to urban residents."
        ),
        eligibility_te=(
            "దేశవ్యాప్తంగా ఉన్న అన్ని ~4,800+ చట్టబద్ధ పట్టణాలు మరియు పట్టణ స్థానిక సంస్థల "
            "(ULBలు) పరిధిలోని నివాసితులందరికీ ఈ పథకం వర్తిస్తుంది."
        ),
        eligibility_hi=(
            "देश भर के सभी लगभग 4,800+ वैधानिक कस्बों व शहरी स्थानीय निकायों (ULB) के "
            "शहरी निवासी इस योजना की सेवाओं के लिए आच्छादित हैं।"
        ),
        benefits_en=(
            "Provides universal household tap water connections, 'Drink from Tap' safe "
            "water, rejuvenation of urban lakes/wetlands/parks, and circular water economy "
            "(recycling treated wastewater for >=20% urban and >=40% industrial demand) "
            "under a ₹2.77–2.99 Lakh Crore mission outlay."
        ),
        benefits_te=(
            "ప్రతి పట్టణ ఇంటికి నల్లా నీటి కనెక్షన్, 'డ్రింక్ ఫ్రమ్ ట్యాప్' శుద్ధ తాగునీరు, "
            "చెరువులు/పార్కుల పునరుద్ధరణ మరియు శుద్ధి చేసిన వ్యర్థ జలాల పునర్వినియోగం "
            "(20% పట్టణ, 40% పారిశ్రామిక అవసరాలకు) అందిస్తుంది."
        ),
        benefits_hi=(
            "सभी वैधानिक कस्बों में हर घर नल जल कनेक्शन, 'ड्रिंक फ्रॉम टैप' स्वच्छ पेयजल, "
            "झीलों/तालाबों व पार्कों का कायाकल्प तथा उपचारित अपशिष्ट जल के पुनर्चक्रण "
            "(20% शहरी, 40% औद्योगिक उपयोग) की सुविधा मिलती है।"
        ),
        steps_en=(
            "Apply for new household tap/sewerage connections through your Urban Local Body "
            "(ULB) / Municipal Corporation or state municipal portal; mission guidelines and "
            "Pey Jal Survekshan updates are hosted on https://amrut.gov.in/."
        ),
        steps_te=(
            "కొత్త నల్లా/మురుగునీటి కనెక్షన్ కోసం మీ పట్టణ స్థానిక సంస్థ (మునిసిపాలిటీ) లేదా "
            "రాష్ట్ర మునిసిపల్ పోర్టల్‌లో దరఖాస్తు చేయండి; వివరాలు https://amrut.gov.in/ లో ఉన్నాయి."
        ),
        steps_hi=(
            "नए नल या सीवरेज कनेक्शन के लिए अपने नगर निगम/नगरपालिका पोर्टल पर आवेदन करें; "
            "मिशन दिशानिर्देश https://amrut.gov.in/ पर उपलब्ध हैं।"
        ),
    ),
    "annapurna-scheme": SchemeDetailedEntry(
        eligibility_en=(
            "Destitute senior citizens aged 65 years or above with no regular means of "
            "subsistence from personal income or family support, who are NOT receiving "
            "IGNOAPS or any other State/Central old-age pension."
        ),
        eligibility_te=(
            "65 ఏళ్లు లేదా అంతకంటే ఎక్కువ వయస్సు గల నిరాశ్రయులైన వృద్ధులు (స్వంత ఆదాయం "
            "లేదా కుటుంబ మద్దతు లేనివారు) మరియు IGNOAPS లేదా ఇతర వృద్ధాప్య పింఛన్ "
            "పొందనివారు మాత్రమే అర్హులు."
        ),
        eligibility_hi=(
            "65 वर्ष या उससे अधिक आयु के निराश्रित वरिष्ठ नागरिक जिनकी आय या पारिवारिक सहारा "
            "नहीं है और जो IGNOAPS या किसी अन्य वृद्धावस्था पेंशन का लाभ नहीं ले रहे हैं, "
            "पात्र हैं।"
        ),
        benefits_en=(
            "Provides 10 kg of food grains (wheat or rice) completely free of cost every "
            "month per eligible beneficiary under NSAP."
        ),
        benefits_te=(
            "అర్హులైన ప్రతి వృద్ధునికి నెలకు 10 కిలోల ఆహార ధాన్యాలు (గోధుమలు లేదా బియ్యం) "
            "పూర్తిగా ఉచితంగా అందించబడతాయి."
        ),
        benefits_hi=(
            "प्रत्येक पात्र वरिष्ठ नागरिक को प्रति माह 10 किलोग्राम खाद्यान्न (गेहूँ या चावल) "
            "निःशुल्क प्रदान किया जाता है।"
        ),
        steps_en=(
            "Beneficiaries are identified by the Gram Sabha / Municipal Ward Committee. "
            "Submit age and non-pension records to your Panchayat or Social Welfare office "
            "for entitlement card issuance (details: https://nsap.nic.in/)."
        ),
        steps_te=(
            "గ్రామ సభ / మునిసిపల్ వార్డు ద్వారా గుర్తింపు జరుగుతుంది; వయస్సు మరియు "
            "పెన్షన్ లేని ధృవీకరణ పత్రాలను పంచాయతీ/సంక్షేమ కార్యాలయంలో సమర్పించండి "
            "(https://nsap.nic.in/)."
        ),
        steps_hi=(
            "ग्राम सभा / नगर निकाय द्वारा पहचान होती है; आयु व गैर-पेंशन प्रमाण पत्र पंचायत "
            "या समाज कल्याण कार्यालय में जमा कर कार्ड प्राप्त करें (https://nsap.nic.in/)।"
        ),
    ),
    "atal-mission-for-rejuvenation-and-urban-transformation": SchemeDetailedEntry(
        eligibility_en=(
            "AMRUT 1.0 covered 500 selected cities (population >=1 Lakh, capitals, and "
            "heritage cities), whereas AMRUT 2.0 expands coverage to all ~4,800+ statutory "
            "towns/ULBs across India."
        ),
        eligibility_te=(
            "AMRUT 1.0 ఎంపిక చేసిన 500 నగరాలకు మాత్రమే వర్తించగా, AMRUT 2.0 దేశంలోని అన్ని "
            "~4,800+ పట్టణాలు/ULBలకు విస్తరించబడింది."
        ),
        eligibility_hi=(
            "AMRUT 1.0 केवल 500 चयनित शहरों तक सीमित था, जबकि AMRUT 2.0 भारत के सभी "
            "लगभग 4,800+ वैधानिक कस्बों/ULB को आच्छादित करता है।"
        ),
        benefits_en=(
            "AMRUT 1.0 (launched 2015) focused on basic water supply, sewerage, drainage, "
            "urban transport, and parks in 500 cities. AMRUT 2.0 (launched Oct 2021, ~3x "
            "outlay ₹2.77–2.99 Lakh Crore) adds universal tap connections, 'Drink from Tap', "
            "circular wastewater reuse (20% urban/40% industrial), water-body restoration, "
            "GIS master plans, and Pey Jal Survekshan across all statutory towns."
        ),
        benefits_te=(
            "AMRUT 1.0 (2015) 500 నగరాల్లో ప్రాథమిక నీటి సరఫరా, డ్రైనేజీ, పార్కులపై దృష్టి "
            "సారించింది. AMRUT 2.0 (2021) దాదాపు 3 రెట్లు ఎక్కువ బడ్జెట్‌తో దేశంలోని అన్ని "
            "పట్టణాల్లో ప్రతి ఇంటికి నల్లా నీరు, 'డ్రింక్ ఫ్రమ్ ట్యాప్', చెరువుల పునరుద్ధరణ, "
            "వ్యర్థ జలాల పునర్వినియోగం మరియు GIS ప్లానింగ్‌ను అందిస్తుంది."
        ),
        benefits_hi=(
            "AMRUT 1.0 (2015) ने 500 शहरों में बुनियादी जल, सीवरेज व पार्क पर काम किया। "
            "AMRUT 2.0 (2021, ~3 गुना बजट) सभी वैधानिक कस्बों में हर घर नल जल, 'ड्रिंक "
            "फ्रॉम टैप', जल स्रोतों का पुनरुद्धार, अपशिष्ट जल पुनर्चक्रण व पेयजल सर्वेक्षण "
            "लागू करता है।"
        ),
        steps_en=(
            "Urban residents can track city plans or apply for municipal water/sewerage "
            "connections through their local ULB or view mission dashboards at "
            "https://amrut.gov.in/."
        ),
        steps_te=(
            "నల్లా/మురుగునీటి కనెక్షన్ల కోసం స్థానిక మునిసిపాలిటీలో దరఖాస్తు చేయండి లేదా "
            "https://amrut.gov.in/ లో ప్రగతిని చూడండి."
        ),
        steps_hi=(
            "नल व सीवरेज कनेक्शन के लिए स्थानीय नगर निकाय से संपर्क करें या "
            "https://amrut.gov.in/ पर विवरण देखें।"
        ),
    ),
    "atal-pension-yojana": SchemeDetailedEntry(
        eligibility_en=(
            "Indian citizens aged 18 to 40 years holding an active savings bank or post "
            "office savings account who are NOT income tax payers."
        ),
        eligibility_te=(
            "18 నుండి 40 సంవత్సరాల వయస్సు గల భారతీయ పౌరులు, సేవింగ్స్ బ్యాంకు లేదా పోస్ట్ "
            "ఆఫీస్ ఖాతా కలిగి ఉండి ఆదాయపు పన్ను చెల్లించనివారు అర్హులు."
        ),
        eligibility_hi=(
            "18 से 40 वर्ष की आयु के भारतीय नागरिक जिनके पास बचत बैंक या डाकघर खाता है और "
            "जो आयकरदाता नहीं हैं, नामांकन के पात्र हैं।"
        ),
        benefits_en=(
            "Guarantees a fixed monthly pension of ₹1,000, ₹2,000, ₹3,000, ₹4,000, or "
            "₹5,000 from age 60, continuing to the spouse after death and returning the "
            "corpus to the nominee."
        ),
        benefits_te=(
            "60 ఏళ్ల తర్వాత నెలకు ₹1,000 నుండి ₹5,000 వరకు హామీ పెన్షన్ లభిస్తుంది; "
            "సభ్యుని తదనంతరం జీవిత భాగస్వామికి పెన్షన్ మరియు నామినీకి నిధి అందుతుంది."
        ),
        benefits_hi=(
            "60 वर्ष की आयु से ₹1,000 से ₹5,000 तक निश्चित मासिक पेंशन मिलती है, "
            "सदस्य के बाद जीवनसाथी को पेंशन और अंत में नॉमिनी को संचित राशि मिलती है।"
        ),
        steps_en=(
            "1) Visit your bank branch or CBS Post Office with Aadhaar and nominee details "
            "to submit the APY auto-debit form, OR 2) Enroll online via your bank's Net/"
            "Mobile Banking or eNPS using Aadhaar e-KYC; manage e-PRAN at "
            "https://www.npscra.nsdl.co.in/."
        ),
        steps_te=(
            "1) మీ బ్యాంకు శాఖ లేదా పోస్ట్ ఆఫీస్‌లో ఆధార్ & నామినీ వివరాలతో ఆటో-డెబిట్ "
            "ఫారమ్ ఇవ్వండి, లేదా 2) నెట్ బ్యాంకింగ్ / eNPS ద్వారా ఆన్‌లైన్‌లో చేరండి. "
            "e-PRAN కోసం https://www.npscra.nsdl.co.in/ చూడండి."
        ),
        steps_hi=(
            "1) अपनी बैंक शाखा या डाकघर में आधार व नॉमिनी विवरण के साथ ऑटो-डेबिट फॉर्म "
            "जमा करें, या 2) नेट बैंकिंग / eNPS के माध्यम से ऑनलाइन पंजीकरण करें। e-PRAN "
            "के लिए https://www.npscra.nsdl.co.in/ देखें।"
        ),
    ),
    "ayushman-bharat-digital-mission": SchemeDetailedEntry(
        eligibility_en=(
            "Open to all Indian citizens, licensed doctors/healthcare professionals, and "
            "hospitals/labs/pharmacies across India on a voluntary basis."
        ),
        eligibility_te=(
            "భారత పౌరులందరూ, లైసెన్స్ పొందిన వైద్యులు మరియు ఆసుపత్రులు/ల్యాబ్‌లు "
            "స్వచ్ఛందంగా ABHA మరియు ABDM సేవలలో నమోదు చేసుకోవచ్చు."
        ),
        eligibility_hi=(
            "सभी भारतीय नागरिक, पंजीकृत डॉक्टर/स्वास्थ्य कर्मी और अस्पताल/लैब स्वेच्छा से "
            "ABHA व ABDM सेवाओं से जुड़ सकते हैं।"
        ),
        benefits_en=(
            "Offers a 14-digit ABHA health ID and handle (name@abdm), paperless longitudinal "
            "storage of prescriptions/lab reports/discharge summaries, consent-based record "
            "sharing (grant or revoke anytime), 'Scan & Share' QR express OPD hospital "
            "registration, plus Healthcare Professionals (HPR) and Facility (HFR) registries."
        ),
        benefits_te=(
            "14 అంకెల ABHA హెల్త్ ID, మందుల చీటీలు/ల్యాబ్ రిపోర్టుల డిజిటల్ నిల్వ, రోగి "
            "అనుమతితోనే రికార్డుల షేరింగ్, ఆసుపత్రిలో QR కోడ్ 'స్కాన్ & షేర్' త్వరిత OPD "
            "నమోదు మరియు ధృవీకరించబడిన వైద్యుల/ఆసుపత్రుల డైరెక్టరీ సేవలు లభిస్తాయి."
        ),
        benefits_hi=(
            "14 अंकों की ABHA हेल्थ ID, डॉक्टर की पर्ची व लैब रिपोर्ट का डिजिटल संग्रह, "
            "मरीज की सहमति से रिकॉर्ड साझाकरण, अस्पताल में QR 'स्कैन एंड शेयर' त्वरित OPD "
            "पंजीकरण और सत्यापित डॉक्टर/अस्पताल रजिस्ट्री (HPR/HFR) की सुविधा मिलती है।"
        ),
        steps_en=(
            "Create your ABHA number and address online at https://abdm.gov.in/ "
            "(abha.abdm.gov.in) or via the ABHA Mobile App using Aadhaar OTP or Driving "
            "Licence, then link PHR records and scan hospital QR codes at OPD counters."
        ),
        steps_te=(
            "https://abdm.gov.in/ లేదా ABHA యాప్‌లో ఆధార్ OTP ద్వారా మీ ABHA నంబర్‌ను "
            "రూపొందించి, ఆరోగ్య రికార్డులను లింక్ చేసి ఆసుపత్రుల్లో QR స్కాన్ ఉపయోగించండి."
        ),
        steps_hi=(
            "https://abdm.gov.in/ या ABHA ऐप पर आधार OTP द्वारा अपना ABHA नंबर बनाएँ, "
            "स्वास्थ्य रिकॉर्ड जोड़ें और अस्पताल OPD काउंटर पर QR स्कैन करें।"
        ),
    ),
    "ayushman-bharat-health-and-wellness-centres": SchemeDetailedEntry(
        eligibility_en=(
            "All citizens can access free comprehensive primary healthcare services at any "
            "Ayushman Bharat Health and Wellness Centre (rebranded Ayushman Arogya Mandir)."
        ),
        eligibility_te=(
            "పౌరులందరూ ఏ ఆయుష్మాన్ భారత్ ఆరోగ్య & సంక్షేమ కేంద్రంలోనైనా (ఆయుష్మాన్ ఆరోగ్య "
            "మందిర్) ఉచిత ప్రాథమిక వైద్య సేవలను పొందవచ్చు."
        ),
        eligibility_hi=(
            "सभी नागरिक किसी भी आयुष्मान भारत स्वास्थ्य एवं कल्याण केंद्र (आयुष्मान आरोग्य "
            "मंदिर) पर निःशुल्क प्राथमिक स्वास्थ्य सेवाओं का लाभ ले सकते हैं।"
        ),
        benefits_en=(
            "Provides free outpatient care, maternal/child healthcare, essential medicines, "
            "diagnostic screening (BP, diabetes, common cancers), teleconsultation via "
            "eSanjeevani, and wellness sessions close to home."
        ),
        benefits_te=(
            "ఇంటికి సమీపంలోనే ఉచిత OP వైద్య సేవలు, మాతా-శిశు సంరక్షణ, ఉచిత మందులు, "
            "వ్యాధి నిర్ధారణ పరీక్షలు (బీపీ, షుగర్) మరియు టెలీ-కన్సల్టేషన్ అందిస్తాయి."
        ),
        benefits_hi=(
            "घर के पास ही निःशुल्क ओपीडी, मातृ-शिशु देखभाल, आवश्यक दवाइयाँ, रोग जांच "
            "(बीपी, शुगर) तथा ई-संजीवनी टेली-परामर्श सेवाएँ उपलब्ध हैं।"
        ),
        steps_en=(
            "Visit https://aam.mohfw.gov.in/ (formerly https://ab-hwc.nhp.gov.in/) to check "
            "state-wise and district-wise operational Sub-Health Centres (SHCs), PHCs, and "
            "Urban PHCs, or use the Ayushman Arogya Mandir mobile app / state health portal."
        ),
        steps_te=(
            "సమీప కేంద్రాన్ని కనుగొనడానికి https://aam.mohfw.gov.in/ (పాత లింక్ "
            "https://ab-hwc.nhp.gov.in/) లో రాష్ట్రం/జిల్లా ప్రకారం SHC/PHC జాబితాను "
            "చూడండి లేదా ఆయుష్మాన్ ఆరోగ్య మందిర్ యాప్ ఉపయోగించండి."
        ),
        steps_hi=(
            "नजदीकी केंद्र खोजने के लिए https://aam.mohfw.gov.in/ (पूर्व "
            "https://ab-hwc.nhp.gov.in/) पर राज्य/जिलावार SHC, PHC व UPHC सूची देखें "
            "या आयुष्मान आरोग्य मंदिर मोबाइल ऐप का उपयोग करें।"
        ),
    ),
    "ayushman-bharat-pm-jay": SchemeDetailedEntry(
        eligibility_en=(
            "Eligible families from SECC 2011 rural deprivation groups (one-room kucha "
            "house, no adult 16-59, female-headed with no adult male, disabled member with no "
            "able-bodied adult, SC/ST, landless casual labour) and urban informal workers "
            "(vendors, domestic/sanitation/construction/transport workers), PLUS all senior "
            "citizens aged 70+ regardless of income (Ayushman Vay Vandana Card)."
        ),
        eligibility_te=(
            "SECC 2011 గ్రామీణ వెనుకబడిన కుటుంబాలు (కచ్చా ఇల్లు, భూమిలేని కూలీలు, SC/ST, "
            "దివ్యాంగ/మహిళా ఆధారిత కుటుంబాలు) మరియు పట్టణ అసంఘటిత కార్మికులు అర్హులు; "
            "అలాగే ఆదాయంతో సంబంధం లేకుండా 70+ ఏళ్ల వృద్ధులందరూ (వయ వందన కార్డు) అర్హులు."
        ),
        eligibility_hi=(
            "SECC 2011 के ग्रामीण वंचित परिवार (कच्चा मकान, भूमिहीन मजदूर, SC/ST, "
            "दिव्यांग/महिला मुखिया परिवार) व शहरी असंगठित कामगार पात्र हैं; साथ ही आय की "
            "सीमा के बिना 70+ वर्ष के सभी वरिष्ठ नागरिक (वय वंदना कार्ड) पात्र हैं।"
        ),
        benefits_en=(
            "Up to ₹5,00,000 (₹5 Lakh) per family per year cashless health insurance "
            "covering secondary and tertiary hospitalization across empanelled public and "
            "private hospitals nationwide."
        ),
        benefits_te=(
            "నమోదిత ప్రభుత్వ మరియు ప్రైవేట్ ఆసుపత్రులలో కుటుంబానికి ఏడాదికి ₹5 లక్షల వరకు "
            "నగదు రహిత (క్యాష్‌లెస్) వైద్య చికిత్స కవరేజీ లభిస్తుంది."
        ),
        benefits_hi=(
            "सूचीबद्ध सरकारी व निजी अस्पतालों में प्रति परिवार प्रति वर्ष ₹5 लाख तक का "
            "कैशलेस सेकेंडरी और टर्शियरी अस्पताल उपचार बीमा मिलता है।"
        ),
        steps_en=(
            "Entitlement-based (no separate application needed): verify name on "
            "https://pmjay.gov.in/ ('Am I Eligible' / beneficiary.nha.gov.in) or Ayushman "
            "App using mobile OTP/ration card, visit CSC or Ayushman Mitra desk, or call "
            "toll-free helpline 14555."
        ),
        steps_te=(
            "ప్రత్యేక దరఖాస్తు అవసరం లేదు: https://pmjay.gov.in/ (లేదా Ayushman App) లో "
            "'Am I Eligible' ద్వారా పేరు తనిఖీ చేసి ఆయుష్మాన్ కార్డు పొందండి; హెల్ప్‌లైన్: 14555."
        ),
        steps_hi=(
            "पात्रता जांचने हेतु https://pmjay.gov.in/ ('Am I Eligible' / Ayushman App) "
            "पर मोबाइल OTP से नाम जांचें, CSC या आयुष्मान मित्र डेस्क पर जाएँ, या हेल्पलाइन "
            "14555 पर कॉल करें।"
        ),
    ),
    "beti-bachao-beti-padhao": SchemeDetailedEntry(
        eligibility_en=(
            "Universal community and institutional outreach programme implemented across "
            "districts focused on protecting, educating, and empowering the girl child "
            "(there is no individual cash DBT component under central BBBP)."
        ),
        eligibility_te=(
            "బాలికల రక్షణ, విద్య మరియు సాధికారత కోసం జిల్లాల వ్యాప్తంగా అమలయ్యే "
            "సామాజిక అవగాహన కార్యక్రమం (కేంద్ర BBBP లో వ్యక్తిగత నగదు DBT లేదు)."
        ),
        eligibility_hi=(
            "बालिकाओं की सुरक्षा, शिक्षा और सशक्तिकरण हेतु जिला-स्तरीय सामुदायिक व "
            "संस्थागत अभियान है (केंद्रीय BBBP में प्रत्यक्ष नकद DBT का प्रावधान नहीं है)।"
        ),
        benefits_en=(
            "Objectives: (1) Prevent gender-biased sex-selective elimination; (2) Ensure "
            "survival, protection, and quality education of the girl child; (3) Promote "
            "gender equality via community mobilization and monitoring Sex Ratio at Birth "
            "(SRB) alongside schemes like Sukanya Samriddhi Yojana for savings."
        ),
        benefits_te=(
            "ప్రధాన లక్ష్యాలు: 1) లింగ నిర్ధారణ భ్రూణహత్యలను అరికట్టడం, 2) బాలికల జీవనం, "
            "భద్రత మరియు పాఠశాల/ఉన్నత విద్యను ప్రోత్సహించడం, 3) జనన సమయంలో లింగ నిష్పత్తి "
            "(SRB) మెరుగుపరచడం."
        ),
        benefits_hi=(
            "उद्देश्य: 1) लिंग-आधारित भ्रूण हत्या को रोकना, 2) बालिकाओं के अस्तित्व, "
            "सुरक्षा व शिक्षा को सुनिश्चित करना, 3) जन्म के समय लिंगानुपात (SRB) की "
            "निगरानी व लैंगिक समानता को बढ़ावा देना।"
        ),
        steps_en=(
            "Participate in district/school BBBP initiatives and girl-education drives via "
            "local Women & Child Development offices (https://wcd.gov.in/); for direct "
            "girl-child financial savings, explore Sukanya Samriddhi Yojana."
        ),
        steps_te=(
            "స్థానిక మహిళా & శిశు సంక్షేమ శాఖ ద్వారా అవగాహన కార్యక్రమాలలో పాల్గొనండి "
            "(https://wcd.gov.in/); ఆర్థిక పొదుపు కోసం సుకన్య సమృద్ధి యోజన చూడండి."
        ),
        steps_hi=(
            "जिला महिला एवं बाल विकास कार्यालयों (https://wcd.gov.in/) के माध्यम से अभियानों "
            "से जुड़ें; वित्तीय बचत हेतु सुकन्या समृद्धि योजना देखें।"
        ),
    ),
    "central-sector-scholarship-scheme": SchemeDetailedEntry(
        eligibility_en=(
            "Students above the 80th percentile in their Class XII Board stream pursuing "
            "regular full-time undergraduate, postgraduate, or professional degrees (not "
            "distance/diploma) with family income <= ₹4.5 Lakh/year and no other "
            "scholarship (50% seats reserved for girls)."
        ),
        eligibility_te=(
            "12వ తరగతి బోర్డు పరీక్షలో 80వ పర్సంటైల్ పైన ఉండి రెగ్యులర్ డిగ్రీ/పీజీ/"
            "వృత్తిపరమైన కోర్సులు చదువుతున్న విద్యార్థులు (కుటుంబ ఆదాయం ₹4.5 లక్షల లోపు, "
            "ఇతర స్కాలర్‌షిప్ లేనివారు) అర్హులు; 50% సీట్లు బాలికలకు కేటాయించబడ్డాయి."
        ),
        eligibility_hi=(
            "कक्षा 12 बोर्ड परीक्षा में 80वें पर्सेंटाइल से ऊपर अंक पाकर नियमित पूर्णकालिक "
            "डिग्री/पीजी/व्यावसायिक कोर्स कर रहे छात्र (पारिवारिक आय <= ₹4.5 लाख, कोई "
            "अन्य छात्रवृत्ति न हो) पात्र हैं; 50% सीटें छात्राओं हेतु आरक्षित हैं।"
        ),
        benefits_en=(
            "PM-USP Central Sector Scholarship provides merit-cum-means financial support "
            "via DBT directly into Aadhaar-seeded student bank accounts to help meet "
            "day-to-day college and higher-education expenses."
        ),
        benefits_te=(
            "PM-USP కేంద్ర రంగ స్కాలర్‌షిప్ ప్రతిభావంతులైన పేద విద్యార్థులకు ఉన్నత విద్యా "
            "ఖర్చుల కోసం ఆధార్-లింక్డ్ ఖాతాలోకి నేరుగా ఆర్థిక సహాయం అందిస్తుంది."
        ),
        benefits_hi=(
            "PM-USP केंद्रीय क्षेत्र छात्रवृत्ति उच्च शिक्षा के दैनिक खर्चों की पूर्ति के लिए "
            "आधार-सीडेड बैंक खाते में DBT द्वारा वित्तीय सहायता प्रदान करती है।"
        ),
        steps_en=(
            "Complete One-Time Registration (OTR) at https://scholarships.gov.in/ (NSP), "
            "fill the PM-USP CSSS form, upload Class XII marksheet, income certificate, and "
            "Aadhaar-seeded bank details before deadline, then complete institute verification."
        ),
        steps_te=(
            "https://scholarships.gov.in/ (NSP) లో OTR నమోదు పూర్తి చేసి 12వ తరగతి మార్కులు, "
            "ఆదాయ పత్రం మరియు ఆధార్-లింక్డ్ బ్యాంకు వివరాలతో దరఖాస్తు చేసి కళాశాల ద్వారా "
            "ధృవీకరించుకోండి."
        ),
        steps_hi=(
            "https://scholarships.gov.in/ (NSP) पर OTR पूरा कर 12वीं की अंकतालिका, आय "
            "प्रमाण व आधार-लिंक्ड बैंक विवरण सहित आवेदन भरें और कॉलेज से सत्यापन कराएँ।"
        ),
    ),
    "credit-guarantee-fund-trust-for-micro-and-small-enterprises": SchemeDetailedEntry(
        eligibility_en=(
            "New and existing Micro and Small Enterprises (MSEs) seeking term loans or "
            "working capital credit facilities through Member Lending Institutions (MLIs)."
        ),
        eligibility_te=(
            "కొత్త మరియు ప్రస్తుత సూక్ష్మ మరియు చిన్న వ్యాపార సంస్థలు (MSEలు) భాగస్వామ్య "
            "బ్యాంకులు/NBFCల (MLIల) ద్వారా టర్మ్ లోన్ లేదా వర్కింగ్ క్యాపిటల్ పొందడానికి అర్హులు."
        ),
        eligibility_hi=(
            "नए व मौजूदा सूक्ष्म और लघु उद्यम (MSE) सहभागी बैंकों/वित्तीय संस्थानों (MLI) के "
            "माध्यम से टर्म लोन या कार्यशील पूंजी ऋण हेतु पात्र हैं।"
        ),
        benefits_en=(
            "Jointly set up by Govt. of India and SIDBI to enable collateral-free credit "
            "up to ₹10 Crore per eligible borrower, backing lenders with 75% to 90% risk "
            "guarantee coverage (higher cover for micro enterprises, women entrepreneurs, "
            "and aspirational districts)."
        ),
        benefits_te=(
            "భారత ప్రభుత్వం మరియు SIDBI సంయుక్తంగా ₹10 కోట్ల వరకు హామీ లేని (కొలేటరల్-ఫ్రీ) "
            "వ్యాపార రుణాలకు 75% నుండి 90% వరకు క్రెడిట్ గ్యారంటీ కవరేజీని బ్యాంకులకు "
            "అందిస్తాయి (సూక్ష్మ/మహిళా వ్యాపారవేత్తలకు అధిక కవరేజీ)."
        ),
        benefits_hi=(
            "भारत सरकार व SIDBI द्वारा संचालित यह ट्रस्ट पात्र MSEs को ₹10 करोड़ तक के "
            "संपार्श्विक-मुक्त (collateral-free) ऋण हेतु बैंकों को 75% से 90% तक गारंटी "
            "कवर प्रदान करता है।"
        ),
        steps_en=(
            "CGTMSE does not lend directly: submit your viable business project report and "
            "MSE/Udyam documents to a participating bank/RRB/NBFC (MLI), which applies for "
            "CGTMSE guarantee cover on your behalf (guidelines: https://www.cgtmse.in/)."
        ),
        steps_te=(
            "CGTMSE నేరుగా రుణం ఇవ్వదు: మీ వ్యాపార ప్రాజెక్ట్ నివేదిక మరియు ఉద్యమ్ పత్రాలతో "
            "బ్యాంకులో దరఖాస్తు చేస్తే, బ్యాంకు CGTMSE గ్యారంటీ కోసం అప్లై చేస్తుంది "
            "(https://www.cgtmse.in/)."
        ),
        steps_hi=(
            "CGTMSE सीधे ऋण नहीं देता: अपनी प्रोजेक्ट रिपोर्ट व उद्यम पंजीकरण के साथ सहभागी "
            "बैंक में ऋण आवेदन करें, बैंक आपकी ओर से गारंटी कवर लेता है (https://www.cgtmse.in/)।"
        ),
    ),
    "day-nulm": SchemeDetailedEntry(
        eligibility_en=(
            "Urban poor households, urban homeless persons, street vendors, and vulnerable "
            "groups including women, SC/ST, minorities, and persons with disabilities "
            "(no strict education bar for EST&P skill training)."
        ),
        eligibility_te=(
            "పట్టణ పేద కుటుంబాలు, నిరాశ్రయులు, వీధి వ్యాపారులు, మహిళలు, SC/ST, "
            "మైనారిటీలు మరియు దివ్యాంగులు అర్హులు (నైపుణ్య శిక్షణకు కఠిన విద్యార్హత నిబంధన లేదు)."
        ),
        eligibility_hi=(
            "शहरी गरीब परिवार, बेघर नागरिक, स्ट्रीट वेंडर, महिलाएँ, SC/ST, अल्पसंख्यक और "
            "दिव्यांगजन पात्र हैं (कौशल प्रशिक्षण हेतु कड़ा शैक्षिक मानदंड नहीं है)।"
        ),
        benefits_en=(
            "Offers 4 core services: (1) EST&P — free market-driven skill training and "
            "placement; (2) SEP — subsidized bank loans for individual/SHG micro-enterprises; "
            "(3) SUSV — street vendor IDs, credit, and vending zones; (4) SUH — 24x7 "
            "shelters for the urban homeless."
        ),
        benefits_te=(
            "4 ప్రధాన సేవలు: 1) EST&P — పట్టణ యువతకు ఉచిత నైపుణ్య శిక్షణ & ఉద్యోగ కల్పన, "
            "2) SEP — స్వయం ఉపాధి/SHG రుణాలకు వడ్డీ రాయితీ, 3) SUSV — వీధి వ్యాపారులకు ID "
            "& రుణ సహాయం, 4) SUH — 24×7 నిరాశ్రయుల ఆశ్రయ కేంద్రాలు."
        ),
        benefits_hi=(
            "4 प्रमुख सेवाएँ: 1) EST&P — निःशुल्क बाजार-आधारित कौशल प्रशिक्षण व प्लेसमेंट, "
            "2) SEP — व्यक्तिगत/SHG उद्यमों हेतु रियायती ऋण, 3) SUSV — स्ट्रीट वेंडर ID व "
            "ऋण सहायता, 4) SUH — 24×7 शहरी आश्रय स्थल।"
        ),
        steps_en=(
            "Contact your City Livelihoods Centre (CLC) or Municipal Corporation / Urban "
            "Local Body (ULB) NULM cell with address and identity proof; portal details at "
            "https://nulm.gov.in/."
        ),
        steps_te=(
            "మీ నగర జీవనోపాధి కేంద్రం (CLC) లేదా మునిసిపల్ కార్పొరేషన్ NULM విభాగంలో "
            "గుర్తింపు/చిరునామా పత్రాలతో నమోదు చేసుకోండి (https://nulm.gov.in/)."
        ),
        steps_hi=(
            "अपने शहर के आजीविका केंद्र (CLC) या नगरपालिका NULM प्रकोष्ठ में पहचान व पता "
            "प्रमाण के साथ पंजीकरण कराएँ (https://nulm.gov.in/)।"
        ),
    ),
    "deen-dayal-upadhyaya-grameen-kaushalya-yojana": SchemeDetailedEntry(
        eligibility_en=(
            "Rural poor youth aged 15 to 35 years (upper age relaxed up to 45 years for "
            "women, SC, ST, Persons with Disabilities, transgender persons, and PVTGs)."
        ),
        eligibility_te=(
            "15 నుండి 35 సంవత్సరాల వయస్సు గల గ్రామీణ పేద యువత అర్హులు (మహిళలు, SC, ST, "
            "దివ్యాంగులు, ట్రాన్స్‌జెండర్లు మరియు PVTGలకు గరిష్ట వయోపరిమితి 45 ఏళ్ల వరకు సడలింపు)."
        ),
        eligibility_hi=(
            "15 से 35 वर्ष के ग्रामीण गरीब युवा पात्र हैं (महिलाओं, SC, ST, दिव्यांग, "
            "ट्रांसजेंडर व PVTG उम्मीदवारों के लिए अधिकतम आयु सीमा 45 वर्ष तक शिथिल है)।"
        ),
        benefits_en=(
            "Free demand-driven, placement-linked skill training across retail, IT, "
            "hospitality, construction, etc., covering tuition, boarding, lodging, uniforms, "
            "and post-placement migration support."
        ),
        benefits_te=(
            "రిటైల్, IT, హాస్పిటాలిటీ తదితర రంగాలలో పూర్తిగా ఉచిత ఉద్యోగ-ఆధారిత నైపుణ్య "
            "శిక్షణతో పాటు ఉచిత వసతి, భోజనం మరియు ఉద్యోగం తర్వాత సహాయం అందిస్తుంది."
        ),
        benefits_hi=(
            "रिटेल, IT, हॉस्पिटैलिटी आदि क्षेत्रों में निःशुल्क रोजगार-आधारित कौशल "
            "प्रशिक्षण, निःशुल्क आवास-भोजन व प्लेसमेंट के बाद भी सहयोग मिलता है।"
        ),
        steps_en=(
            "Register through your Gram Panchayat, Block Mission Management Unit, or "
            "Project Implementing Agencies (PIAs) listed via https://ddugky.gov.in/."
        ),
        steps_te=(
            "మీ గ్రామ పంచాయతీ, బ్లాక్ మిషన్ యూనిట్ లేదా https://ddugky.gov.in/ లోని "
            "శిక్షణ కేంద్రాల (PIA) ద్వారా నమోదు చేసుకోండి."
        ),
        steps_hi=(
            "अपनी ग्राम पंचायत, ब्लॉक मिशन इकाई या https://ddugky.gov.in/ पर सूचीबद्ध "
            "प्रशिक्षण केंद्रों (PIA) के माध्यम से पंजीकरण करें।"
        ),
    ),
    "deendayal-antyodaya-yojana-nrlm": SchemeDetailedEntry(
        eligibility_en=(
            "Rural poor households, particularly women, seeking to organize into "
            "Self-Help Groups (SHGs) under the State Rural Livelihoods Mission (SRLM)."
        ),
        eligibility_te=(
            "రాష్ట్ర గ్రామీణ జీవనోపాధి మిషన్ (SRLM) కింద స్వయం సహాయక సంఘాలలో (SHGలు) "
            "చేరాలనుకునే గ్రామీణ పేద కుటుంబాల మహిళలు అర్హులు."
        ),
        eligibility_hi=(
            "राज्य ग्रामीण आजीविका मिशन (SRLM) के अंतर्गत स्वयं सहायता समूहों (SHG) से "
            "जुड़ने की इच्छुक ग्रामीण गरीब परिवारों की महिलाएँ पात्र हैं।"
        ),
        benefits_en=(
            "Provides Revolving Funds, Community Investment Funds (CIF), collateral-free "
            "bank credit linkages with interest subvention for prompt repayment, plus "
            "livelihood and Lakhpati Didi enterprise support."
        ),
        benefits_te=(
            "SHGలకు రివాల్వింగ్ ఫండ్, కమ్యూనిటీ ఇన్వెస్ట్‌మెంట్ ఫండ్ (CIF), వడ్డీ రాయితీతో "
            "బ్యాంకు రుణాలు మరియు 'లఖ్‌పతి దీదీ' జీవనోపాధి శిక్షణ అందిస్తుంది."
        ),
        benefits_hi=(
            "SHG को रिवॉल्विंग फंड, सामुदायिक निवेश निधि (CIF), ब्याज अनुदान सहित बैंक ऋण "
            "व 'लखपति दीदी' आजीविका उद्यम सहायता प्रदान की जाती है।"
        ),
        steps_en=(
            "Connect with your village community coordinator, ASHA, or Block Mission "
            "Management Unit (BMMU) under SRLM (portal: https://aajeevika.gov.in/) to join "
            "or form a local women's SHG."
        ),
        steps_te=(
            "స్థానిక మహిళా SHGలో చేరడానికి మీ గ్రామ కమ్యూనిటీ కోఆర్డినేటర్, ఆశా కార్యకర్త "
            "లేదా మండల BMMU కార్యాలయాన్ని సంప్రదించండి (https://aajeevika.gov.in/)."
        ),
        steps_hi=(
            "स्थानीय महिला SHG से जुड़ने के लिए गाँव के सामुदायिक समन्वयक, आशा या ब्लॉक "
            "मिशन प्रबंधन इकाई (BMMU) से संपर्क करें (https://aajeevika.gov.in/)।"
        ),
    ),
    "e-nam": SchemeDetailedEntry(
        eligibility_en=(
            "Farmers, Farmer Producer Organizations (FPOs), and licensed mandi traders "
            "selling/buying commodities at integrated APMC mandis."
        ),
        eligibility_te=(
            "అనుసంధానించబడిన APMC మార్కెట్లలో పంటలు విక్రయించే రైతులు, FPOలు మరియు లైసెన్స్ "
            "పొందిన వ్యాపారులు నమోదు చేసుకోవచ్చు."
        ),
        eligibility_hi=(
            "एकीकृत APMC मंडियों में उपज बेचने/खरीदने वाले किसान, FPO और लाइसेंसधारी "
            "व्यापारी पंजीकरण के पात्र हैं।"
        ),
        benefits_en=(
            "Pan-India electronic trading portal connecting APMC mandis for transparent "
            "price discovery, online competitive bidding across mandis, reduced middlemen, "
            "and direct digital payments (UPI/RTGS/NEFT) to the farmer's bank account."
        ),
        benefits_te=(
            "పారదర్శక ధరల నిర్ధారణ, ఇతర మార్కెట్ల నుండి ఆన్‌లైన్ బిడ్డింగ్, మధ్యవర్తుల తగ్గింపు "
            "మరియు UPI/NEFT ద్వారా రైతు బ్యాంకు ఖాతాలోకి నేరుగా చెల్లింపులు అందిస్తుంది."
        ),
        benefits_hi=(
            "पारदर्शी मूल्य निर्धारण, अंतर-मंडी ऑनलाइन बोली, बिचौलियों में कमी और UPI/RTGS/"
            "NEFT से सीधे किसान के बैंक खाते में डिजिटल भुगतान की सुविधा मिलती है।"
        ),
        steps_en=(
            "Visit https://www.enam.gov.in/ (or e-NAM mobile app), click Registration -> "
            "Farmer, enter name, Aadhaar/ID, mobile, bank details, and local APMC mandi, "
            "then complete verification/KYC at your APMC mandi to activate trading ID."
        ),
        steps_te=(
            "https://www.enam.gov.in/ (లేదా e-NAM యాప్) లో Registration -> Farmer ఎంచుకుని "
            "ఆధార్, బ్యాంకు & APMC మండి వివరాలు నమోదు చేసి, మీ మండిలో KYC పూర్తి చేయండి."
        ),
        steps_hi=(
            "https://www.enam.gov.in/ (या e-NAM ऐप) पर Registration -> Farmer चुनें, "
            "आधार, बैंक व स्थानीय APMC मंडी विवरण भरें और मंडी में KYC पूर्ण कर व्यापार शुरू करें।"
        ),
    ),
    "esanjeevani-telemedicine-service": SchemeDetailedEntry(
        eligibility_en=(
            "Open to all Indian citizens seeking remote doctor teleconsultations directly "
            "via smartphone/web (eSanjeevaniOPD) or assisted via nearby Health & Wellness "
            "Centres."
        ),
        eligibility_te=(
            "స్మార్ట్‌ఫోన్/వెబ్ (eSanjeevaniOPD) ద్వారా లేదా సమీప ఆరోగ్య కేంద్రాల ద్వారా "
            "వైద్య సలహా కోరే భారతీయ పౌరులందరూ అర్హులు."
        ),
        eligibility_hi=(
            "स्मार्टफोन/वेब (eSanjeevaniOPD) या नजदीकी स्वास्थ्य केंद्र के माध्यम से "
            "डॉक्टर परामर्श चाहने वाले सभी भारतीय नागरिक पात्र हैं।"
        ),
        benefits_en=(
            "Free online General and Specialty OPD doctor consultations from home, digital "
            "queue tokens, optional ABHA integration, and downloadable e-Prescriptions."
        ),
        benefits_te=(
            "ఇంటి నుండే ఉచిత జనరల్ మరియు స్పెషలిస్ట్ డాక్టర్ వీడియో కన్సల్టేషన్, టోకెన్ "
            "నంబర్ మరియు డిజిటల్ e-ప్రిస్క్రిప్షన్ పొందవచ్చు."
        ),
        benefits_hi=(
            "घर बैठे निःशुल्क सामान्य व विशेषज्ञ डॉक्टर वीडियो परामर्श, डिजिटल टोकन और "
            "डाउनलोड करने योग्य ई-पर्ची (e-Prescription) मिलती है।"
        ),
        steps_en=(
            "1) Visit https://esanjeevani.mohfw.gov.in/ or the eSanjeevaniOPD app; "
            "2) Register via mobile OTP and optionally link ABHA; 3) Select state/OPD and "
            "upload prior prescriptions to get a Token Number; 4) Join the video call when "
            "alerted and download your e-Prescription."
        ),
        steps_te=(
            "1) https://esanjeevani.mohfw.gov.in/ లేదా యాప్‌లో మొబైల్ OTP తో నమోదు చేయండి; "
            "2) రాష్ట్రం/OPD ఎంచుకుని టోకెన్ నంబర్ పొందండి; 3) మీ వంతు వచ్చినప్పుడు వీడియో "
            "కాల్ ద్వారా మాట్లాడి e-ప్రిస్క్రిప్షన్ డౌన్‌లోడ్ చేసుకోండి."
        ),
        steps_hi=(
            "1) https://esanjeevani.mohfw.gov.in/ या ऐप पर मोबाइल OTP से पंजीकरण करें; "
            "2) राज्य व OPD चुनकर टोकन नंबर प्राप्त करें; 3) बारी आने पर वीडियो परामर्श लें "
            "और ई-पर्ची डाउनलोड करें।"
        ),
    ),
    "indira-gandhi-national-disability-pension-scheme": SchemeDetailedEntry(
        eligibility_en=(
            "Persons belonging to Below Poverty Line (BPL) households with specified "
            "severe/multiple or benchmark disability (medical disability certificate) as per "
            "NSAP guidelines."
        ),
        eligibility_te=(
            "దారిద్ర్య రేఖకు దిగువన (BPL) ఉన్న కుటుంబాలకు చెంది, నిర్దేశిత దివ్యాంగత్వ "
            "ధృవీకరణ పత్రం ఉన్న వ్యక్తులు NSAP నియమాల ప్రకారం అర్హులు."
        ),
        eligibility_hi=(
            "गरीबी रेखा से नीचे (BPL) परिवारों के वे नागरिक जिनके पास निर्धारित बेंचमार्क / "
            "गंभीर दिव्यांगता का चिकित्सा प्रमाण पत्र है, पात्र हैं।"
        ),
        benefits_en=(
            "Provides monthly central pension assistance via DBT (supplemented by State "
            "government top-ups) under the National Social Assistance Programme (NSAP)."
        ),
        benefits_te=(
            "NSAP కింద కేంద్ర నెలవారీ దివ్యాంగ పింఛన్ (రాష్ట్ర ప్రభుత్వ అదనపు మొత్తంతో "
            "కలిపి) DBT ద్వారా బ్యాంకు ఖాతాలో జమ అవుతుంది."
        ),
        benefits_hi=(
            "NSAP के अंतर्गत मासिक केंद्रीय दिव्यांग पेंशन (राज्य सरकार के अतिरिक्त अंशदान "
            "सहित) DBT द्वारा खाते में दी जाती है।"
        ),
        steps_en=(
            "Submit application with BPL proof, age proof, disability certificate, and "
            "Aadhaar-linked bank passbook at your Gram Panchayat, Block Development Office, "
            "District Social Welfare Office, Municipal office, or CSC (https://nsap.nic.in/)."
        ),
        steps_te=(
            "BPL కార్డు, దివ్యాంగత్వ సర్టిఫికేట్ మరియు బ్యాంకు పాస్‌బుక్‌తో గ్రామ పంచాయతీ, "
            "BDO/సంక్షేమ కార్యాలయం లేదా CSC వద్ద దరఖాస్తు చేయండి (https://nsap.nic.in/)."
        ),
        steps_hi=(
            "BPL प्रमाण, दिव्यांगता प्रमाण पत्र व बैंक पासबुक के साथ ग्राम पंचायत, BDO, "
            "समाज कल्याण कार्यालय या CSC पर आवेदन करें (https://nsap.nic.in/)।"
        ),
    ),
    "indira-gandhi-national-old-age-pension-scheme": SchemeDetailedEntry(
        eligibility_en=(
            "Indian citizens belonging to Below Poverty Line (BPL) households aged 60 years "
            "or above under NSAP."
        ),
        eligibility_te=(
            "దారిద్ర్య రేఖకు దిగువన (BPL) ఉన్న కుటుంబాలకు చెందిన 60 సంవత్సరాలు లేదా అంతకంటే "
            "ఎక్కువ వయస్సు గల పౌరులు అర్హులు."
        ),
        eligibility_hi=(
            "गरीबी रेखा से नीचे (BPL) परिवारों के 60 वर्ष या उससे अधिक आयु के नागरिक पात्र हैं।"
        ),
        benefits_en=(
            "Central monthly pension of ₹200/month for ages 60-79 and ₹500/month for ages "
            "80+ via DBT, frequently enhanced by State government top-up pensions."
        ),
        benefits_te=(
            "60-79 ఏళ్ల వారికి నెలకు ₹200 మరియు 80+ ఏళ్ల వారికి నెలకు ₹500 కేంద్ర పింఛన్ "
            "(రాష్ట్ర ప్రభుత్వ అదనపు పెన్షన్‌తో కలిపి) అందిస్తుంది."
        ),
        benefits_hi=(
            "60-79 वर्ष की आयु के लिए ₹200/माह और 80+ वर्ष के लिए ₹500/माह केंद्रीय पेंशन "
            "DBT से मिलती है (कई राज्य अतिरिक्त शीर्ष-अप राशि भी जोड़ते हैं)।"
        ),
        steps_en=(
            "Apply offline at your Gram Panchayat, BDO, District Social Welfare Office, or "
            "Municipality, or online via your State e-District portal / CSC with age proof, "
            "BPL record, and Aadhaar-linked passbook (https://nsap.nic.in/)."
        ),
        steps_te=(
            "వయస్సు & BPL పత్రాలతో గ్రామ పంచాయతీ, BDO/మునిసిపాలిటీ లేదా రాష్ట్ర e-District/"
            "CSC కేంద్రంలో దరఖాస్తు చేయండి (https://nsap.nic.in/)."
        ),
        steps_hi=(
            "आयु व BPL प्रमाण पत्र के साथ ग्राम पंचायत, BDO, नगरपालिका या राज्य ई-डिस्ट्रिक्ट/"
            "CSC पर आवेदन करें (https://nsap.nic.in/)।"
        ),
    ),
    "indira-gandhi-national-widow-pension-scheme": SchemeDetailedEntry(
        eligibility_en=(
            "Widows aged 40 to 79 years belonging to Below Poverty Line (BPL) households "
            "under the National Social Assistance Programme (NSAP)."
        ),
        eligibility_te=(
            "దారిద్ర్య రేఖకు దిగువన (BPL) ఉన్న కుటుంబాలకు చెందిన 40 నుండి 79 సంవత్సరాల "
            "వయస్సు గల వితంతు మహిళలు అర్హులు."
        ),
        eligibility_hi=(
            "गरीबी रेखा से नीचे (BPL) परिवारों की 40 से 79 वर्ष आयु वर्ग की विधवा महिलाएँ पात्र हैं।"
        ),
        benefits_en=(
            "Central pension of ₹300/month (rising to ₹500/month at age 80+) credited via "
            "DBT, plus State government top-up assistance where applicable."
        ),
        benefits_te=(
            "నెలకు ₹300 కేంద్ర వితంతు పింఛన్ (80 ఏళ్లు దాటితే ₹500) DBT ద్వారా మరియు "
            "వర్తించే రాష్ట్ర ప్రభుత్వ అదనపు సాయం లభిస్తుంది."
        ),
        benefits_hi=(
            "₹300 प्रति माह केंद्रीय विधवा पेंशन (80+ वर्ष होने पर ₹500/माह) DBT से मिलती "
            "है, साथ ही राज्य सरकार द्वारा अतिरिक्त सहायता भी दी जाती है।"
        ),
        steps_en=(
            "Submit the application form along with spouse death certificate, age proof, "
            "BPL card, and Aadhaar-seeded bank passbook at your Gram Panchayat, BDO, "
            "Municipal office, or State e-District/CSC (https://nsap.nic.in/)."
        ),
        steps_te=(
            "భర్త మరణ ధృవీకరణ పత్రం, వయస్సు, BPL కార్డు మరియు బ్యాంకు పాస్‌బుక్‌తో గ్రామ "
            "పంచాయతీ, BDO/మునిసిపాలిటీ లేదా CSC ద్వారా దరఖాస్తు చేయండి (https://nsap.nic.in/)."
        ),
        steps_hi=(
            "पति का मृत्यु प्रमाण पत्र, आयु, BPL प्रमाण व बैंक पासबुक के साथ ग्राम पंचायत, "
            "BDO/नगर निकाय या CSC/e-District से आवेदन करें (https://nsap.nic.in/)।"
        ),
    ),
    "inspire-scholarship": SchemeDetailedEntry(
        eligibility_en=(
            "Students aged 17 to 22 years pursuing B.Sc., B.S., or Integrated M.Sc./M.S. "
            "in Basic/Natural Sciences (Physics, Chemistry, Maths, Biology, etc.) who are in "
            "the top 1% of Class XII Boards, ranked in the top 10,000 in JEE/NEET, or "
            "KVPY/NTSE/JBNSTS/International Olympiad scholars."
        ),
        eligibility_te=(
            "17-22 ఏళ్ల మధ్య ఉండి బేసిక్ & నేచురల్ సైన్సెస్ (B.Sc./Integrated M.Sc.) "
            "చదువుతూ 12వ తరగతి బోర్డులో టాప్ 1% లో ఉన్నవారు లేదా JEE/NEET లో టాప్ 10,000 "
            "ర్యాంకు లేదా KVPY/NTSE/ఒలింపియాడ్ విజేతలు అర్హులు."
        ),
        eligibility_hi=(
            "17-22 वर्ष के छात्र जो बेसिक/नेचुरल साइंस (B.Sc./Integrated M.Sc.) में पढ़ते "
            "हैं और 12वीं बोर्ड में शीर्ष 1% में हैं, या JEE/NEET में शीर्ष 10,000 रैंक, "
            "अथवा KVPY/NTSE/ओलंपियाड स्कॉलर हैं, पात्र हैं।"
        ),
        benefits_en=(
            "₹80,000 per annum: ₹5,000/month (₹60,000/year) scholarship plus ₹20,000/year "
            "summer mentorship grant for research attachment."
        ),
        benefits_te=(
            "ఏడాదికి మొత్తం ₹80,000 (నెలకు ₹5,000 చొప్పున ₹60,000 స్కాలర్‌షిప్ మరియు "
            "₹20,000 వేసవి పరిశోధన మెంటర్‌షిప్ గ్రాంట్) అందిస్తుంది."
        ),
        benefits_hi=(
            "₹80,000 प्रति वर्ष: ₹60,000/वर्ष (₹5,000/माह) छात्रवृत्ति तथा ₹20,000/वर्ष "
            "समर रिसर्च मेंटरशिप अनुदान मिलता है।"
        ),
        steps_en=(
            "Apply online during active calls at https://online-inspire.gov.in/ with "
            "Class XII marksheet/rank proof, principal/registrar-endorsed college "
            "enrollment certificate, and DBT bank details."
        ),
        steps_te=(
            "https://online-inspire.gov.in/ లో 12వ తరగతి మార్కుల జాబితా/ర్యాంకు, కళాశాల "
            "ఎండార్స్‌మెంట్ సర్టిఫికేట్ మరియు బ్యాంకు వివరాలతో ఆన్‌లైన్ దరఖాస్తు చేయండి."
        ),
        steps_hi=(
            "https://online-inspire.gov.in/ पर ऑनलाइन आवेदन करें और 12वीं अंकतालिका/रैंक "
            "प्रमाण, कॉलेज नामांकन एंडोर्समेंट व बैंक विवरण अपलोड करें।"
        ),
    ),
    "jal-jeevan-mission": SchemeDetailedEntry(
        eligibility_en=(
            "All rural households, schools, and Anganwadi centres across India are covered "
            "under Functional Household Tap Connection (FHTC) implementation."
        ),
        eligibility_te=(
            "భారతదేశంలోని అన్ని గ్రామీణ గృహాలు, పాఠశాలలు మరియు అంగన్‌వాడీ కేంద్రాలు "
            "ఇంటింటికీ నల్లా నీటి కనెక్షన్ (FHTC) కింద వర్తిస్తాయి."
        ),
        eligibility_hi=(
            "भारत के सभी ग्रामीण परिवार, स्कूल और आंगनवाड़ी केंद्र हर घर नल जल कनेक्शन "
            "(FHTC) के अंतर्गत आच्छादित हैं।"
        ),
        benefits_en=(
            "Aims to supply 55 litres per capita per day of safe potable tap water to "
            "every rural home, track village tap coverage, and monitor water quality."
        ),
        benefits_te=(
            "ప్రతి గ్రామీణ ఇంటికి నల్లా ద్వారా రోజుకు మనిషికి 55 లీటర్ల శుద్ధ తాగునీరు, "
            "పాఠశాలలు/అంగన్‌వాడీలకు నీటి సరఫరా మరియు నీటి నాణ్యత పరీక్షలు అందిస్తుంది."
        ),
        benefits_hi=(
            "प्रत्येक ग्रामीण घर में नल से 55 लीटर प्रति व्यक्ति प्रतिदिन स्वच्छ पेयजल "
            "आपूर्ति व जल गुणवत्ता निगरानी सुनिश्चित करता है।"
        ),
        steps_en=(
            "To check your village coverage: open https://jaljeevanmission.gov.in/ "
            "(or ejalshakti.gov.in/jjmreport -> Village Profile), select State, District, "
            "Block, Panchayat, and Village to view household tap percentages, school/AWC "
            "status, and water quality reports."
        ),
        steps_te=(
            "మీ గ్రామం కవరేజీ తనిఖీ చేయడానికి: https://jaljeevanmission.gov.in/ (లేదా "
            "ejalshakti.gov.in/jjmreport -> Village Profile) లో రాష్ట్రం, జిల్లా, బ్లాక్, "
            "పంచాయతీ మరియు గ్రామం ఎంచుకుని ఇంటి నల్లాల శాతం & నీటి నాణ్యత చూడండి."
        ),
        steps_hi=(
            "अपने गाँव की कवरेज जांचने हेतु https://jaljeevanmission.gov.in/ (या "
            "ejalshakti.gov.in/jjmreport -> Village Profile) खोलकर राज्य, जिला, ब्लॉक, "
            "पंचायत व गाँव चुनें और नल कनेक्शन प्रगति व जल जांच रिपोर्ट देखें।"
        ),
    ),
    "janani-shishu-suraksha-karyakram": SchemeDetailedEntry(
        eligibility_en=(
            "Universal entitlement for ALL pregnant women delivering in public health "
            "institutions and ALL sick newborns/infants up to 1 year of age, irrespective "
            "of income or caste."
        ),
        eligibility_te=(
            "ఆదాయం లేదా కులంతో సంబంధం లేకుండా ప్రభుత్వ ఆసుపత్రులకు వచ్చే గర్భిణీ స్త్రీలందరూ "
            "మరియు 1 సంవత్సరం లోపు అనారోగ్యంతో ఉన్న శిశువులందరూ ఉచిత సేవలకు అర్హులు."
        ),
        eligibility_hi=(
            "आय या जाति के भेदभाव के बिना सरकारी स्वास्थ्य केंद्रों में आने वाली सभी गर्भवती "
            "महिलाएँ तथा 1 वर्ष तक के सभी बीमार नवजात/शिशु इसके पात्र हैं।"
        ),
        benefits_en=(
            "Guarantees 100% free and cashless delivery (normal and C-section), free drugs, "
            "consumables, diagnostics, blood, hospital diet, zero user charges, and free "
            "to-and-fro transport for pregnant women and sick infants up to 1 year."
        ),
        benefits_te=(
            "ప్రభుత్వ ఆసుపత్రులలో సాధారణ/సిజేరియన్ ప్రసవం, మందులు, పరీక్షలు, రక్తం, ఆహారం, "
            "ఇంటి నుండి ఆసుపత్రికి & తిరిగి ఇంటికి రవాణా (1 ఏడాది లోపు శిశువులకు కూడా) "
            "పూర్తిగా ఉచితంగా మరియు నగదు రహితంగా అందిస్తుంది."
        ),
        benefits_hi=(
            "सरकारी अस्पतालों में सामान्य व सिजेरियन प्रसव, दवाइयाँ, जांच, रक्त, आहार, "
            "अस्पताल शुल्क से छूट तथा घर से अस्पताल आने-जाने का परिवहन (1 वर्ष तक के बीमार "
            "शिशु सहित) पूरी तरह निःशुल्क मिलता है।"
        ),
        steps_en=(
            "Visit any Government hospital, CHC, or PHC for antenatal check-ups, delivery, "
            "or newborn care (or coordinate through your local ASHA worker; details at "
            "https://nhm.gov.in/)."
        ),
        steps_te=(
            "ప్రసవం లేదా శిశు చికిత్స కోసం మీ సమీప ప్రభుత్వ ఆసుపత్రి/PHC ని సందర్శించండి "
            "లేదా ఆశా కార్యకర్త సహాయం తీసుకోండి (https://nhm.gov.in/)."
        ),
        steps_hi=(
            "प्रसव या शिशु उपचार हेतु नजदीकी सरकारी अस्पताल/PHC जाएँ या स्थानीय आशा "
            "कार्यकर्ता से संपर्क करें (https://nhm.gov.in/)।"
        ),
    ),
    "janani-suraksha-yojana": SchemeDetailedEntry(
        eligibility_en=(
            "In Low-Performing States (LPS), all pregnant women delivering in government "
            "or accredited private health facilities are eligible regardless of age/parity. "
            "In High-Performing States (HPS), BPL, SC, and ST pregnant women qualify."
        ),
        eligibility_te=(
            "తక్కువ ప్రసూతి పనితీరు గల రాష్ట్రాలలో (LPS) ప్రభుత్వ లేదా గుర్తింపు పొందిన "
            "ఆసుపత్రులలో ప్రసవించే గర్భిణీ స్త్రీలందరూ అర్హులు; అధిక పనితీరు రాష్ట్రాలలో "
            "(HPS) BPL, SC మరియు ST గర్భిణీ స్త్రీలు అర్హులు."
        ),
        eligibility_hi=(
            "कम प्रदर्शन वाले राज्यों (LPS) में सरकारी या मान्यता प्राप्त निजी अस्पतालों "
            "में प्रसव कराने वाली सभी गर्भवती महिलाएँ पात्र हैं; उच्च प्रदर्शन वाले राज्यों "
            "(HPS) में BPL, SC और ST गर्भवती महिलाएँ पात्र हैं।"
        ),
        benefits_en=(
            "Conditional cash transfer via DBT (typically ₹1,400 rural baseline in LPS, "
            "varying by state/urban area) for institutional delivery, plus ASHA incentive "
            "support for antenatal checkups and escorting mothers."
        ),
        benefits_te=(
            "ఆసుపత్రి ప్రసవానికి DBT ద్వారా నగదు ప్రోత్సాహకం (రాష్ట్రం/గ్రామీణ-పట్టణ "
            "నియమాల ప్రకారం సాధారణంగా ₹1,400 వరకు) మరియు ఆశా కార్యకర్త తోడ్పాటు లభిస్తుంది."
        ),
        benefits_hi=(
            "संस्थागत प्रसव के लिए DBT द्वारा नकद सहायता (राज्य व ग्रामीण/शहरी क्षेत्र के "
            "अनुसार सामान्यतः ग्रामीण ₹1,400) तथा आशा कार्यकर्ता का सहयोग मिलता है।"
        ),
        steps_en=(
            "Register pregnancy with your ANM/ASHA worker using the Mother & Child "
            "Protection (MCP) card, deliver at a government/accredited facility, and submit "
            "DBT bank details (https://nhm.gov.in/)."
        ),
        steps_te=(
            "MCP కార్డుతో ANM/ఆశా కార్యకర్త వద్ద గర్భధారణ నమోదు చేసి, ప్రభుత్వ/అధీకృత "
            "ఆసుపత్రిలో ప్రసవం తర్వాత బ్యాంకు వివరాలు ఇవ్వండి (https://nhm.gov.in/)."
        ),
        steps_hi=(
            "MCP कार्ड के साथ ANM/आशा के पास पंजीकरण कराएँ, सरकारी/मान्यता प्राप्त अस्पताल "
            "में प्रसव कराएँ और DBT बैंक विवरण दें (https://nhm.gov.in/)।"
        ),
    ),
    "kisan-credit-card": SchemeDetailedEntry(
        eligibility_en=(
            "Individual owner-cultivator farmers, joint borrowers, tenant farmers, oral "
            "lessees, sharecroppers, SHGs/JLGs of farmers, and farmers in animal "
            "husbandry, dairy, poultry, or fisheries."
        ),
        eligibility_te=(
            "భూమి ఉన్న రైతులు, కౌలు రైతులు, వాటాదారులు, రైతు SHG/JLG బృందాలు అలాగే "
            "పాడి, పశుపోషణ మరియు మత్స్య రైతులు అర్హులు."
        ),
        eligibility_hi=(
            "भूमि मालिक किसान, किरायेदार/बटाईदार किसान, किसान SHG/JLG तथा पशुपालन, "
            "डेयरी, मुर्गीपालन व मत्स्य पालन से जुड़े किसान पात्र हैं।"
        ),
        benefits_en=(
            "Short-term crop loans at 7% p.a. interest with an additional 3% Prompt "
            "Repayment Incentive for timely repayment (effective 4% p.a. on loans up to "
            "₹3 Lakh), plus collateral-free KCC limits up to ₹2 Lakh per RBI norms."
        ),
        benefits_te=(
            "₹3 లక్షల వరకు స్వల్పకాలిక పంట రుణాలపై 7% వడ్డీ, సకాలంలో తిరిగి చెల్లిస్తే "
            "అదనపు 3% రాయితీతో కేవలం 4% నికర వడ్డీ మాత్రమే వర్తిస్తుంది (₹2 లక్షల వరకు "
            "కొలేటరల్ అవసరం లేదు)."
        ),
        benefits_hi=(
            "₹3 लाख तक के अल्पकालिक फसल ऋण पर 7% वार्षिक ब्याज व समय पर भुगतान करने पर "
            "3% अतिरिक्त प्रोत्साहन छूट (प्रभावी 4% वार्षिक ब्याज) और ₹2 लाख तक बिना "
            "गारंटी ऋण सीमा मिलती है।"
        ),
        steps_en=(
            "Apply offline at any commercial, RRB, or cooperative bank branch or CSC, or "
            "online via Jan Samarth / bank portals / https://www.myscheme.gov.in/ with ID, "
            "address proof, and land ownership or tenancy records."
        ),
        steps_te=(
            "మీ సమీప బ్యాంకు శాఖ/CSC లో లేదా Jan Samarth / https://www.myscheme.gov.in/ "
            "ద్వారా గుర్తింపు, చిరునామా మరియు భూమి/కౌలు పత్రాలతో దరఖాస్తు చేయండి."
        ),
        steps_hi=(
            "नजदीकी बैंक शाखा या CSC पर या ऑनलाइन जन समर्थ / https://www.myscheme.gov.in/ "
            "के माध्यम से पहचान, पता व भूमि/पट्टा दस्तावेज़ के साथ आवेदन करें।"
        ),
    ),
    "lakhpati-didi-initiative": SchemeDetailedEntry(
        eligibility_en=(
            "Rural women who are active members of Self-Help Groups (SHGs) under DAY-NRLM "
            "aiming to build sustainable farm or non-farm livelihoods."
        ),
        eligibility_te=(
            "DAY-NRLM కింద స్వయం సహాయక సంఘాలలో (SHGలు) చురుకుగా ఉన్న గ్రామీణ మహిళలు "
            "స్థిరమైన జీవనోపాధి కోసం అర్హులు."
        ),
        eligibility_hi=(
            "DAY-NRLM के अंतर्गत स्वयं सहायता समूहों (SHG) की सक्रिय ग्रामीण महिला सदस्य "
            "सतत आजीविका बढ़ाने हेतु पात्र हैं।"
        ),
        benefits_en=(
            "Supports rural SHG women to earn a sustainable annual household income of "
            "₹1,00,000+ (₹10,000+/month across four agricultural/business cycles) through "
            "skill training, financial literacy, enterprise mentoring, and bank credit."
        ),
        benefits_te=(
            "SHG మహిళలకు నైపుణ్య శిక్షణ, ఆర్థిక అక్షరాస్యత, బ్యాంకు రుణ అనుసంధానం ద్వారా "
            "కుటుంబానికి ఏడాదికి కనీసం ₹1,00,000 (నెలకు ₹10,000+) స్థిర ఆదాయం వచ్చేలా "
            "మద్దతు అందిస్తుంది."
        ),
        benefits_hi=(
            "कौशल प्रशिक्षण, वित्तीय साक्षरता, उद्यम मार्गदर्शन व बैंक ऋण लिंकेज द्वारा "
            "ग्रामीण SHG महिलाओं को सालाना ₹1,00,000+ (₹10,000+/माह) की स्थायी आय "
            "अर्जित करने में मदद करती है।"
        ),
        steps_en=(
            "Join or work through your local DAY-NRLM Self-Help Group (SHG), Village "
            "Organization (VO), or Cluster Level Federation (CLF) via your Block Mission "
            "office (https://nrlm.gov.in/)."
        ),
        steps_te=(
            "మీ గ్రామ DAY-NRLM స్వయం సహాయక సంఘం (SHG), గ్రామ సంఘం (VO) లేదా మండల CLF "
            "ద్వారా జీవనోపాధి ప్రణాళికతో చేరండి (https://nrlm.gov.in/)."
        ),
        steps_hi=(
            "अपने गाँव के DAY-NRLM स्वयं सहायता समूह (SHG), ग्राम संगठन (VO) या क्लस्टर "
            "स्तरीय संघ (CLF) के माध्यम से जुड़ें (https://nrlm.gov.in/)।"
        ),
    ),
    "mgnrega": SchemeDetailedEntry(
        eligibility_en=(
            "Every rural household whose adult members (18 years or older) volunteer to do "
            "unskilled manual work (no BPL or income cap applies)."
        ),
        eligibility_te=(
            "నైపుణ్యం అవసరం లేని శారీరక శ్రమ చేయడానికి సిద్ధంగా ఉన్న 18 ఏళ్లు పైబడిన "
            "వయోజనులు ఉన్న ఏ గ్రామీణ కుటుంబమైనా అర్హమే (BPL/ఆదాయ పరిమితి లేదు)."
        ),
        eligibility_hi=(
            "हर ग्रामीण परिवार जिसके वयस्क सदस्य (18 वर्ष या उससे अधिक) अकुशल शारीरिक "
            "श्रम करने के इच्छुक हैं, पात्र हैं (कोई BPL या आय सीमा नहीं है)।"
        ),
        benefits_en=(
            "Legally guarantees at least 100 days of wage employment per financial year per "
            "rural household, DBT wages, work within 5 km (or travel allowance), and an "
            "unemployment allowance if work is not allotted within 15 days of demand."
        ),
        benefits_te=(
            "ప్రతి ఆర్థిక సంవత్సరంలో కుటుంబానికి కనీసం 100 రోజుల వేతన ఉపాధి హామీ, DBT "
            "వేతనాలు, 5 కి.మీ. లోపు పని మరియు 15 రోజుల్లో పని ఇవ్వకపోతే నిరుద్యోగ భృతి లభిస్తుంది."
        ),
        benefits_hi=(
            "प्रति ग्रामीण परिवार प्रति वित्त वर्ष कम से कम 100 दिन का मजदूरी रोजगार, "
            "DBT वेतन, 5 किमी के भीतर काम और 15 दिन में काम न मिलने पर बेरोजगारी भत्ता मिलता है।"
        ),
        steps_en=(
            "Apply (orally or in writing) to your Gram Panchayat with Aadhaar and bank "
            "details for a free household Job Card, then submit a demand for work; check "
            "muster rolls and payments at https://nrega.nic.in/."
        ),
        steps_te=(
            "ఉచిత జాబ్ కార్డు కోసం మీ గ్రామ పంచాయతీలో ఆధార్ & బ్యాంకు వివరాలతో దరఖాస్తు "
            "చేసి పని అభ్యర్థించండి; చెల్లింపులు https://nrega.nic.in/ లో చూడండి."
        ),
        steps_hi=(
            "निःशुल्क जॉब कार्ड के लिए ग्राम पंचायत में आधार व बैंक विवरण के साथ आवेदन करें "
            "और काम मांगें; मस्टर रोल व भुगतान https://nrega.nic.in/ पर देखें।"
        ),
    ),
    "mission-shakti": SchemeDetailedEntry(
        eligibility_en=(
            "Women and girls across India, including women in distress/violence, pregnant "
            "and lactating mothers, and working women needing safe shelter or creche care."
        ),
        eligibility_te=(
            "దేశంలోని మహిళలు మరియు బాలికలు, హింస/కష్టాల్లో ఉన్న మహిళలు, గర్భిణీ/పాలిచ్చే "
            "తల్లులు మరియు ఉద్యోగినులు ఈ మిషన్ సేవలకు అర్హులు."
        ),
        eligibility_hi=(
            "देश की महिलाएँ व बालिकाएँ, हिंसा/संकट से प्रभावित महिलाएँ, गर्भवती/स्तनपान "
            "कराने वाली माताएँ तथा कामकाजी महिलाएँ इसके अंतर्गत सेवाओं की पात्र हैं।"
        ),
        benefits_en=(
            "Umbrella women's mission with two verticals: Sambal (One Stop Centres, 24x7 "
            "Women Helpline 181, Beti Bachao Beti Padhao, Nari Adalat for safety) and "
            "Samarthya (PMMVY maternity benefit, Shakti Sadan relief homes, Sakhi Niwas "
            "hostels, Palna creches, and SANKALP)."
        ),
        benefits_te=(
            "రెండు విభాగాలు: సంబల్ (వన్ స్టాప్ సెంటర్లు, 24×7 మహిళా హెల్ప్‌లైన్ 181, "
            "బేటీ బచావో, నారీ అదాలత్) మరియు సామర్థ్య (PMMVY మాతృత్వ సహాయం, శక్తి సదన్ "
            "ఆశ్రయాలు, సఖి నివాస్ హాస్టళ్లు, పల్నా క్రెచ్‌లు)."
        ),
        benefits_hi=(
            "दो उप-योजनाएँ: संबल (वन स्टॉप सेंटर, 24x7 महिला हेल्पलाइन 181, बेटी बचाओ "
            "बेटी पढ़ाओ, नारी अदालत) और सामर्थ्य (PMMVY मातृत्व सहायता, शक्ति सदन, सखी "
            "निवास हॉस्टल, पालना क्रेच व संकल्प)।"
        ),
        steps_en=(
            "Call Women Helpline 181 for immediate support, visit your nearest district "
            "One Stop Centre / Sakhi Niwas, or apply under component schemes via local WCD "
            "offices and https://wcd.gov.in/."
        ),
        steps_te=(
            "తక్షణ సహాయం కోసం 181 హెల్ప్‌లైన్‌కు కాల్ చేయండి, జిల్లా వన్ స్టాప్ సెంటర్‌ను "
            "సందర్శించండి లేదా https://wcd.gov.in/ ద్వారా సమాచారం పొందండి."
        ),
        steps_hi=(
            "तत्काल सहायता हेतु हेल्पलाइन 181 पर कॉल करें, नजदीकी वन स्टॉप सेंटर जाएँ या "
            "https://wcd.gov.in/ पर विवरण देखें।"
        ),
    ),
    "mission-vatsalya": SchemeDetailedEntry(
        eligibility_en=(
            "Children in need of care and protection, orphans, missing/vulnerable "
            "children, children in conflict with law, and families seeking foster care, "
            "sponsorship, or adoption."
        ),
        eligibility_te=(
            "సంరక్షణ మరియు రక్షణ అవసరమైన పిల్లలు, అనాథలు, తప్పిపోయిన పిల్లలు మరియు ఫోస్టర్ "
            "కేర్, స్పాన్సర్‌షిప్ లేదా దత్తత కోరే కుటుంబాలకు వర్తిస్తుంది."
        ),
        eligibility_hi=(
            "देखभाल व सुरक्षा की आवश्यकता वाले बच्चे, अनाथ, लापता बच्चे तथा फोस्टर केयर, "
            "स्पॉन्सरशिप या दत्तक ग्रहण (गोद लेने) वाले परिवार इसके पात्र हैं।"
        ),
        benefits_en=(
            "Prioritizes family-based non-institutional care (foster care, sponsorship, "
            "transparent adoption via CARINGS), Child Welfare Committees (CWCs), Juvenile "
            "Justice Boards (JJBs), Child Care Institutions as last resort, and TrackChild "
            "missing-child tracking."
        ),
        benefits_te=(
            "కుటుంబ ఆధారిత సంరక్షణ (ఫోస్టర్ కేర్, స్పాన్సర్‌షిప్, CARINGS ద్వారా పారదర్శక "
            "దత్తత), జిల్లా బాలల సంక్షేమ కమిటీలు (CWC), ట్రాక్‌చైల్డ్ పోర్టల్ మరియు "
            "అత్యవసర బాలల రక్షణ సేవలు అందిస్తుంది."
        ),
        benefits_hi=(
            "परिवार-आधारित देखभाल (फोस्टर केयर, स्पॉन्सरशिप, CARINGS पोर्टल से पारदर्शी "
            "दत्तक ग्रहण), बाल कल्याण समितियाँ (CWC), ट्रैकचाइल्ड लापता खोज प्रणाली व "
            "चाइल्ड हेल्पलाइन सेवाएँ प्रदान करती है।"
        ),
        steps_en=(
            "Contact your District Child Protection Unit (DCPU) / Child Welfare Committee "
            "(CWC) or use the Mission Vatsalya portal (https://missionvatsalya.wcd.gov.in/ "
            "/ https://wcd.gov.in/) and CARINGS for adoption/sponsorship."
        ),
        steps_te=(
            "జిల్లా బాలల రక్షణ విభాగం (DCPU) / CWC ని సంప్రదించండి లేదా "
            "https://wcd.gov.in/ (Mission Vatsalya / CARINGS పోర్టల్) ద్వారా సేవలు పొందండి."
        ),
        steps_hi=(
            "जिला बाल संरक्षण इकाई (DCPU) / CWC से संपर्क करें या https://wcd.gov.in/ "
            "(Mission Vatsalya / CARINGS पोर्टल) के माध्यम से आवेदन करें।"
        ),
    ),
    "namo-drone-didi": SchemeDetailedEntry(
        eligibility_en=(
            "Women Self-Help Groups (SHGs) formed under DAY-NRLM selected in identified "
            "agricultural clusters, with at least one member eligible for free 15-day DGCA "
            "drone pilot training."
        ),
        eligibility_te=(
            "DAY-NRLM కింద ఎంపిక చేసిన వ్యవసాయ క్లస్టర్లలోని మహిళా స్వయం సహాయక సంఘాలు "
            "(SHGలు) అర్హులు; కనీసం ఒక సభ్యురాలికి ఉచిత 15 రోజుల డ్రోన్ పైలట్ శిక్షణ ఇస్తారు."
        ),
        eligibility_hi=(
            "DAY-NRLM के अंतर्गत चयनित कृषि क्लस्टर के महिला स्वयं सहायता समूह (SHG) पात्र "
            "हैं; कम से कम एक सदस्य को निःशुल्क 15-दिवसीय DGCA ड्रोन पायलट प्रशिक्षण मिलता है।"
        ),
        benefits_en=(
            "Provides 80% central financial subsidy up to ₹8.0 Lakh on the agricultural "
            "drone package (spare batteries, charger, 1-year insurance, 2-year AMC), 3% "
            "AIF interest subvention on the remaining loan, free 15-day pilot + 5-day "
            "assistant training, helping SHGs earn ₹1 Lakh+/year renting drones."
        ),
        benefits_te=(
            "వ్యవసాయ డ్రోన్ ప్యాకేజీపై 80% సబ్సిడీ (గరిష్టంగా ₹8.0 లక్షల వరకు), మిగిలిన "
            "రుణంపై 3% AIF వడ్డీ రాయితీ, ఉచిత 15 రోజుల పైలట్ శిక్షణ మరియు అదనపు ₹1 లక్ష+ "
            "వార్షిక ఆదాయ అవకాశం లభిస్తుంది."
        ),
        benefits_hi=(
            "कृषि ड्रोन पैकेज पर 80% सब्सिडी (अधिकतम ₹8.0 लाख तक), शेष ऋण पर 3% AIF "
            "ब्याज अनुदान, निःशुल्क 15-दिन पायलट + 5-दिन सहायक प्रशिक्षण और ₹1 लाख+ "
            "वार्षिक आय का अवसर मिलता है।"
        ),
        steps_en=(
            "Women SHGs should coordinate with their Cluster Level Federation (CLF), Gram "
            "Panchayat, or local Pradhan Mantri Kisan Samriddhi Kendra (PMKSK) for cluster "
            "selection (details: https://www.myscheme.gov.in/)."
        ),
        steps_te=(
            "మహిళా SHGలు తమ CLF, గ్రామ పంచాయతీ లేదా సమీప PMKSK కేంద్రం ద్వారా క్లస్టర్ "
            "ఎంపికలో పాల్గొనవచ్చు (https://www.myscheme.gov.in/)."
        ),
        steps_hi=(
            "महिला SHG अपने क्लस्टर संघ (CLF), ग्राम पंचायत या स्थानीय PMKSK केंद्र के "
            "माध्यम से क्लस्टर चयन प्रक्रिया में भाग लें (https://www.myscheme.gov.in/)।"
        ),
    ),
    "national-agriculture-market": SchemeDetailedEntry(
        eligibility_en=(
            "Farmers, FPOs, and licensed traders operating across APMC mandis integrated "
            "with the e-NAM platform."
        ),
        eligibility_te=(
            "e-NAM తో అనుసంధానమైన APMC మండిలలో వ్యాపారం చేసే రైతులు, FPOలు మరియు లైసెన్స్ "
            "పొందిన వ్యాపారులు అర్హులు."
        ),
        eligibility_hi=(
            "e-NAM से जुड़ी APMC मंडियों में व्यापार करने वाले किसान, FPO और लाइसेंसधारी "
            "व्यापारी पात्र हैं।"
        ),
        benefits_en=(
            "Networks APMC mandis nationwide into one unified electronic market, giving "
            "farmers real-time price discovery, transparent online bidding across mandis "
            "without middlemen, quality assaying, and direct bank settlement (UPI/NEFT)."
        ),
        benefits_te=(
            "దేశంలోని APMC మార్కెట్లను డిజిటల్‌గా అనుసంధానించి, రైతులకు నిజ-సమయ ధరల "
            "పారదర్శకత, మధ్యవర్తులు లేకుండా ఆన్‌లైన్ వేలం మరియు నేరుగా బ్యాంకు ఖాతాలోకి "
            "చెల్లింపు సౌకర్యం కల్పిస్తుంది."
        ),
        benefits_hi=(
            "देश भर की APMC मंडियों को जोड़कर किसानों को वास्तविक समय में मूल्य जानकारी, "
            "बिना बिचौलियों के पारदर्शी ऑनलाइन बोली, गुणवत्ता जांच और सीधे बैंक खाते में "
            "भुगतान दिलाता है।"
        ),
        steps_en=(
            "Register as a Farmer on https://www.enam.gov.in/ (or e-NAM app) with ID and "
            "bank details, complete KYC at your local APMC mandi, and upload/assay produce "
            "lots for online bidding."
        ),
        steps_te=(
            "https://www.enam.gov.in/ లో రైతుగా నమోదు చేసి స్థానిక APMC మండిలో KYC పూర్తి "
            "చేసి ఆన్‌లైన్ వేలంలో పంటను విక్రయించండి."
        ),
        steps_hi=(
            "https://www.enam.gov.in/ पर किसान पंजीकरण करें, अपनी स्थानीय APMC मंडी में "
            "KYC पूरा करें और ऑनलाइन बोली हेतु उपज सूचीबद्ध करें।"
        ),
    ),
    "national-aids-control-programme": SchemeDetailedEntry(
        eligibility_en=(
            "All citizens seeking confidential HIV counselling, testing, or treatment — "
            "lifelong ART care is provided free regardless of socio-economic background."
        ),
        eligibility_te=(
            "గోప్యమైన HIV కౌన్సిలింగ్, పరీక్ష లేదా చికిత్స కోరే పౌరులందరూ ఆదాయంతో "
            "సంబంధం లేకుండా ఉచిత జీవితకాల ART సేవలకు అర్హులు."
        ),
        eligibility_hi=(
            "गोपनीय HIV परामर्श, जांच या उपचार चाहने वाले सभी नागरिक बिना किसी आय सीमा "
            "के आजीवन निःशुल्क ART सेवाओं के पात्र हैं।"
        ),
        benefits_en=(
            "Provides 100% free confidential pre/post-test counselling and rapid HIV "
            "testing at ICTCs, lifelong free Antiretroviral Therapy (ART), CD4/viral load "
            "monitoring, TB/opportunistic infection care, and 24x7 toll-free helpline 1097."
        ),
        benefits_te=(
            "ICTC కేంద్రాలలో ఉచిత & గోప్యమైన కౌన్సిలింగ్ మరియు HIV పరీక్షలు, ART కేంద్రాలలో "
            "జీవితకాల ఉచిత మందులు, CD4/వైరల్ లోడ్ పరీక్షలు మరియు 24×7 హెల్ప్‌లైన్ 1097 "
            "సేవలు అందుబాటులో ఉంటాయి."
        ),
        benefits_hi=(
            "ICTC केंद्रों पर निःशुल्क व गोपनीय परामर्श एवं जांच, ART केंद्रों पर आजीवन "
            "निःशुल्क दवाइयाँ, CD4/वायरल लोड टेस्ट और 24x7 हेल्पलाइन 1097 उपलब्ध है।"
        ),
        steps_en=(
            "Call the 24x7 toll-free National HIV/AIDS Helpline 1097 or visit the nearest "
            "Government Hospital ICTC / ART Centre; facility info at https://naco.gov.in/."
        ),
        steps_te=(
            "24×7 టోల్-ఫ్రీ హెల్ప్‌లైన్ 1097 కు కాల్ చేయండి లేదా సమీప ప్రభుత్వ ఆసుపత్రిలోని "
            "ICTC / ART కేంద్రాన్ని సందర్శించండి (https://naco.gov.in/)."
        ),
        steps_hi=(
            "24x7 टोल-फ्री हेल्पलाइन 1097 पर कॉल करें या नजदीकी सरकारी अस्पताल के ICTC / "
            "ART केंद्र जाएँ (विवरण: https://naco.gov.in/)।"
        ),
    ),
    "national-apprenticeship-promotion-scheme": SchemeDetailedEntry(
        eligibility_en=(
            "Establishments/employers registered under the Apprentices Act, 1961 engaging "
            "youth apprentices (14-21+ years depending on trade) via the NAPS portal."
        ),
        eligibility_te=(
            "అప్రెంటిస్ చట్టం, 1961 కింద NAPS పోర్టల్‌లో నమోదు చేసుకున్న సంస్థలు/యజమానులు "
            "మరియు అర్హులైన యువ అప్రెంటిస్‌లు పాల్గొనవచ్చు."
        ),
        eligibility_hi=(
            "अप्रेंटिस अधिनियम, 1961 के तहत NAPS पोर्टल पर पंजीकृत नियोक्ता/संस्थान और "
            "निर्धारित योग्यता वाले युवा प्रशिक्षु पात्र हैं।"
        ),
        benefits_en=(
            "Government contributes up to 25% of monthly stipend (capped at ₹1,500/month "
            "per apprentice) directly to the apprentice's bank account via DBT (plus up to "
            "₹7,500 basic training cost support where applicable); apprentices are exempt "
            "from employer EPF/ESI/gratuity liabilities."
        ),
        benefits_te=(
            "ప్రభుత్వం ప్రతి అప్రెంటిస్ నెలవారీ స్టైపెండ్‌లో 25% వరకు (గరిష్టంగా నెలకు "
            "₹1,500) DBT ద్వారా చెల్లిస్తుంది; అప్రెంటిస్‌లకు EPF/ESI/గ్రాట్యుటీ "
            "బాధ్యతల నుండి యజమానులకు మినహాయింపు ఉంటుంది."
        ),
        benefits_hi=(
            "सरकार प्रति प्रशिक्षु मासिक स्टाइपेंड का 25% (अधिकतम ₹1,500/माह) DBT द्वारा "
            "सीधे प्रशिक्षु को देती है; नियोक्ता को EPF/ESI/ग्रेच्युटी दायित्व से छूट मिलती है।"
        ),
        steps_en=(
            "Employer steps: register as an Establishment on "
            "https://www.apprenticeshipindia.gov.in/ with TAN/PAN/CIN/GST, post trade "
            "vacancies, sign digital apprenticeship contracts, and pay full monthly stipend "
            "so Aadhaar-eKYC apprentices receive DBT support."
        ),
        steps_te=(
            "యజమానులు https://www.apprenticeshipindia.gov.in/ లో TAN/PAN/GST తో "
            "ఎస్టాబ్లిష్‌మెంట్‌గా నమోదు చేసి ఖాళీలను పోస్ట్ చేసి డిజిటల్ ఒప్పందాలు "
            "సంతకం చేయాలి."
        ),
        steps_hi=(
            "नियोक्ता https://www.apprenticeshipindia.gov.in/ पर TAN/PAN/GST के साथ "
            "पंजीकरण करें, पद प्रकाशित करें, डिजिटल अनुबंध बनाएँ और मासिक स्टाइपेंड दें।"
        ),
    ),
    "national-career-service": SchemeDetailedEntry(
        eligibility_en=(
            "All job seekers, students, skilled workers, employers, and career counsellors "
            "across India."
        ),
        eligibility_te=(
            "భారతదేశం అంతటా ఉన్న ఉద్యోగార్ధులు, విద్యార్థులు, నైపుణ్య కార్మికులు మరియు "
            "యజమానులందరూ ఉచితంగా నమోదు చేసుకోవచ్చు."
        ),
        eligibility_hi=(
            "देश भर के सभी नौकरी चाहने वाले, छात्र, कुशल कामगार व नियोक्ता निःशुल्क "
            "पंजीकरण कर सकते हैं।"
        ),
        benefits_en=(
            "Provides a unique NCS ID for matching domestic and international job "
            "vacancies, virtual job fairs, resume building, free career counselling, and "
            "skill-training information (toll-free helpline 1514)."
        ),
        benefits_te=(
            "జాతీయ మరియు అంతర్జాతీయ ఉద్యోగ అవకాశాలు, వర్చువల్ జాబ్ ఫెయిర్‌లు, రెజ్యూమే "
            "తయారీ, కెరీర్ కౌన్సిలింగ్ మరియు నైపుణ్య శిక్షణ సమాచారం అందిస్తుంది (హెల్ప్‌లైన్: 1514)."
        ),
        benefits_hi=(
            "देश-विदेश की नौकरी खोज, वर्चुअल जॉब फेयर, रेज़्यूमे निर्माण, करियर परामर्श "
            "व कौशल प्रशिक्षण की जानकारी देता है (टोल-फ्री हेल्पलाइन: 1514)।"
        ),
        steps_en=(
            "Visit https://www.ncs.gov.in/, click Jobseeker -> Register, authenticate via "
            "UAN / e-Shram / PAN / DigiLocker / mobile OTP, fill education, skills, and "
            "experience details to receive your NCS ID."
        ),
        steps_te=(
            "https://www.ncs.gov.in/ లో Jobseeker -> Register క్లిక్ చేసి UAN/e-Shram/"
            "PAN/OTP ద్వారా ధృవీకరించి విద్య & నైపుణ్య వివరాలు నమోదు చేయండి."
        ),
        steps_hi=(
            "https://www.ncs.gov.in/ पर Jobseeker -> Register चुनें, UAN/e-Shram/PAN/"
            "मोबाइल OTP से सत्यापन करें और शिक्षा व कौशल विवरण भरकर NCS ID प्राप्त करें।"
        ),
    ),
    "national-fellowship-for-sc-students": SchemeDetailedEntry(
        eligibility_en=(
            "Scheduled Caste (SC) students with valid State/UT caste certificates "
            "admitted to regular full-time M.Phil. or Ph.D. courses at UGC-recognized "
            "universities/institutions, who have qualified UGC-NET-JRF or UGC-CSIR NET-JRF "
            "(merit-based, 2,000 fresh slots/year, no separate family income ceiling)."
        ),
        eligibility_te=(
            "చెల్లుబాటు అయ్యే SC కుల ధృవీకరణ పత్రం ఉండి, UGC గుర్తింపు పొందిన విశ్వవిద్యాలయంలో "
            "రెగ్యులర్ M.Phil./Ph.D. లో ప్రవేశం పొంది, UGC-NET-JRF లేదా CSIR-NET-JRF అర్హత "
            "సాధించిన విద్యార్థులు అర్హులు (ఆదాయ పరిమితి లేదు; ఏడాదికి 2,000 స్లాట్లు)."
        ),
        eligibility_hi=(
            "मान्य SC प्रमाण पत्र धारक छात्र जो UGC-मान्यता प्राप्त विश्वविद्यालय में नियमित "
            "पूर्णकालिक M.Phil. या Ph.D. कर रहे हैं और UGC-NET-JRF या UGC-CSIR NET-JRF "
            "उत्तीर्ण हैं, पात्र हैं (मेरिट आधारित 2,000 नए स्लॉट; अलग आय सीमा नहीं)।"
        ),
        benefits_en=(
            "Provides JRF/SRF monthly research fellowship, contingency grant, and HRA as "
            "applicable for up to 5 years of M.Phil./Ph.D. research."
        ),
        benefits_te=(
            "M.Phil./Ph.D. పరిశోధన కోసం గరిష్టంగా 5 సంవత్సరాల వరకు JRF/SRF నెలవారీ "
            "ఫెలోషిప్, కంటింజెన్సీ గ్రాంట్ మరియు HRA సహాయం లభిస్తుంది."
        ),
        benefits_hi=(
            "M.Phil./Ph.D. शोध के लिए अधिकतम 5 वर्षों तक मासिक JRF/SRF फेलोशिप, "
            "आकस्मिक अनुदान और नियमानुसार HRA मिलता है।"
        ),
        steps_en=(
            "Qualify UGC-NET / CSIR-NET under NFSC merit list, enroll in a UGC-recognized "
            "full-time M.Phil./Ph.D., and upload university joining endorsement on the "
            "designated fellowship portal (info: https://socialjustice.gov.in/)."
        ),
        steps_te=(
            "UGC-NET/CSIR-NET అర్హత సాధించి UGC విశ్వవిద్యాలయంలో M.Phil./Ph.D. చేరిన "
            "తర్వాత విశ్వవిద్యాలయ ధృవీకరణతో పోర్టల్‌లో సమర్పించండి (https://socialjustice.gov.in/)."
        ),
        steps_hi=(
            "UGC-NET/CSIR-NET उत्तीर्ण कर मान्यता प्राप्त विश्वविद्यालय में प्रवेश लें व "
            "विभाग के अनुमोदन से फेलोशिप पोर्टल पर जमा करें (https://socialjustice.gov.in/)।"
        ),
    ),
    "national-food-security-act": SchemeDetailedEntry(
        eligibility_en=(
            "Eligible households identified under State/UT Priority Household (PHH) or "
            "Antyodaya Anna Yojana (AAY) ration categories (covering up to 75% rural and "
            "50% urban population)."
        ),
        eligibility_te=(
            "రాష్ట్ర/కేంద్రపాలిత ప్రాంత నియమాల ప్రకారం PHH లేదా అంత్యోదయ (AAY) రేషన్ "
            "కార్డులు కలిగిన అర్హులైన కుటుంబాలు అర్హులు."
        ),
        eligibility_hi=(
            "राज्य/केंद्रशासित प्रदेश द्वारा चिन्हित प्राथमिकता परिवार (PHH) या अंत्योदय "
            "अन्न योजना (AAY) राशन कार्ड धारक परिवार पात्र हैं।"
        ),
        benefits_en=(
            "Legal right to subsidized food grains through Fair Price Shops: AAY "
            "households receive 35 kg per household/month and PHH households receive 5 kg "
            "per person/month."
        ),
        benefits_te=(
            "రేషన్ దుకాణాల ద్వారా అంత్యోదయ (AAY) కుటుంబాలకు నెలకు 35 కిలోలు మరియు ప్రాధాన్య "
            "(PHH) కుటుంబాలలో ప్రతి వ్యక్తికి నెలకు 5 కిలోల ఆహార ధాన్యాల హక్కు లభిస్తుంది."
        ),
        benefits_hi=(
            "उचित मूल्य की दुकानों से AAY परिवारों को 35 किग्रा/परिवार/माह और PHH परिवारों "
            "को 5 किग्रा/व्यक्ति/माह सब्सिडी वाला खाद्यान्न प्राप्त करने का कानूनी अधिकार है।"
        ),
        steps_en=(
            "Apply for a PHH/AAY ration card via your State Food & Civil Supplies portal, "
            "collect monthly rations at any Fair Price Shop via e-PoS authentication, and "
            "track entitlements on https://nfsa.gov.in/ or the Mera Ration mobile app."
        ),
        steps_te=(
            "రాష్ట్ర పౌరసరఫరాల పోర్టల్‌లో రేషన్ కార్డుకు దరఖాస్తు చేసి రేషన్ షాపులో "
            "e-PoS ద్వారా ధాన్యం పొందండి; వివరాలకు https://nfsa.gov.in/ లేదా Mera Ration "
            "యాప్ చూడండి."
        ),
        steps_hi=(
            "राज्य खाद्य एवं रसद पोर्टल पर राशन कार्ड हेतु आवेदन करें, उचित मूल्य की दुकान "
            "पर e-PoS से खाद्यान्न लें और https://nfsa.gov.in/ या Mera Ration ऐप पर देखें।"
        ),
    ),
    "national-food-security-mission": SchemeDetailedEntry(
        eligibility_en=(
            "Farmers cultivating rice, wheat, pulses, coarse cereals, and nutri-cereals/"
            "millets in districts covered under NFSM/NFSNM."
        ),
        eligibility_te=(
            "వరి, గోధుమలు, పప్పుధాన్యాలు మరియు చిరుధాన్యాలు సాగు చేసే అర్హులైన "
            "జిల్లాల్లోని రైతులు ఈ మిషన్ సహాయానికి అర్హులు."
        ),
        eligibility_hi=(
            "NFSM जिलों में धान, गेहूँ, दलहन, मोटे अनाज व श्री अन्न (मिलेट्स) की खेती "
            "करने वाले किसान पात्र हैं।"
        ),
        benefits_en=(
            "Provides financial assistance for certified/high-yielding seeds & minikits, "
            "cluster frontline demonstrations, Integrated Nutrient & Pest Management "
            "(INM/IPM), soil restoration, and KVK farmer training."
        ),
        benefits_te=(
            "అధిక దిగుబడి/ధృవీకరించబడిన విత్తనాలు & మినీకిట్‌లపై సబ్సిడీ, క్లస్టర్ "
            "ప్రదర్శన క్షేత్రాలు, INM/IPM పోషక-సస్యరక్షణ మరియు KVK రైతు శిక్షణ అందిస్తుంది."
        ),
        benefits_hi=(
            "प्रमाणित उन्नत बीज व मिनीकिट सहायता, क्लस्टर फसल प्रदर्शन, समेकित पोषक/कीट "
            "प्रबंधन (INM/IPM) और KVK द्वारा किसान प्रशिक्षण प्रदान करता है।"
        ),
        steps_en=(
            "Contact your Mandal/District Agriculture Office or Krishi Vigyan Kendra (KVK) "
            "with land/crop details; guidelines and district coverage are at "
            "https://nfsm.gov.in/."
        ),
        steps_te=(
            "భూమి/పంట వివరాలతో మీ మండల/జిల్లా వ్యవసాయ కార్యాలయం లేదా KVK ని సంప్రదించండి "
            "(https://nfsm.gov.in/)."
        ),
        steps_hi=(
            "भूमि व फसल विवरण सहित अपने ब्लॉक/जिला कृषि कार्यालय या कृषि विज्ञान केंद्र "
            "(KVK) से संपर्क करें (https://nfsm.gov.in/)।"
        ),
    ),
    "national-health-mission": SchemeDetailedEntry(
        eligibility_en=(
            "All rural and urban citizens across India, prioritizing pregnant women, "
            "newborns, children, adolescents, and vulnerable households using public health "
            "facilities."
        ),
        eligibility_te=(
            "దేశంలోని గ్రామీణ & పట్టణ పౌరులందరూ (ముఖ్యంగా గర్భిణీలు, శిశువులు, పిల్లలు "
            "మరియు పేద కుటుంబాలు) ప్రభుత్వ ఆరోగ్య కేంద్రాల ద్వారా అర్హులు."
        ),
        eligibility_hi=(
            "देश के सभी ग्रामीण व शहरी नागरिक (विशेषकर गर्भवती महिलाएँ, नवजात, बच्चे व "
            "वंचित वर्ग) सरकारी स्वास्थ्य केंद्रों के माध्यम से पात्र हैं।"
        ),
        benefits_en=(
            "Delivers accessible public healthcare across Rural & Urban Health Missions: "
            "maternal/newborn/child/adolescent care (RMNCH+A), universal immunization, "
            "communicable & NCD control, free essential drugs/diagnostics, and ASHA "
            "community outreach."
        ),
        benefits_te=(
            "మాతా-శిశు-కిశోర ఆరోగ్య సేవలు (RMNCH+A), ఉచిత టీకాలు, అంటువ్యాధులు & దీర్ఘకాలిక "
            "వ్యాధుల నియంత్రణ, ఉచిత మందులు/పరీక్షలు మరియు ఆశా కార్యకర్తల సేవలు అందిస్తుంది."
        ),
        benefits_hi=(
            "ग्रामीण व शहरी स्वास्थ्य मिशन के तहत मातृ-शिशु-किशोर देखभाल (RMNCH+A), "
            "टीकाकरण, रोग नियंत्रण, निःशुल्क दवाएँ/जांच और आशा सेवाएँ उपलब्ध कराता है।"
        ),
        steps_en=(
            "Visit any nearby Government Sub-Centre, PHC, CHC, or District Hospital, or "
            "connect through your local ASHA worker; programme guidelines at "
            "https://nhm.gov.in/."
        ),
        steps_te=(
            "సమీప ప్రభుత్వ సబ్-సెంటర్, PHC, CHC లేదా జిల్లా ఆసుపత్రిని సందర్శించండి "
            "లేదా ఆశా కార్యకర్తను సంప్రదించండి (https://nhm.gov.in/)."
        ),
        steps_hi=(
            "नजदीकी उप-केंद्र, PHC, CHC या जिला अस्पताल जाएँ अथवा स्थानीय आशा कार्यकर्ता से "
            "जुड़ें (दिशानिर्देश: https://nhm.gov.in/)।"
        ),
    ),
    "national-livestock-mission": SchemeDetailedEntry(
        eligibility_en=(
            "Individuals, Self-Help Groups (SHGs), FPOs, JLGs, Farmer Cooperative "
            "Societies, and Section 8 companies starting poultry, sheep/goat, pig, or "
            "fodder entrepreneurship units."
        ),
        eligibility_te=(
            "కోళ్లు, గొర్రెలు/మేకలు, పందులు లేదా పశుగ్రాసం యూనిట్లు స్థాపించే వ్యక్తులు, "
            "SHGలు, FPOలు, JLGలు మరియు సహకార సంఘాలు అర్హులు."
        ),
        eligibility_hi=(
            "मुर्गीपालन, भेड़/बकरी पालन, सूअर पालन या चारा प्रसंस्करण इकाई स्थापित करने "
            "वाले व्यक्ति, SHG, FPO, JLG व सहकारी समितियाँ पात्र हैं।"
        ),
        benefits_en=(
            "50% back-ended credit-linked capital subsidy under NLM-EDP: up to ₹25 Lakh "
            "for rural poultry, ₹10-50 Lakh for sheep/goat farms, ₹15-30 Lakh for piggery, "
            "and up to ₹50 Lakh for silage/fodder processing units."
        ),
        benefits_te=(
            "50% బ్యాక్-ఎండెడ్ క్యాపిటల్ సబ్సిడీ: గ్రామీణ పౌల్ట్రీకి ₹25 లక్షల వరకు, "
            "గొర్రెలు/మేకలకు ₹10-50 లక్షలు, పందుల పెంపకానికి ₹15-30 లక్షలు మరియు "
            "పశుగ్రాస యూనిట్లకు ₹50 లక్షల వరకు సబ్సిడీ లభిస్తుంది."
        ),
        benefits_hi=(
            "50% बैक-एंडेड पूंजी सब्सिडी: ग्रामीण पोल्ट्री हेतु ₹25 लाख तक, भेड़/बकरी पालन "
            "हेतु ₹10-50 लाख, सूअर पालन हेतु ₹15-30 लाख तथा चारा/साइलेज इकाई हेतु ₹50 लाख "
            "तक सब्सिडी मिलती है।"
        ),
        steps_en=(
            "Prepare your livestock/fodder DPR and submit an online application through "
            "the SIDBI UdyamiMitra NLM portal (nlm.udyamimitra.in / guidelines at "
            "https://dahd.gov.in/) with bank consent."
        ),
        steps_te=(
            "పశుసంవర్ధక ప్రాజెక్ట్ నివేదికతో nlm.udyamimitra.in పోర్టల్‌లో ఆన్‌లైన్ "
            "దరఖాస్తు సమర్పించండి (వివరాలు: https://dahd.gov.in/)."
        ),
        steps_hi=(
            "पशुपालन परियोजना रिपोर्ट के साथ nlm.udyamimitra.in पोर्टल पर ऑनलाइन आवेदन "
            "करें (दिशानिर्देश: https://dahd.gov.in/)।"
        ),
    ),
    "national-means-cum-merit-scholarship": SchemeDetailedEntry(
        eligibility_en=(
            "Regular Class 8 students in Government, Government-aided, or local body "
            "schools who scored >=55% in Class 7 (50% for SC/ST) with parental annual "
            "income <= ₹3,50,000, and who qualify the State MAT+SAT exam (KV, JNV, "
            "Sainik, residential & private schools excluded)."
        ),
        eligibility_te=(
            "ప్రభుత్వ / ఎయిడెడ్ / స్థానిక సంస్థల పాఠశాలల్లో 8వ తరగతి చదువుతూ 7వ "
            "తరగతిలో కనీసం 55% మార్కులు (SC/ST లకు 50%) సాధించి, తల్లిదండ్రుల వార్షికాదాయం "
            "₹3,50,000 లోపు ఉండి రాష్ట్ర MAT+SAT పరీక్షలో ఉత్తీర్ణులైనవారు అర్హులు."
        ),
        eligibility_hi=(
            "सरकारी/सहायता प्राप्त/स्थानीय निकाय स्कूलों में कक्षा 8 के नियमित छात्र "
            "जिन्होंने कक्षा 7 में >=55% अंक (SC/ST हेतु 50%) पाए हों, पारिवारिक आय "
            "<= ₹3.50 लाख हो और राज्य की MAT+SAT परीक्षा उत्तीर्ण की हो, पात्र हैं।"
        ),
        benefits_en=(
            "₹12,000 per annum (₹1,000/month) for 4 years from Class 9 to Class 12 via "
            "DBT to prevent dropouts after Class 8."
        ),
        benefits_te=(
            "9వ తరగతి నుండి 12వ తరగతి వరకు నాలుగేళ్ల పాటు ఏడాదికి ₹12,000 (నెలకు "
            "₹1,000) DBT ద్వారా స్కాలర్‌షిప్ లభిస్తుంది."
        ),
        benefits_hi=(
            "कक्षा 9 से कक्षा 12 तक प्रति वर्ष ₹12,000 (₹1,000 प्रति माह) DBT के माध्यम से "
            "प्रदान किए जाते हैं।"
        ),
        steps_en=(
            "Appear for the State NMMS MAT+SAT exam through your school, then apply/"
            "renew via OTR on the National Scholarship Portal (https://scholarships.gov.in/) "
            "with income proof, marksheet, and bank passbook."
        ),
        steps_te=(
            "మీ పాఠశాల ద్వారా రాష్ట్ర NMMS పరీక్ష రాసి అర్హత సాధించిన తర్వాత "
            "https://scholarships.gov.in/ లో OTR ద్వారా దరఖాస్తు/పునరుద్ధరణ చేయండి."
        ),
        steps_hi=(
            "अपने स्कूल के माध्यम से राज्य NMMS परीक्षा उत्तीर्ण करें, फिर "
            "https://scholarships.gov.in/ पर OTR द्वारा आवेदन व नवीनीकरण करें।"
        ),
    ),
    "national-overseas-scholarship-for-sc-students": SchemeDetailedEntry(
        eligibility_en=(
            "Low-income students from Scheduled Castes (SC), DNT, Landless Agricultural "
            "Labourers, or Traditional Artisan families, aged below 35 years, with >=60% "
            "marks in Bachelor's (for Master's abroad) or Master's (for Ph.D. abroad), total "
            "family income <= ₹8 Lakh/year, holding an unconditional offer (priority for "
            "QS top-500 foreign universities)."
        ),
        eligibility_te=(
            "SC, DNT, భూమిలేని వ్యవసాయ కూలీలు లేదా సాంప్రదాయ వృత్తి కుటుంబాలకు చెంది, 35 "
            "ఏళ్ల లోపు వయస్సు, డిగ్రీ/పీజీలో >=60% మార్కులు, కుటుంబ వార్షికాదాయం ₹8 లక్షల "
            "లోపు ఉండి విదేశీ విశ్వవిద్యాలయ (QS టాప్-500 ప్రాధాన్యత) ఆఫర్ ఉన్నవారు అర్హులు."
        ),
        eligibility_hi=(
            "SC, विमुक्त/घुमंतू जनजाति (DNT), भूमिहीन खेतिहर मजदूर या पारंपरिक कारीगर "
            "परिवारों के 35 वर्ष से कम आयु के छात्र, जिन्होंने स्नातक/स्नातकोत्तर में >=60% "
            "अंक प्राप्त किए हों, पारिवारिक आय <= ₹8 लाख हो और विदेशी विश्वविद्यालय (QS "
            "टॉप-500 प्राथमिकता) का अनकंडीशनल ऑफर हो, पात्र हैं।"
        ),
        benefits_en=(
            "Covers full tuition fees, living/maintenance allowance, contingency grant, "
            "airfare, visa fees, and health insurance for pursuing Master's or Ph.D. "
            "degrees abroad."
        ),
        benefits_te=(
            "విదేశాలలో మాస్టర్స్ లేదా Ph.D. చదువుకోవడానికి పూర్తి ట్యూషన్ ఫీజు, "
            "జీవన భత్యం, విమాన ప్రయాణం, వీసా మరియు వైద్య బీమా ఖర్చులను ప్రభుత్వం భరిస్తుంది."
        ),
        benefits_hi=(
            "विदेश में मास्टर्स या Ph.D. करने हेतु पूरी ट्यूशन फीस, जीवन निर्वाह भत्ता, "
            "आकस्मिक अनुदान, हवाई टिकट, वीज़ा शुल्क व स्वास्थ्य बीमा कवर किया जाता है।"
        ),
        steps_en=(
            "Register and submit your application online at https://nosmsje.gov.in/ "
            "during selection cycles with unconditional foreign university offer letter, "
            "degree transcripts, income proof, and caste/category certificate."
        ),
        steps_te=(
            "https://nosmsje.gov.in/ పోర్టల్‌లో విదేశీ విశ్వవిద్యాలయ ఆఫర్ లేఖ, మార్కుల "
            "జాబితా, ఆదాయ & కుల పత్రాలతో ఆన్‌లైన్ దరఖాస్తు చేయండి."
        ),
        steps_hi=(
            "https://nosmsje.gov.in/ पोर्टल पर विदेशी विश्वविद्यालय के अनकंडीशनल ऑफर "
            "लेटर, अंकतालिका, आय व जाति प्रमाण पत्र के साथ ऑनलाइन आवेदन करें।"
        ),
    ),
    "national-scholarship-portal": SchemeDetailedEntry(
        eligibility_en=(
            "Students across India applying for Central Ministry, State, AICTE, or UGC "
            "scholarships who complete mandatory Aadhaar-linked One-Time Registration (OTR)."
        ),
        eligibility_te=(
            "కేంద్ర, రాష్ట్ర, AICTE లేదా UGC స్కాలర్‌షిప్‌లకు దరఖాస్తు చేసే విద్యార్థులందరూ "
            "తప్పనిసరి 14-అంకెల OTR నమోదు పూర్తి చేసి పోర్టల్ ఉపయోగించవచ్చు."
        ),
        eligibility_hi=(
            "केंद्रीय, राज्य, AICTE या UGC छात्रवृत्ति के इच्छुक सभी छात्र आधार-आधारित "
            "अनिवार्य वन-टाइम रजिस्ट्रेशन (OTR) पूरा कर पोर्टल उपयोग कर सकते हैं।"
        ),
        benefits_en=(
            "Single-window digital portal for discovering eligible scholarships, submitting "
            "fresh/renewal applications via 14-digit OTR ID, tracking verification stages, "
            "and receiving DBT payments tracked via PFMS."
        ),
        benefits_te=(
            "అర్హమైన స్కాలర్‌షిప్‌లను కనుగొనడానికి, OTR ID తో దరఖాస్తు చేయడానికి, కళాశాల/"
            "రాష్ట్ర ధృవీకరణ స్థితిని చూడటానికి మరియు PFMS ద్వారా చెల్లింపులు ట్రాక్ చేయడానికి "
            "ఏకైక పోర్టల్."
        ),
        benefits_hi=(
            "पात्र छात्रवृत्तियाँ खोजने, 14-अंकीय OTR ID से आवेदन करने, संस्थान/राज्य "
            "सत्यापन स्थिति जांचने और PFMS द्वारा DBT भुगतान ट्रैक करने का एकीकृत मंच।"
        ),
        steps_en=(
            "1) Visit https://scholarships.gov.in/ and complete 14-digit One-Time "
            "Registration (OTR) using Aadhaar/EID; 2) Browse eligible schemes and submit "
            "your application; 3) Log in under 'Check Your Status' (and PFMS 'Track Your "
            "Payment') to monitor verification and Aadhaar-seeded DBT payout."
        ),
        steps_te=(
            "1) https://scholarships.gov.in/ లో 14-అంకెల OTR పూర్తి చేసి పథకాలు ఎంచుకుని "
            "దరఖాస్తు చేయండి; 2) లాగిన్ అయ్యి 'Check Your Status' మరియు PFMS పోర్టల్‌లో "
            "ధృవీకరణ & చెల్లింపు స్థితిని తనిఖీ చేయండి."
        ),
        steps_hi=(
            "1) https://scholarships.gov.in/ पर आधार से 14-अंकीय OTR पूरा करें और "
            "छात्रवृत्ति खोजकर आवेदन करें; 2) 'Check Your Status' व PFMS पोर्टल पर "
            "सत्यापन और DBT भुगतान स्थिति देखें।"
        ),
    ),
    "national-small-industries-corporation-schemes": SchemeDetailedEntry(
        eligibility_en=(
            "Registered Micro, Small, and Medium Enterprises (MSMEs / Udyam-registered "
            "units) across manufacturing and services."
        ),
        eligibility_te=(
            "తయారీ మరియు సేవా రంగాలలో ఉద్యమ్ (Udyam) నమోదు చేసుకున్న సూక్ష్మ, చిన్న "
            "మరియు మధ్యతరహా సంస్థలు (MSMEలు) అర్హులు."
        ),
        eligibility_hi=(
            "विनिर्माण व सेवा क्षेत्र में उद्यम (Udyam) पंजीकृत सूक्ष्म, लघु और मध्यम "
            "उद्यम (MSME) पात्र हैं।"
        ),
        benefits_en=(
            "Key NSIC services: (1) Single Point Registration Scheme (SPRS) — EMD "
            "exemption & free government tender documents; (2) Raw Material Assistance "
            "(RMA) bulk procurement financing; (3) Bank Credit Facilitation; (4) Marketing "
            "Assistance for trade fairs/exhibitions; (5) MSME Saarthi digital services."
        ),
        benefits_te=(
            "ప్రధాన సేవలు: 1) SPRS — ప్రభుత్వ టెండర్లలో EMD మినహాయింపు & ఉచిత టెండర్ పత్రాలు, "
            "2) ముడి సరుకుల కొనుగోలు ఆర్థిక సహాయం (RMA), 3) బ్యాంకు రుణ సహాయం, 4) వాణిజ్య "
            "ప్రదర్శనలకు మార్కెటింగ్ సహాయం."
        ),
        benefits_hi=(
            "प्रमुख सेवाएँ: 1) सिंगल पॉइंट रजिस्ट्रेशन (SPRS) — सरकारी टेंडर में EMD छूट "
            "व निःशुल्क टेंडर, 2) कच्चा माल सहायता (RMA) वित्तपोषण, 3) बैंक ऋण सुविधा, "
            "4) व्यापार मेलों हेतु विपणन सहायता व MSME सारथी।"
        ),
        steps_en=(
            "Apply online through https://www.nsic.co.in/ (or msmemart.com) with your "
            "Udyam registration, entity documents, and financial statements or visit your "
            "nearest NSIC branch office."
        ),
        steps_te=(
            "ఉద్యమ్ రిజిస్ట్రేషన్ మరియు ఆర్థిక నివేదికలతో https://www.nsic.co.in/ ద్వారా "
            "ఆన్‌లైన్‌లో లేదా సమీప NSIC శాఖలో దరఖాస్తు చేయండి."
        ),
        steps_hi=(
            "उद्यम पंजीकरण व वित्तीय विवरण के साथ https://www.nsic.co.in/ पर ऑनलाइन आवेदन "
            "करें या नजदीकी NSIC शाखा कार्यालय से संपर्क करें।"
        ),
    ),
    "national-social-assistance-programme": SchemeDetailedEntry(
        eligibility_en=(
            "Below Poverty Line (BPL) senior citizens aged 60+ (IGNOAPS), BPL widows "
            "aged 40-79 (IGNWPS), BPL persons with specified benchmark disabilities "
            "(IGNDPS), and uncovered destitute seniors aged 65+ (Annapurna)."
        ),
        eligibility_te=(
            "BPL వృద్ధులు 60+ (IGNOAPS), BPL వితంతువులు 40-79 (IGNWPS), BPL దివ్యాంగులు "
            "(IGNDPS) మరియు పెన్షన్ లేని 65+ నిరాశ్రయ వృద్ధులు (అన్నపూర్ణ) అర్హులు."
        ),
        eligibility_hi=(
            "BPL वरिष्ठ नागरिक 60+ (IGNOAPS), BPL विधवा महिलाएँ 40-79 (IGNWPS), BPL "
            "दिव्यांगजन (IGNDPS) तथा पेंशन से वंचित 65+ निराश्रित वृद्ध (अन्नपूर्णा) पात्र हैं।"
        ),
        benefits_en=(
            "Provides monthly DBT social pensions (IGNOAPS ₹200-₹500/mo, IGNWPS ₹300-"
            "₹500/mo, IGNDPS monthly pension, often topped up by State governments), 10 kg "
            "free grains/month under Annapurna, and one-time NFBS family support."
        ),
        benefits_te=(
            "నెలవారీ DBT సామాజిక పింఛన్లు (కేంద్ర సహాయంతో పాటు రాష్ట్ర ప్రభుత్వ టాప్-అప్), "
            "అన్నపూర్ణ కింద నెలకు 10 కిలోల ఉచిత ధాన్యం మరియు కుటుంబ సహాయం అందిస్తుంది."
        ),
        benefits_hi=(
            "मासिक DBT सामाजिक पेंशन (केंद्रीय राशि + राज्य सरकार का अतिरिक्त अंशदान), "
            "अन्नपूर्णा के तहत 10 किग्रा निःशुल्क अनाज व पारिवारिक सहायता (NFBS) मिलती है।"
        ),
        steps_en=(
            "Apply via your Gram Panchayat, BDO, District Social Welfare Office, Municipal "
            "office, or State e-District/CSC with BPL proof, age/disability/death record, "
            "and Aadhaar-linked bank passbook (https://nsap.nic.in/)."
        ),
        steps_te=(
            "BPL కార్డు, వయస్సు/దివ్యాంగ/మరణ పత్రం మరియు బ్యాంకు పాస్‌బుక్‌తో గ్రామ పంచాయతీ, "
            "BDO/మునిసిపాలిటీ లేదా CSC లో దరఖాస్తు చేయండి (https://nsap.nic.in/)."
        ),
        steps_hi=(
            "BPL कार्ड, आयु/दिव्यांगता/मृत्यु प्रमाण पत्र व बैंक पासबुक के साथ ग्राम पंचायत, "
            "BDO, समाज कल्याण कार्यालय या CSC पर आवेदन करें (https://nsap.nic.in/)।"
        ),
    ),
    "national-urban-livelihoods-mission": SchemeDetailedEntry(
        eligibility_en=(
            "Urban poor households, unemployed urban youth, women SHGs, street vendors, "
            "and urban homeless citizens."
        ),
        eligibility_te=(
            "పట్టణ పేద కుటుంబాలు, నిరుద్యోగ పట్టణ యువత, మహిళా SHGలు, వీధి వ్యాపారులు మరియు "
            "పట్టణ నిరాశ్రయులు అర్హులు."
        ),
        eligibility_hi=(
            "शहरी गरीब परिवार, बेरोजगार शहरी युवा, महिला SHG, स्ट्रीट वेंडर और शहरी बेघर "
            "नागरिक इस मिशन के पात्र हैं।"
        ),
        benefits_en=(
            "Provides free market-relevant skill training and wage placement (EST&P), "
            "interest-subsidized self-employment loans for individuals & SHGs (SEP), "
            "street vendor IDs & credit access (SUSV), and 24x7 urban shelters (SUH)."
        ),
        benefits_te=(
            "ఉచిత నైపుణ్య శిక్షణ & ఉద్యోగ కల్పన (EST&P), స్వయం ఉపాధి & SHG రుణాలకు వడ్డీ "
            "సబ్సిడీ (SEP), వీధి వ్యాపారుల ID & రుణం (SUSV) మరియు 24×7 ఆశ్రయ గృహాలు (SUH) అందిస్తుంది."
        ),
        benefits_hi=(
            "निःशुल्क कौशल प्रशिक्षण व प्लेसमेंट (EST&P), व्यक्तिगत/SHG स्वरोजगार हेतु "
            "ब्याज-अनुदान ऋण (SEP), स्ट्रीट वेंडर पहचान/ऋण (SUSV) व 24x7 आश्रय (SUH) देता है।"
        ),
        steps_en=(
            "Visit your City Livelihoods Centre (CLC) or Municipal Corporation NULM cell "
            "with identity and urban address proof (portal: https://nulm.gov.in/)."
        ),
        steps_te=(
            "గుర్తింపు మరియు పట్టణ చిరునామా పత్రాలతో మీ నగర జీవనోపాధి కేంద్రం (CLC) లేదా "
            "మునిసిపాలిటీ NULM విభాగంలో నమోదు చేసుకోండి (https://nulm.gov.in/)."
        ),
        steps_hi=(
            "पहचान व शहरी पता प्रमाण के साथ अपने सिटी लाइवलीहुड सेंटर (CLC) या नगरपालिका "
            "NULM कार्यालय में पंजीकरण कराएँ (https://nulm.gov.in/)।"
        ),
    ),
    "nikshay-poshan-yojana": SchemeDetailedEntry(
        eligibility_en=(
            "All notified Tuberculosis (TB) patients undergoing anti-TB treatment and "
            "registered on the Nikshay portal (public or private sector patients)."
        ),
        eligibility_te=(
            "నిక్షయ్ పోర్టల్‌లో నమోదు చేయబడి క్షయ (TB) చికిత్స పొందుతున్న రోగులందరూ "
            "(ప్రభుత్వ లేదా ప్రైవేట్ ఆసుపత్రిలో) అర్హులు."
        ),
        eligibility_hi=(
            "निक्षय पोर्टल पर पंजीकृत और टीबी (क्षय रोग) का उपचार करा रहे सभी रोगी "
            "(सरकारी या निजी स्वास्थ्य केंद्र में) इसके पात्र हैं।"
        ),
        benefits_en=(
            "Provides ₹1,000 per month (enhanced from ₹500/month) directly via DBT to the "
            "patient's bank account for nutritional support throughout anti-TB treatment."
        ),
        benefits_te=(
            "TB చికిత్స పూర్తి అయ్యే వరకు పోషకాహార సహాయం కోసం నెలకు ₹1,000 (గతంలో ₹500) "
            "DBT ద్వారా నేరుగా రోగి బ్యాంకు ఖాతాలోకి జమ చేయబడుతుంది."
        ),
        benefits_hi=(
            "संपूर्ण टीबी उपचार अवधि के दौरान पोषण सहायता हेतु ₹1,000 प्रति माह (₹500 से "
            "बढ़ाकर) DBT द्वारा सीधे रोगी के बैंक खाते में भेजे जाते हैं।"
        ),
        steps_en=(
            "Register at a government DOTS/TB centre or private clinic linked to Nikshay "
            "(https://nikshay.in/) and link your Aadhaar/bank account details for monthly "
            "DBT nutrition support."
        ),
        steps_te=(
            "నిక్షయ్ (https://nikshay.in/) తో అనుసంధానమైన ప్రభుత్వ TB/DOTS కేంద్రం లేదా "
            "వైద్యుని వద్ద నమోదు చేసుకుని బ్యాంకు ఖాతా వివరాలు ఇవ్వండి."
        ),
        steps_hi=(
            "निक्षय (https://nikshay.in/) से जुड़े सरकारी TB/DOTS केंद्र या निजी क्लिनिक "
            "में पंजीकरण कराकर अपना बैंक खाता लिंक कराएँ।"
        ),
    ),
    "one-stop-centre-scheme": SchemeDetailedEntry(
        eligibility_en=(
            "All women (including girls under 18 with guardianship coordination) affected by "
            "physical, sexual, emotional, psychological, or economic violence in private or "
            "public spaces."
        ),
        eligibility_te=(
            "ఇంటిలో లేదా బహిరంగ ప్రదేశాలలో శారీరక, లైంగిక, మానసిక లేదా ఆర్థిక హింసకు "
            "గురైన మహిళలందరూ (18 ఏళ్ల లోపు బాలికలతో సహా) సహాయం పొందవచ్చు."
        ),
        eligibility_hi=(
            "निजी या सार्वजनिक स्थान पर शारीरिक, यौन, भावनात्मक, मानसिक या आर्थिक हिंसा से "
            "प्रभावित सभी महिलाएँ (और 18 वर्ष से कम बालिकाएँ) सहायता प्राप्त कर सकती हैं।"
        ),
        benefits_en=(
            "Popularly called 'Sakhi', OSCs provide integrated support under one roof: "
            "emergency medical aid, police assistance/FIR facilitation, free legal aid & "
            "counselling, psycho-social support, and temporary shelter (up to 5 days)."
        ),
        benefits_te=(
            "'సఖి' కేంద్రాల ద్వారా ఒకే చోట వైద్య సహాయం, పోలీసు/FIR సహాయం, ఉచిత న్యాయ "
            "సలహా, మానసిక కౌన్సిలింగ్ మరియు తాత్కాలిక ఆశ్రయం (5 రోజుల వరకు) అందుతాయి."
        ),
        benefits_hi=(
            "'सखी' वन स्टॉप सेंटर एक ही छत के नीचे चिकित्सा सहायता, पुलिस/FIR मदद, निःशुल्क "
            "कानूनी सहायता, मनो-सामाजिक परामर्श और अस्थायी आश्रय (5 दिन तक) प्रदान करते हैं।"
        ),
        steps_en=(
            "Call the 24x7 toll-free Women Helpline 181 (integrated with emergency rescue) "
            "or walk directly into your district Sakhi One Stop Centre (info: "
            "https://wcd.gov.in/)."
        ),
        steps_te=(
            "24×7 ఉచిత మహిళా హెల్ప్‌లైన్ 181 కు కాల్ చేయండి లేదా మీ జిల్లా సఖి వన్ స్టాప్ "
            "సెంటర్‌కు నేరుగా వెళ్లండి (https://wcd.gov.in/)."
        ),
        steps_hi=(
            "24x7 टोल-फ्री महिला हेल्पलाइन 181 पर कॉल करें या सीधे अपने जिले के सखी वन स्टॉप "
            "सेंटर जाएँ (विवरण: https://wcd.gov.in/)।"
        ),
    ),
    "paramparagat-krishi-vikas-yojana": SchemeDetailedEntry(
        eligibility_en=(
            "Farmers willing to adopt organic farming together in clusters (typically 20 "
            "hectares per cluster) using PGS-India participatory certification."
        ),
        eligibility_te=(
            "PGS-ఇండియా భాగస్వామ్య ధృవీకరణతో క్లస్టర్లలో (సాధారణంగా 20 హెక్టార్ల క్లస్టర్) "
            "సేంద్రీయ వ్యవసాయం చేయడానికి సిద్ధంగా ఉన్న రైతులు అర్హులు."
        ),
        eligibility_hi=(
            "PGS-इंडिया सहभागी प्रमाणन के साथ क्लस्टर (सामान्यतः 20 हेक्टेयर क्लस्टर) में "
            "जैविक खेती अपनाने वाले किसान पात्र हैं।"
        ),
        benefits_en=(
            "Provides ₹31,500 per hectare over 3 years: ₹15,000/ha DBT directly to farmers "
            "for organic inputs (bio-fertilizers, vermicompost), ₹9,000/ha for training & "
            "capacity building, ₹4,500/ha for packaging/marketing/branding, and ₹3,000/ha "
            "for PGS-India organic certification & residue testing."
        ),
        benefits_te=(
            "3 ఏళ్లలో హెక్టారుకు ₹31,500 సహాయం: సేంద్రీయ ఇన్‌పుట్‌లకు ₹15,000 (DBT), "
            "శిక్షణకు ₹9,000, ప్యాకేజింగ్ & మార్కెటింగ్‌కు ₹4,500 మరియు PGS-ఇండియా "
            "సర్టిఫికేషన్‌కు ₹3,000 అందించబడుతుంది."
        ),
        benefits_hi=(
            "3 वर्षों में ₹31,500 प्रति हेक्टेयर सहायता: जैविक इनपुट हेतु ₹15,000/हेक्टेयर "
            "DBT, प्रशिक्षण हेतु ₹9,000, पैकेजिंग/विपणन हेतु ₹4,500 व PGS-इंडिया प्रमाणन "
            "हेतु ₹3,000 मिलते हैं।"
        ),
        steps_en=(
            "Join or form a 20-hectare organic cluster through your District/Mandal "
            "Agriculture Office or State organic agency and register under PGS-India at "
            "https://pgsindia-ncof.gov.in/."
        ),
        steps_te=(
            "జిల్లా/మండల వ్యవసాయ కార్యాలయం ద్వారా 20 హెక్టార్ల సేంద్రీయ క్లస్టర్‌లో చేరి "
            "https://pgsindia-ncof.gov.in/ లో PGS-ఇండియా నమోదు చేసుకోండి."
        ),
        steps_hi=(
            "जिला/ब्लॉक कृषि कार्यालय के माध्यम से 20 हेक्टेयर जैविक क्लस्टर से जुड़ें और "
            "https://pgsindia-ncof.gov.in/ पर PGS-इंडिया पंजीकरण कराएँ।"
        ),
    ),
}


def get_scheme_detail_text(
    scheme_id: str,
    section: str,
    language: SupportedLanguage,
) -> str | None:
    """Return verified, language-specific detailed text for a scheme section."""
    entry = DETAILED_SCHEME_KB.get(scheme_id)
    if entry is None:
        return None
    return getattr(entry, f"{section}_{language}", None)

