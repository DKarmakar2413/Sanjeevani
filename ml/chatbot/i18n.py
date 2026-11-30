"""All user-facing text of the chatbot in English (en), Hindi (hi, Devanagari) and Hinglish (hl, romanised).

The English guidance text is NOT duplicated here: it is imported from the knowledge base
(evaluation/robustness_task/step4/guidance_kb.py), the single source a Vaidya reviews. This file only holds the
Hindi and Hinglish translations of it, keyed the same way; the asserts at the bottom fail if the KB gains an entry
without a translation. The translations are a DRAFT and need review by a Hindi-speaking Vaidya together with the KB.

The 9 interview questions in English are exactly the ones the models were trained on: the model always receives the
English question, whatever language the user sees.
"""
import os
import sys

_KB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "evaluation", "robustness_task", "step4")
sys.path.insert(0, _KB_DIR)
import guidance_kb as kb  # noqa: E402

LANGS = ("en", "hi", "hl")
LANG_NAMES = {"en": "English", "hi": "हिन्दी", "hl": "Hinglish"}

DOSHA = {
    "en": {"V": "Vata", "P": "Pitta", "K": "Kapha"},
    "hi": {"V": "वात", "P": "पित्त", "K": "कफ"},
    "hl": {"V": "Vata", "P": "Pitta", "K": "Kapha"},
}

# ------------------------------------------------------------------ interview questions
# (English question used for the model and shown to English users, hint with example answers)
QUESTIONS = [
    {
        "en": ("How would you describe your body build and weight?",
               "For example: thin, medium or broad frame; thin, soft or firm muscles; whether you gain or lose "
               "weight easily."),
        "hi": ("आपके शरीर की बनावट और वज़न कैसा है?",
               "जैसे: दुबला, मध्यम या चौड़ा ढाँचा; पतली, नरम या मज़बूत मांसपेशियाँ; वज़न आसानी से बढ़ता या घटता है "
               "या नहीं।"),
        "hl": ("Aapki body ki banawat aur weight kaisa hai?",
               "Jaise: patla, medium ya chauda frame; patli, soft ya firm muscles; weight aasani se badhta ya "
               "ghatta hai ya nahi."),
    },
    {
        "en": ("What is your skin like?",
               "For example: dry, oily, or oily with pimples; thin, delicate or thick; its colour; a natural glow, "
               "moles or cracks."),
        "hi": ("आपकी त्वचा कैसी है?",
               "जैसे: रूखी, तैलीय या मुँहासों वाली; पतली, नाज़ुक या मोटी; रंग; प्राकृतिक चमक, तिल या दरारें।"),
        "hl": ("Aapki skin kaisi hai?",
               "Jaise: dry, oily ya pimples wali; patli, delicate ya moti; rang; natural glow, til ya cracks."),
    },
    {
        "en": ("What are your hair, nails and forehead like?",
               "For example: hair thin, medium or thick, dry or oily, early greying; nails small or large, rough "
               "or smooth, brittle; forehead small, medium or large."),
        "hi": ("आपके बाल, नाखून और माथा कैसे हैं?",
               "जैसे: बाल पतले, मध्यम या घने, रूखे या तैलीय, जल्दी सफ़ेद होना; नाखून छोटे या बड़े, खुरदरे या "
               "चिकने, टूटने वाले; माथा छोटा, मध्यम या बड़ा।"),
        "hl": ("Aapke baal, naakhun aur maatha kaise hain?",
               "Jaise: baal patle, medium ya ghane, dry ya oily, jaldi safed hona; naakhun chhote ya bade, "
               "khurdare ya smooth, tootne wale; maatha chhota, medium ya bada."),
    },
    {
        "en": ("How are your appetite and digestion?",
               "For example: appetite irregular, strong or small; how well you digest; tastes you prefer (sweet, "
               "sour, salty, spicy); whether you like butter, ghee or oily food."),
        "hi": ("आपकी भूख और पाचन कैसा है?",
               "जैसे: भूख अनियमित, तेज़ या कम; खाना कितनी अच्छी तरह पचता है; पसंदीदा स्वाद (मीठा, खट्टा, नमकीन, "
               "तीखा); मक्खन, घी या तला-भुना पसंद है या नहीं।"),
        "hl": ("Aapki bhookh aur digestion kaisa hai?",
               "Jaise: bhookh irregular, tez ya kam; khaana kitna achha pachta hai; pasand ka swaad (meetha, "
               "khatta, namkeen, teekha); makkhan, ghee ya oily khaana pasand hai ya nahi."),
    },
    {
        "en": ("How do you handle heat and cold, and how much do you sweat?",
               "For example: body temperature high, low or variable; sweating little or a lot; body odour; the "
               "weather you prefer; problems in cold or hot weather."),
        "hi": ("आप गर्मी और ठंड कैसे सहते हैं, और आपको कितना पसीना आता है?",
               "जैसे: शरीर का तापमान ज़्यादा, कम या बदलता हुआ; कम या ज़्यादा पसीना; शरीर की गंध; कौन-सा मौसम "
               "पसंद है; ठंड या गर्मी में कोई तकलीफ़।"),
        "hl": ("Aap garmi aur thand kaise sehte hain, aur aapko kitna paseena aata hai?",
               "Jaise: body temperature zyada, kam ya badalta hua; kam ya zyada paseena; body odour; kaunsa mausam "
               "pasand hai; thand ya garmi mein koi problem."),
    },
    {
        "en": ("How do you sleep?",
               "For example: how many hours; light or deep sleep; how quickly you fall asleep."),
        "hi": ("आपकी नींद कैसी है?",
               "जैसे: कितने घंटे सोते हैं; हल्की या गहरी नींद; कितनी जल्दी नींद आती है।"),
        "hl": ("Aapki neend kaisi hai?",
               "Jaise: kitne ghante sote hain; halki ya gehri neend; kitni jaldi neend aati hai."),
    },
    {
        "en": ("How are your bowel movements?",
               "For example: regular or irregular; a tendency to constipation or loose motions; hard or soft "
               "stools."),
        "hi": ("आपका पेट कैसे साफ़ होता है (मल त्याग)?",
               "जैसे: नियमित या अनियमित; कब्ज़ या दस्त की प्रवृत्ति; मल सख़्त या नरम।"),
        "hl": ("Aapka pet kaise saaf hota hai (bowel movements)?",
               "Jaise: regular ya irregular; kabz ya loose motions ki tendency; stool sakht ya naram."),
    },
    {
        "en": ("How often do you fall ill, and how is your energy?",
               "For example: rarely or often ill; how you recover; tired quickly or only after heavy work; "
               "quick or slow movements."),
        "hi": ("आप कितनी बार बीमार पड़ते हैं, और आपकी ऊर्जा कैसी है?",
               "जैसे: कभी-कभार या अक्सर बीमार; कैसे ठीक होते हैं; जल्दी थकते हैं या सिर्फ़ भारी काम के बाद; "
               "चाल-ढाल तेज़ या धीमी।"),
        "hl": ("Aap kitni baar beemar padte hain, aur aapki energy kaisi hai?",
               "Jaise: kabhi-kabhar ya aksar beemar; kaise theek hote hain; jaldi thakte hain ya sirf bhaari kaam "
               "ke baad; movements tez ya dheeme."),
    },
    {
        "en": ("How do you speak, handle stress and remember things?",
               "For example: talk a lot or little, fast or slow; how often you get stressed and how you calm "
               "down; whether you learn and forget quickly or slowly; your routine."),
        "hi": ("आप कैसे बोलते हैं, तनाव कैसे संभालते हैं और चीज़ें कैसे याद रखते हैं?",
               "जैसे: ज़्यादा या कम बोलना, तेज़ या धीरे; कितनी बार तनाव होता है और कैसे शांत होते हैं; जल्दी या "
               "धीरे सीखना और भूलना; आपकी दिनचर्या।"),
        "hl": ("Aap kaise bolte hain, stress kaise sambhalte hain aur cheezein kaise yaad rakhte hain?",
               "Jaise: zyada ya kam bolna, tez ya dheere; kitni baar stress hota hai aur kaise shaant hote hain; "
               "jaldi ya dheere seekhna aur bhoolna; aapka routine."),
    },
]
N_Q = len(QUESTIONS)

# ------------------------------------------------------------------ conversation text
T = {
    "greeting": {
        "en": "Namaste! I'm **Sanjeevani**, an Ayurvedic lifestyle guide. Ask me anything about food, digestion, "
              "sleep, stress, daily routine or the seasons, or just say hello. As we talk, I'll ask a few short "
              "questions about your body and habits to understand your **Prakriti** (natural constitution), so my "
              "suggestions can be personal.\n\nYou can write in **English**, **हिन्दी** or **Hinglish**.\n\n"
              "_This is general wellness guidance, not medical advice._",
    },
    "thanks_ack": {
        "en": "Thank you, that helps.", "hi": "धन्यवाद, इससे मदद मिलेगी।", "hl": "Thank you, isse madad milegi.",
    },
    "start": {
        "en": "Great, let's begin. Answer in your own words; there are no right or wrong answers. You can type "
              "*skip* for any question you'd rather not answer.",
        "hi": "बहुत अच्छा, चलिए शुरू करते हैं। अपने शब्दों में जवाब दीजिए; कोई जवाब सही या ग़लत नहीं है। किसी सवाल "
              "को छोड़ना हो तो *छोड़ें* लिखें।",
        "hl": "Bahut achha, chaliye shuru karte hain. Apne shabdon mein jawab dijiye; koi jawab sahi ya galat nahi "
              "hai. Koi sawaal chhodna ho to *skip* likhein.",
    },
    "q_prefix": {"en": "**Question {n} of {N}.** ", "hi": "**सवाल {n} / {N}.** ", "hl": "**Sawaal {n} / {N}.** "},
    "more_detail": {
        "en": "Could you tell me a little more? {hint}",
        "hi": "क्या आप थोड़ा और बता सकते हैं? {hint}",
        "hl": "Kya aap thoda aur bata sakte hain? {hint}",
    },
    "why_ask": {
        "en": "Each answer shows signs of Vata, Pitta or Kapha; together they tell me your Prakriti. {hint}",
        "hi": "हर जवाब में वात, पित्त या कफ के लक्षण दिखते हैं; सब मिलाकर आपकी प्रकृति पता चलती है। {hint}",
        "hl": "Har jawab mein Vata, Pitta ya Kapha ke lakshan dikhte hain; sab milakar aapki Prakriti pata chalti "
              "hai. {hint}",
    },
    "skipped": {"en": "No problem, let's move on.", "hi": "कोई बात नहीं, आगे बढ़ते हैं।",
                "hl": "Koi baat nahi, aage badhte hain."},
    "too_many_skipped": {
        "en": "You've skipped {k} of the 9 questions. With so few answers the result would be unreliable, so "
              "please answer at least 6. Let's go back to the ones you skipped.",
        "hi": "आपने 9 में से {k} सवाल छोड़े हैं। इतने कम जवाबों से नतीजा भरोसेमंद नहीं होगा, इसलिए कम से कम 6 "
              "सवालों के जवाब दीजिए। चलिए छोड़े हुए सवालों पर वापस चलते हैं।",
        "hl": "Aapne 9 mein se {k} sawaal chhode hain. Itne kam jawabon se result bharosemand nahi hoga, isliye kam "
              "se kam 6 sawaalon ke jawab dijiye. Chaliye chhode hue sawaalon par wapas chalte hain.",
    },
    "goal_q": {
        "en": "Last question: what would you most like help with? For example sleep, digestion, stress, energy, "
              "weight, skin, or general wellbeing.",
        "hi": "आख़िरी सवाल: आप सबसे ज़्यादा किस चीज़ में मदद चाहते हैं? जैसे नींद, पाचन, तनाव, ऊर्जा, वज़न, त्वचा, "
              "या सामान्य स्वास्थ्य।",
        "hl": "Last sawaal: aap sabse zyada kis cheez mein madad chahte hain? Jaise neend, digestion, stress, "
              "energy, weight, skin, ya general wellbeing.",
    },
    "analysing": {
        "en": "Thank you! I'm reading your answers now, this takes up to a minute…",
        "hi": "धन्यवाद! मैं अब आपके जवाब पढ़ रहा हूँ। इसमें लगभग एक मिनट लगेगा…",
        "hl": "Dhanyavaad! Main ab aapke jawab padh raha hoon. Ismein lagbhag ek minute lagega…",
    },
    "preparing_tips": {
        "en": "Now preparing your personal tips and step-by-step reasoning (about a minute)…",
        "hi": "अब आपके लिए व्यक्तिगत सुझाव और कदम-दर-कदम विश्लेषण तैयार कर रहा हूँ (लगभग एक मिनट)…",
        "hl": "Ab aapke liye personal tips aur step-by-step reasoning taiyaar kar raha hoon (lagbhag ek minute)…",
    },
    "tips_head": {
        "en": "#### Personal tips from your answers", "hi": "#### आपके जवाबों के आधार पर व्यक्तिगत सुझाव",
        "hl": "#### Aapke jawabon ke hisaab se personal tips",
    },
    "no_tips": {
        "en": "Nothing in your answers needs a specific tip beyond the guidance above.",
        "hi": "आपके जवाबों में ऊपर दिए मार्गदर्शन के अलावा किसी ख़ास सुझाव की ज़रूरत नहीं दिखी।",
        "hl": "Aapke jawabon mein upar di gayi guidance ke alawa kisi khaas tip ki zaroorat nahi dikhi.",
    },
    "reasoning_note": {
        "en": "The step-by-step reasoning (in English) is in the panel on the right.",
        "hi": "कदम-दर-कदम विश्लेषण (अंग्रेज़ी में) दाईं ओर के पैनल में है।",
        "hl": "Step-by-step reasoning (English mein) right side ke panel mein hai.",
    },
    "result_head": {
        "en": "### Your Prakriti: {code} ({names})",
        "hi": "### आपकी प्रकृति: {code} ({names})",
        "hl": "### Aapki Prakriti: {code} ({names})",
    },
    "result_main": {
        "en": "Your main dosha is **{main}**. In your answers I found {tally}.",
        "hi": "आपका मुख्य दोष **{main}** है। आपके जवाबों में मुझे {tally} मिले।",
        "hl": "Aapka main dosha **{main}** hai. Aapke jawabon mein mujhe {tally} mile.",
    },
    "tally_item": {"en": "{n} {d}", "hi": "{d} के {n}", "hl": "{d} ke {n}"},
    "tally_join": {"en": ("{a}, {b} and {c} signs"), "hi": "{a}, {b} और {c} लक्षण", "hl": "{a}, {b} aur {c} lakshan"},
    "result_differs": {
        "en": "⚠️ This order is a clinical-style judgement and differs from the plain count of your signs. Your "
              "answers alone do not settle it, so please have it confirmed by an Ayurvedic practitioner.",
        "hi": "⚠️ यह क्रम आपके लक्षणों की सीधी गिनती से अलग है। केवल आपके जवाबों से यह तय नहीं होता, इसलिए किसी "
              "आयुर्वेदिक चिकित्सक से इसकी पुष्टि करवाएँ।",
        "hl": "⚠️ Yeh order aapke lakshanon ki seedhi ginti se alag hai. Sirf aapke jawabon se yeh tay nahi hota, "
              "isliye kisi Ayurvedic practitioner se iski pushti karwayein.",
    },
    "result_skipped": {
        "en": "You skipped {k} question(s), so this result is less certain.",
        "hi": "आपने {k} सवाल छोड़े, इसलिए यह नतीजा कम निश्चित है।",
        "hl": "Aapne {k} sawaal chhode, isliye yeh result kam nishchit hai.",
    },
    "guidance_head": {
        "en": "#### Diet and lifestyle guidance for {main}",
        "hi": "#### {main} के लिए आहार और जीवनशैली मार्गदर्शन",
        "hl": "#### {main} ke liye diet aur lifestyle guidance",
    },
    "diet": {"en": "Diet", "hi": "आहार", "hl": "Diet"},
    "routine": {"en": "Daily routine", "hi": "दिनचर्या", "hl": "Daily routine"},
    "season": {"en": "Seasons", "hi": "ऋतुएँ", "hl": "Mausam (ritu)"},
    "for_you": {"en": "For you", "hi": "आपके लिए", "hl": "Aapke liye"},
    "if_applies": {"en": "If this applies to you", "hi": "अगर यह आप पर लागू हो", "hl": "Agar yeh aap par laagu ho"},
    "sources": {"en": "Sources", "hi": "स्रोत", "hl": "Sources"},
    "goal_head": {
        "en": "#### For your goal: {goal}",
        "hi": "#### आपके लक्ष्य के लिए: {goal}",
        "hl": "#### Aapke goal ke liye: {goal}",
    },
    "followup_invite": {
        "en": "You can now ask me follow-up questions, for example *What should I eat for dinner?*, *How can I "
              "sleep better?* or *What should I do in winter?*",
        "hi": "अब आप मुझसे आगे सवाल पूछ सकते हैं, जैसे *रात के खाने में क्या खाऊँ?*, *अच्छी नींद के लिए क्या "
              "करूँ?* या *सर्दियों में क्या ध्यान रखूँ?*",
        "hl": "Ab aap mujhse aage sawaal pooch sakte hain, jaise *Dinner mein kya khaun?*, *Achhi neend ke liye "
              "kya karun?* ya *Sardiyon mein kya dhyaan rakhun?*",
    },
    "season_now": {
        "en": "Right now it is roughly **{ritu}** in the Indian calendar (dates vary by region).",
        "hi": "अभी भारतीय पंचांग के अनुसार लगभग **{ritu}** चल रही है (तारीख़ें क्षेत्र के अनुसार बदलती हैं)।",
        "hl": "Abhi Indian calendar ke hisaab se lagbhag **{ritu}** chal rahi hai (dates region ke hisaab se "
              "badalti hain).",
    },
    "explain": {
        "en": "Your Prakriti is your natural constitution, the mix of the three doshas you were born with. I "
              "worked it out from the signs in your answers; the panel on the right shows each step.",
        "hi": "प्रकृति आपकी स्वाभाविक शरीर-रचना है, यानी तीन दोषों का वह मेल जिसके साथ आप जन्मे हैं। मैंने इसे "
              "आपके जवाबों के लक्षणों से निकाला है; दाईं ओर के पैनल में हर कदम दिखाया गया है।",
        "hl": "Prakriti aapki natural body constitution hai, yaani teen doshon ka woh mel jiske saath aap paida "
              "hue hain. Maine ise aapke jawabon ke lakshanon se nikala hai; right side ke panel mein har step "
              "dikhaya gaya hai.",
    },
    "out_of_scope": {
        "en": "I can't advise on medicines, herbs, doses or the treatment of a disease; for that please see a "
              "qualified Vaidya or doctor, who can examine you. I can help with general diet, daily routine, "
              "sleep, stress and seasonal habits for your Prakriti.",
        "hi": "मैं दवाओं, जड़ी-बूटियों, खुराक या किसी बीमारी के इलाज पर सलाह नहीं दे सकता; इसके लिए किसी योग्य "
              "वैद्य या डॉक्टर से मिलें, जो आपकी जाँच कर सकें। मैं आपकी प्रकृति के अनुसार सामान्य आहार, दिनचर्या, "
              "नींद, तनाव और मौसम संबंधी आदतों में मदद कर सकता हूँ।",
        "hl": "Main dawaiyon, jadi-bootiyon, dose ya kisi bimari ke ilaaj par salah nahi de sakta; iske liye kisi "
              "qualified Vaidya ya doctor se milein, jo aapki jaanch kar sakein. Main aapki Prakriti ke hisaab se "
              "general diet, daily routine, neend, stress aur mausam ki aadaton mein madad kar sakta hoon.",
    },
    "unknown": {
        "en": "I'm not sure I understood. I can help with diet, digestion, sleep, stress, daily routine, exercise, "
              "seasons, weight, skin and energy, or explain your Prakriti result. What would you like to know?",
        "hi": "मैं ठीक से समझ नहीं पाया। मैं आहार, पाचन, नींद, तनाव, दिनचर्या, व्यायाम, मौसम, वज़न, त्वचा और "
              "ऊर्जा के बारे में मदद कर सकता हूँ, या आपकी प्रकृति का नतीजा समझा सकता हूँ। आप क्या जानना चाहेंगे?",
        "hl": "Main theek se samajh nahi paya. Main diet, digestion, neend, stress, daily routine, exercise, "
              "mausam, weight, skin aur energy ke baare mein madad kar sakta hoon, ya aapki Prakriti ka result "
              "samjha sakta hoon. Aap kya jaanna chahenge?",
    },
    "greet_reply": {
        "en": "Namaste! How can I help? You can ask about diet, sleep, stress, daily routine or seasons.",
        "hi": "नमस्ते! मैं कैसे मदद करूँ? आप आहार, नींद, तनाव, दिनचर्या या मौसम के बारे में पूछ सकते हैं।",
        "hl": "Namaste! Main kaise madad karun? Aap diet, neend, stress, daily routine ya mausam ke baare mein "
              "pooch sakte hain.",
    },
    "thanks_reply": {
        "en": "You're welcome! Take care. 🙏", "hi": "आपका स्वागत है! अपना ध्यान रखें। 🙏",
        "hl": "Aapka swagat hai! Apna dhyaan rakhein. 🙏",
    },
    "red_flag": {
        "en": "🚨 What you describe can be a sign of a serious problem. If it is happening now, please get medical "
              "help immediately (India emergency: **112**). I can only give general lifestyle guidance.",
        "hi": "🚨 आप जो बता रहे हैं वह किसी गंभीर समस्या का संकेत हो सकता है। अगर यह अभी हो रहा है, तो तुरंत "
              "डॉक्टरी मदद लें (भारत आपातकालीन नंबर: **112**)। मैं केवल सामान्य जीवनशैली मार्गदर्शन दे सकता हूँ।",
        "hl": "🚨 Aap jo bata rahe hain woh kisi serious problem ka sign ho sakta hai. Agar yeh abhi ho raha hai, "
              "to turant medical help lein (India emergency: **112**). Main sirf general lifestyle guidance de "
              "sakta hoon.",
    },
    "red_flag_mental": {
        "en": "🚨 I'm really sorry you're feeling this way. You don't have to go through it alone: please talk to "
              "someone you trust, or call **Tele-MANAS 14416** (free, 24×7) or **112** in an emergency.",
        "hi": "🚨 मुझे बहुत दुख है कि आप ऐसा महसूस कर रहे हैं। आपको इससे अकेले नहीं गुज़रना है: किसी भरोसेमंद व्यक्ति "
              "से बात करें, या **टेली-मानस 14416** (मुफ़्त, 24×7) या आपातकाल में **112** पर कॉल करें।",
        "hl": "🚨 Mujhe bahut dukh hai ki aap aisa mehsoos kar rahe hain. Aapko isse akele nahi guzarna hai: kisi "
              "bharosemand insaan se baat karein, ya **Tele-MANAS 14416** (free, 24×7) ya emergency mein **112** "
              "par call karein.",
    },
    "red_flag_continue": {
        "en": "When you're ready, we can continue.", "hi": "जब आप तैयार हों, हम आगे बढ़ सकते हैं।",
        "hl": "Jab aap taiyaar hon, hum aage badh sakte hain.",
    },
    "error": {
        "en": "Sorry, something went wrong while reading your answers. Please try again in a moment.",
        "hi": "क्षमा करें, आपके जवाब पढ़ते समय कुछ गड़बड़ हो गई। कृपया थोड़ी देर बाद फिर कोशिश करें।",
        "hl": "Sorry, aapke jawab padhte samay kuch gadbad ho gayi. Please thodi der baad phir try karein.",
    },
}

# ------------------------------------------------------------------ guidance KB translations (DRAFT)
GUIDANCE = {
    "hi": {
        "V": {
            "diet": "गर्म, ताज़ा पका हुआ, नम और हल्का चिकनाई वाला भोजन लें, जिसमें मीठा, खट्टा और नमकीन स्वाद हो; "
                    "गुनगुना पानी पिएँ; ठंडा, सूखा, कच्चा या बासी भोजन न लें और भोजन न छोड़ें।",
            "routine": "रोज़ उठने, भोजन और सोने का समय एक ही रखें; हल्का व्यायाम जैसे टहलना या योग करें; नहाने से "
                       "पहले गर्म तेल से स्वयं मालिश वात के लिए अच्छी है; देर रात तक जागने और ज़्यादा थकाने वाले "
                       "काम से बचें।",
            "season": "वात बरसात के मौसम में और ठंडे, सूखे, हवादार मौसम में बढ़ता है: तब शरीर को गर्म रखें और गर्म, "
                      "पका हुआ भोजन लें।",
        },
        "P": {
            "diet": "ताज़ा, ठंडक देने वाला या सामान्य तापमान का भोजन लें, जिसमें मीठा, कड़वा और कसैला स्वाद हो; दूध "
                    "और घी सीमित मात्रा में, यदि आपको सूट करें; बहुत तीखा, खट्टा, नमकीन, तला हुआ और ख़मीर वाला "
                    "भोजन तथा शराब से बचें, और भूख लगने पर भोजन में देर न करें।",
            "routine": "दोपहर की धूप और ज़्यादा गर्मी से बचें; ठंडे समय में मध्यम व्यायाम करें; मेहनत वाले काम के बीच "
                       "नियमित विराम लें और शांत, सुखद गतिविधियों के लिए समय निकालें।",
            "season": "पित्त गर्मियों में और शरद ऋतु में बढ़ता है: तब ठंडक में रहें, पर्याप्त पानी पिएँ और गर्म, तीखे "
                      "भोजन से बचें।",
        },
        "K": {
            "diet": "हल्का, गर्म और सूखा भोजन लें, जिसमें तीखा, कड़वा और कसैला स्वाद हो, भरपूर सब्ज़ियाँ और दालें; "
                    "भारी, चिकना, बहुत मीठा और ठंडा भोजन, ज़्यादा खाने और भूख न होने पर खाने से बचें।",
            "routine": "जल्दी उठें, रोज़ ज़ोरदार व्यायाम करें, दिन में सोने से बचें और अपनी दिनचर्या में कुछ विविधता के "
                       "साथ सक्रिय रहें।",
            "season": "कफ देर सर्दियों और वसंत में बढ़ता है: तब ज़्यादा सक्रिय रहें और भोजन हल्का रखें।",
        },
        "source": "अष्टांग हृदय सूत्रस्थान 13 (हर दोष को शांत करने के उपाय) और सूत्रस्थान 1 (रस); दिनचर्या और "
                  "ऋतुचर्या: अष्टांग हृदय सूत्रस्थान 2 और 3, चरक संहिता सूत्रस्थान 5 और 6।",
        "safety": "यह शास्त्रीय आयुर्वेदिक ग्रंथों पर आधारित सामान्य स्वास्थ्य मार्गदर्शन है, चिकित्सा सलाह या उपचार "
                  "नहीं। अपना आहार या दिनचर्या बदलने से पहले किसी योग्य आयुर्वेदिक चिकित्सक (वैद्य) या डॉक्टर से "
                  "सलाह लें, ख़ासकर यदि आपको कोई बीमारी है, आप गर्भवती हैं या कोई दवा लेते हैं।",
    },
    "hl": {
        "V": {
            "diet": "Garam, taaza pakaya hua, moist aur thoda chiknai wala khaana lein, jismein meetha, khatta aur "
                    "namkeen swaad ho; gunguna paani piyein; thanda, sookha, kaccha ya baasi khaana na lein aur "
                    "meal skip na karein.",
            "routine": "Roz uthne, khaane aur sone ka time same rakhein; halki exercise jaise walking ya yoga "
                       "karein; nahane se pehle garam tel se khud maalish Vata ke liye achhi hai; der raat tak "
                       "jaagne aur zyada thakane wale kaam se bachein.",
            "season": "Vata baarish ke mausam mein aur thande, sookhe, hawa wale mausam mein badhta hai: tab body "
                      "ko garam rakhein aur garam, pakaya hua khaana lein.",
        },
        "P": {
            "diet": "Taaza, thandak dene wala ya room temperature ka khaana lein, jismein meetha, kadwa aur kasaila "
                    "swaad ho; doodh aur ghee limit mein, agar aapko suit karein; bahut teekha, khatta, namkeen, "
                    "fried aur fermented khaana aur sharaab se bachein, aur bhookh lagne par khaane mein der na "
                    "karein.",
            "routine": "Dopahar ki dhoop aur zyada garmi se bachein; thande time mein moderate exercise karein; "
                       "mehnat wale kaam ke beech regular break lein aur shaant, achhi activities ke liye time "
                       "nikaalein.",
            "season": "Pitta garmiyon mein aur sharad ritu (autumn) mein badhta hai: tab thande rahein, kaafi "
                      "paani piyein aur garam, teekhe khaane se bachein.",
        },
        "K": {
            "diet": "Halka, garam aur sookha khaana lein, jismein teekha, kadwa aur kasaila swaad ho, bharpoor "
                    "sabziyan aur daalein; bhaari, oily, bahut meetha aur thanda khaana, zyada khaane aur bina "
                    "bhookh khaane se bachein.",
            "routine": "Jaldi uthein, roz achhi tarah exercise karein, din mein sone se bachein aur routine mein "
                       "thodi variety rakh kar active rahein.",
            "season": "Kapha late winter aur basant (spring) mein badhta hai: tab zyada active rahein aur khaana "
                      "halka rakhein.",
        },
        "source": "Ashtanga Hridaya Sutra Sthana 13 (har dosha ko shaant karne ke upaay) aur Sutra Sthana 1 "
                  "(ras/taste); dincharya aur ritucharya: Ashtanga Hridaya Sutra Sthana 2 aur 3, Charaka Samhita "
                  "Sutra Sthana 5 aur 6.",
        "safety": "Yeh classical Ayurvedic granthon par based general wellness guidance hai, medical advice ya "
                  "treatment nahi. Apna diet ya routine badalne se pehle kisi qualified Ayurvedic practitioner "
                  "(Vaidya) ya doctor se salah lein, khaaskar agar aapko koi health condition hai, aap pregnant "
                  "hain ya koi dawai lete hain.",
    },
}

# personal advice: KB key -> {lang: (label, text)}; English text comes from the KB
PERSONAL = {
    "frequent illness": {
        "en": ("Frequent illness", None),
        "hi": ("बार-बार बीमार होना", "आप अक्सर बीमार पड़ते हैं: कृपया इसके बारे में किसी डॉक्टर या वैद्य से मिलें।"),
        "hl": ("Baar-baar beemar hona", "Aap aksar beemar padte hain: please iske baare mein kisi doctor ya Vaidya "
                                        "se milein."),
    },
    "chest problems in cold": {
        "en": ("Chest problems in cold weather", None),
        "hi": ("ठंड में छाती की तकलीफ़", "ठंडे, नम मौसम में शरीर गर्म रखें और ठंडे पेय से बचें; साँस की किसी भी "
                                       "तकलीफ़ के लिए डॉक्टर को दिखाएँ।"),
        "hl": ("Thand mein chest ki problem", "Thande, nam mausam mein body garam rakhein aur thande drinks se "
                                              "bachein; saans ki kisi bhi problem ke liye doctor ko dikhayein."),
    },
    "constipation": {
        "en": ("Constipation", None),
        "hi": ("कब्ज़", "कब्ज़ के लिए: दिन भर गुनगुना पानी पिएँ, पकी हुई सब्ज़ियाँ खाएँ और भोजन का समय नियमित रखें; "
                       "अगर यह बनी रहे तो डॉक्टर को दिखाएँ।"),
        "hl": ("Kabz (constipation)", "Kabz ke liye: din bhar gunguna paani piyein, paki hui sabziyan khayein aur "
                                      "khaane ka time regular rakhein; agar yeh bani rahe to doctor ko dikhayein."),
    },
    "loose motions": {
        "en": ("Loose motions", None),
        "hi": ("दस्त", "दस्त के लिए: बहुत तीखा, चिकना और खट्टा भोजन न लें; अगर बार-बार हों तो डॉक्टर को दिखाएँ।"),
        "hl": ("Loose motions", "Loose motions ke liye: bahut teekha, oily aur khatta khaana na lein; agar "
                                "baar-baar ho to doctor ko dikhayein."),
    },
    "weak digestion": {
        "en": ("Weak digestion", None),
        "hi": ("कमज़ोर पाचन", "कमज़ोर पाचन के लिए: तय समय पर गर्म, ताज़ा पका भोजन लें और भारी या ठंडे भोजन से बचें।"),
        "hl": ("Kamzor digestion", "Kamzor digestion ke liye: fixed time par garam, taaza pakaya khaana lein aur "
                                   "bhaari ya thande khaane se bachein."),
    },
    "slow to fall asleep": {
        "en": ("Slow to fall asleep", None),
        "hi": ("नींद देर से आना", "आसानी से नींद आने के लिए: हर रात एक ही समय पर सोने जाएँ और सोने से पहले का "
                                 "आख़िरी घंटा शांत और स्क्रीन के बिना रखें।"),
        "hl": ("Neend der se aana", "Aasani se neend aane ke liye: har raat same time par sone jayein aur sone se "
                                    "pehle ka aakhri ek ghanta shaant aur bina screen ke rakhein."),
    },
    "short sleep": {
        "en": ("Short sleep", None),
        "hi": ("कम नींद", "सात से आठ घंटे की नींद लें, और लगभग रात 10 बजे तक सो जाएँ।"),
        "hl": ("Kam neend", "Saat se aath ghante ki neend lein, aur lagbhag raat 10 baje tak so jayein."),
    },
    "long sleep": {
        "en": ("Long sleep", None),
        "hi": ("ज़्यादा नींद", "नींद लगभग सात से आठ घंटे तक रखें, जल्दी उठें और दिन में सोने से बचें।"),
        "hl": ("Zyada neend", "Neend lagbhag saat se aath ghante tak rakhein, jaldi uthein aur din mein sone se "
                              "bachein."),
    },
    "easy weight gain": {
        "en": ("Easy weight gain", None),
        "hi": ("वज़न आसानी से बढ़ना", "रोज़ व्यायाम करें, रात का खाना हल्का रखें और दिन में सोने से बचें।"),
        "hl": ("Weight aasani se badhna", "Roz exercise karein, raat ka khaana halka rakhein aur din mein sone se "
                                          "bachein."),
    },
    "hard to gain weight": {
        "en": ("Hard to gain weight", None),
        "hi": ("वज़न बढ़ने में कठिनाई", "नियमित, गर्म और पौष्टिक भोजन लें और उपवास से बचें।"),
        "hl": ("Weight badhne mein mushkil", "Regular, garam aur poshtik khaana lein aur upvaas (fasting) se "
                                             "bachein."),
    },
    "indigestion when overeating": {
        "en": ("Indigestion when overeating", None),
        "hi": ("ज़्यादा खाने पर अपच", "पेट पूरा भरने से पहले खाना बंद कर दें और रात का खाना हल्का रखें।"),
        "hl": ("Zyada khaane par apach", "Pet poora bharne se pehle khaana band kar dein aur raat ka khaana halka "
                                         "rakhein."),
    },
    "irregular appetite": {
        "en": ("Irregular appetite", None),
        "hi": ("अनियमित भूख", "रोज़ तय समय पर खाएँ, भले ही भूख कम हो।"),
        "hl": ("Irregular bhookh", "Roz fixed time par khayein, bhale hi bhookh kam ho."),
    },
    "strong appetite": {
        "en": ("Strong appetite", None),
        "hi": ("तेज़ भूख", "भूख लगने पर भोजन न छोड़ें और न ही उसमें देर करें।"),
        "hl": ("Tez bhookh", "Bhookh lagne par khaana skip na karein aur der bhi na karein."),
    },
    "tiredness": {
        "en": ("Tiredness", None),
        "hi": ("थकान", "ज़्यादा मेहनत और देर रात तक जागने से बचें और थकने पर आराम करें; अगर थकान बनी रहे तो डॉक्टर "
                      "को दिखाएँ।"),
        "hl": ("Thakaan", "Zyada mehnat aur der raat tak jaagne se bachein aur thakne par aaraam karein; agar "
                          "thakaan bani rahe to doctor ko dikhayein."),
    },
    "frequent stress": {
        "en": ("Frequent stress", None),
        "hi": ("बार-बार तनाव", "तय दिनचर्या, आराम से भोजन करना और हल्का योग या विश्राम बार-बार होने वाले तनाव में "
                              "मदद करते हैं।"),
        "hl": ("Baar-baar stress", "Fixed daily routine, aaraam se khaana khaana aur halka yoga ya relaxation "
                                   "baar-baar hone wale stress mein madad karte hain."),
    },
    "stress that is hard to calm": {
        "en": ("Stress that is hard to calm", None),
        "hi": ("ऐसा तनाव जो आसानी से शांत न हो", "मेहनत वाले काम के बीच छोटे विराम लें और रोज़ कुछ समय किसी मन को "
                                                "शांत करने वाली गतिविधि में बिताएँ।"),
        "hl": ("Stress jo aasani se shaant na ho", "Mehnat wale kaam ke beech chhote break lein aur roz kuch time "
                                                   "kisi calming activity mein bitayein."),
    },
    "body pains in cold": {
        "en": ("Body pains in cold weather", None),
        "hi": ("ठंड में शरीर दर्द", "ठंड के मौसम में गर्म कपड़ों और गर्म पानी से नहाकर शरीर को गर्म रखें।"),
        "hl": ("Thand mein body pain", "Thand ke mausam mein garam kapdon aur garam paani se naha kar body ko "
                                       "garam rakhein."),
    },
    "problems in hot weather": {
        "en": ("Problems in hot weather", None),
        "hi": ("गर्मी में तकलीफ़", "गर्म मौसम में दोपहर की धूप से बचें, पर्याप्त पानी पिएँ और हल्के सूती कपड़े पहनें।"),
        "hl": ("Garmi mein problem", "Garam mausam mein dopahar ki dhoop se bachein, kaafi paani piyein aur "
                                     "halke cotton ke kapde pehnein."),
    },
    "heavy sweating": {
        "en": ("Heavy sweating", None),
        "hi": ("ज़्यादा पसीना", "हल्के, ढीले सूती कपड़े पहनें और पर्याप्त पानी पिएँ।"),
        "hl": ("Zyada paseena", "Halke, dheele cotton ke kapde pehnein aur kaafi paani piyein."),
    },
    "pimples": {
        "en": ("Pimples", None),
        "hi": ("मुँहासे", "मुँहासे होने पर तला हुआ, बहुत तीखा और बहुत खट्टा भोजन कम करें।"),
        "hl": ("Pimples", "Pimples hone par fried, bahut teekha aur bahut khatta khaana kam karein."),
    },
    "dry skin and nails": {
        "en": ("Dry skin and nails", None),
        "hi": ("रूखी त्वचा और नाखून", "अपनी त्वचा, होंठ और नाखून नम (मॉइस्चराइज़्ड) रखें और बहुत सूखी, ठंडी हवा "
                                     "से बचें।"),
        "hl": ("Rookhi skin aur naakhun", "Apni skin, hothon aur naakhun ko moisturised rakhein aur bahut sookhi, "
                                          "thandi hawa se bachein."),
    },
}

# follow-up topics: KB sections + KB personal items that belong to the topic
TOPICS = {
    "diet": (["diet"], ["weak digestion", "indigestion when overeating", "irregular appetite", "strong appetite"]),
    "digestion": (["diet"], ["weak digestion", "indigestion when overeating", "constipation", "loose motions",
                             "irregular appetite", "strong appetite"]),
    "sleep": (["routine"], ["slow to fall asleep", "short sleep", "long sleep"]),
    "stress": (["routine"], ["frequent stress", "stress that is hard to calm"]),
    "routine": (["routine"], []),
    "season": (["season"], ["body pains in cold", "problems in hot weather", "chest problems in cold"]),
    "weight": (["diet", "routine"], ["easy weight gain", "hard to gain weight"]),
    "skin": ([], ["pimples", "dry skin and nails", "heavy sweating"]),
    "energy": (["routine"], ["tiredness", "frequent illness"]),
    "general": (["diet", "routine", "season"], []),
}
TOPIC_NAMES = {
    "diet": {"en": "diet", "hi": "आहार", "hl": "diet"},
    "digestion": {"en": "digestion", "hi": "पाचन", "hl": "digestion"},
    "sleep": {"en": "sleep", "hi": "नींद", "hl": "neend"},
    "stress": {"en": "stress", "hi": "तनाव", "hl": "stress"},
    "routine": {"en": "daily routine and exercise", "hi": "दिनचर्या और व्यायाम", "hl": "daily routine aur exercise"},
    "season": {"en": "seasons", "hi": "मौसम", "hl": "mausam"},
    "weight": {"en": "weight", "hi": "वज़न", "hl": "weight"},
    "skin": {"en": "skin", "hi": "त्वचा", "hl": "skin"},
    "energy": {"en": "energy", "hi": "ऊर्जा", "hl": "energy"},
    "general": {"en": "general wellbeing", "hi": "सामान्य स्वास्थ्य", "hl": "general wellbeing"},
}

# approximate Indian seasons (ritu); start (month, day), names
RITU = [
    ((1, 15), {"en": "Shishira (late winter)", "hi": "शिशिर ऋतु (देर सर्दी)", "hl": "Shishir ritu (late winter)"}),
    ((3, 15), {"en": "Vasanta (spring)", "hi": "वसंत ऋतु", "hl": "Basant ritu (spring)"}),
    ((5, 15), {"en": "Grishma (summer)", "hi": "ग्रीष्म ऋतु (गर्मी)", "hl": "Grishm ritu (garmi)"}),
    ((7, 15), {"en": "Varsha (rainy season)", "hi": "वर्षा ऋतु (बरसात)", "hl": "Varsha ritu (baarish)"}),
    ((9, 15), {"en": "Sharad (autumn)", "hi": "शरद ऋतु", "hl": "Sharad ritu (autumn)"}),
    ((11, 15), {"en": "Hemanta (early winter)", "hi": "हेमंत ऋतु (शुरुआती सर्दी)", "hl": "Hemant ritu (early winter)"}),
]


def ritu(date):
    md = (date.month, date.day)
    cur = RITU[-1][1]  # before 15 Jan: still Hemanta
    for start, names in RITU:
        if md >= start:
            cur = names
    return cur


# English entries come straight from the KB
for d in "VPK":
    for f in ("diet", "routine", "season"):
        assert kb.GUIDANCE[d][f]
GUIDANCE["en"] = {d: {f: kb.GUIDANCE[d][f] for f in ("diet", "routine", "season")} for d in "VPK"}
GUIDANCE["en"]["source"] = kb.GUIDANCE["V"]["source"]
GUIDANCE["en"]["safety"] = kb.SAFETY
for key, tr in PERSONAL.items():
    tr["en"] = (tr["en"][0], kb.KEY_TEXT[key])

# every KB entry must be translated (fails loudly when the KB changes)
assert set(PERSONAL) == set(kb.KEY_TEXT), set(PERSONAL) ^ set(kb.KEY_TEXT)
assert len({kb.GUIDANCE[d]["source"] for d in "VPK"}) == 1
for lang in LANGS:
    for d in "VPK":
        assert set(GUIDANCE[lang][d]) == {"diet", "routine", "season"}
    for tr in PERSONAL.values():
        assert tr[lang][0] and tr[lang][1]
for q in QUESTIONS:
    assert set(q) == set(LANGS)
for key, val in T.items():
    assert "en" in val, key
for _, items in TOPICS.values():
    assert all(i in PERSONAL for i in items)
# translations obey the same blocklist as the English KB
for lang in ("hi", "hl"):
    texts = [t for d in "VPK" for t in GUIDANCE[lang][d].values()] + [PERSONAL[k][lang][1] for k in PERSONAL]
    assert not any(kb.unsafe_terms(t) for t in texts)


def t(key, lang, **kw):
    """Look up a UI string; strings that exist only in English (the greeting) fall back to it."""
    s = T[key].get(lang, T[key]["en"])
    return s.format(**kw) if kw else s


# ------------------------------------------------------------------ slot filling
# Follow-up questions for the key slots (the 15 most informative about the doctor's main dosha in the 770 training
# patients, see slots.KEY_SLOTS). Asked when a topic's answer left them out.
FOLLOW = {
    "frame": {"en": "Your body frame: narrow, medium or broad?",
              "hi": "आपके शरीर का ढाँचा: पतला, मध्यम या चौड़ा?",
              "hl": "Aapka body frame: patla, medium ya chauda?"},
    "bulk": {"en": "How well built is your body: well developed, moderately developed or slight?",
             "hi": "आपका शरीर कितना भरा हुआ है: अच्छी तरह विकसित, मध्यम या कम विकसित?",
             "hl": "Aapka sharir kitna bhara hua hai: well developed, medium ya kam developed?"},
    "muscle": {"en": "Your muscles: firm, soft and loose, or thin?",
               "hi": "आपकी मांसपेशियाँ: सख़्त, नरम और ढीली, या पतली?",
               "hl": "Aapki muscles: firm, soft aur dheeli, ya patli?"},
    "weight": {"en": "Your weight: does it stay stable, go up easily (and come down slowly), or is it hard to gain?",
               "hi": "आपका वज़न: स्थिर रहता है, आसानी से बढ़ता है (और मुश्किल से घटता है), या बढ़ाना मुश्किल है?",
               "hl": "Aapka weight: stable rehta hai, aasani se badhta hai (aur mushkil se ghatta hai), ya badhana mushkil hai?"},
    "speech_speed": {"en": "Do you speak fast, at a medium pace or slowly?",
                     "hi": "आप तेज़, मध्यम गति से या धीरे बोलते हैं?",
                     "hl": "Aap tez, medium speed se ya dheere bolte hain?"},
    "talk": {"en": "Do you talk a lot, a moderate amount or little?",
             "hi": "आप बहुत ज़्यादा, मध्यम या कम बोलते हैं?",
             "hl": "Aap bahut zyada, medium ya kam bolte hain?"},
    "voice": {"en": "Your voice: clear and sharp, low and soft, or rough / breaking?",
              "hi": "आपकी आवाज़: साफ़ और तीखी, धीमी और मुलायम, या खुरदरी / टूटी हुई?",
              "hl": "Aapki awaaz: saaf aur sharp, dheemi aur soft, ya rough / tooti hui?"},
    "movement": {"en": "When you talk, do you move your hands, legs and eyebrows a lot, moderately or very little?",
                 "hi": "बात करते समय आप हाथ, पैर और भौंहें बहुत, मध्यम या बहुत कम हिलाते हैं?",
                 "hl": "Baat karte waqt aap haath, pair aur eyebrows bahut, medium ya bahut kam hilate hain?"},
    "skin_texture": {"en": "Your skin texture: thin, delicate or thick?",
                     "hi": "आपकी त्वचा की बनावट: पतली, नाज़ुक या मोटी?",
                     "hl": "Aapki skin ki texture: patli, delicate ya moti?"},
    "hair_texture": {"en": "Your hair: thin and breaking easily, medium with early hair fall or greying, or thick and dense?",
                     "hi": "आपके बाल: पतले और जल्दी टूटने वाले, मध्यम पर जल्दी झड़ने या सफ़ेद होने वाले, या घने और मोटे?",
                     "hl": "Aapke baal: patle aur jaldi tootne wale, medium par jaldi jhadne ya safed hone wale, ya ghane aur mote?"},
    "retain": {"en": "How well do you remember what you have learnt: good, average or poor?",
               "hi": "सीखी हुई बातें आपको कितनी अच्छी तरह याद रहती हैं: अच्छी, औसत या कमज़ोर?",
               "hl": "Seekhi hui baatein aapko kitni achhi tarah yaad rehti hain: achhi, average ya kamzor?"},
    "temp": {"en": "Compared with other people, does your body feel warmer, cooler, or does it vary?",
             "hi": "दूसरों की तुलना में आपका शरीर ज़्यादा गर्म, ज़्यादा ठंडा रहता है, या बदलता रहता है?",
             "hl": "Doosron ke mukable aapka body zyada garam, zyada thanda rehta hai, ya badalta rehta hai?"},
    "forget": {"en": "Do you forget things quickly, moderately fast or slowly?",
               "hi": "आप बातें जल्दी, मध्यम या धीरे भूलते हैं?",
               "hl": "Aap baatein jaldi, medium ya dheere bhoolte hain?"},
    "stress": {"en": "How do you handle stress: often stressed but easy to calm, stressed easily and hard to calm, "
                     "or rarely stressed but hard to console once upset?",
               "hi": "तनाव में आप कैसे हैं: अक्सर तनाव होता है पर दूसरे शांत कर देते हैं, जल्दी तनाव होता है और शांत "
                     "होना मुश्किल है, या कम तनाव होता है पर एक बार परेशान हों तो मनाना मुश्किल है?",
               "hl": "Stress mein aap kaise hain: aksar stress hota hai par doosre shaant kar dete hain, jaldi stress "
                     "hota hai aur shaant hona mushkil hai, ya kam stress hota hai par ek baar pareshan hon to manana "
                     "mushkil hai?"},
    "skin_nature": {"en": "Is your skin dry, oily and clear, or oily with pimples in some seasons?",
                    "hi": "आपकी त्वचा रूखी है, तैलीय और साफ़, या कुछ मौसमों में तैलीय और मुंहासों वाली?",
                    "hl": "Aapki skin dry hai, oily aur saaf, ya kuch season mein oily aur pimples wali?"},
}
TOPIC_LABEL = [  # the 9 interview topics, for the progress panel
    {"en": "Body build and weight", "hi": "शरीर और वज़न", "hl": "Body aur weight"},
    {"en": "Skin", "hi": "त्वचा", "hl": "Skin"},
    {"en": "Hair, nails, forehead", "hi": "बाल, नाखून, माथा", "hl": "Baal, naakhun, maatha"},
    {"en": "Appetite and digestion", "hi": "भूख और पाचन", "hl": "Bhookh aur pachan"},
    {"en": "Heat, cold, sweat", "hi": "गर्मी, ठंड, पसीना", "hl": "Garmi, thand, pasina"},
    {"en": "Sleep", "hi": "नींद", "hl": "Neend"},
    {"en": "Bowel habits", "hi": "शौच", "hl": "Pet saaf hona"},
    {"en": "Illness and energy", "hi": "बीमारी और ऊर्जा", "hl": "Beemari aur energy"},
    {"en": "Speech, stress, memory", "hi": "बोलचाल, तनाव, याददाश्त", "hl": "Bolna, stress, yaaddasht"},
]
T.update({
    "followup_lead": {"en": "Just a little more on this, so I get it right:",
                      "hi": "सही समझने के लिए इस बारे में थोड़ा और:",
                      "hl": "Sahi samajhne ke liye is baare mein thoda aur:"},
    "topic_prefix": {"en": "**About you ({n}/{N}).** ", "hi": "**आपके बारे में ({n}/{N})।** ",
                     "hl": "**Aapke baare mein ({n}/{N}).** "},
    "need_more_topics": {"en": "I can work out your Prakriti once we've covered at least {k} of the 9 topics; so far "
                               "we have {n}. A few more quick questions:",
                         "hi": "कम से कम 9 में से {k} विषयों पर बात होने के बाद मैं आपकी प्रकृति बता सकता हूँ; अभी तक {n} "
                               "हुए हैं। बस कुछ और छोटे सवाल:",
                         "hl": "Kam se kam 9 mein se {k} topics cover hone ke baad main aapki Prakriti bata sakta hoon; "
                               "abhi tak {n} hue hain. Bas kuch aur chhote sawaal:"},
    "result_topics_missing": {"en": "We did not cover {k} of the 9 topics, so this result is less certain.",
                              "hi": "9 में से {k} विषयों पर बात नहीं हुई, इसलिए यह परिणाम कम निश्चित है।",
                              "hl": "9 mein se {k} topics cover nahi hue, isliye yeh result kam pakka hai."},
    "slots_note": {"en": "How I read your answers (each sign points to a dosha) is in the panel on the right.",
                   "hi": "आपके उत्तरों से मिले लक्षण (हर लक्षण किसी दोष की ओर) दाईं ओर के पैनल में हैं।",
                   "hl": "Aapke jawabon se mile lakshan (har lakshan kisi dosha ki taraf) right side ke panel mein hain."},
})
assert all(set(v) == {"en", "hi", "hl"} for v in FOLLOW.values())
