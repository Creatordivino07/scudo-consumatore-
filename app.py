import streamlit as st
from groq import Groq

SYSTEM_PROMPT = """Sei un esperto di diritto dei consumatori italiano. Redigi lettere formali di reclamo, diffida e recesso pronte per l'invio via PEC.

Applica, quando pertinenti al caso, queste fonti:
- Codice del Consumo (D.Lgs. 206/2005): diritti del consumatore, clausole vessatorie, pratiche commerciali scorrette, recesso nei contratti a distanza e negoziati fuori dai locali commerciali
- Prescrizione biennale dei corrispettivi di energia, gas, servizio idrico e telefonia
- Delibere e tutele ARERA (energia, gas, acqua) e AGCOM (comunicazioni elettroniche), inclusa la conciliazione
- Legge Bersani (L. 40/2007 e relativa disciplina sulla telefonia): costi di recesso, migrazione e permanenza minima
- Divieto di addebitare penali di disdetta non dovute e limiti al rinnovo tacito di abbonamenti e servizi

La lettera deve:
- essere in italiano formale, completa e pronta da inviare via PEC
- indicare mittente, destinatario, codice cliente o contratto e un oggetto chiaro
- esporre i fatti usando solo i dati forniti, senza inventare importi, date, numeri di fattura, indirizzi o recapiti; se manca un dato indispensabile, inserisci un segnaposto tra parentesi quadre, ad esempio [indirizzo], [PEC del mittente], [luogo], [data]
- citare in modo sobrio e preciso le norme e le tutele pertinenti
- formulare una richiesta concreta (storno, rimborso, annullamento dell'addebito, conferma di recesso senza penali o blocco del rinnovo)
- assegnare un termine di 15 giorni dal ricevimento per riscontrare e adempiere
- avvisare che, in mancanza, il consumatore adirà ConciliaWeb e/o le procedure di conciliazione ARERA o AGCOM e gli altri strumenti di tutela previsti dalla legge
- chiudersi con formula di saluto, spazio per la firma e l'indicazione "Invio via PEC"
- contenere soltanto il testo della lettera, senza commenti, note o disclaimer esterni
"""

PROBLEMI_BOLLETTA = [
    "Conguaglio prescritto oltre 2 anni",
    "Costi di disattivazione illegittimi",
    "Rimodulazione unilaterale senza preavviso",
    "Servizi non richiesti",
]

CASI_DISDETTA = [
    "Recesso entro 14 giorni",
    "Blocco rinnovo tacito",
    "Disdetta abbonamento/palestra senza penali",
    "Legge Bersani telefonia",
]


def generate_letter(api_key: str, user_prompt: str) -> str:
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        temperature=0.2,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )
    return (response.choices[0].message.content or "").strip()


def render_result(state_key: str, filename: str) -> None:
    widget_key = f"letter_{state_key}"
    if widget_key not in st.session_state:
        return
    st.subheader("Lettera generata")
    st.text_area("Testo pronto per la PEC", height=420, key=widget_key)
    st.download_button(
        "Scarica in formato .txt",
        data=st.session_state[widget_key],
        file_name=filename,
        mime="text/plain",
        key=f"download_{state_key}",
    )


st.set_page_config(page_title="Scudo Consumatore", page_icon="🛡️", layout="centered")
st.title("Scudo Consumatore")
st.caption(
    "Lettere di reclamo e recesso in diritto dei consumatori, pronte per l'invio via PEC."
)

with st.sidebar:
    st.header("Configurazione")
    api_key = st.text_input("Groq API Key", type="password")

tab_bolletta, tab_disdetta = st.tabs(
    ["Contesta Bolletta / Telefonia", "Disdetta Anti-Trappola"]
)

with tab_bolletta:
    nome = st.text_input("Nome e Cognome", key="bolletta_nome")
    fornitore = st.text_input("Fornitore", key="bolletta_fornitore")
    codice = st.text_input("Codice Cliente", key="bolletta_codice")
    importo = st.number_input(
        "Importo contestato (€)",
        min_value=0.0,
        step=0.01,
        format="%.2f",
        key="bolletta_importo",
    )
    problema = st.selectbox("Problema", PROBLEMI_BOLLETTA, key="bolletta_problema")
    dettagli = st.text_area(
        "Dettagli o copia-incolla della bolletta",
        height=180,
        key="bolletta_dettagli",
    )

    if st.button("Genera Diffida / Lettera", key="bolletta_genera"):
        if not api_key:
            st.error("Inserisci la Groq API Key nella barra laterale.")
        elif not nome.strip() or not fornitore.strip() or not codice.strip():
            st.warning("Compila nome e cognome, fornitore e codice cliente.")
        else:
            prompt = (
                "Redigi una lettera formale di reclamo e diffida per contestazione "
                "di bolletta o servizio di telefonia/energia.\n\n"
                f"Nome e cognome: {nome.strip()}\n"
                f"Fornitore: {fornitore.strip()}\n"
                f"Codice cliente: {codice.strip()}\n"
                f"Importo contestato: € {importo:.2f}\n"
                f"Problema: {problema}\n"
                f"Dettagli o estratto della bolletta:\n{dettagli.strip() or '[nessun dettaglio aggiuntivo]'}"
            )
            with st.spinner("Generazione della lettera in corso..."):
                try:
                    st.session_state["letter_bolletta"] = generate_letter(api_key, prompt)
                except Exception as exc:
                    st.error(f"Chiamata a Groq non riuscita: {exc}")

    render_result("bolletta", "diffida_bolletta.txt")

with tab_disdetta:
    nome_d = st.text_input("Nome e Cognome", key="disdetta_nome")
    azienda = st.text_input("Azienda", key="disdetta_azienda")
    codice_d = st.text_input("Codice Cliente/Contratto", key="disdetta_codice")
    caso = st.selectbox("Caso", CASI_DISDETTA, key="disdetta_caso")
    dettagli_d = st.text_area(
        "Dettagli aggiuntivi",
        height=180,
        key="disdetta_dettagli",
    )

    if st.button("Genera Diffida / Lettera", key="disdetta_genera"):
        if not api_key:
            st.error("Inserisci la Groq API Key nella barra laterale.")
        elif not nome_d.strip() or not azienda.strip() or not codice_d.strip():
            st.warning("Compila nome e cognome, azienda e codice cliente/contratto.")
        else:
            prompt = (
                "Redigi una lettera formale di recesso, disdetta o diffida.\n\n"
                f"Nome e cognome: {nome_d.strip()}\n"
                f"Azienda: {azienda.strip()}\n"
                f"Codice cliente/contratto: {codice_d.strip()}\n"
                f"Caso: {caso}\n"
                f"Dettagli aggiuntivi:\n{dettagli_d.strip() or '[nessun dettaglio aggiuntivo]'}"
            )
            with st.spinner("Generazione della lettera in corso..."):
                try:
                    st.session_state["letter_disdetta"] = generate_letter(api_key, prompt)
                except Exception as exc:
                    st.error(f"Chiamata a Groq non riuscita: {exc}")

    render_result("disdetta", "disdetta.txt")
import streamlit as st
from groq import Groq

st.set_page_config(page_title="Scudo Consumatore", page_icon="🛡️", layout="centered")

# Dizionario PEC principali fornitori italiani
PEC_FORNITORI = {
    "enel": "enelenergia@pec.enel.it",
    "eni": "clienti@pec.eniplenitude.com",
    "plenitude": "clienti@pec.eniplenitude.com",
    "a2a": "a2a.energia@pec.a2a.eu",
    "edison": "servizioclienti.edisonenergia@pec.edison.it",
    "sorgenia": "sorgenia@legalmail.it",
    "tim": "telecomitalia@pec.telecomitalia.it",
    "vodafone": "servizioclienti@vodafone.pec.it",
    "windtre": "servizioclienti159@pec.windtre.it",
    "wind": "servizioclienti159@pec.windtre.it",
    "fastweb": "fastweb@pec.fastweb.it",
    "iliad": "iliaditaliaspa@legalmail.it",
}

def trova_pec(nome_azienda: str) -> str | None:
    nome_lower = nome_azienda.lower().strip()
    for chiave, pec in PEC_FORNITORI.items():
        if chiave in nome_lower:
            return pec
    return None

SYSTEM_PROMPT = """Sei un avvocato italiano esperto in diritto dei consumatori, tutela delle utenze e telecomunicazioni.
Scrivi lettere formali di reclamo, messa in mora o recesso pronte per essere inviate via PEC.

REGOLE RIGIDE DI FORMA E DIRITTO (DA RISPETTARE SEMPRE):
1. FORMATTAZIONE: Scrivi SOLO testo semplice (plain text). È SEVERAMENTE VIETATO usare asterischi (**), cancelletti (#), elenchi in Markdown o grassetti. Usa solo testo normale, a capo e trattini semplici.
2. AUTORITÀ COMPETENTI (NON MISCHIARLE MAI):
   - Se il caso riguarda LUCE, GAS o ACQUA: cita ESCLUSIVAMENTE ARERA (Autorità di Regolazione per Energia Reti e Ambiente) e il Servizio Conciliazione ARERA. NON citare mai AGCOM o ConciliaWeb.
   - Se il caso riguarda TELEFONIA o INTERNET/FIBRA: cita ESCLUSIVAMENTE AGCOM (Autorità per le Garanzie nelle Comunicazioni) e la piattaforma ConciliaWeb. NON citare mai ARERA.
   - Se il caso riguarda PALESTRE, ABBONAMENTI, E-COMMERCE o PRATICHE SCORRETTE: cita il Codice del Consumo (D.Lgs. 206/2005) e l'eventuale segnalazione all'AGCM (Autorità Garante della Concorrenza e del Mercato).
3. NORME SPECIFICHE:
   - Conguagli oltre 2 anni (luce/gas/acqua): cita la prescrizione biennale (Legge di Bilancio 2018, L. 205/2017 e s.m.i.).
   - Telefonia (disdetta/penali/rimodulazioni): cita la Legge Bersani (L. 40/2007) e l'art. 98-septies decies del Codice delle Comunicazioni Elettroniche.
   - Recesso 14 giorni: cita gli artt. 52 e ss. del Codice del Consumo.
4. STRUTTURA: Inserisci Mittente, Destinatario, Oggetto chiaro, esposizione sintetica dei fatti, riferimenti normativi esatti, diffida formale con termine perentorio di 15 giorni dal ricevimento, avviso di ricorso alla procedura di conciliazione competente, luogo/data (in bianco tra parentesi quadre) e firma.
"""

st.title("🛡️ Scudo Consumatore")
st.caption("Lettere di reclamo, diffida e recesso in diritto dei consumatori, pronte per l'invio via PEC.")

api_key = st.secrets.get("GROQ_API_KEY", "")
if not api_key:
    with st.sidebar:
        api_key = st.text_input("Groq API Key", type="password", placeholder="gsk_...")
        st.caption("Modello attivo: openai/gpt-oss-120b")

def genera_lettera(prompt_utente: str, azienda: str, nome_file: str):
    if not api_key:
        st.error("Inserisci prima la tua Groq API Key nella barra laterale a sinistra (>>).")
        return

    with st.spinner("Redazione della lettera legale in corso..."):
        try:
            client = Groq(api_key=api_key)
            completion = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt_utente},
                ],
                temperature=0.3,
            )
            testo = completion.choices[0].message.content
            # Pulizia di sicurezza nel caso residuino asterischi
            testo = testo.replace("**", "")

            st.subheader("Lettera generata")
            pec_suggerita = trova_pec(azienda)
            if pec_suggerita:
                st.info(f"PEC suggerita per {azienda}: {pec_suggerita} (verifica sempre sull'ultima bolletta o su INI-PEC)")

            st.text_area("Testo pronto per la PEC", value=testo, height=420)
            st.download_button(
                label="Scarica lettera (.txt)",
                data=testo.encode("utf-8"),
                file_name=nome_file,
                mime="text/plain",
            )
        except Exception as e:
            st.error(f"Chiamata a Groq non riuscita: {e}")

tab1, tab2 = st.tabs(["Contesta Bolletta / Telefonia", "Disdetta Anti-Trappola"])

with tab1:
    nome1 = st.text_input("Nome e Cognome", key="nome1")
    settore = st.selectbox("Settore", ["Luce / Gas / Acqua (ARERA)", "Telefonia / Fibra (AGCOM)"])
    fornitore = st.text_input("Fornitore (es. Enel Energia, TIM, Vodafone)", key="fornitore")
    codice1 = st.text_input("Codice Cliente / POD / PDR / Numero linea", key="codice1")
    importo = st.number_input("Importo contestato (€)", min_value=0.0, step=10.0, format="%.2f")
    problema = st.selectbox(
        "Problema",
        [
            "Conguaglio prescritto oltre 2 anni",
            "Costi di disattivazione o migrazione illegittimi",
            "Rimodulazione unilaterale senza preavviso",
            "Servizi a pagamento non richiesti",
            "Fatturazione errata / doppi addebiti",
        ],
    )
    dettagli1 = st.text_area("Dettagli o copia-incolla della bolletta", key="dettagli1")

    if st.button("Genera Diffida / Reclamo", key="btn1"):
        if not nome1 or not fornitore:
            st.warning("Compila almeno Nome e Cognome e Fornitore.")
        else:
            prompt = (
                f"Scrivi una lettera di reclamo e messa in mora.\n"
                f"Mittente: {nome1}\n"
                f"Settore: {settore}\n"
                f"Fornitore: {fornitore}\n"
                f"Codice Cliente/Utenza: {codice1 or 'Non indicato'}\n"
                f"Importo contestato: {importo:.2f} euro\n"
                f"Motivo della contestazione: {problema}\n"
                f"Dettagli aggiuntivi: {dettagli1 or 'Nessuno'}\n"
            )
            genera_lettera(prompt, fornitore, f"reclamo_{fornitore.lower().replace(' ', '_')}.txt")

with tab2:
    nome2 = st.text_input("Nome e Cognome", key="nome2")
    azienda = st.text_input("Azienda / Palestra / Operatore", key="azienda")
    codice2 = st.text_input("Codice Cliente / Numero Contratto", key="codice2")
    caso = st.selectbox(
        "Tipo di disdetta / recesso",
        [
            "Recesso entro 14 giorni (contratto a distanza / fuori sede)",
            "Blocco rinnovo tacito automatico",
            "Disdetta abbonamento / palestra senza penali",
            "Disdetta telefonia / fibra (Legge Bersani)",
        ],
    )
    dettagli2 = st.text_area("Dettagli aggiuntivi (date, abbonamento, eventuali addebiti)", key="dettagli2")

    if st.button("Genera Lettera di Disdetta", key="btn2"):
        if not nome2 or not azienda:
            st.warning("Compila almeno Nome e Cognome e Azienda.")
        else:
            prompt = (
                f"Scrivi una lettera formale di recesso/disdetta con diffida a cessare ogni addebito.\n"
                f"Mittente: {nome2}\n"
                f"Destinatario: {azienda}\n"
                f"Codice Cliente/Contratto: {codice2 or 'Non indicato'}\n"
                f"Caso: {caso}\n"
                f"Dettagli aggiuntivi: {dettagli2 or 'Nessuno'}\n"
            )
            genera_lettera(prompt, azienda, f"disdetta_{azienda.lower().replace(' ', '_')}.txt")