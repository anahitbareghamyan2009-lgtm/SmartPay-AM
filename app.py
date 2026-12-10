import streamlit as st
from google import genai
from google.genai import types
import requests

# Էջի կարգավորումներ
st.set_page_config(page_title="Խելացի Վարկային և Ապառիկի Օգնական", page_icon="💳", layout="wide")

# API բանալիների ստացում Streamlit Secrets-ից
GEMINI_API_KEY = st.secrets.get("GEMINI_API_KEY", "")
TELEGRAM_BOT_TOKEN = st.secrets.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = st.secrets.get("TELEGRAM_CHAT_ID", "")

# Telegram հաղորդագրություն ուղարկելու ֆունկցիա
def send_telegram_lead(name, phone, loan_type, amount, months, monthly_payment):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False
    text = (
        f"🔔 **Նոր Հայտ Կայքից**\n\n"
        f"👤 **Անուն:** {name}\n"
        f"📞 **Հեռախոս:** {phone}\n"
        f"📌 **Տեսակ:** {loan_type}\n"
        f"💰 **Գումար:** {amount:,.0f} AMD\n"
        f"📅 **Ժամկետ:** {months} ամիս\n"
        f"💳 **Ամսական վճար (մոտավոր):** {monthly_payment:,.0f} AMD"
    )
    url = f"https://telegram.org{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "Markdown"}
    try:
        res = requests.post(url, json=payload)
        return res.status_code == 200
    except Exception:
        return False

# Վերնագիր
st.title("💳 Խելացի Վարկային և Ապառիկի Օգնական")
st.markdown("Հաշվիր քո ամսական վճարը, ստացիր անհատական խորհրդատվություն արհեստական բանականությունից և դիմիր հարմար պայմաններով։")
st.divider()

# Կայքի բաժանում 2 հիմնական սյունակի
col_calc, col_ai = st.columns([1.1, 1], gap="large")

# --- ՍՅՈՒՆԱԿ 1: ՀԱՇՎԻՉ ԵՎ ՀԱՅՏԻ ՈՒՂԱՐԿՈՒՄ ---
with col_calc:
    st.subheader("🧮 Վարկի և Ապառիկի Հաշվիչ")
    
    loan_type = st.radio("Ի՞նչ ես ուզում ձևակերպել", ["Ապառիկ գնում", "Սպառողական վարկ"], horizontal=True)
    
    c1, c2 = st.columns(2)
    with c1:
        amount = st.number_input("Ապրանքի արժեքը կամ վարկի գումարը (AMD)", min_value=20000, max_value=20000000, value=300000, step=10000)
        months = st.select_slider("Ժամկետը (ամիս)", options=[3, 6, 9, 12, 18, 24, 36, 48, 60], value=12)
    with c2:
        down_payment = st.number_input("Կանխավճար (AMD)", min_value=0, max_value=int(amount), value=0, step=10000)
        interest_rate = st.number_input("Տարեկան տոկոսադրույք (%)", min_value=0.0, max_value=40.0, value=14.0, step=0.5)
        
    income = st.number_input("Քո ամսական մաքուր եկամուտը (AMD) — բեռնվածությունը ստուգելու համար", min_value=0, max_value=10000000, value=250000, step=10000)

    # Հաշվարկի բանաձև (Անուիտետային)
    principal = amount - down_payment
    if principal <= 0:
        monthly_payment = 0
        total_payment = down_payment
    elif interest_rate == 0:
        monthly_payment = principal / months
        total_payment = amount
    else:
        monthly_rate = (interest_rate / 100) / 12
        monthly_payment = principal * (monthly_rate * (1 + monthly_rate) ** months) / ((1 + monthly_rate) ** months - 1)
        total_payment = (monthly_payment * months) + down_payment

    overpayment = total_payment - amount

    # Արդյունքների ցուցադրում
    st.markdown("### 📊 Հաշվարկի արդյունքը")
    m1, m2, m3 = st.columns(3)
    m1.metric("Ամսական վճար", f"{monthly_payment:,.0f} ֏")
    m2.metric("Ընդհանուր գումար", f"{total_payment:,.0f} ֏")
    m3.metric("Տոկոսագումար", f"{overpayment:,.0f} ֏")

    # Բյուջեի ծանրաբեռնվածության գնահատական
    if income > 0 and monthly_payment > 0:
        ratio = (monthly_payment / income) * 100
        if ratio <= 30:
            st.success(f"✅ **Հարմար տարբերակ է.** Ամսական վճարը կազմում է քո եկամտի {ratio:.1f}%-ը։ Բանկերի կողմից հաստատման հավանականությունը բարձր է։")
        elif ratio <= 50:
            st.warning(f"⚠️ **Միջին ծանրաբեռնվածություն.** Վճարը կազմում է եկամտիդ {ratio:.1f}%-ը։ Կարող ես դիտարկել ավելի երկար ժամկետ՝ ամսական վճարը փոքրացնելու համար։")
        else:
            st.error(f"🚨 **Բարձր ռիսկ.** Վճարը գերազանցում է եկամտիդ 50%-ը ({ratio:.1f}%)։ Մեծ է հավանականությունը, որ բանկը կմերժի կամ կպահանջի երաշխավոր։")

    st.divider()

    # Հայտի ուղարկման դաշտ
    st.subheader("📩 Թողնել հայտ՝ հարմար պայմաններ ստանալու համար")
    with st.form("lead_form", clear_on_submit=True):
        f1, f2 = st.columns(2)
        with f1:
            user_name = st.text_input("Անուն Ազգանուն *")
        with f2:
            user_phone = st.text_input("Հեռախոսահամար * (օր.՝ 099 123456)")
        
        submitted = st.form_submit_button("Ուղարկել հայտը", use_container_width=True, type="primary")
        if submitted:
            if not user_name or not user_phone:
                st.error("Խնդրում ենք լրացնել անունը և հեռախոսահամարը։")
            else:
                sent = send_telegram_lead(user_name, user_phone, loan_type, amount, months, monthly_payment)
                if sent:
                    st.success("🎉 Շնորհակալություն։ Քո հայտը հաջողությամբ ուղարկվեց։ Մեր մասնագետը շուտով կկապվի քեզ հետ։")
                else:
                    st.info("✅ Հայտն ընդունված է։ (Ծանուցում. Telegram-ի կարգավորումները դեռ միացված չեն)")

# --- ՍՅՈՒՆԱԿ 2: AI ՎԱՐԿԱՅԻՆ ԽՈՐՀՐԴԱՏՈՒ ---
with col_ai:
    st.subheader("🤖 AI Վարկային Խորհրդատու")
    st.caption("Հարցրու ամեն ինչ վարկերի, ապառիկի, վարկային պատմության կամ փաստացի տոկոսադրույքի մասին։")

    # Չաթի պատմության պահպանում
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Բարև Ձեզ։ Ես Ձեր AI վարկային խորհրդատուն եմ։ Կարող եմ օգնել հասկանալ՝ ինչպես ավելի շահավետ ապառիկ կամ վարկ ձևակերպել, ինչ փաստաթղթեր են պետք կամ վերլուծել Ձեր հաշվարկը։ Ի՞նչ հարց ունեք։"}
        ]

    # Արագ հարցերի կոճակներ
    quick_q = None
    q1, q2 = st.columns(2)
    if q1.button("💡 Ինչպե՞ս խուսափել մերժումից", use_container_width=True):
        quick_q = "Ինչպե՞ս խուսափել վարկի կամ ապառիկի մերժումից Հայաստանում, ի՞նչ խորհուրդ կտաս։"
    if q2.button("🔍 Ի՞նչ է փաստացի տոկոսադրույքը", use_container_width=True):
        quick_q = "Պարզ բառերով բացատրիր՝ ի՞նչ է անվանական և փաստացի տոկոսադրույքների տարբերությունը և ինչի վրա ուշադրություն դարձնել։"

    # Չաթի պատուհան
    chat_container = st.container(height=420)
    with chat_container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    # Օգտատիրոջ մուտքագրում
    user_prompt = st.chat_input("Գրիր հարցդ այստեղ...") or quick_q

    if user_prompt:
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with chat_container:
            with st.chat_message("user"):
                st.markdown(user_prompt)

            with st.chat_message("assistant"):
                if not GEMINI_API_KEY:
                    reply = "⚠️ AI խորհրդատուն աշխատեցնելու համար անհրաժեշտ է ավելացնել GEMINI_API_KEY-ը Streamlit Secrets-ում։"
                    st.warning(reply)
                else:
                    try:
                        client = genai.Client(api_key=GEMINI_API_KEY)
                        
                        # Համակարգային հրահանգ՝ հաշվիչի տվյալների հետ համակցված
                        sys_instruction = (
                            "Դու պրոֆեսիոնալ, բարեհամբույր ֆինանսական և վարկային խորհրդատու ես Հայաստանում։ "
                            "Պատասխանիր պարզ, հասկանալի հայերենով, կարճ պարբերություններով։ "
                            "Օգնիր օգտատիրոջը հասկանալ ապառիկի և սպառողական վարկերի նրբությունները (կանխավճար, սպասարկման վճար, վարկային պատմություն, ԱՔՌԱ)։ "
                            f"Այս պահին օգտատերը հաշվիչում ընտրել է՝ Տեսակը: {loan_type}, Գումարը: {amount} դրամ, "
                            f"Կանխավճարը: {down_payment} դրամ, Ժամկետը: {months} ամիս, Տոկոսը: {interest_rate}%, "
                            f"Ամսական վճարը: {monthly_payment:.0f} դրամ, Եկամուտը: {income} դրամ։ "
                            "Եթե հարցը վերաբերում է իր հաշվարկին, հաշվի առ այս թվերը։"
                        )
                        
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=user_prompt,
                            config=types.GenerateContentConfig(
                                system_instruction=sys_instruction,
                                temperature=0.7
                            )
                        )
                        reply = response.text
                        st.markdown(reply)
                    except Exception as e:
                        reply = f"Տեղի ունեցավ սխալ AI-ին միանալիս. {str(e)}"
                        st.error(reply)

        st.session_state.messages.append({"role": "assistant", "content": reply})
        if quick_q:
            st.rerun()
