import io
import streamlit as st
from groq import Groq
from pypdf import PdfReader
from docx import Document

st.set_page_config(page_title="Scudo Consumatore", page_icon="🛡️", layout="centered")

MAX_GENERAZIONI = 5
if "generazioni" not in st.session_state:
    st.session_state.generazioni = 0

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
    "ita airways": "itaairways@pec.it",
    "ryanair": "Verifica il portale reclami ufficiale Ryanair (o PEC tramite INI-PEC)",
    "amazon": "amazoneu@pec.it",
}

def trova_pec(nome_azienda: str) -> str | None:
    nome_lower = nome_azienda.lower().strip()
    for chiave, pec in PEC_FORNITORI.items():
        if chiave in nome_lower:
            return pec
    return None

def estrai_testo_pdf(file_pdf) -> str:
    try:
        reader = PdfReader(file_pdf)
        testo = "\n".join(page.extract_text() or "" for page in reader.pages)
        return testo.strip()[:6000]
    except Exception:
        return ""

def crea_docx(testo: str) -> bytes:
    doc = Document()
    for paragrafo in testo.split("\n"):
        doc.add_paragraph(paragrafo)
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()

def compila_esempio_bolletta():
    st.session_state["nome1"] = "Mario Rossi"
    st.session_state["settore1"] = "Luce / Gas / Acqua (ARERA)"
    st.session_state["fornitore1"] = "Enel Energia"
    st.session_state["codice1"] = "IT001E12345678"
    st.session_state["importo1"] = 640.50
    st.session_state["problema1"] = "Conguaglio prescritto oltre 2 anni"
    st.session_state["dettagli1"] = "Fattura n. 458921 del 10/11/2026 relativa a consumi stimati del periodo gennaio-giugno 2023, mai fatturati prima."

SYSTEM_PROMPT = """Sei un avvocato italiano esperto in diritto dei consumatori, tutela delle utenze, telecomunicazioni, trasporto aereo ed e-commerce.
Scrivi lettere formali di reclamo, messa in mora, recesso o richiesta di compensazione pronte per essere inviate via PEC.

REGOLE RIGIDE DI FORMA E DIRITTO (DA RISPETTARE SEMPRE):
1. FORMATTAZIONE: Scrivi SOLO testo semplice (plain text). È SEVERAMENTE VIETATO usare asterischi (**), cancelletti (#), elenchi in Markdown o grassetti. Usa solo testo normale, a capo e trattini semplici.
2. AUTORITÀ COMPETENTI (NON MISCHIARLE MAI):
   - LUCE, GAS o ACQUA: cita ESCLUSIVAMENTE ARERA e il Servizio Conciliazione ARERA. MAI AGCOM o ConciliaWeb.
   - TELEFONIA o INTERNET/FIBRA: cita ESCLUSIVAMENTE AGCOM e la piattaforma ConciliaWeb. MAI ARERA.
   - VOLI AEREI: cita il Regolamento (CE) n. 261/2004 (compensazione pecuniaria di 250€, 400€ o 600€ in base alla tratta) e l'ENAC / ConciliaWeb ART (Autorità di Regolazione dei Trasporti).
   - PALESTRE, ABBONAMENTI, E-COMMERCE o GARANZIA: cita il Codice del Consumo (D.Lgs. 206/2005) e l'eventuale segnalazione all'AGCM.
3. NORME SPECIFICHE:
   - Conguagli oltre 2 anni: prescrizione biennale (L. 205/2017 e s.m.i.).
   - Telefonia: Legge Bersani (L. 40/2007) e art. 98-septies decies del Codice delle Comunicazioni Elettroniche.
   - Recesso 14 giorni: artt. 52 e ss. del Codice del Consumo.
   - Garanzia legale 24 mesi: artt. 128 e ss. del Codice del Consumo.
4. STRUTTURA: Mittente, Destinatario, Oggetto chiaro, esposizione sintetica dei fatti (usando anche eventuali dati estratti dal PDF allegato, senza inventare nulla), riferimenti normativi esatti, diffida formale con termine perentorio di 15 giorni, avviso di ricorso alla procedura competente, luogo/data tra parentesi quadre e firma.
"""

st.title("🛡️ Scudo Consumatore")
st.caption("Lettere di reclamo, diffida, recesso e rimborsi in diritto dei consumatori, pronte per la PEC.")

api_key = st.secrets.get("GROQ_API_KEY", "")
if not api_key:
    with st.sidebar:
        api_key = st.text_input("Groq API Key", type="password", placeholder="gsk_...")

def genera_lettera(prompt_utente: str, azienda: str, nome_base: str):
    if not api_key:
        st.error("Chiave API mancante. Configura GROQ_API_KEY nei Secrets di Streamlit.")
        return

    if st.session_state.generazioni >= MAX_GENERAZIONI:
        st.warning(f"Hai raggiunto il limite di {MAX_GENERAZIONI} lettere per questa sessione. Ricarica la pagina se hai bisogno di continuare.")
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
            st.session_state.generazioni += 1

            st.subheader("Lettera generata")
            pec_suggerita = trova_pec(azienda)
            if pec_suggerita:
                st.info(f"PEC suggerita per {azienda}: {pec_suggerita} (verifica sempre sull'ultima fattura o su INI-PEC)")

            st.text_area("Modifica o controlla il testo", value=testo, height=380)

            with st.expander("Copia veloce per il corpo della PEC (clicca l'icona in alto a destra)"):
                st.code(testo, language=None)

            c_dl1, c_dl2 = st.columns(2)
            with c_dl1:
                st.download_button(
                    label="Scarica in Word (.docx)",
                    data=crea_docx(testo),
                    file_name=f"{nome_base}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True,
                )
            with c_dl2:
                st.download_button(
                    label="Scarica in testo (.txt)",
                    data=testo.encode("utf-8"),
                    file_name=f"{nome_base}.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
        except Exception as e:
            st.error(f"Chiamata a Groq non riuscita: {e}")

tab1, tab2, tab3 = st.tabs([
    "Bollette / Telefonia",
    "Disdetta Anti-Trappola",
    "Voli / E-commerce"
])

with tab1:
    st.button("Compila con un esempio", on_click=compila_esempio_bolletta)

    col1, col2 = st.columns(2)
    with col1:
        nome1 = st.text_input("Nome e Cognome", key="nome1")
        fornitore = st.text_input("Fornitore (es. Enel, TIM)", key="fornitore1")
        importo = st.number_input("Importo contestato (€)", min_value=0.0, step=10.0, format="%.2f", key="importo1")
    with col2:
        settore = st.selectbox("Settore", ["Luce / Gas / Acqua (ARERA)", "Telefonia / Fibra (AGCOM)"], key="settore1")
        codice1 = st.text_input("Codice Cliente / POD / PDR / Linea", key="codice1")
        problema = st.selectbox(
            "Problema",
            [
                "Conguaglio prescritto oltre 2 anni",
                "Costi di disattivazione o migrazione illegittimi",
                "Rimodulazione unilaterale senza preavviso",
                "Servizi a pagamento non richiesti",
                "Fatturazione errata / doppi addebiti",
            ],
            key="problema1",
        )

    pdf_bolletta = st.file_uploader("Carica la bolletta in PDF (opzionale: l'AI estrae i dati in automatico)", type=["pdf"], key="pdf1")
    dettagli1 = st.text_area("Dettagli aggiuntivi", key="dettagli1")

    if st.button("Genera Diffida / Reclamo", key="btn1", type="primary"):
        if not nome1 or not fornitore:
            st.warning("Compila almeno Nome e Cognome e Fornitore.")
        else:
            testo_pdf = estrai_testo_pdf(pdf_bolletta) if pdf_bolletta else ""
            prompt = (
                f"Scrivi una lettera di reclamo e messa in mora.\n"
                f"Mittente: {nome1}\nSettore: {settore}\nFornitore: {fornitore}\n"
                f"Codice Cliente/Utenza: {codice1 or 'Non indicato'}\n"
                f"Importo contestato: {importo:.2f} euro\nMotivo: {problema}\n"
                f"Dettagli utente: {dettagli1 or 'Nessuno'}\n"
            )
            if testo_pdf:
                prompt += f"\nTesto estratto dalla bolletta PDF allegata:\n{testo_pdf}\n"
            genera_lettera(prompt, fornitore, f"reclamo_{fornitore.lower().replace(' ', '_')}")

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        nome2 = st.text_input("Nome e Cognome", key="nome2")
        codice2 = st.text_input("Codice Cliente / Numero Contratto", key="codice2")
    with col2:
        azienda = st.text_input("Azienda / Palestra / Operatore", key="azienda2")
        caso = st.selectbox(
            "Tipo di disdetta / recesso",
            [
                "Recesso entro 14 giorni (contratto a distanza / fuori sede)",
                "Blocco rinnovo tacito automatico",
                "Disdetta abbonamento / palestra senza penali",
                "Disdetta telefonia / fibra (Legge Bersani)",
            ],
            key="caso2",
        )
    dettagli2 = st.text_area("Dettagli aggiuntivi (date, abbonamento, eventuali addebiti)", key="dettagli2")

    if st.button("Genera Lettera di Disdetta", key="btn2", type="primary"):
        if not nome2 or not azienda:
            st.warning("Compila almeno Nome e Cognome e Azienda.")
        else:
            prompt = (
                f"Scrivi una lettera formale di recesso/disdetta con diffida a cessare ogni addebito.\n"
                f"Mittente: {nome2}\nDestinatario: {azienda}\n"
                f"Codice Cliente/Contratto: {codice2 or 'Non indicato'}\n"
                f"Caso: {caso}\nDettagli aggiuntivi: {dettagli2 or 'Nessuno'}\n"
            )
            genera_lettera(prompt, azienda, f"disdetta_{azienda.lower().replace(' ', '_')}")

with tab3:
    col1, col2 = st.columns(2)
    with col1:
        nome3 = st.text_input("Nome e Cognome", key="nome3")
        azienda3 = st.text_input("Compagnia Aerea / Negozio Online", key="azienda3")
        importo3 = st.number_input("Importo richiesto / pagato (€)", min_value=0.0, step=10.0, format="%.2f", key="importo3")
    with col2:
        tipo3 = st.selectbox(
            "Tipo di richiesta",
            [
                "Volo in ritardo oltre 3 ore (Reg. CE 261/2004)",
                "Volo cancellato o negato imbarco (Reg. CE 261/2004)",
                "Prodotto difettoso - Garanzia legale 24 mesi",
                "Reso / Rimborso E-commerce non ricevuto",
            ],
            key="tipo3",
        )
        rif3 = st.text_input("Numero Volo / Codice Ordine / PNR", key="rif3")

    dettagli3 = st.text_area("Dettagli (tratta, data del volo o acquisto, difetto riscontrato)", key="dettagli3")

    if st.button("Genera Richiesta di Rimborso", key="btn3", type="primary"):
        if not nome3 or not azienda3:
            st.warning("Compila almeno Nome e Cognome e Compagnia/Negozio.")
        else:
            prompt = (
                f"Scrivi una lettera formale di reclamo e richiesta di rimborso/compensazione.\n"
                f"Mittente: {nome3}\nDestinatario: {azienda3}\n"
                f"Riferimento (Volo/Ordine): {rif3 or 'Non indicato'}\n"
                f"Importo: {importo3:.2f} euro\nCaso: {tipo3}\n"
                f"Dettagli: {dettagli3 or 'Nessuno'}\n"
            )
            genera_lettera(prompt, azienda3, f"rimborso_{azienda3.lower().replace(' ', '_')}")

st.divider()
st.caption(
    "Avvertenza: Scudo Consumatore è uno strumento di supporto basato su intelligenza artificiale "
    "e non costituisce consulenza legale professionale. Verifica sempre i dati e la PEC del destinatario prima dell'invio."
)
