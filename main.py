import math
import random
import turtle


# ============================================================
#  STAŁE GLOBALNE
# ============================================================
WORLD_SIZE  = 200
STEP_SIZE   = 20
MOVE_COST   = 10
HIT_RADIUS  = 28
SCALE       = 1.45

COLOR_MAP = {
    "crater":    "saddlebrown",
    "crystal":   "yellow",
    "storm":     "gray",
    "base":      "cyan",
    "sample":    "lime green",
    "volcano":   "orangered",
    "oasis":     "deepskyblue",
    "ruins":     "plum",
}
LABEL_MAP = {
    "crater":  "K",
    "crystal": "C",
    "storm":   "B",
    "base":    "S",
    "sample":  "P",
    "volcano": "V",
    "oasis":   "O",
    "ruins":   "R",
}


# ============================================================
#  SEKCJA 1 – POMOCNICZE FUNKCJE WEJŚCIA
# ============================================================

def get_int(prompt, min_val=None, max_val=None, default=None):
    while True:
        try:
            raw = input(prompt).strip()
            if raw == "" and default is not None:
                return default
            val = int(raw)
            if min_val is not None and val < min_val:
                print(f"  [!] Wartosc musi byc >= {min_val}. Sprobuj ponownie.")
                continue
            if max_val is not None and val > max_val:
                print(f"  [!] Wartosc musi byc <= {max_val}. Sprobuj ponownie.")
                continue
            return val
        except ValueError:
            if default is not None:
                print(f"  [!] Nieprawidlowa wartosc — przyjeto domyslna: {default}")
                return default
            print("  [!] Prosze podac liczbe calkowita.")


def get_float(prompt, min_val=None, max_val=None, default=None):
    while True:
        try:
            raw = input(prompt).strip()
            if raw == "" and default is not None:
                return default
            val = float(raw)
            if min_val is not None and val < min_val:
                print(f"  [!] Wartosc musi byc >= {min_val}.")
                continue
            if max_val is not None and val > max_val:
                print(f"  [!] Wartosc musi byc <= {max_val}.")
                continue
            return val
        except ValueError:
            if default is not None:
                print(f"  [!] Nieprawidlowa wartosc — przyjeto domyslna: {default}")
                return default
            print("  [!] Prosze podac liczbe (np. 1.5).")


def get_string(prompt, default="Voyager-1", max_len=30):
    while True:
        raw = input(prompt).strip()
        if raw == "":
            return default
        if len(raw) > max_len:
            print(f"  [!] Nazwa za dluga (maks. {max_len} znakow).")
            continue
        return raw


def get_choice(prompt, valid_choices, default=None):
    while True:
        raw = input(prompt).strip().lower()
        if raw == "" and default is not None:
            return default
        if raw in valid_choices:
            return raw
        print(f"  [!] Prosze wybrac jedna z opcji: {valid_choices}")


def press_enter(msg="Nacisnij Enter, aby kontynuowac..."):
    input(f"\n  {msg}")


# ============================================================
#  SEKCJA 2 – EKRANY TEKSTOWE
# ============================================================

def print_separator(char="=", width=66):
    print(char * width)


def print_header(title, char="=", width=66):
    print_separator(char, width)
    padding = (width - len(title) - 2) // 2
    print(f"{char}{' ' * padding}{title}{' ' * padding}{char}")
    print_separator(char, width)


def display_intro():
    print("\n")
    print_header("SYMULATOR MISJI LAZIKA KOSMICZNEGO")
    print("             >>> Planeta Kepler-7b <<<")
    print_separator()
    print()
    print("  Witaj, Kierowniku Misji Kosmicznej!")
    print()
    print("  Twoj lazik wyladowal na nieznanej planecie Kepler-7b.")
    print("  Twoje zadanie: zebrac probki naukowe z wyznaczonych")
    print("  punktow i wrocic do bazy przed wyczerpaniem energii.")
    print()
    print("  Planeta jest pelna niebezpieczenstw i niespodzianek.")
    print("  Dobre planowanie trasy to klucz do sukcesu misji!")
    print()
    print_separator("-")
    print("  ZASADY GRY:")
    print_separator("-")
    print(f"  * Swiat to kwadrat od -{WORLD_SIZE} do +{WORLD_SIZE}"
          f" na obu osiach (X i Y).")
    print(f"  * Jeden krok = ruch o {STEP_SIZE} jednostek planetarnych.")
    print(f"  * Kazdy ruch kosztuje -{MOVE_COST} energii (koszt bazowy).")
    print("  * Zbierz wszystkie probki zanim energia spadnie do 0!")
    print("  * Uwazaj na granice — wyjscie poza nie kosztuje energie!")
    print()
    print_separator("-")
    print("  UKLAD KIERUNKOW (kat w stopniach):")
    print_separator("-")
    print("            90 (Polnoc / gora)")
    print("               |")
    print("  180 (Zachod) --- 0 / 360 (Wschod)")
    print("               |")
    print("            270 (Poludnie / dol)")
    print()
    print_separator("-")
    print("  ELEMENTY SWIATA NA PLANECIE:")
    print_separator("-")
    print("  [K] Krater wulkaniczny    – trudny teren,        -15 energii")
    print("  [C] Krysztal energetyczny – zrodlo ladowania,   +30 energii")
    print("  [B] Burza pylowa          – grozna strefa,       -40 energii")
    print("  [S] Stacja bazowa         – ladowanie baterii,   +50 energii (raz)")
    print("  [P] Punkt probkowania     – glowny cel misji,    probka!")
    print("  [V] Wulkan                – bardzo niebezpieczny,-55 energii")
    print("  [O] Oaza mineralna        – rzadki zasob,        +45 energii")
    print("  [R] Starozytne ruiny      – bonus naukowy,       +20 en. + punkty")
    print()
    print_separator("-")
    print("  MOZLIWE ZDARZENIA LOSOWE (szansa 20% na krok):")
    print_separator("-")
    print("  * Rozblysk sloneczny  – promieniowanie uszkadza systemy")
    print("  * Trzesienie planety  – lazik zepchniety z kursu")
    print("  * Kapsulaz zapasami   – znaleziona skrzynka z energia")
    print("  * Burza magnetyczna   – zaklocenia nawigacji, losowy obrot")
    print("  * Pyl lodowy          – zwiekszony opor, -5 energii na krok")
    print("  * Awaria systemu      – utrata czesci energii")
    print()
    print_separator()


def display_world_elements(elements):
    print()
    print_separator("-")
    print("  MAPA ELEMENTOW SWIATA (lokacje):")
    print_separator("-")
    type_order = ["sample", "base", "crystal", "oasis",
                  "ruins", "crater", "storm", "volcano"]
    sorted_els = sorted(
        elements,
        key=lambda e: type_order.index(e["type"])
        if e["type"] in type_order else 99
    )
    for el in sorted_els:
        sx = f"({el['x']:7.1f}, {el['y']:7.1f})"
        print(f"  {el['symbol']}  {sx}   {el['name']}")
    print()


def display_mission_header(rover_name, start_x, start_y, start_angle,
                           start_energy, num_samples, max_steps,
                           difficulty_name):
    print()
    print_header("START MISJI – DANE OPERACYJNE")
    print(f"  Nazwa lazika       : {rover_name}")
    print(f"  Poziom trudnosci   : {difficulty_name}")
    print_separator("-")
    print(f"  Pozycja startowa   : X = {start_x:7.1f},  Y = {start_y:7.1f}")
    print(f"  Kat startowy       : {start_angle}")
    print(f"  Energia startowa   : {start_energy:.1f} jednostek")
    print_separator("-")
    print(f"  Granice swiata     : X w [-{WORLD_SIZE}, +{WORLD_SIZE}]")
    print(f"                       Y w [-{WORLD_SIZE}, +{WORLD_SIZE}]")
    print_separator("-")
    print(f"  Cel misji          : zebrac {num_samples} probek naukowych")
    print(f"  Limit krokow       : {max_steps} krokow")
    print_separator("-")
    print("  WARUNKI ZAKONCZENIA:")
    print("   V SUKCES  – zebrano wszystkie probki naukowe przed limitem")
    print("   X PORAZKA – energia lazika spada do 0")
    print("   X PORAZKA – przekroczono limit krokow")
    print_separator()


# ============================================================
#  SEKCJA 3 – GENEROWANIE SWIATA
# ============================================================

def too_close(elements, x, y, min_dist=42.0):
    for el in elements:
        if math.hypot(x - el["x"], y - el["y"]) < min_dist:
            return True
    return False


def random_pos(elements, start_x, start_y,
               margin=30, min_from_start=55.0):
    limit = WORLD_SIZE - margin
    for _ in range(800):
        x = random.uniform(-limit, limit)
        y = random.uniform(-limit, limit)
        if math.hypot(x - start_x, y - start_y) < min_from_start:
            continue
        if not too_close(elements, x, y):
            return round(x, 1), round(y, 1)
    return (
        round(random.uniform(-limit, limit), 1),
        round(random.uniform(-limit, limit), 1),
    )


def generate_world(num_samples, start_x, start_y, difficulty):
    elements = []
    counts = {
        1: {"crater": 3, "crystal": 4, "storm": 1,
            "base": 2, "volcano": 1, "oasis": 3, "ruins": 2},
        2: {"crater": 4, "crystal": 3, "storm": 2,
            "base": 1, "volcano": 2, "oasis": 2, "ruins": 2},
        3: {"crater": 5, "crystal": 2, "storm": 3,
            "base": 1, "volcano": 3, "oasis": 1, "ruins": 1},
    }
    blueprint_counts = counts.get(difficulty, counts[2])
    type_info = {
        "crater":  ("[K]", "Krater wulkaniczny"),
        "crystal": ("[C]", "Krysztal energetyczny"),
        "storm":   ("[B]", "Burza pylowa"),
        "base":    ("[S]", "Stacja bazowa"),
        "volcano": ("[V]", "Aktywny wulkan"),
        "oasis":   ("[O]", "Oaza mineralna"),
        "ruins":   ("[R]", "Starozytne ruiny"),
    }
    for etype, count in blueprint_counts.items():
        symbol, name = type_info[etype]
        for _ in range(count):
            x, y = random_pos(elements, start_x, start_y)
            elements.append({
                "type":    etype,
                "symbol":  symbol,
                "name":    name,
                "x":       x,
                "y":       y,
                "visited": False,
            })
    for i in range(num_samples):
        x, y = random_pos(elements, start_x, start_y)
        elements.append({
            "type":      "sample",
            "symbol":    "[P]",
            "name":      f"Punkt probkowania #{i + 1}",
            "x":         x,
            "y":         y,
            "collected": False,
        })
    return elements


def check_element(elements, x, y):
    for el in elements:
        if math.hypot(x - el["x"], y - el["y"]) <= HIT_RADIUS:
            return el
    return None


# ============================================================
#  SEKCJA 4 – WIZUALIZACJA TURTLE
# ============================================================

def to_screen(x, y):
    """Przelicza wspolrzedne swiata na piksele ekranu turtle."""
    return x * SCALE, y * SCALE


def _label_align_and_offset(el_x, el_y, world_size, scale):
    """
    Oblicza bezpieczne przesuniecie i wyrownanie etykiety elementu
    tak aby nie wyjechal poza granice mapy w oknie turtle.

    Jesli element jest przy prawej krawedzi  -> etykieta na lewo od kropki
    Jesli element jest przy lewej krawedzi   -> etykieta na prawo od kropki
    Jesli element jest przy gornej krawedzi  -> etykieta ponizej kropki
    W pozostalych przypadkach               -> etykieta powyzej i na prawo
    """
    margin_world = world_size * 0.75   # prog bliskosci krawedzi (w j.s.)

    # Poziomo
    if el_x > margin_world:
        # blisko prawej krawedzi — pisz w lewo
        ox, align = -6, "right"
    else:
        # normalnie — pisz w prawo
        ox, align = 6, "left"

    # Pionowo
    if el_y > margin_world:
        # blisko gornej krawedzi — pisz ponizej
        oy = -14
    else:
        # normalnie — pisz powyzej
        oy = 5

    return ox, oy, align


def turtle_init(elements, start_x, start_y, rover_name):
    """
    Tworzy okno turtle i rysuje scene poczatkowa:
    – pasek tytulowy okna z nazwa lazika,
    – ramke swiata (wszystkie elementy mieszcza sie w srodku),
    – osie pomocnicze,
    – etykiety granic AZ POZA ramka (nie zaslaniaja mapy),
    – nazwe lazika w gornym lewym rogu (wewnatrz ramki),
    – legende w lewym dolnym rogu (wewnatrz ramki),
    – elementy swiata z etykietami dopasowanymi do krawedzi,
    – punkt startowy z napisem START (bez nazwy lazika).
    Zwraca (screen, path_turtle, marker_turtle, label_turtle).
    """
    scr = turtle.Screen()
    scr.title(f"Lazik: {rover_name}  |  Misja – Planeta Kepler-7b")
    scr.bgcolor("#0a0a1a")

    # Okno jest wieksze niz mapa zeby etykiety granic mialy miejsce
    canvas = int(WORLD_SIZE * SCALE * 2 + 160)
    scr.setup(width=canvas, height=canvas)
    scr.tracer(0)

    # Zolw trasy
    pt = turtle.Turtle()
    pt.hideturtle()
    pt.pensize(2)
    pt.speed(0)

    # Zolw znacznikow statycznych
    mt = turtle.Turtle()
    mt.hideturtle()
    mt.speed(0)

    # Zolw ruchomej etykiety lazika
    label_t = turtle.Turtle()
    label_t.hideturtle()
    label_t.speed(0)

    # s = polowa boku mapy w pikselach turtle
    s = WORLD_SIZE * SCALE

    # ── Ramka swiata ─────────────────────────────────────────
    mt.pencolor("white")
    mt.pensize(2)
    mt.penup()
    mt.goto(-s, -s)
    mt.pendown()
    for corner in [(-s, s), (s, s), (s, -s), (-s, -s)]:
        mt.goto(corner)
    mt.penup()

    # ── Osie pomocnicze (wewnatrz ramki) ────────────────────
    mt.pensize(1)
    mt.pencolor("#2a2a4a")
    mt.penup(); mt.goto(-s, 0); mt.pendown(); mt.goto(s, 0)
    mt.penup(); mt.goto(0, -s); mt.pendown(); mt.goto(0, s)
    mt.penup()

    # ── Etykiety granic OSI – umieszczone POZA ramka mapy ───
    # Dzieki temu nie nachodza na elementy swiata
    mt.pencolor("#cccccc")
    border_labels = [
        # (x_pix, y_pix, tekst, wyrownanie)
        ( s + 8,   -6,   f"+{WORLD_SIZE}", "left"),    # prawa os X
        (-s - 8,   -6,   f"-{WORLD_SIZE}", "right"),   # lewa os X
        (  6,    s + 6,  f"+{WORLD_SIZE}", "left"),    # gorna os Y
        (  6,   -s - 18, f"-{WORLD_SIZE}", "left"),    # dolna os Y
    ]
    for lx, ly, txt, align in border_labels:
        mt.penup()
        mt.goto(lx, ly)
        mt.write(txt, align=align, font=("Arial", 8, "normal"))

    # ── Nazwa lazika – gorny lewy ROG wewnatrz ramki ─────────
    # Pozycja: 8px od lewej krawedzi, 8px od gornej krawedzi
    mt.penup()
    mt.goto(-s + 8, s - 22)
    mt.pencolor("gold")
    mt.write(
        f">> {rover_name}",
        align="left",
        font=("Arial", 12, "bold")
    )
    # Zlota linia pod nazwa (rowna dlugosci napisu, wewnatrz ramki)
    underline_len = min(len(rover_name) * 9 + 26, int(s * 1.8))
    mt.goto(-s + 8, s - 27)
    mt.pendown()
    mt.pencolor("gold")
    mt.pensize(1)
    mt.goto(-s + 8 + underline_len, s - 27)
    mt.penup()

    # ── Elementy swiata ──────────────────────────────────────
    # Kazdy element rysowany jest WEWNATRZ ramki.
    # Etykieta tekstowa jest przesunieta tak, zeby nie wyjechac
    # poza granice (funkcja _label_align_and_offset).
    for el in elements:
        sx, sy = to_screen(el["x"], el["y"])
        col = COLOR_MAP.get(el["type"], "white")
        lbl = LABEL_MAP.get(el["type"], "?")

        # Kropka elementu
        mt.penup()
        mt.goto(sx, sy)
        mt.pencolor(col)
        mt.dot(9)

        # Etykieta – bezpieczne przesuniecie
        ox, oy, align = _label_align_and_offset(
            el["x"], el["y"], WORLD_SIZE, SCALE
        )
        mt.goto(sx + ox, sy + oy)
        mt.write(lbl, align=align, font=("Arial", 7, "normal"))

    # ── Legenda – lewy dolny ROG wewnatrz ramki ──────────────
    legend_items = [
        ("K Krater",    "saddlebrown"),
        ("C Krysztal",  "yellow"),
        ("B Burza",     "gray"),
        ("S Stacja",    "cyan"),
        ("P Probka",    "lime green"),
        ("V Wulkan",    "orangered"),
        ("O Oaza",      "deepskyblue"),
        ("R Ruiny",     "plum"),
    ]
    # Legenda startuje 8px od lewej i 8px od dolnej krawedzi
    leg_x     = -s + 8
    leg_y_top = -s + 8 + len(legend_items) * 14
    for i, (lbl_txt, col) in enumerate(legend_items):
        ly = leg_y_top - i * 14
        mt.penup()
        mt.goto(leg_x, ly)
        mt.pencolor(col)
        mt.dot(7)
        mt.goto(leg_x + 10, ly - 4)
        mt.write(lbl_txt, align="left", font=("Arial", 7, "normal"))

    # ── Punkt startowy – tylko biala kropka i napis START ────
    # BRAK nazwy lazika tutaj — jest ona w gornym rogu i przy laziku
    sx_start, sy_start = to_screen(start_x, start_y)
    mt.penup()
    mt.goto(sx_start, sy_start)
    mt.pencolor("white")
    mt.dot(12)
    mt.goto(sx_start, sy_start + 13)
    mt.pencolor("white")
    mt.write("START", align="center", font=("Arial", 8, "bold"))

    scr.update()
    return scr, pt, mt, label_t


def turtle_draw_segment(scr, pt, x1, y1, x2, y2, color="lime green"):
    """Rysuje odcinek trasy miedzy dwoma punktami swiata."""
    pt.pencolor(color)
    pt.penup()
    pt.goto(*to_screen(x1, y1))
    pt.pendown()
    pt.goto(*to_screen(x2, y2))
    scr.update()


def turtle_mark_event(scr, mt, x, y, color, size=14):
    """Rysuje kolorowy znacznik zdarzenia."""
    mt.penup()
    mt.goto(*to_screen(x, y))
    mt.pencolor(color)
    mt.dot(size)
    scr.update()


def turtle_mark_end(scr, mt, x, y, success):
    """Rysuje znacznik konca misji z etykieta."""
    color = "gold" if success else "red"
    label = "SUKCES!" if success else "KONIEC"
    sx, sy = to_screen(x, y)
    mt.penup()
    mt.goto(sx, sy)
    mt.pencolor(color)
    mt.dot(18)
    mt.goto(sx, sy - 22)
    mt.write(label, align="center", font=("Arial", 10, "bold"))
    scr.update()


def turtle_draw_arrow(scr, mt, x, y, angle_deg, color="white"):
    """
    Rysuje mala strzalke przy laziuku pokazujaca biezacy kierunek.
    """
    sx, sy = to_screen(x, y)
    length = 18
    rad = math.radians(angle_deg)
    ex  = sx + length * math.cos(rad)
    ey  = sy + length * math.sin(rad)
    mt.pencolor(color)
    mt.penup()
    mt.goto(sx, sy)
    mt.pendown()
    mt.goto(ex, ey)
    for side in [30, -30]:
        bx = ex + 7 * math.cos(math.radians(angle_deg + 180 + side))
        by = ey + 7 * math.sin(math.radians(angle_deg + 180 + side))
        mt.goto(ex, ey)
        mt.goto(bx, by)
        mt.goto(ex, ey)
    mt.penup()
    scr.update()


def turtle_update_rover_label(scr, label_t, x, y,
                               rover_name, angle, step):
    """
    Odswiezana co krok ruchoma etykieta przy aktualnej pozycji lazika.
    Zawiera:
    – biala kropke (biezaca pozycja),
    – zlota nazwe lazika nad kropka,
    – jasnozielony numer kroku i kat pod kropka.
    Etykieta jest dopasowywana do krawedzi mapy tak samo jak
    etykiety elementow swiata, zeby nie wyjechac poza ramke.
    """
    label_t.clear()
    label_t.penup()

    sx, sy = to_screen(x, y)

    # Biala kropka biezacej pozycji
    label_t.goto(sx, sy)
    label_t.pencolor("white")
    label_t.dot(6)

    # Oblicz bezpieczne przesuniecie etykiety
    ox, oy, align = _label_align_and_offset(x, y, WORLD_SIZE, SCALE)

    # Nazwa lazika nad kropka
    label_t.goto(sx + ox, sy + 14)
    label_t.pencolor("gold")
    label_t.write(
        rover_name,
        align=align,
        font=("Arial", 9, "bold")
    )

    # Numer kroku i kat pod kropka
    label_t.goto(sx + ox, sy - 20)
    label_t.pencolor("#aaffaa")
    label_t.write(
        f"krok:{step}  {angle}",
        align=align,
        font=("Arial", 7, "normal")
    )

    scr.update()


# ============================================================
#  SEKCJA 5 – LOGIKA RUCHU I ZDARZEN
# ============================================================

def compute_move_cost(base_cost, terrain_penalty):
    return base_cost + terrain_penalty


def apply_world_element(hit, rover_energy, samples_collected,
                        num_samples, events_log, step,
                        scr, mt):
    etype = hit["type"]

    if etype == "crater" and not hit.get("visited"):
        print(f"\n  +-- [K] KRATER WULKANICZNY"
              f" w ({hit['x']:.0f}, {hit['y']:.0f})!")
        print("  |   Lazik grzeznie w skalistym terenie.")
        print("  +-- Dodatkowy koszt: -15 energii.")
        rover_energy -= 15
        hit["visited"] = True
        events_log.append(
            f"Krok {step:3}: Krater ({hit['x']:.0f},{hit['y']:.0f}),"
            f" -15 en."
        )
        turtle_mark_event(scr, mt, hit["x"], hit["y"],
                          "saddlebrown", 14)

    elif etype == "crystal" and not hit.get("visited"):
        print(f"\n  +-- [C] KRYSZTAL ENERGETYCZNY"
              f" w ({hit['x']:.0f}, {hit['y']:.0f})!")
        print("  |   Ogniwa absorbuja promieniowanie krysztalu.")
        print("  +-- Ladowanie baterii: +30 energii.")
        rover_energy += 30
        hit["visited"] = True
        events_log.append(
            f"Krok {step:3}: Krysztal ({hit['x']:.0f},{hit['y']:.0f}),"
            f" +30 en."
        )
        turtle_mark_event(scr, mt, hit["x"], hit["y"], "yellow", 14)

    elif etype == "storm" and not hit.get("visited"):
        print(f"\n  +-- [B] BURZA PYLOWA"
              f" w ({hit['x']:.0f}, {hit['y']:.0f})!")
        print("  |   Pyl blokuje panele sloneczne.")
        print("  +-- Strata energii: -40.")
        rover_energy -= 40
        hit["visited"] = True
        events_log.append(
            f"Krok {step:3}: Burza pylowa ({hit['x']:.0f},{hit['y']:.0f}),"
            f" -40 en."
        )
        turtle_mark_event(scr, mt, hit["x"], hit["y"], "gray", 14)

    elif etype == "base" and not hit.get("visited"):
        print(f"\n  +-- [S] STACJA BAZOWA"
              f" w ({hit['x']:.0f}, {hit['y']:.0f})!")
        print("  |   Lazik dokuje do stacji ladowania.")
        print("  +-- Pelne ladowanie: +50 energii (tylko raz).")
        rover_energy += 50
        hit["visited"] = True
        events_log.append(
            f"Krok {step:3}: Stacja bazowa ({hit['x']:.0f},{hit['y']:.0f}),"
            f" +50 en."
        )
        turtle_mark_event(scr, mt, hit["x"], hit["y"], "cyan", 14)

    elif etype == "volcano" and not hit.get("visited"):
        print(f"\n  +-- [V] AKTYWNY WULKAN"
              f" w ({hit['x']:.0f}, {hit['y']:.0f})!")
        print("  |   Erupcja lawy! Oslony termiczne na granicy.")
        print("  +-- Powazna strata energii: -55.")
        rover_energy -= 55
        hit["visited"] = True
        events_log.append(
            f"Krok {step:3}: Wulkan ({hit['x']:.0f},{hit['y']:.0f}),"
            f" -55 en."
        )
        turtle_mark_event(scr, mt, hit["x"], hit["y"],
                          "orangered", 16)

    elif etype == "oasis" and not hit.get("visited"):
        print(f"\n  +-- [O] OAZA MINERALNA"
              f" w ({hit['x']:.0f}, {hit['y']:.0f})!")
        print("  |   Rzadkie mineraly uzupelniaja ogniwa lazika.")
        print("  +-- Ladowanie: +45 energii.")
        rover_energy += 45
        hit["visited"] = True
        events_log.append(
            f"Krok {step:3}: Oaza ({hit['x']:.0f},{hit['y']:.0f}),"
            f" +45 en."
        )
        turtle_mark_event(scr, mt, hit["x"], hit["y"],
                          "deepskyblue", 14)

    elif etype == "ruins" and not hit.get("visited"):
        print(f"\n  +-- [R] STAROZYTNE RUINY"
              f" w ({hit['x']:.0f}, {hit['y']:.0f})!")
        print("  |   Odkryto slady zaginionej cywilizacji!")
        print("  |   Zasilacze awaryjne z ruin: +20 energii.")
        print("  +-- Bonus naukowy: +150 punktow do wyniku.")
        rover_energy += 20
        hit["visited"] = True
        events_log.append(
            f"Krok {step:3}: Ruiny ({hit['x']:.0f},{hit['y']:.0f}),"
            f" +20 en., +150 pkt."
        )
        turtle_mark_event(scr, mt, hit["x"], hit["y"], "plum", 14)

    elif etype == "sample" and not hit.get("collected"):
        samples_collected += 1
        hit["collected"] = True
        print(f"\n  +-- [P] PUNKT PROBKOWANIA #{samples_collected}"
              f" w ({hit['x']:.0f}, {hit['y']:.0f})!")
        print("  |   Ramie robota pobiera probke gleby i atmosfery.")
        print(f"  +-- Probka {samples_collected}/{num_samples}"
              f" zabezpieczona!")
        events_log.append(
            f"Krok {step:3}: Probka #{samples_collected} zebrana"
            f" ({hit['x']:.0f},{hit['y']:.0f})"
        )
        turtle_mark_event(scr, mt, hit["x"], hit["y"],
                          "lime green", 16)

    return rover_energy, samples_collected


def apply_random_event(rover_x, rover_y, rover_angle,
                       rover_energy, terrain_penalty,
                       events_log, step,
                       scr, pt, mt):
    roll = random.random()

    if roll < 0.20:
        dmg = random.randint(8, 28)
        print(f"\n  [!] ZDARZENIE LOSOWE: Rozblysk sloneczny!")
        print(f"      Fala promieniowania jonizujacego uderza w lazika.")
        print(f"      Uszkodzenie elektroniki: -{dmg} energii.")
        rover_energy -= dmg
        events_log.append(
            f"Krok {step:3}: Rozblysk sloneczny --> -{dmg} energii"
        )

    elif roll < 0.38:
        sx = random.randint(-25, 25)
        sy = random.randint(-25, 25)
        new_x = max(-WORLD_SIZE, min(WORLD_SIZE, rover_x + sx))
        new_y = max(-WORLD_SIZE, min(WORLD_SIZE, rover_y + sy))
        print(f"\n  [!] ZDARZENIE LOSOWE: Trzesienie planety!")
        print(f"      Grunt peka pod kolami. Lazik zepchniety z kursu!")
        print(f"      Przesuniecie: ({sx:+.0f}, {sy:+.0f})")
        print(f"      Stara pozycja : ({rover_x:7.1f}, {rover_y:7.1f})")
        print(f"      Nowa pozycja  : ({new_x:7.1f}, {new_y:7.1f})")
        turtle_draw_segment(scr, pt, rover_x, rover_y,
                            new_x, new_y, color="orange")
        rover_x, rover_y = new_x, new_y
        events_log.append(
            f"Krok {step:3}: Trzesienie planety --> "
            f"przesuniecie ({sx:+},{sy:+})"
        )

    elif roll < 0.54:
        gain = random.randint(12, 32)
        print(f"\n  [!] ZDARZENIE LOSOWE: Odkryto kapsule!")
        print(f"      Skaner wykrywa zakopany zasobnik energetyczny.")
        print(f"      Zapasowe ogniwa: +{gain} energii.")
        rover_energy += gain
        events_log.append(
            f"Krok {step:3}: Kapsula ratunkowa --> +{gain} energii"
        )

    elif roll < 0.68:
        random_turn = random.choice([-90, -45, 45, 90, 135, -135])
        old_angle   = rover_angle
        rover_angle = (rover_angle + random_turn) % 360
        print(f"\n  [!] ZDARZENIE LOSOWE: Burza magnetyczna!")
        print(f"      Pole magnetyczne planety zakloca zyrosopy!")
        print(f"      Losowy obrot: {random_turn:+}")
        print(f"      Kierunek: {old_angle} --> {rover_angle}")
        events_log.append(
            f"Krok {step:3}: Burza magnetyczna --> "
            f"obrot {random_turn:+} "
            f"(kat: {old_angle} --> {rover_angle})"
        )

    elif roll < 0.80:
        extra_drain     = 5
        terrain_penalty = extra_drain
        print(f"\n  [!] ZDARZENIE LOSOWE: Pyl lodowy!")
        print(f"      Warstwa krysztalow lodu zwieksza opory ruchu.")
        print(f"      Dodatkowe zuzycie: -{extra_drain} pkt/krok")
        print(f"      (efekt trwa do nastepnego zdarzenia)")
        events_log.append(
            f"Krok {step:3}: Pyl lodowy --> "
            f"kara terenowa +{extra_drain}/krok"
        )

    else:
        dmg = random.randint(15, 35)
        print(f"\n  [!] ZDARZENIE LOSOWE: Awaria systemu!")
        print(f"      Krotkie spiecie w systemie zasilania!")
        print(f"      Strata energii: -{dmg}.")
        rover_energy -= dmg
        events_log.append(
            f"Krok {step:3}: Awaria systemu --> -{dmg} energii"
        )

    return rover_x, rover_y, rover_angle, rover_energy, terrain_penalty


# ============================================================
#  SEKCJA 6 – MENU AKCJI
# ============================================================

def choose_action(step, max_steps, rover_x, rover_y,
                  rover_angle, rover_energy,
                  samples_collected, num_samples):
    options = {
        "1": ( 0,    "Jedz prosto (bez zmiany kierunku)"),
        "2": ( 45,   "Skret w lewo   45 i jedz"),
        "3": (-45,   "Skret w prawo  45 i jedz"),
        "4": ( 90,   "Skret w lewo   90 i jedz"),
        "5": (-90,   "Skret w prawo  90 i jedz"),
        "6": ( 135,  "Skret w lewo  135 i jedz"),
        "7": (-135,  "Skret w prawo 135 i jedz"),
        "8": ( 180,  "Zawroc (180) i jedz"),
    }
    progress = (
        "[" + "#" * samples_collected
        + "." * (num_samples - samples_collected) + "]"
    )
    print()
    print_separator("-")
    print(f"  Krok : {step}/{max_steps}"
          f"  |  Poz: ({rover_x:7.1f}, {rover_y:7.1f})"
          f"  |  Kat: {rover_angle:3}")
    print(f"  Energia : {rover_energy:6.1f}"
          f"  |  Probki: {progress} {samples_collected}/{num_samples}")
    print_separator("-")
    print("  DOSTEPNE AKCJE:")
    for key, (_, desc) in options.items():
        print(f"    [{key}] {desc}")
    print_separator("-")
    choice = input("  Twoj wybor (1-8): ").strip()
    if choice not in options:
        print("  [!] Nieznana akcja – lazik jedzie prosto.")
        choice = "1"
    return options[choice]


# ============================================================
#  SEKCJA 7 – RAPORT KOŃCOWY
# ============================================================

def count_ruins_bonus(elements):
    total = 0
    for el in elements:
        if el["type"] == "ruins" and el.get("visited"):
            total += 150
    return total


def calculate_score(samples_collected, num_samples,
                    steps_done, max_steps,
                    energy, start_energy,
                    success, ruins_bonus,
                    distance_traveled):
    score = samples_collected * 200
    if success:
        score += 500
    energy_ratio = energy / max(1.0, start_energy * 1.5)
    score += int(energy_ratio * 300)
    if steps_done > 0:
        step_bonus = int((1.0 - steps_done / max_steps) * 200)
        score += max(0, step_bonus)
    score += ruins_bonus
    explore_bonus = min(50, int(distance_traveled / 16))
    score += explore_bonus
    return max(0, score)


def print_full_report(rover_name, start_x, start_y, start_angle,
                      start_energy, num_samples, max_steps,
                      difficulty_name,
                      end_x, end_y, steps_done,
                      energy, samples_collected,
                      elements, events_log,
                      end_reason, success,
                      distance_traveled,
                      max_energy_reached, min_energy_reached,
                      terrain_penalty_steps):

    ruins_bonus = count_ruins_bonus(elements)
    score = calculate_score(
        samples_collected, num_samples,
        steps_done, max_steps,
        energy, start_energy,
        success, ruins_bonus,
        distance_traveled
    )

    if success:
        result_title   = "  V  SUKCES MISJI  V"
        result_comment = ("Wszystkie probki naukowe zabezpieczone.\n"
                          "  Lazik powraca na orbite. Misja zakonczona!")
    elif "energia" in end_reason.lower():
        result_title   = "  X  PORAZKA – BRAK ENERGII  X"
        result_comment = ("Lazik unieruchomiony na powierzchni planety.\n"
                          "  Wyslano sygnal ratunkowy. Misja przerwana.")
    elif "limit" in end_reason.lower():
        result_title   = "  X  PORAZKA – LIMIT KROKOW  X"
        result_comment = ("Misja trwala zbyt dlugo.\n"
                          "  Przerwana ze wzgledow budzetowych.")
    else:
        result_title   = "  X  PORAZKA  X"
        result_comment = "Misja zakonczona niepomyslnie."

    visited_lines     = []
    not_visited_lines = []
    for el in elements:
        sym  = el["symbol"]
        pos  = f"({el['x']:7.1f},{el['y']:7.1f})"
        name = el["name"]
        if el["type"] == "sample":
            if el.get("collected"):
                visited_lines.append(
                    f"  {sym} {pos}  {name}  <- ZEBRANA V"
                )
            else:
                not_visited_lines.append(
                    f"  {sym} {pos}  {name}  <- POMINIETA X"
                )
        elif el.get("visited"):
            visited_lines.append(f"  {sym} {pos}  {name}")
        else:
            not_visited_lines.append(
                f"  {sym} {pos}  {name}  (nieodwiedzony)"
            )

    visited_str = (
        "\n".join(visited_lines) if visited_lines
        else "  Brak odwiedzonych elementow."
    )
    not_visited_str = (
        "\n".join(not_visited_lines) if not_visited_lines
        else "  Wszystkie elementy zostaly odwiedzone."
    )
    events_str = (
        "\n".join(f"  {e}" for e in events_log)
        if events_log else "  Brak zdarzen."
    )

    stars     = min(5, max(1, score // 300))
    stars_str = "*" * stars + "-" * (5 - stars)

    print()
    print_separator("=")
    print_header("  RAPORT KONCOWY MISJI", "=")
    print_separator("=")
    print(f"\n  Nazwa lazika       : {rover_name}")
    print(f"  Poziom trudnosci   : {difficulty_name}")
    print_separator("-")
    print("  PARAMETRY STARTOWE:")
    print(f"  Pozycja startowa   : ({start_x}, {start_y})")
    print(f"  Kat startowy       : {start_angle}")
    print(f"  Energia startowa   : {start_energy:.1f}")
    print(f"  Cel – probki       : {num_samples}")
    print(f"  Limit krokow       : {max_steps}")
    print_separator("-")
    print("  STATYSTYKI MISJI:")
    print(f"  Koncowa pozycja    : ({end_x:.1f}, {end_y:.1f})")
    print(f"  Wykonanych krokow  : {steps_done} / {max_steps}")
    print(f"  Przebyty dystans   : {distance_traveled:.1f} j.p. lacznie")
    print(f"  Zebrane probki     : {samples_collected} / {num_samples}")
    print(f"  Pozostala energia  : {energy:.1f}")
    print(f"  Max energia        : {max_energy_reached:.1f}")
    print(f"  Min energia        : {min_energy_reached:.1f}")
    print(f"  Kroki z kara teren.: {terrain_penalty_steps}")
    print_separator("-")
    print("  ODWIEDZONE ELEMENTY:")
    print(visited_str)
    print_separator("-")
    print("  POMINIETE / NIEODWIEDZONE:")
    print(not_visited_str)
    print_separator("-")
    print("  DZIENNIK ZDARZEN:")
    print(events_str)
    print_separator("-")
    print("  PRZYCZYNA ZAKONCZENIA:")
    print(f"  {end_reason}")
    print_separator("=")
    print("  WYNIK KONCOWY:")
    print()
    print(f"  {result_title}")
    print(f"  {result_comment}")
    print()
    print(f"  Ocena misji        : [{stars_str}] {stars}/5")
    print(f"  Punkty za probki   : +{samples_collected * 200}"
          f"  ({samples_collected} x 200)")
    if success:
        print("  Bonus za sukces    : +500")
    en_bonus = int(energy / max(1.0, start_energy * 1.5) * 300)
    print(f"  Bonus energia      : +{en_bonus}")
    if steps_done > 0:
        sb = max(0, int((1.0 - steps_done / max_steps) * 200))
        print(f"  Bonus szybkosc     : +{sb}")
    if ruins_bonus > 0:
        print(f"  Bonus ruiny        : +{ruins_bonus}")
    ex_bonus = min(50, int(distance_traveled / 16))
    if ex_bonus > 0:
        print(f"  Bonus eksploracja  : +{ex_bonus}")
    print()
    print(f"  >>> LACZNY WYNIK   : {score} punktow <<<")
    print_separator("=")


# ============================================================
#  SEKCJA 8 – GŁÓWNA SYMULACJA
# ============================================================

def run_simulation():
    display_intro()
    press_enter("Nacisnij Enter, aby przejsc do konfiguracji misji...")

    print()
    print_header("KONFIGURACJA MISJI")
    print()

    rover_name = get_string(
        "  Nazwa lazika        (domyslnie: Voyager-1): ",
        default="Voyager-1",
    )

    print()
    print("  Pozycja startowa (zakres: -150 do 150 na kazdej osi):")
    start_x = float(get_int(
        "    x startowe        (domyslnie:  0): ", -150, 150, 0
    ))
    start_y = float(get_int(
        "    y startowe        (domyslnie:  0): ", -150, 150, 0
    ))

    print()
    print("  Kat startowy: 0=wschod  90=polnoc  180=zachod  270=poludnie")
    start_angle = get_int(
        "    Kat 0-359         (domyslnie: 90): ", 0, 359, 90
    )

    print()
    print("  Energia startowa lazika (zakres: 80-600):")
    start_energy = float(get_int(
        "    Energia           (domyslnie: 250): ", 80, 600, 250
    ))

    print()
    print("  Liczba punktow probkowania do zebrania (zakres: 2-8):")
    num_samples = get_int(
        "    Liczba probek     (domyslnie:   3): ", 2, 8, 3
    )

    print()
    print("  Maksymalna liczba krokow misji (zakres: 30-300):")
    max_steps = get_int(
        "    Maks. krokow      (domyslnie:  90): ", 30, 300, 90
    )

    print()
    print("  Poziom trudnosci:")
    print("    [1] Latwy    – wiecej bonusow, mniej zagrozen")
    print("    [2] Normalny – zbalansowana rozgrywka")
    print("    [3] Trudny   – duzo zagrozen, malo bonusow")
    diff_str = get_choice(
        "    Wybierz (1/2/3)   (domyslnie:   2): ",
        ["1", "2", "3"],
        default="2",
    )
    difficulty      = int(diff_str)
    difficulty_name = {1: "Latwy", 2: "Normalny", 3: "Trudny"}[difficulty]

    rover_x           = start_x
    rover_y           = start_y
    rover_angle       = start_angle
    rover_energy      = start_energy
    max_energy        = start_energy * 1.5
    samples_collected = 0

    distance_traveled     = 0.0
    max_energy_reached    = start_energy
    min_energy_reached    = start_energy
    terrain_penalty_steps = 0
    terrain_penalty       = 0
    events_log: list      = []

    elements = generate_world(num_samples, start_x, start_y, difficulty)

    display_mission_header(
        rover_name, start_x, start_y, start_angle,
        start_energy, num_samples, max_steps, difficulty_name
    )
    display_world_elements(elements)

    press_enter(
        "Nacisnij Enter, aby otworzyc okno graficzne i rozpoczac misje..."
    )

    # Turtle – przekazujemy rover_name
    scr, pt, mt, label_t = turtle_init(
        elements, start_x, start_y, rover_name
    )

    # Pokaz etykiete lazika juz na starcie
    turtle_update_rover_label(
        scr, label_t,
        rover_x, rover_y,
        rover_name, rover_angle, 0
    )

    step       = 0
    end_reason = ""
    success    = False

    while step < max_steps:
        step += 1

        delta_angle, action_desc = choose_action(
            step, max_steps,
            rover_x, rover_y, rover_angle, rover_energy,
            samples_collected, num_samples
        )

        prev_angle  = rover_angle
        rover_angle = (rover_angle + delta_angle) % 360

        if delta_angle != 0:
            print(f"\n  Zmiana kierunku: {prev_angle} --> {rover_angle}"
                  f"  ({action_desc})")
        else:
            print(f"\n  Kierunek: {rover_angle}  ({action_desc})")

        rad   = math.radians(rover_angle)
        new_x = rover_x + STEP_SIZE * math.cos(rad)
        new_y = rover_y + STEP_SIZE * math.sin(rad)

        prev_x, prev_y = rover_x, rover_y
        prev_energy    = rover_energy

        actual_cost = compute_move_cost(MOVE_COST, terrain_penalty)
        if terrain_penalty > 0:
            terrain_penalty_steps += 1

        if abs(new_x) > WORLD_SIZE or abs(new_y) > WORLD_SIZE:
            print()
            print("  +-- [!] GRANICA SWIATA!")
            print("  |   Lazik probuje przekroczyc granice planety.")
            print("  |   Pole silowe blokuje ruch.")
            print("  +-- Koszt blokady: -8 energii.")
            rover_energy -= 8
            events_log.append(
                f"Krok {step:3}: Zablokowany na granicy --> -8 energii"
            )
            # Odswiezamy etykiete nawet gdy brak ruchu
            turtle_update_rover_label(
                scr, label_t,
                rover_x, rover_y,
                rover_name, rover_angle, step
            )
        else:
            rover_x      = new_x
            rover_y      = new_y
            rover_energy -= actual_cost
            seg_dist      = math.hypot(
                rover_x - prev_x, rover_y - prev_y
            )
            distance_traveled += seg_dist

            print(f"\n  Pozycja  : ({prev_x:7.1f}, {prev_y:7.1f})"
                  f"  -->  ({rover_x:7.1f}, {rover_y:7.1f})")
            cost_msg = f"-{MOVE_COST}"
            if terrain_penalty > 0:
                cost_msg += (f" (bazowy) -{terrain_penalty}"
                             f" (teren) = -{actual_cost}")
            print(f"  Energia  : {prev_energy:7.1f}"
                  f"  -->  {rover_energy:7.1f}  [{cost_msg}]")

            turtle_draw_segment(scr, pt, prev_x, prev_y,
                                rover_x, rover_y)
            turtle_draw_arrow(scr, mt, rover_x, rover_y,
                              rover_angle, color="#88ff88")
            # Ruchoma etykieta z nazwa lazika przy jego pozycji
            turtle_update_rover_label(
                scr, label_t,
                rover_x, rover_y,
                rover_name, rover_angle, step
            )

        hit = check_element(elements, rover_x, rover_y)
        if hit is not None:
            rover_energy, samples_collected = apply_world_element(
                hit, rover_energy, samples_collected,
                num_samples, events_log, step, scr, mt
            )

        event_chance = {1: 0.15, 2: 0.20, 3: 0.26}.get(difficulty, 0.20)
        if random.random() < event_chance:
            (rover_x, rover_y, rover_angle,
             rover_energy, terrain_penalty) = apply_random_event(
                rover_x, rover_y, rover_angle,
                rover_energy, terrain_penalty,
                events_log, step, scr, pt, mt
            )
            # Po zdarzeniu losowym odswiezamy etykiete
            turtle_update_rover_label(
                scr, label_t,
                rover_x, rover_y,
                rover_name, rover_angle, step
            )

        rover_energy = min(rover_energy, max_energy)

        if rover_energy > max_energy_reached:
            max_energy_reached = rover_energy
        if rover_energy < min_energy_reached:
            min_energy_reached = rover_energy

        print()
        print_separator("-")
        print(f"  Koniec kroku {step}:"
              f"  Poz. ({rover_x:.1f}, {rover_y:.1f})"
              f"  |  Energia: {rover_energy:.1f}"
              f"  |  Probki: {samples_collected}/{num_samples}")
        print_separator("-")

        if samples_collected >= num_samples:
            print()
            print_separator("*")
            print("  *  WSZYSTKIE PROBKI NAUKOWE ZOSTALY ZEBRANE!  *")
            print("  *  MISJA ZAKONCZONA PELNYM SUKCESEM!          *")
            print_separator("*")
            end_reason = "Zebrano wszystkie probki naukowe"
            success    = True
            turtle_mark_end(scr, mt, rover_x, rover_y, success=True)
            break

        if rover_energy <= 0:
            rover_energy = 0
            print()
            print_separator("!")
            print("  !!!  ENERGIA LAZIKA WYCZERPANA DO ZERA  !!!")
            print("  !!!  LAZIK UNIERUCHOMIONY NA PLANECIE   !!!")
            print_separator("!")
            end_reason = "Wyczerpanie energii lazika"
            success    = False
            turtle_mark_end(scr, mt, rover_x, rover_y, success=False)
            break

    else:
        print()
        print_separator("!")
        print(f"  !!!  PRZEKROCZONO LIMIT {max_steps} KROKOW  !!!")
        print("  !!!  CENTRUM KONTROLI PRZERYWA MISJE     !!!")
        print_separator("!")
        end_reason = f"Przekroczono limit {max_steps} krokow"
        success    = False
        turtle_mark_end(scr, mt, rover_x, rover_y, success=False)

    print_full_report(
        rover_name, start_x, start_y, start_angle,
        start_energy, num_samples, max_steps,
        difficulty_name,
        rover_x, rover_y,
        step, rover_energy,
        samples_collected, elements,
        events_log, end_reason, success,
        distance_traveled,
        max_energy_reached, min_energy_reached,
        terrain_penalty_steps,
    )

    press_enter("Nacisnij Enter, aby zamknac okno graficzne...")
    try:
        scr.bye()
    except Exception:
        pass


# ============================================================
#  SEKCJA 9 – PUNKT WEJŚCIA
# ============================================================

def main():
    print()
    print_separator("=")
    print("  Program : Symulator Misji Lazika Kosmicznego")
    print("  Wersja  : 2.2  |  Python 3.11  |  Kepler-7b Edition")
    print_separator("=")

    while True:
        run_simulation()
        print()
        print_separator("=")
        again = get_choice(
            "  Czy uruchomic nowa misje? (tak / nie, domyslnie: nie): ",
            ["tak", "t", "nie", "n", "yes", "y", "no"],
            default="nie",
        )
        if again not in ("tak", "t", "yes", "y"):
            print()
            print_separator("=")
            print("  Dziekujemy za udzial w programie misji kosmicznych!")
            print("  Do widzenia, Kierowniku!")
            print_separator("=")
            print()
            break


if __name__ == "__main__":
    main()