import re

from app.agents.state import SupportedLanguage

CATEGORY_LABELS: dict[str, dict[str, str]] = {
    "agriculture": {
        "en": "Agriculture",
        "te": "వ్యవసాయం",
        "hi": "कृषि",
    },
    "education": {
        "en": "Education",
        "te": "విద్య",
        "hi": "शिक्षा",
    },
    "employment": {
        "en": "Employment & Skills",
        "te": "ఉపాధి & నైపుణ్యాలు",
        "hi": "रोज़गार एवं कौशल",
    },
    "women": {
        "en": "Women & Child",
        "te": "మహిళా & శిశు సంక్షేమం",
        "hi": "महिला एवं बाल कल्याण",
    },
    "health": {
        "en": "Health",
        "te": "ఆరోగ్యం",
        "hi": "स्वास्थ्य",
    },
    "housing": {
        "en": "Housing & Infrastructure",
        "te": "గృహ & మౌలిక సదుపాయాలు",
        "hi": "आवास एवं बुनियादी ढाँचा",
    },
    "finance": {
        "en": "Finance & Enterprise",
        "te": "ఆర్థిక & వ్యాపార సహాయం",
        "hi": "वित्त एवं उद्यम",
    },
    "senior_citizens": {
        "en": "Senior Citizens & Social Security",
        "te": "వృద్ధులు & సామాజిక భద్రత",
        "hi": "वरिष्ठ नागरिक एवं सामाजिक सुरक्षा",
    },
}

LEVEL_LABELS: dict[str, dict[str, str]] = {
    "central": {"en": "Central", "te": "కేంద్ర పథకం", "hi": "केंद्रीय योजना"},
    "state": {"en": "State", "te": "రాష్ట్ర పథకం", "hi": "राज्य योजना"},
}

ELIGIBILITY_LABELS: dict[str, dict[str, str]] = {
    "Applicant is a woman or girl child": {
        "te": "దరఖాస్తుదారు మహిళ లేదా బాలిక అయి ఉండాలి",
        "hi": "आवेदक महिला या बालिका होनी चाहिए",
    },
    "Check age/category norms on official portal": {
        "te": "అధికారిక పోర్టల్‌లో వయస్సు/వర్గ నియమాలను తనిఖీ చేయండి",
        "hi": "आधिकारिक पोर्टल पर आयु और श्रेणी के नियम देखें",
    },
    "Eligible citizen under scheme guidelines": {
        "te": "పథక మార్గదర్శకాల ప్రకారం అర్హులైన పౌరులు",
        "hi": "योजना दिशानिर्देशों के अंतर्गत पात्र नागरिक",
    },
    "You are 18 years or older": {
        "te": "మీ వయస్సు 18 సంవత్సరాలు లేదా అంతకంటే ఎక్కువ ఉండాలి",
        "hi": "आयु 18 वर्ष या उससे अधिक होनी चाहिए",
    },
    "You are 60 years or older": {
        "te": "మీ వయస్సు 60 సంవత్సరాలు లేదా అంతకంటే ఎక్కువ ఉండాలి",
        "hi": "आयु 60 वर्ष या उससे अधिक होनी चाहिए",
    },
    "You are a farmer": {
        "te": "మీరు రైతు అయి ఉండాలి",
        "hi": "आवेदक किसान होना चाहिए",
    },
    "You are a student": {
        "te": "మీరు విద్యార్థి అయి ఉండాలి",
        "hi": "आवेदक छात्र/छात्रा होना चाहिए",
    },
    "You meet minimum school/college age criteria": {
        "te": "పాఠశాల/కళాశాల కనీస వయస్సు ప్రమాణాలు పూర్తి చేయాలి",
        "hi": "न्यूनतम स्कूल/कॉलेज आयु मानदंड पूरे होने चाहिए",
    },
}

DOC_TRANSLATIONS: dict[str, dict[str, str]] = {
    "AICTE technical course admission letter": {
        "te": "AICTE సాంకేతిక కోర్సు ప్రవేశ లేఖ",
        "hi": "AICTE तकनीकी पाठ्यक्रम प्रवेश पत्र",
    },
    "Academic transcripts": {
        "te": "విద్యా మార్కుల పత్రాలు",
        "hi": "शैक्षणिक अंकतालिकाएँ",
    },
    "Academic transcripts & qualifying exam score": {
        "te": "విద్యా మార్కుల జాబితా & అర్హత పరీక్ష స్కోరు",
        "hi": "शैक्षणिक अंकतालिका व अर्हता परीक्षा स्कोर",
    },
    "Address proof": {
        "te": "చిరునామా ధృవీకరణ పత్రం",
        "hi": "पता प्रमाण पत्र",
    },
    "Address proof (if available)": {
        "te": "చిరునామా పత్రం (అందుబాటులో ఉంటే)",
        "hi": "पता प्रमाण (यदि उपलब्ध हो)",
    },
    "Age proof": {
        "te": "వయస్సు ధృవీకరణ పత్రం",
        "hi": "आयु प्रमाण पत्र",
    },
    "Age proof (60+ years)": {
        "te": "వయస్సు ధృవీకరణ పత్రం (60+ సంవత్సరాలు)",
        "hi": "आयु प्रमाण पत्र (60+ वर्ष)",
    },
    "Anganwadi center registration / MCP card": {
        "te": "అంగన్‌వాడీ కేంద్రం నమోదు / MCP కార్డు",
        "hi": "आंगनवाड़ी केंद्र पंजीकरण / MCP कार्ड",
    },
    "Antenatal / newborn hospital admission record": {
        "te": "ప్రసవపూర్వ / నవజాత ఆసుపత్రి నమోదు పత్రం",
        "hi": "प्रसवपूर्व / नवजात अस्पताल भर्ती रिकॉर्ड",
    },
    "Apprenticeship contract details": {
        "te": "అప్రెంటిస్‌షిప్ ఒప్పంద వివరాలు",
        "hi": "अप्रेंटिसशिप अनुबंध विवरण",
    },
    "BPL / SECC household record": {
        "te": "BPL / SECC కుటుంబ రికార్డు",
        "hi": "BPL / SECC परिवार रिकॉर्ड",
    },
    "BPL / eligible household ration card": {
        "te": "BPL / అర్హత గల కుటుంబ రేషన్ కార్డు",
        "hi": "BPL / पात्र परिवार राशन कार्ड",
    },
    "BPL / household income proof": {
        "te": "BPL / కుటుంబ ఆదాయ ధృవీకరణ పత్రం",
        "hi": "BPL / पारिवारिक आय प्रमाण पत्र",
    },
    "BPL / income card (if applicable)": {
        "te": "BPL / ఆదాయ కార్డు (వర్తిస్తే)",
        "hi": "BPL / आय कार्ड (यदि लागू हो)",
    },
    "BPL / income certificate": {
        "te": "BPL / ఆదాయ ధృవీకరణ పత్రం",
        "hi": "BPL / आय प्रमाण पत्र",
    },
    "Bank passbook": {
        "te": "బ్యాంకు పాస్‌బుక్",
        "hi": "बैंक पासबुक",
    },
    "Basic / natural sciences enrollment certificate": {
        "te": "సైన్స్ కోర్సు నమోదు ధృవీకరణ పత్రం",
        "hi": "विज्ञान पाठ्यक्रम नामांकन प्रमाण पत्र",
    },
    "Borrower identity proof": {
        "te": "రుణగ్రహీత గుర్తింపు పత్రం",
        "hi": "ऋणधारक पहचान पत्र",
    },
    "Business / micro-enterprise plan & quotation": {
        "te": "వ్యాపార / సూక్ష్మ సంస్థ ప్రణాళిక & కొటేషన్",
        "hi": "व्यवसाय / सूक्ष्म उद्यम योजना व कोटेशन",
    },
    "Business identity proof": {
        "te": "వ్యాపార గుర్తింపు పత్రం",
        "hi": "व्यवसाय पहचान प्रमाण",
    },
    "Business project report & financials": {
        "te": "వ్యాపార ప్రాజెక్ట్ నివేదిక & ఆర్థిక వివరాలు",
        "hi": "व्यवसाय परियोजना रिपोर्ट व वित्तीय विवरण",
    },
    "Caller / grievance details": {
        "te": "ఫిర్యాదుదారు / ఫిర్యాదు వివరాలు",
        "hi": "शिकायतकर्ता / शिकायत विवरण",
    },
    "Care & protection application": {
        "te": "సంరక్షణ & రక్షణ దరఖాస్తు",
        "hi": "देखभाल और संरक्षण आवेदन",
    },
    "Child birth / age record (if available)": {
        "te": "పిల్లల జనన / వయస్సు రికార్డు (ఉంటే)",
        "hi": "बच्चे का जन्म / आयु रिकॉर्ड (यदि उपलब्ध हो)",
    },
    "Child school / Anganwadi health screening card": {
        "te": "పాఠశాల / అంగన్‌వాడీ ఆరోగ్య పరీక్ష కార్డు",
        "hi": "स्कूल / आंगनवाड़ी स्वास्थ्य जांच कार्ड",
    },
    "Class 12 / previous academic marksheet": {
        "te": "12వ తరగతి / గత విద్యా మార్కుల జాబితా",
        "hi": "कक्षा 12 / पिछली शैक्षणिक अंकतालिका",
    },
    "Class 12 merit / rank certificate": {
        "te": "12వ తరగతి మెరిట్ / ర్యాంక్ ధృవీకరణ పత్రం",
        "hi": "कक्षा 12 मेरिट / रैंक प्रमाण पत्र",
    },
    "Clinical / diagnostic referral record": {
        "te": "వైద్య / రోగనిర్ధారణ రిఫరల్ రికార్డు",
        "hi": "चिकित्सा / नैदानिक रेफरल रिकॉर्ड",
    },
    "Clinical referral / health card record": {
        "te": "వైద్య రిఫరల్ / ఆరోగ్య కార్డు రికార్డు",
        "hi": "चिकित्सा रेफरल / स्वास्थ्य कार्ड रिकॉर्ड",
    },
    "College admission & bonafide certificate": {
        "te": "కళాశాల ప్రవేశ & బోనఫైడ్ సర్టిఫికేట్",
        "hi": "कॉलेज प्रवेश व बोनाफाइड प्रमाण पत्र",
    },
    "Confidential patient registration details": {
        "te": "గోప్యమైన రోగి నమోదు వివరాలు",
        "hi": "गोपनीय रोगी पंजीकरण विवरण",
    },
    "Crop sowing / insurance declaration": {
        "te": "పంట సాగు / బీమా డిక్లరేషన్",
        "hi": "फसल बुवाई / बीमा घोषणा पत्र",
    },
    "Dairy / cattle ownership details": {
        "te": "పాడి / పశువుల యాజమాన్య వివరాలు",
        "hi": "डेयरी / पशुपालन स्वामित्व विवरण",
    },
    "Disability certificate": {
        "te": "దివ్యాంగత్వ ధృవీకరణ పత్రం",
        "hi": "दिव्यांगता प्रमाण पत्र",
    },
    "Doctor prescription": {
        "te": "వైద్యుని చీటీ (ప్రిస్క్రిప్షన్)",
        "hi": "डॉक्टर की पर्ची (प्रिस्क्रिप्शन)",
    },
    "Doctoral / research institution enrollment endorsement": {
        "te": "డాక్టోరల్ / పరిశోధన సంస్థ నమోదు ధృవీకరణ",
        "hi": "डॉक्टोरल / शोध संस्थान नामांकन प्रमाण",
    },
    "Drone training nomination / endorsement": {
        "te": "డ్రోన్ శిక్షణ నామినేషన్ / ధృవీకరణ",
        "hi": "ड्रोन प्रशिक्षण नामांकन / अनुमोदन",
    },
    "Educational / ITI / trade qualification certificate": {
        "te": "విద్యా / ITI / ట్రేడ్ అర్హత పత్రం",
        "hi": "शैक्षणिक / ITI / ट्रेड योग्यता प्रमाण पत्र",
    },
    "Educational / degree / diploma certificates": {
        "te": "విద్యా / డిగ్రీ / డిప్లొమా పత్రాలు",
        "hi": "शैक्षणिक / डिग्री / डिप्लोमा प्रमाण पत्र",
    },
    "Educational / experience certificates": {
        "te": "విద్యా / అనుభవ ధృవీకరణ పత్రాలు",
        "hi": "शैक्षणिक / अनुभव प्रमाण पत्र",
    },
    "Educational / qualification certificate": {
        "te": "విద్యా / అర్హత ధృవీకరణ పత్రం",
        "hi": "शैक्षणिक / योग्यता प्रमाण पत्र",
    },
    "Educational / skill training enrollment details": {
        "te": "విద్యా / నైపుణ్య శిక్షణ నమోదు వివరాలు",
        "hi": "शैक्षणिक / कौशल प्रशिक्षण नामांकन विवरण",
    },
    "Educational certificate": {
        "te": "విద్యా ధృవీకరణ పత్రం",
        "hi": "शैक्षणिक प्रमाण पत्र",
    },
    "Educational qualification proof": {
        "te": "విద్యా అర్హత పత్రం",
        "hi": "शैक्षणिक योग्यता प्रमाण",
    },
    "Employment / appointment letter": {
        "te": "ఉపాధి / నియామక లేఖ",
        "hi": "रोज़गार / नियुक्ति पत्र",
    },
    "Entity incorporation / partnership registration": {
        "te": "సంస్థ నమోదు / భాగస్వామ్య రిజిస్ట్రేషన్",
        "hi": "संस्था निगमन / साझेदारी पंजीकरण",
    },
    "Existing NFSA / AAY / PHH ration card": {
        "te": "ప్రస్తుత NFSA / AAY / PHH రేషన్ కార్డు",
        "hi": "मौजूदा NFSA / AAY / PHH राशन कार्ड",
    },
    "Existing medical / prescription history (optional)": {
        "te": "గత వైద్య చరిత్ర (ఐచ్ఛికం)",
        "hi": "पिछला चिकित्सा विवरण (वैकल्पिक)",
    },
    "Family household income / priority ration card details": {
        "te": "కుటుంబ ఆదాయ / ప్రాధాన్య రేషన్ కార్డు వివరాలు",
        "hi": "पारिवारिक आय / प्राथमिकता राशन कार्ड विवरण",
    },
    "Family income certificate": {
        "te": "కుటుంబ ఆదాయ ధృవీకరణ పత్రం",
        "hi": "पारिवारिक आय प्रमाण पत्र",
    },
    "Farm machinery quotation / invoice": {
        "te": "వ్యవసాయ యంత్రాల కొటేషన్ / ఇన్‌వాయిస్",
        "hi": "कृषि मशीनरी कोटेशन / चालान",
    },
    "Financial statements & project profile": {
        "te": "ఆర్థిక నివేదికలు & ప్రాజెక్ట్ ప్రొఫైల్",
        "hi": "वित्तीय विवरण व परियोजना प्रोफ़ाइल",
    },
    "Fisheries / pond lease or ownership record": {
        "te": "మత్స్య / చెరువు లీజు లేదా యాజమాన్య పత్రం",
        "hi": "मत्स्य / तालाब पट्टा या स्वामित्व रिकॉर्ड",
    },
    "Food processing project report": {
        "te": "ఆహార శుద్ధి ప్రాజెక్ట్ నివేదిక",
        "hi": "खाद्य प्रसंस्करण परियोजना रिपोर्ट",
    },
    "Founder identity proof": {
        "te": "స్థాపకుడి గుర్తింపు పత్రం",
        "hi": "संस्थापक पहचान पत्र",
    },
    "Girl child birth certificate": {
        "te": "బాలిక జనన ధృవీకరణ పత్రం",
        "hi": "बालिका जन्म प्रमाण पत्र",
    },
    "Gram Panchayat / block road connectivity proposal details": {
        "te": "గ్రామ పంచాయతీ / బ్లాక్ రోడ్డు అనుసంధాన ప్రతిపాదన",
        "hi": "ग्राम पंचायत / ब्लॉक सड़क संपर्क प्रस्ताव विवरण",
    },
    "Gram Panchayat household sanitation application": {
        "te": "గ్రామ పంచాయతీ గృహ పారిశుధ్య దరఖాస్తు",
        "hi": "ग्राम पंचायत घरेलू स्वच्छता आवेदन",
    },
    "Greenfield project report": {
        "te": "గ్రీన్‌ఫీల్డ్ ప్రాజెక్ట్ నివేదిక",
        "hi": "ग्रीनफील्ड परियोजना रिपोर्ट",
    },
    "Guardian / social worker referral report": {
        "te": "సంరక్షకుడు / సామాజిక కార్యకర్త రిఫరల్ నివేదిక",
        "hi": "अभिभावक / सामाजिक कार्यकर्ता रेफरल रिपोर्ट",
    },
    "Higher education admission & bonafide proof": {
        "te": "ఉన్నత విద్య ప్రవేశ & బోనఫైడ్ పత్రం",
        "hi": "उच्च शिक्षा प्रवेश व बोनाफाइड प्रमाण",
    },
    "Hospital / institutional delivery certificate": {
        "te": "ఆసుపత్రి ప్రసవ ధృవీకరణ పత్రం",
        "hi": "अस्पताल प्रसव प्रमाण पत्र",
    },
    "Household electricity connection application": {
        "te": "గృహ విద్యుత్ కనెక్షన్ దరఖాస్తు",
        "hi": "घरेलू बिजली कनेक्शन आवेदन",
    },
    "Household income certificate": {
        "te": "కుటుంబ ఆదాయ ధృవీకరణ పత్రం",
        "hi": "पारिवारिक आय प्रमाण पत्र",
    },
    "Household tap water connection request": {
        "te": "ఇంటి నల్లా నీటి కనెక్షన్ అభ్యర్థన",
        "hi": "घरेलू नल जल कनेक्शन अनुरोध",
    },
    "Identity proof": {
        "te": "గుర్తింపు పత్రం",
        "hi": "पहचान प्रमाण पत्र",
    },
    "Identity proof (if available)": {
        "te": "గుర్తింపు పత్రం (అందుబాటులో ఉంటే)",
        "hi": "पहचान प्रमाण (यदि उपलब्ध हो)",
    },
    "Identity proof (if follow-up requested)": {
        "te": "గుర్తింపు పత్రం (ఫాలో-అప్ అవసరమైతే)",
        "hi": "पहचान प्रमाण (यदि फॉलो-अप आवश्यक हो)",
    },
    "Identity proof (optional in emergency)": {
        "te": "గుర్తింపు పత్రం (అత్యవసరంలో ఐచ్ఛికం)",
        "hi": "पहचान प्रमाण (आपातकाल में वैकल्पिक)",
    },
    "Identity proof (where required at Kendra)": {
        "te": "గుర్తింపు పత్రం (కేంద్రంలో అవసరమైనచోట)",
        "hi": "पहचान प्रमाण (जहाँ केंद्र पर आवश्यक हो)",
    },
    "Incident / assistance request record": {
        "te": "సంఘటన / సహాయ అభ్యర్థన రికార్డు",
        "hi": "घटना / सहायता अनुरोध रिकॉर्ड",
    },
    "Income certificate": {
        "te": "ఆదాయ ధృవీకరణ పత్రం",
        "hi": "आय प्रमाण पत्र",
    },
    "Income certificate (if applicable)": {
        "te": "ఆదాయ ధృవీకరణ పత్రం (వర్తిస్తే)",
        "hi": "आय प्रमाण पत्र (यदि लागू हो)",
    },
    "Infrastructure project proposal": {
        "te": "మౌలిక సదుపాయాల ప్రాజెక్ట్ ప్రతిపాదన",
        "hi": "अवसंरचना परियोजना प्रस्ताव",
    },
    "Institution admission & fee receipt": {
        "te": "సంస్థ ప్రవేశ & ఫీజు రసీదు",
        "hi": "संस्थान प्रवेश व शुल्क रसीद",
    },
    "Institution application / offer record": {
        "te": "సంస్థ దరఖాస్తు / ఆఫర్ రికార్డు",
        "hi": "संस्थान आवेदन / प्रस्ताव रिकॉर्ड",
    },
    "Irrigation / water source details": {
        "te": "నీటిపారుదల / నీటి వనరుల వివరాలు",
        "hi": "सिंचाई / जल स्रोत विवरण",
    },
    "Land / housing site document": {
        "te": "భూమి / గృహ స్థలం పత్రం",
        "hi": "भूमि / आवास स्थल दस्तावेज़",
    },
    "Land ownership / cultivation record": {
        "te": "భూమి యాజమాన్య / సాగు రికార్డు",
        "hi": "भूमि स्वामित्व / खेती रिकॉर्ड",
    },
    "Land ownership or lease agreement": {
        "te": "భూమి యాజమాన్య లేదా కౌలు ఒప్పందం",
        "hi": "भूमि स्वामित्व या पट्टा समझौता",
    },
    "Land survey / farm plot details": {
        "te": "భూమి సర్వే / పొలం ప్లాట్ వివరాలు",
        "hi": "भूमि सर्वेक्षण / खेत प्लॉट विवरण",
    },
    "Latest electricity consumer bill": {
        "te": "తాజా విద్యుత్ బిల్లు",
        "hi": "नवीनतम बिजली बिल",
    },
    "Livelihood enterprise plan": {
        "te": "జీవనోపాధి వ్యాపార ప్రణాళిక",
        "hi": "आजीविका उद्यम योजना",
    },
    "Livestock / animal husbandry unit plan": {
        "te": "పశుసంవర్ధక యూనిట్ ప్రణాళిక",
        "hi": "पशुपालन इकाई योजना",
    },
    "Local urban body application": {
        "te": "స్థానిక పట్టణ సంస్థ దరఖాస్తు",
        "hi": "स्थानीय शहरी निकाय आवेदन",
    },
    "M.Phil / PhD university admission & guide endorsement": {
        "te": "M.Phil / PhD విశ్వవిద్యాలయ ప్రవేశ & గైడ్ ధృవీకరణ",
        "hi": "M.Phil / PhD विश्वविद्यालय प्रवेश व गाइड अनुमोदन",
    },
    "Mandi / farmer trade registration details": {
        "te": "మండి / రైతు వ్యాపార నమోదు వివరాలు",
        "hi": "मंडी / किसान व्यापार पंजीकरण विवरण",
    },
    "Maternal & Child Protection (MCP) card": {
        "te": "మాతా & శిశు సంరక్షణ (MCP) కార్డు",
        "hi": "मातृ एवं शिशु सुरक्षा (MCP) कार्ड",
    },
    "Minority community declaration / certificate": {
        "te": "మైనారిటీ వర్గ ధృవీకరణ పత్రం",
        "hi": "अल्पसंख्यक समुदाय प्रमाण पत्र",
    },
    "Municipal / ward citizen service application (if applicable)": {
        "te": "మునిసిపల్ / వార్డు పౌర సేవా దరఖాస్తు (వర్తిస్తే)",
        "hi": "नगर निगम / वार्ड नागरिक सेवा आवेदन (यदि लागू हो)",
    },
    "Municipal household toilet application": {
        "te": "మునిసిపల్ గృహ మరుగుదొడ్డి దరఖాస్తు",
        "hi": "नगरपालिका घरेलू शौचालय आवेदन",
    },
    "Municipal property / water connection record": {
        "te": "మునిసిపల్ ఆస్తి / నీటి కనెక్షన్ రికార్డు",
        "hi": "नगरपालिका संपत्ति / जल कनेक्शन रिकॉर्ड",
    },
    "Nephrology / hospital renal diagnosis & referral": {
        "te": "కిడ్నీ వ్యాధి నిర్ధారణ & ఆసుపత్రి రిఫరల్",
        "hi": "नेफ्रोलॉजी / अस्पताल किडनी निदान व रेफरल",
    },
    "Nominee details": {
        "te": "నామినీ వివరాలు",
        "hi": "नामित व्यक्ति (नॉमिनी) विवरण",
    },
    "Notified institution admission & fee receipt": {
        "te": "అధీకృత సంస్థ ప్రవేశ & ఫీజు రసీదు",
        "hi": "अधिसूचित संस्थान प्रवेश व शुल्क रसीद",
    },
    "Organic farmer cluster declaration": {
        "te": "సేంద్రీయ రైతు క్లస్టర్ డిక్లరేషన్",
        "hi": "जैविक किसान क्लस्टर घोषणा पत्र",
    },
    "Overseas university unconditional offer letter": {
        "te": "విదేశీ విశ్వవిద్యాలయ ప్రవేశ ఆఫర్ లేఖ",
        "hi": "विदेशी विश्वविद्यालय प्रवेश प्रस्ताव पत्र",
    },
    "Parent / guardian identity proof": {
        "te": "తల్లిదండ్రులు / సంరక్షకుల గుర్తింపు పత్రం",
        "hi": "माता-पिता / अभिभावक पहचान पत्र",
    },
    "Parent identity proof": {
        "te": "తల్లిదండ్రుల గుర్తింపు పత్రం",
        "hi": "माता-पिता पहचान पत्र",
    },
    "Parental income certificate": {
        "te": "తల్లిదండ్రుల ఆదాయ ధృవీకరణ పత్రం",
        "hi": "माता-पिता का आय प्रमाण पत्र",
    },
    "Passport & identity proof": {
        "te": "పాస్‌పోర్ట్ & గుర్తింపు పత్రం",
        "hi": "पासपोर्ट व पहचान पत्र",
    },
    "Passport / identity proof": {
        "te": "పాస్‌పోర్ట్ / గుర్తింపు పత్రం",
        "hi": "पासपोर्ट / पहचान पत्र",
    },
    "Passport-size photographs": {
        "te": "పాస్‌పోర్ట్ సైజు ఫోటోలు",
        "hi": "पासपोर्ट आकार के फोटो",
    },
    "Personal health records (for optional ABHA linking)": {
        "te": "వ్యక్తిగత ఆరోగ్య రికార్డులు (ABHA అనుసంధానం కోసం)",
        "hi": "व्यक्तिगत स्वास्थ्य रिकॉर्ड (ABHA लिंकिंग हेतु)",
    },
    "Post-graduate marksheet": {
        "te": "పోస్ట్ గ్రాడ్యుయేట్ మార్కుల జాబితా",
        "hi": "स्नातकोत्तर अंकतालिका",
    },
    "Pregnancy / childbirth hospital record": {
        "te": "గర్భధారణ / ప్రసవ ఆసుపత్రి రికార్డు",
        "hi": "गर्भावस्था / प्रसव अस्पताल रिकॉर्ड",
    },
    "Previous academic marksheet": {
        "te": "గత విద్యా సంవత్సర మార్కుల జాబితా",
        "hi": "पिछली शैक्षणिक अंकतालिका",
    },
    "Previous class marksheet": {
        "te": "గత తరగతి మార్కుల జాబితా",
        "hi": "पिछली कक्षा की अंकतालिका",
    },
    "Previous degree transcripts": {
        "te": "గత డిగ్రీ మార్కుల పత్రాలు",
        "hi": "पिछली डिग्री अंकतालिका",
    },
    "Previous marksheet": {
        "te": "గత మార్కుల జాబితా",
        "hi": "पिछली अंकतालिका",
    },
    "Previous outpatient / clinical prescription (if any)": {
        "te": "గత వైద్య చీటీ (ఉంటే)",
        "hi": "पिछला बाह्य रोगी प्रिस्क्रिप्शन (यदि हो)",
    },
    "Previous qualifying marksheet": {
        "te": "గత అర్హత పరీక్ష మార్కుల జాబితా",
        "hi": "पिछली अर्हता परीक्षा अंकतालिका",
    },
    "Project cost & viability report": {
        "te": "ప్రాజెక్ట్ వ్యయ & సాధ్యాసాధ్య నివేదిక",
        "hi": "परियोजना लागत व व्यवहार्यता रिपोर्ट",
    },
    "Project proposal": {
        "te": "ప్రాజెక్ట్ ప్రతిపాదన",
        "hi": "परियोजना प्रस्ताव",
    },
    "Property / no-pucca-house declaration": {
        "te": "ఆస్తి / పక్కా ఇల్లు లేదని డిక్లరేషన్",
        "hi": "संपत्ति / पक्का मकान न होने की घोषणा",
    },
    "Ration card / eligible family household record": {
        "te": "రేషన్ కార్డు / అర్హత గల కుటుంబ రికార్డు",
        "hi": "राशन कार्ड / पात्र परिवार रिकॉर्ड",
    },
    "Research proposal": {
        "te": "పరిశోధన ప్రతిపాదన",
        "hi": "शोध प्रस्ताव",
    },
    "Resume / skill profile": {
        "te": "రెజ్యూమే / నైపుణ్య ప్రొఫైల్",
        "hi": "रेज़्यूमे / कौशल प्रोफ़ाइल",
    },
    "Rooftop / house ownership proof": {
        "te": "ఇంటి పైకప్పు / ఇంటి యాజమాన్య పత్రం",
        "hi": "छत / मकान स्वामित्व प्रमाण",
    },
    "Rural address proof": {
        "te": "గ్రామీణ చిరునామా పత్రం",
        "hi": "ग्रामीण पता प्रमाण",
    },
    "Rural household / BPL / MGNREGA job card proof": {
        "te": "గ్రామీణ కుటుంబ / BPL / MGNREGA జాబ్ కార్డు పత్రం",
        "hi": "ग्रामीण परिवार / BPL / मनरेगा जॉब कार्ड प्रमाण",
    },
    "Rural household job card application": {
        "te": "గ్రామీణ కుటుంబ జాబ్ కార్డు దరఖాస్తు",
        "hi": "ग्रामीण परिवार जॉब कार्ड आवेदन",
    },
    "SC caste certificate": {
        "te": "SC కుల ధృవీకరణ పత్రం",
        "hi": "अनुसूचित जाति (SC) प्रमाण पत्र",
    },
    "Salary / income proof": {
        "te": "జీతం / ఆదాయ పత్రం",
        "hi": "वेतन / आय प्रमाण पत्र",
    },
    "Savings bank passbook": {
        "te": "సేవింగ్స్ బ్యాంకు పాస్‌బుక్",
        "hi": "बचत बैंक पासबुक",
    },
    "Savings bank passbook & consent form": {
        "te": "సేవింగ్స్ బ్యాంకు పాస్‌బుక్ & సమ్మతి ఫారమ్",
        "hi": "बचत बैंक पासबुक व सहमति प्रपत्र",
    },
    "School / college bonafide certificate": {
        "te": "పాఠశాల / కళాశాల బోనఫైడ్ సర్టిఫికేట్",
        "hi": "स्कूल / कॉलेज बोनाफाइड प्रमाण पत्र",
    },
    "School bonafide enrollment certificate": {
        "te": "పాఠశాల బోనఫైడ్ నమోదు పత్రం",
        "hi": "स्कूल बोनाफाइड नामांकन प्रमाण पत्र",
    },
    "School enrollment / bonafide certificate": {
        "te": "పాఠశాల నమోదు / బోనఫైడ్ సర్టిఫికేట్",
        "hi": "स्कूल नामांकन / बोनाफाइड प्रमाण पत्र",
    },
    "School enrollment / fee receipt": {
        "te": "పాఠశాల నమోదు / ఫీజు రసీదు",
        "hi": "स्कूल नामांकन / शुल्क रसीद",
    },
    "School enrollment record (if applicable)": {
        "te": "పాఠశాల నమోదు రికార్డు (వర్తిస్తే)",
        "hi": "स्कूल नामांकन रिकॉर्ड (यदि लागू हो)",
    },
    "Seed / input subsidy application": {
        "te": "విత్తన / ఇన్‌పుట్ సబ్సిడీ దరఖాస్తు",
        "hi": "बीज / कृषि इनपुट सब्सिडी आवेदन",
    },
    "Self-Help Group (SHG) or micro-enterprise plan": {
        "te": "స్వయం సహాయక సంఘం (SHG) లేదా సూక్ష్మ వ్యాపార ప్రణాళిక",
        "hi": "स्वयं सहायता समूह (SHG) या सूक्ष्म उद्यम योजना",
    },
    "Self-Help Group (SHG) or urban livelihood profile": {
        "te": "స్వయం సహాయక సంఘం (SHG) లేదా పట్టణ జీవనోపాధి ప్రొఫైల్",
        "hi": "स्वयं सहायता समूह (SHG) या शहरी आजीविका प्रोफ़ाइल",
    },
    "Senior citizen non-pension / BPL eligibility record": {
        "te": "పెన్షన్ లేని వృద్ధుల / BPL అర్హత రికార్డు",
        "hi": "गैर-पेंशन वरिष्ठ नागरिक / BPL पात्रता रिकॉर्ड",
    },
    "Skill training / group project enrollment details": {
        "te": "నైపుణ్య శిక్షణ / బృంద ప్రాజెక్ట్ నమోదు వివరాలు",
        "hi": "कौशल प्रशिक्षण / समूह परियोजना नामांकन विवरण",
    },
    "Social category & income certificate": {
        "te": "సామాజిక వర్గం & ఆదాయ ధృవీకరణ పత్రం",
        "hi": "सामाजिक श्रेणी व आय प्रमाण पत्र",
    },
    "Social category (SC/ST) or woman entrepreneur proof": {
        "te": "SC/ST వర్గం లేదా మహిళా పారిశ్రామికవేత్త పత్రం",
        "hi": "SC/ST वर्ग या महिला उद्यमी प्रमाण",
    },
    "Social category / income certificate": {
        "te": "సామాజిక వర్గం / ఆదాయ పత్రం",
        "hi": "सामाजिक श्रेणी / आय प्रमाण पत्र",
    },
    "Soil sample test registration details": {
        "te": "మట్టి నమూనా పరీక్ష నమోదు వివరాలు",
        "hi": "मृदा नमूना जांच पंजीकरण विवरण",
    },
    "Spouse death certificate": {
        "te": "జీవిత భాగస్వామి మరణ ధృవీకరణ పత్రం",
        "hi": "जीवनसाथी का मृत्यु प्रमाण पत्र",
    },
    "Startup pitch / innovation brief": {
        "te": "స్టార్టప్ పిచ్ / నూతన ఆవిష్కరణ సారాంశం",
        "hi": "स्टार्टअप पिच / नवाचार संक्षिप्त विवरण",
    },
    "Street vendor certificate / Letter of Recommendation (LoR)": {
        "te": "వీధి వ్యాపారి సర్టిఫికేట్ / సిఫార్సు లేఖ (LoR)",
        "hi": "स्ट्रीट वेंडर प्रमाण पत्र / अनुशंसा पत्र (LoR)",
    },
    "Student institution bonafide & admission proof": {
        "te": "విద్యార్థి సంస్థ బోనఫైడ్ & ప్రవేశ పత్రం",
        "hi": "छात्र संस्थान बोनाफाइड व प्रवेश प्रमाण",
    },
    "Support / rehabilitation application details": {
        "te": "సహాయం / పునరావాస దరఖాస్తు వివరాలు",
        "hi": "सहायता / पुनर्वास आवेदन विवरण",
    },
    "Supporting category / eligibility certificate": {
        "te": "వర్గ / అర్హత ధృవీకరణ పత్రం",
        "hi": "सहायक श्रेणी / पात्रता प्रमाण पत्र",
    },
    "TB notification / Nikshay treatment ID record": {
        "te": "TB నమోదు / నిక్షయ్ చికిత్స ID రికార్డు",
        "hi": "TB अधिसूचना / निक्षय उपचार ID रिकॉर्ड",
    },
    "Traditional artisan / trade activity declaration": {
        "te": "సాంప్రదాయ హస్తకళాకారుడు / వృత్తి డిక్లరేషన్",
        "hi": "पारंपरिक कारीगर / व्यवसाय घोषणा पत्र",
    },
    "Udyam / FSSAI registration (if applicable)": {
        "te": "ఉద్యమ్ / FSSAI నమోదు (వర్తిస్తే)",
        "hi": "उद्यम / FSSAI पंजीकरण (यदि लागू हो)",
    },
    "Udyam / MSME registration certificate": {
        "te": "ఉద్యమ్ / MSME నమోదు ధృవీకరణ పత్రం",
        "hi": "उद्यम / MSME पंजीकरण प्रमाण पत्र",
    },
    "Updated resume / skill profile": {
        "te": "అప్‌డేట్ చేసిన రెజ్యూమే / నైపుణ్య ప్రొఫైల్",
        "hi": "अद्यतन रेज़्यूमे / कौशल प्रोफ़ाइल",
    },
    "Urban address proof": {
        "te": "పట్టణ చిరునామా పత్రం",
        "hi": "शहरी पता प्रमाण पत्र",
    },
    "Vending zone / address proof": {
        "te": "విక్రయ ప్రాంతం / చిరునామా పత్రం",
        "hi": "विक्रय क्षेत्र / पता प्रमाण पत्र",
    },
    "Women Self-Help Group (SHG) membership record": {
        "te": "మహిళా స్వయం సహాయక సంఘం (SHG) సభ్యత్వ రికార్డు",
        "hi": "महिला स्वयं सहायता समूह (SHG) सदस्यता रिकॉर्ड",
    },
}


def localize_category(category: str, language: SupportedLanguage) -> str:
    """Return localized category label."""
    return CATEGORY_LABELS.get(category, {}).get(language, category)


def localize_level(level: str, language: SupportedLanguage) -> str:
    """Return localized central/state level label."""
    return LEVEL_LABELS.get(level, {}).get(language, level)


def localize_eligibility(labels: list[str], language: SupportedLanguage) -> list[str]:
    """Translate recorded eligibility labels to Telugu or Hindi."""
    if language == "en":
        return labels
    return [ELIGIBILITY_LABELS.get(lbl, {}).get(language, lbl) for lbl in labels]


def localize_documents(docs: list[str], language: SupportedLanguage) -> list[str]:
    """Translate scheme document names to Telugu or Hindi."""
    if language == "en":
        return docs
    return [DOC_TRANSLATIONS.get(doc, {}).get(language, doc) for doc in docs]


def localize_steps(
    steps: list[str], source_url: str, language: SupportedLanguage
) -> list[str]:
    """Translate standard application steps to Telugu or Hindi."""
    if language == "en":
        return steps
    out: list[str] = []
    for step in steps:
        if "Visit the official portal" in step:
            if language == "te":
                out.append(f"తాజా మార్గదర్శకాల కోసం అధికారిక పోర్టల్ ({source_url}) చూడండి")
            else:
                out.append(f"नवीनतम दिशानिर्देशों के लिए आधिकारिक पोर्टल ({source_url}) देखें")
        elif "Prepare the required supporting documents" in step:
            if language == "te":
                out.append("అవసరమైన సహాయక పత్రాలను సిద్ధం చేసుకోండి")
            else:
                out.append("आवश्यक सहायक दस्तावेज़ तैयार करें")
        elif "Submit your application" in step:
            if language == "te":
                out.append("అధికారిక పోర్టల్ లేదా నియమించిన కేంద్రం ద్వారా దరఖాస్తు సమర్పించండి")
            else:
                out.append("आधिकारिक पोर्टल या निर्धारित केंद्र के माध्यम से आवेदन जमा करें")
        else:
            out.append(step)
    return out


def localize_benefit_summary(
    name: str,
    category: str,
    level: str,
    source_url: str,
    language: SupportedLanguage,
) -> str:
    """Return verified localized benefit summary pointing to the official portal."""
    cat = localize_category(category, language)
    lvl = localize_level(level, language)
    if language == "te":
        return (
            f"{name} ({cat}, {lvl}). ధృవీకరించబడిన పూర్తి ప్రయోజనాలు మరియు అర్హత "
            f"నియమాల కోసం అధికారిక పోర్టల్ ({source_url}) ను చూడండి."
        )
    if language == "hi":
        return (
            f"{name} ({cat}, {lvl})। सत्यापित लाभ विवरण और पात्रता नियमों के लिए "
            f"आधिकारिक पोर्टल ({source_url}) देखें।"
        )
    return f"{name} ({cat}, {lvl}). Refer to {source_url} for verified details."


def localize_deadline(deadline: str | None, language: SupportedLanguage) -> str:
    """Localize common deadline strings while keeping verified dates intact."""
    if not deadline:
        if language == "te":
            return "అధికారిక పోర్టల్‌లో తనిఖీ చేయండి"
        if language == "hi":
            return "आधिकारिक पोर्टल पर जाँचें"
        return "Check official portal"
    if language == "en":
        return deadline
    date_match = re.search(r"\b\d{4}-\d{2}-\d{2}\b", deadline)
    if "Open year-round" in deadline:
        return "సంవత్సరం పొడవునా తెరిచి ఉంటుంది" if language == "te" else "पूरे वर्ष खुला"
    if "Ongoing year-round" in deadline or "Ongoing continuous" in deadline:
        return "నిరంతర సేవ (సంవత్సరం పొడవునా)" if language == "te" else "निरंतर सेवा (पूरे वर्ष)"
    if date_match:
        d_str = date_match.group(0)
        return (
            f"{d_str} (అధికారిక షెడ్యూల్ ప్రకారం)"
            if language == "te"
            else f"{d_str} (आधिकारिक समय-सारणी के अनुसार)"
        )
    return deadline
