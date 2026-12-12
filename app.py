import streamlit as st
from groq import Groq

st.set_page_config(page_title="Scudo Consumatore", page_icon="🛡️", layout="centered")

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
        st.error("Chiave API mancante. Configura GROQ_API_KEY nei Secrets di Streamlit.")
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
            testo = completion.choices[0].message.content.replace("**", "")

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
