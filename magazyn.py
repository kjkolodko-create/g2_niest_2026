import random
import pandas as pd


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """
    Generuje początkowy stan magazynu części samochodowych
    z wykorzystaniem generatora pseudolosowego dla powtarzalności wyników.
    """
    rng = random.Random(seed)
    
    # 7 przykładowych towarów dla magazynu części samochodowych
    produkty = [
        "Filtr oleju",
        "Klocki hamulcowe przód",
        "Tarcza hamulcowa",
        "Świeca zapłonowa",
        "Akumulator 60Ah",
        "Płyn chłodniczy 5L",
        "Żarówka H7",
    ]
    
    dane = {
        "nazwa": produkty,
        "liczba": [rng.randint(5, 30) for _ in produkty],
    }
    
    df = pd.DataFrame(dane)
    df["nazwa"] = df["nazwa"].astype("string")
    df["liczba"] = df["liczba"].astype("int64")
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """
    Przyjmuje towar na magazyn (zwiększa stan lub dodaje nową pozycję).
    Zwraca nową kopię tabeli DataFrame.
    """
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Ilość przyjmowanego towaru musi być większa od zera.")

    nowy_df = df.copy()
    
    # Szukamy towaru bez uwzględniania wielkości liter
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()
    
    if maska.any():
        # Aktualizacja stanu istniejącego towaru (zgodnie z pandas 3.x bez chained assignment)
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + int(n)
    else:
        # Dodanie nowego towaru za pomocą pd.concat
        nowy_wiersz = pd.DataFrame({
            "nazwa": pd.Series([nazwa_czysta], dtype="string"),
            "liczba": pd.Series([int(n)], dtype="int64"),
        })
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)
        
    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """
    Wydaje towar z magazynu (zmniejsza jego stan).
    Rzuca ValueError, gdy towaru nie ma lub stan jest niewystarczający.
    """
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Ilość wydawanego towaru musi być większa od zera.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()
    
    if not maska.any():
        raise ValueError(f"Brak towaru '{nazwa_czysta}' na magazynie.")
    
    obecny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
    
    if obecny_stan < n:
        raise ValueError(
            f"Niewystarczająca ilość towaru '{nazwa_czysta}'. "
            f"Dostępne: {obecny_stan} szt., próba wydania: {n} szt."
        )
    
    # Odjęcie wydanej ilości (jeśli zostanie 0, wiersz zostaje w tabeli)
    nowy_df.loc[maska, "liczba"] = obecny_stan - int(n)
    return nowy_df


def filtruj_niskie_stany(df: pd.DataFrame, prog: int = 5) -> pd.DataFrame:
    """
    Dodatkowa funkcja: zwraca towary, których stan jest mniejszy lub równy podanemu progowi.
    """
    return df[df["liczba"] <= prog].copy()
def oblicz_wartosc_magazynu(df: pd.DataFrame, ceny: dict[str, float]) -> pd.DataFrame:
    """
    Dodatkowa funkcja: zwraca kopię tabeli z kolumnami 'cena_jedn' oraz 'wartosc_pln'.
    Dla towarów spoza słownika cen przyjmuje cenę domyślną 0.0 zł.
    """
    wynik = df.copy()
    ceny_mapowane = wynik["nazwa"].map(ceny).fillna(0.0).astype("float64")
    wynik["cena_jedn"] = ceny_mapowane
    wynik["wartosc_pln"] = (wynik["liczba"].astype("float64") * wynik["cena_jedn"]).round(2)
    return wynik
