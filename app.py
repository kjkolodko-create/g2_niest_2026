import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie, filtruj_niskie_stany

# Konfiguracja strony
st.set_page_config(page_title="System Magazynowy – Części Samochodowe", layout="centered")
st.title("📦 Magazyn Części Samochodowych (Etap 1)")

# Inicjalizacja danych w pamięci sesji (tylko raz na sesję)
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Formularz operacji magazynowych (PZ / WZ)
with st.form("formularz_operacji", clear_on_submit=True):
    st.subheader("Rejestracja ruchu magazynowego")
    
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        nazwa_towaru = st.text_input("Towar", placeholder="np. Filtr oleju")
    with col2:
        ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    with col3:
        operacja = st.radio("Operacja", ["Przyjęcie", "Wydanie"])
        
    zatwierdz = st.form_submit_button("Wykonaj operację")

# Obsługa kliknięcia przycisku w formularzu
if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            st.success(f"Przyjęto na magazyn: {nazwa_towaru} ({ilosc} szt.).")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            st.success(f"Wydano z magazynu: {nazwa_towaru} ({ilosc} szt.).")
    except ValueError as blad:
        st.error(f"Błąd operacji: {blad}")

st.divider()

# Dodatkowa funkcja: alert o niskich stanach magazynowych
st.subheader("📊 Aktualny stan magazynu")
prog_alarmowy = st.slider("Próg niskiego stanu (szt.):", min_value=0, max_value=20, value=5)

niskie_stany = filtruj_niskie_stany(st.session_state["towary"], prog=prog_alarmowy)
if not niskie_stany.empty:
    st.warning(f"Uwaga! Liczba pozycji wymagających uzupełnienia (≤ {prog_alarmowy} szt.): {len(niskie_stany)}")

# Wyświetlenie pełnej tabeli stanów magazynowych
st.dataframe(
    st.session_state["towary"],
    use_container_width=True,
    hide_index=True,
)
from datetime import datetime
import pandas as pd
import streamlit as st
from magazyn import (
    filtruj_niskie_stany,
    generuj_towary,
    oblicz_wartosc_magazynu,
    przyjecie,
    wydanie,
)

# Przykładowy cennik jednostkowy (PLN) w pamięci aplikacji
CENY_JEDNOSTKOWE: dict[str, float] = {
    "Filtr oleju": 35.0,
    "Klocki hamulcowe przód": 145.0,
    "Tarcza hamulcowa": 190.0,
    "Świeca zapłonowa": 28.0,
    "Akumulator 60Ah": 360.0,
    "Płyn chłodniczy 5L": 65.0,
    "Żarówka H7": 22.0,
    "Wycieraczki przód": 80.0,
}

st.set_page_config(page_title="System Magazynowy – Części Samochodowe", layout="centered")
st.title("📦 Magazyn Części Samochodowych (Ulepszony Etap 1)")

# Inicjalizacja danych w pamięci sesji (tylko raz na sesję)
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Nowa funkcja w sesji: dziennik operacji magazynowych (tylko w pamięci)
if "historia" not in st.session_state:
    st.session_state["historia"] = []


def dopisz_do_historii(typ: str, towar: str, ilosc: int, status: str) -> None:
    """Dodaje wpis do dziennika operacji przechowywanego w st.session_state."""
    wpis = {
        "czas": datetime.now().strftime("%H:%M:%S"),
        "typ": typ,
        "towar": towar.strip() if towar.strip() else "(brak nazwy)",
        "ilosc": int(ilosc),
        "status": status,
    }
    st.session_state["historia"].append(wpis)


# Formularz operacji magazynowych (PZ / WZ)
with st.form("formularz_operacji", clear_on_submit=True):
    st.subheader("Rejestracja ruchu magazynowego")

    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        nazwa_towaru = st.text_input("Towar", placeholder="np. Filtr oleju")
    with col2:
        ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    with col3:
        operacja = st.radio("Operacja", ["Przyjęcie", "Wydanie"])

    zatwierdz = st.form_submit_button("Wykonaj operację")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            dopisz_do_historii("Przyjęcie (PZ)", nazwa_towaru, int(ilosc), "OK")
            st.success(f"Przyjęto na magazyn: {nazwa_towaru} ({ilosc} szt.).")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], nazwa_towaru, int(ilosc)
            )
            dopisz_do_historii("Wydanie (WZ)", nazwa_towaru, int(ilosc), "OK")
            st.success(f"Wydano z magazynu: {nazwa_towaru} ({ilosc} szt.).")
    except ValueError as blad:
        dopisz_do_historii(operacja, nazwa_towaru, int(ilosc), f"BŁĄD: {blad}")
        st.error(f"Błąd operacji: {blad}")

st.divider()

# Podsumowanie wartości magazynu i alert niskich stanów
st.subheader("📊 Aktualny stan i wartość magazynu")

tabela_z_wartoscia = oblicz_wartosc_magazynu(st.session_state["towary"], CENY_JEDNOSTKOWE)
laczna_wartosc = float(tabela_z_wartoscia["wartosc_pln"].sum())
laczna_liczba_sztuk = int(st.session_state["towary"]["liczba"].sum())

m1, m2 = st.columns(2)
m1.metric("Łączna liczba sztuk", f"{laczna_liczba_sztuk} szt.")
m2.metric("Łączna wartość zapasów", f"{laczna_wartosc:,.2f} zł")

prog_alarmowy = st.slider("Próg niskiego stanu (szt.):", min_value=0, max_value=20, value=5)
niskie_stany = filtruj_niskie_stany(st.session_state["towary"], prog=prog_alarmowy)
if not niskie_stany.empty:
    st.warning(
        f"Uwaga! Liczba pozycji wymagających uzupełnienia (≤ {prog_alarmowy} szt.): {len(niskie_stany)}"
    )

st.dataframe(
    tabela_z_wartoscia,
    use_container_width=True,
    hide_index=True,
)

st.divider()

# Dziennik operacji w bieżącej sesji
st.subheader("🧾 Dziennik operacji (bieżąca sesja)")

col_btn, _ = st.columns([1, 3])
with col_btn:
    if st.button("Wyczyść dziennik"):
        st.session_state["historia"] = []
        st.rerun()

if st.session_state["historia"]:
    df_historia = pd.DataFrame(st.session_state["historia"])
    st.dataframe(df_historia, use_container_width=True, hide_index=True)
else:
    st.info("Brak zarejestrowanych operacji w tej sesji.")
