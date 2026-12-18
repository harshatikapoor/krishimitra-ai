import html, re

# (English text, Hindi, Gujarati). Text must match the page exactly. Add more rows any time.
ROWS = [
 ("Dashboard", "डैशबोर्ड", "ડેશબોર્ડ"),
 ("Check photos", "फोटो जाँचें", "ફોટા તપાસો"),
 ("Ask AI", "AI से पूछें", "AI ને પૂછો"),
 ("Weather", "मौसम", "હવામાન"),
 ("History", "इतिहास", "ઇતિહાસ"),
 ("Experts", "विशेषज्ञ", "નિષ્ણાતો"),
 ("Profile & settings", "प्रोफ़ाइल और सेटिंग", "પ્રોફાઇલ અને સેટિંગ"),
 ("Log out", "लॉग आउट", "લૉગ આઉટ"),
 ("Log in", "लॉग इन", "લૉગ ઇન"),
 ("Register", "पंजीकरण", "નોંધણી"),
 ("Start free", "मुफ़्त शुरू करें", "મફત શરૂ કરો"),
 ("Namaste,", "नमस्ते,", "નમસ્તે,"),
 ("Check crop / leaf", "फसल / पत्ता जाँचें", "પાક / પાન તપાસો"),
 ("Check soil", "मिट्टी जाँचें", "માટી તપાસો"),
 ("Weather & alerts", "मौसम और अलर्ट", "હવામાન અને ચેતવણી"),
 ("Recent checks", "हाल की जाँचें", "તાજેતરની તપાસ"),
 ("See all", "सभी देखें", "બધું જુઓ"),
 ("No photo checks yet.", "अभी तक कोई फोटो जाँच नहीं।", "હજુ કોઈ ફોટો તપાસ નથી."),
 ("Check your first photo", "अपना पहला फोटो जाँचें", "તમારો પહેલો ફોટો તપાસો"),
 ("Analyse with AI", "AI से विश्लेषण करें", "AI થી વિશ્લેષણ કરો"),
 ("What are you checking?", "आप क्या जाँच रहे हैं?", "તમે શું તપાસો છો?"),
 ("Soil", "मिट्टी", "માટી"),
 ("Crop / Leaf", "फसल / पत्ता", "પાક / પાન"),
 ("Farm environment", "खेत का वातावरण", "ખેતરનું વાતાવરણ"),
 ("What is the problem? (short)", "समस्या क्या है? (संक्षेप में)", "સમસ્યા શું છે? (ટૂંકમાં)"),
 ("Possible problem (not a confirmed diagnosis)", "संभावित समस्या (पक्का निदान नहीं)", "સંભવિત સમસ્યા (પાકું નિદાન નથી)"),
 ("What the AI can see", "AI को क्या दिख रहा है", "AI ને શું દેખાય છે"),
 ("Possible causes", "संभावित कारण", "સંભવિત કારણો"),
 ("Do this now", "अभी यह करें", "હમણાં આ કરો"),
 ("Prevention", "रोकथाम", "અટકાવ"),
 ("When to ask an expert", "विशेषज्ञ से कब पूछें", "નિષ્ણાતને ક્યારે પૂછવું"),
 ("Precautions", "सावधानियाँ", "સાવચેતીઓ"),
 ("Ask a follow-up question", "अगला सवाल पूछें", "આગળનો પ્રશ્ન પૂછો"),
 ("Delete", "हटाएँ", "કાઢી નાખો"),
 ("Try again", "फिर कोशिश करें", "ફરી પ્રયત્ન કરો"),
 ("Ask KrishiMitra", "कृषिमित्र से पूछें", "કૃષિમિત્રને પૂછો"),
 ("New chat", "नई चैट", "નવી ચેટ"),
 ("Send", "भेजें", "મોકલો"),
 ("Save changes", "बदलाव सहेजें", "ફેરફાર સાચવો"),
 ("Show weather", "मौसम दिखाएँ", "હવામાન બતાવો"),
 ("Use my location", "मेरा स्थान उपयोग करें", "મારું સ્થાન વાપરો"),
 ("Temperature", "तापमान", "તાપમાન"),
 ("Humidity", "नमी", "ભેજ"),
 ("Farming tips", "खेती के सुझाव", "ખેતીની ટિપ્સ"),
 ("Your name", "आपका नाम", "તમારું નામ"),
 ("Mobile number or email", "मोबाइल नंबर या ईमेल", "મોબાઇલ નંબર અથવા ઇમેઇલ"),
 ("Password", "पासवर्ड", "પાસવર્ડ"),
 ("Country", "देश", "દેશ"),
 ("State", "राज्य", "રાજ્ય"),
 ("District", "ज़िला", "જિલ્લો"),
 ("Village", "गाँव", "ગામ"),
 ("Language", "भाषा", "ભાષા"),
 ("Listening…", "सुन रहा हूँ…", "સાંભળું છું…"),
 ("No internet connection. Please try again.", "इंटरनेट नहीं है। फिर कोशिश करें।", "ઇન્ટરનેટ નથી. ફરી પ્રયત્ન કરો."),
]
TEXT = {en: {"hi": hi, "gu": gu} for en, hi, gu in ROWS}

def table(lang):
    return {en: v[lang] for en, v in TEXT.items() if lang in v}

NODE = re.compile(r">([^<>]+)<")
ATTR = re.compile(r'(placeholder|aria-label|title)="([^"]+)"')
CONFIRM = re.compile(r"confirm\('([^']+)'\)")

def _find(raw, lang):
    return TEXT.get(" ".join(html.unescape(raw).split()), {}).get(lang)

def translate_html(page, lang):
    def node(m):
        raw, new = m.group(1), _find(m.group(1), lang)
        if not new:
            return m.group(0)
        lead, trail = raw[:len(raw) - len(raw.lstrip())], raw[len(raw.rstrip()):]
        return ">" + lead + html.escape(new, quote=False) + trail + "<"
    def attr(m):
        new = _find(m.group(2), lang)
        return f'{m.group(1)}="{html.escape(new)}"' if new else m.group(0)
    def conf(m):
        new = _find(m.group(1), lang)
        return f"confirm('{new}')" if new else m.group(0)
    return CONFIRM.sub(conf, ATTR.sub(attr, NODE.sub(node, page)))