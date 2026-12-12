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
