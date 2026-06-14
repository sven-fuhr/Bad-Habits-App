import streamlit as st
import pandas as pd

def future_value(monthly_cost, r, g, years):
    """
    Endkapital einer Gewohnheit, wenn die jährliche Ersparnis angelegt wird
    (wachsende Rente / 'growing annuity').

    monthly_cost: monatliche Kosten in Euro
    r:            jährliche Rendite als Dezimalzahl (z.B. 0.05)
    g:            jährliche Inflation als Dezimalzahl (z.B. 0.025)
    years:        Anzahl der Jahre (N)
    """
    if years <= 0:
        return 0.0

    C = monthly_cost * 12  # Jahresbetrag der Ersparnis im Jahr 0

    if abs(r - g) < 1e-9:
        # Sonderfall r == g: die allgemeine Formel würde sonst durch 0 teilen.
        return C * years * (1 + r) ** years

    return C * (1 + r) * ((1 + r) ** years - (1 + g) ** years) / (r - g)


def euro(value):
    """Formatiert eine Zahl im deutschen Stil, z.B. 1.234,56 €."""
    formatted = f"{value:,.2f}"             # 1,234.56  (US-Stil)
    formatted = formatted.replace(",", "X") # 1X234.56
    formatted = formatted.replace(".", ",") # 1X234,56
    formatted = formatted.replace("X", ".") # 1.234,56
    return formatted + " €"

st.title("Kosten schlechter Gewohnheiten")

st.header("Deine schlechten Gewohnheiten")

# Der Nutzer wählt die Anzahl der Gewohnheiten; min/max erzwingen die 1–50 Grenze.
num_habits = st.number_input(
    "Wie viele schlechte Gewohnheiten möchtest du erfassen?",
    min_value=1,
    max_value=50,
    value=1,
    step=1,
)

# Diese Schleife läuft bei jedem Rerun neu. Bei num_habits = 3 zeichnet sie 3 Zeilen.
habits = []
for i in range(int(num_habits)):
    # Zwei Spalten nebeneinander: links der Name, rechts die monatlichen Kosten.
    col_name, col_cost = st.columns(2)

    with col_name:
        name = st.text_input(
            f"Name der Gewohnheit #{i + 1}",
            value=f"Gewohnheit {i + 1}",
            key=f"name_{i}",
        )

    with col_cost:
        cost = st.number_input(
            "Monatliche Kosten (€)",
            min_value=0.0,
            value=50.0,
            step=10.0,
            key=f"cost_{i}",
        )

    # Name und Kosten gehören zusammen -> als kleines Dict speichern.
    habits.append({"name": name, "cost": cost})

# session_state ist Streamlits Gedächtnis: es überlebt jeden Rerun.
# Beim allerersten Laden der Seite existiert der Schlüssel noch nicht,
# also legen wir ihn einmalig mit False an.
if "show_calculation" not in st.session_state:
    st.session_state.show_calculation = False

# Der Button ist nur in dem einen Rerun True, in dem geklickt wird.
# Wir merken uns den Klick dauerhaft, indem wir das Flag auf True setzen.
# --- Eigenes CSS, um den Button grün zu färben ---
# Streamlit bietet keine Farboption für Buttons, also schleusen wir CSS ein.
st.markdown(
    """
    <style>
    div.stButton > button {
        background-color: #2e7d32;   /* Grün */
        color: white;
        border: none;
        padding: 0.6em 2em;
        font-size: 1.05em;
        border-radius: 8px;
    }
    div.stButton > button:hover {
        background-color: #1b5e20;   /* Dunkleres Grün beim Überfahren */
        color: white;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Etwas vertikaler Abstand vor dem Button.
st.write("")
st.write("")

# Drei gleich breite Spalten; der Button kommt in die mittlere -> horizontal zentriert.
col_left, col_mid, col_right = st.columns([1, 1, 1])
with col_mid:
    if st.button("Nächster Schritt ➡️", use_container_width=True):
        st.session_state.show_calculation = True

# Alles Folgende erscheint erst, nachdem der Button einmal geklickt wurde.
if st.session_state.show_calculation:

    st.divider()
    st.header("Berechnung")

    # --- Die vier Parameter, die alle Berechnungen steuern ---
    col_age, col_retire = st.columns(2)

    with col_age:
        current_age = st.number_input(
            "Aktuelles Alter",
            min_value=0,
            max_value=120,
            value=30,
            step=1,
        )

    with col_retire:
        retirement_age = st.number_input(
            "Renteneintrittsalter",
            min_value=0,
            max_value=120,
            value=67,
            step=1,
        )

    col_return, col_infl = st.columns(2)

    with col_return:
        return_pct = st.number_input(
            "Erwartete jährliche Rendite (%)",
            min_value=0.0,
            max_value=100.0,
            value=7.0,
            step=0.1,
        )

    with col_infl:
        inflation_pct = st.number_input(
            "Erwartete jährliche Inflation (%)",
            min_value=0.0,
            max_value=100.0,
            value=2.0,
            step=0.1,
        )

    # --- Aus den Eingaben die Größen aus unserer Formel ableiten ---
    N = int(retirement_age - current_age)   # Anzahl der Jahre
    r = return_pct / 100                    # Rendite als Dezimalzahl, z.B. 0.05
    g = inflation_pct / 100                 # Inflation als Dezimalzahl, z.B. 0.025

    # Schutz: ohne sinnvollen Anlagezeitraum ergibt die Rechnung keinen Sinn.
    if N <= 0:
        st.warning(
            "Das Renteneintrittsalter muss größer als das aktuelle Alter sein."
        )
        st.stop()

# --- Schritt-Steuerung für den dritten Abschnitt (gleiches Muster wie oben) ---
    if "show_results" not in st.session_state:
        st.session_state.show_results = False

    st.write("")
    st.write("")
    col_l, col_m, col_r = st.columns([1, 1, 1])
    with col_m:
        if st.button("Nächster Schritt ➡️", use_container_width=True, key="btn_results"):
            st.session_state.show_results = True

    # --- Dritter Abschnitt: die eigentlichen Berechnungen ---
    if st.session_state.show_results:
        st.divider()
        st.header("Ergebnisse")

        # Pro Gewohnheit den Zukunftswert berechnen und anzeigen.
        total_invested = 0.0
        for habit in habits:
            fv = future_value(habit["cost"], r, g, N)
            total_invested += fv

            # Alarm-Emoji vor jedem Namen, damit klar ist, wo eine neue Gewohnheit beginnt.
            st.subheader(f"🚨 {habit['name']}")
            st.markdown(f"Monatliche Kosten: **{euro(habit['cost'])}**")
            st.markdown(
                f"Wenn du diese Gewohnheit aufgibst und das Geld {N} Jahre "
                f"lang anlegst, hättest du bis zur Rente:"
            )
            # Eingerückte, größere, fette Zahl in eigener Zeile.
            st.markdown(
                f"<div style='margin-left: 2em; font-size: 1.4em; "
                f"font-weight: bold;'>{euro(fv)}</div>",
                unsafe_allow_html=True,
            )

        # --- Zusammenfassung: alle Gewohnheiten zusammen ---
        st.divider()
        st.header("Zusammenfassung")
        st.metric(
            "Gesamtes Endkapital bei Verzicht auf alle Gewohnheiten",
            euro(total_invested),
        )

        # --- Reine Ersparnis ohne Anlage (nur Inflation, keine Rendite) ---
        st.subheader("Reine Ersparnis ohne Anlage")
        st.caption(
            "Hier wird das Geld nicht angelegt, sondern nur gespart. "
            "Die Inflation lässt die Sparbeträge trotzdem wachsen."
        )

        # N immer dabei (Ersparnis bis zur Rente); 2/5/10 nur, wenn sie <= N sind.
        # set() entfernt Dopplungen (falls N z.B. genau 5 ist), sorted() ordnet sie.
        horizons = sorted({h for h in [2, 5, 10, N] if h <= N})

        for horizon in horizons:
            saved = sum(future_value(h["cost"], 0.0, g, horizon) for h in habits)
            if horizon == N:
                label = f"Nach {horizon} Jahren (bis zur Rente)"
            else:
                label = f"Nach {horizon} Jahren"
            st.markdown(f"{label}: **{euro(saved)}**")

# --- Erklärung für Interessierte (einklappbar) ---
        st.divider()
        with st.expander("Erklärung für Interessierte"):
            st.markdown(
                "Stell dir vor, du hast eine Gewohnheit, die **50 € pro Monat** "
                "kostet. Das sind **600 € im Jahr**.\n\n"
                "Im nächsten Jahr bleibt es aber nicht bei 600 €, denn die Preise "
                "steigen. Bei einer Inflation von 2 % kostet die Gewohnheit im "
                "zweiten Jahr 600 € × 1,02 = **612 €**. Im dritten Jahr steigt der "
                "Betrag erneut um 2 %: 612 € × 1,02 = **624,24 €**.\n\n"
                "Jetzt zum Anlegen. Angenommen, du hast noch **10 Jahre** bis zur "
                "Rente. Die erste Einzahlung von 600 € wird volle 10 Jahre angelegt. "
                "Die zweite Einzahlung im Jahr 2 wird nur noch 9 Jahre angelegt – "
                "im ersten Jahr gab es sie ja noch nicht. Die dritte 8 Jahre, und so weiter."
            )

            # Kleine Tabelle, die das Beispiel zusammenfasst (Jahre als Spalten).
            beispiel = pd.DataFrame(
                {
                    "Jahr 1": ["600,00 €", "10 Jahre"],
                    "Jahr 2": ["612,00 €", "9 Jahre"],
                    "Jahr 3": ["624,24 €", "8 Jahre"],
                },
                index=["Einzahlung", "Anlagedauer"],
            )
            st.table(beispiel)

            st.markdown(
                "Jede Einzahlung wächst also zunächst durch die Inflation und wird "
                "anschließend bis zur Rente mit der Rendite verzinst."
            )

            st.subheader("Erklärung für die sehr Ambitionierten")
            st.markdown(
                "Summiert man alle Einzahlungen auf, entsteht eine **geometrische "
                "Reihe**. Mit der Summenformel für geometrische Reihen lässt sich "
                "das Ganze zu einer kompakten Formel zusammenfassen:"
            )
            st.latex(r"FV = C \cdot (1+r) \cdot \frac{(1+r)^N - (1+g)^N}{r - g}")

            st.markdown(
                "Dabei ist:\n"
                "- $C$ = jährliche Ersparnis (monatliche Kosten × 12)\n"
                "- $r$ = jährliche Rendite als Dezimalzahl (z. B. 0,05)\n"
                "- $g$ = jährliche Inflation als Dezimalzahl (z. B. 0,02)\n"
                "- $N$ = Anzahl der Jahre bis zur Rente"
            )

            st.markdown(
                "Im Sonderfall $r = g$ (Rendite gleich Inflation) würde der Nenner "
                "Null. Dann gilt stattdessen:"
            )
            st.latex(r"FV = C \cdot N \cdot (1+r)^N")
            st.markdown(
                "Diese Formeln stecken technisch hinter den oben durchgeführten Berechnungen."
            )