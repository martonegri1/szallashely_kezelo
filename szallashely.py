import psycopg2
import logging
from datetime import date
import bcrypt

logging.basicConfig(
    filename="szallashely_naplo.log",
    level=logging.INFO,
    format="%(asctime)s -  %(levelname)s - %(message)s",
    encoding="utf-8"
)

try:
    conn = psycopg2.connect(
        host = "localhost",
        database = "postgres",
        user = "postgres",
        password = "admin",
        port = "5432"
    )
except psycopg2.Error:
    print("Adatbázis kapcsolat létrehozása sikertelen.")
    logging.exception("Adatbázis kapcsolat létrehozása sikertelen.")
    raise SystemExit(1)

logging.info("A program elindult.")
print("A kapcsolat sikeresen létrejött.")

cur = conn.cursor()

class Szallashely():
    def __init__(self, azonosito, fajta, cim):
        self.azonosito = self.azonosito_beallitasa(azonosito)
        self.fajta = self.fajta_beallitasa(fajta)
        self.cim = cim

    def azonosito_beallitasa(self, azonosito):
        helyes_azonosito = azonosito.strip()
        if not helyes_azonosito:
            raise ValueError("Az azonosító megadása kötelező!")

        if len(helyes_azonosito) != 8:
            raise ValueError("Az azonosító 8 karaktert kell, hogy tartalmazzon!")
        return helyes_azonosito

    def fajta_beallitasa(self, fajta):
        helyes_fajta = ["üzleti", "sport", "gyógy", "egyéb"]
        if fajta not in helyes_fajta:
            raise ValueError("A fajta nem megfelelő!")
        return fajta

class Epitett_szallashely(Szallashely):
    def __init__(self, azonosito, fajta, cim, ar, ertekeles):
        super().__init__(azonosito, fajta, cim)
        self.ar = self.ar_beallitasa(ar)
        self.ertekeles = self.ertekeles_beallitasa(ertekeles)

    def ertekeles_beallitasa(self, ertekeles):
        if type(ertekeles) is not int:
            raise ValueError("Az étékelés csak egész szám lehet!")
        if ertekeles < 1 or ertekeles > 5:
            raise ValueError("Az értékelés 1 és 5 közötti szám lehet!")
        return ertekeles

    def ar_beallitasa(self, ar):
        if type(ar) is not int:
            raise ValueError("Az ár csak egész szám lehet!")
        if ar <= 0:
            raise ValueError("Az ár csak poziív szám lehet!")
        return ar

    def ar_szamitasa(self, kedvezmenyek):
        vegso_ar = self.ar + (self.ar//10 * self.ertekeles)
        szazalek = kedvezmenyek.ervenyes_kedvezmeny(self.azonosito)
        csokkentett_ar = vegso_ar - ((vegso_ar // 100) * szazalek)
        return csokkentett_ar


class Szalloda(Epitett_szallashely):
    def __init__(self, azonosito, fajta, cim, ar, ertekeles, wellness):
        super().__init__(azonosito, fajta, cim, ar, ertekeles)
        self.wellness = self.wellness_beallitasa(wellness)

    def wellness_beallitasa(self, wellness):
        if not isinstance(wellness, bool):
            raise ValueError("Csak igen vagy nem lehet!")
        return wellness

class Panzio(Epitett_szallashely):
    def __init__(self, azonosito, fajta, cim, ar, ertekeles, reggeli):
        super().__init__(azonosito, fajta, cim, ar, ertekeles)
        self.reggeli = self.reggeli_beallitasa(reggeli)

    def reggeli_beallitasa(self, reggeli):
        if not isinstance(reggeli, bool):
            raise ValueError("Csak igen vagy nem lehet!")
        return reggeli

class Camping(Szallashely):
    def __init__(self, azonosito, fajta, cim, vizpart):
        super().__init__(azonosito, fajta, cim)
        self.vizpart = self.vizpart_beallitasa(vizpart)

    def vizpart_beallitasa(self, vizpart):
        if not isinstance(vizpart, bool):
            raise ValueError("Csak igen vagy nem lehet!")
        return vizpart

    def ar_szamitasa(self, kedvezmenyek):
        if self.vizpart:
            ar = 5000
        else:
            ar = 3500

        szazalek = kedvezmenyek.ervenyes_kedvezmeny(self.azonosito)
        vegso_ar = ar - ((ar // 100) * szazalek)
        return vegso_ar

class Cim():
    def __init__(self, iranyitoszam, telepules, kozterulet_neve, hazszam):
        self.iranyitoszam = self.iranyitoszam_beallitasa(iranyitoszam)
        self.telepules = self.telepules_beallitasa(telepules)
        self.kozterulet_neve = self.kozterulet_beallitasa(kozterulet_neve)
        self.hazszam = self.hazszam_beallitasa(hazszam)

    def iranyitoszam_beallitasa(self,iranyitoszam):
        if type(iranyitoszam) is not int:
            raise ValueError("Az irányítószám csak egész szám lehet!")
        if iranyitoszam < 1000 or iranyitoszam > 9999:
            raise ValueError("Az irányítószám helytelen!")
        return iranyitoszam

    def telepules_beallitasa(self,telepules):
        if type(telepules) is not str:
            raise ValueError("A település csak szöveg lehet!")
        helyes_telepules = telepules.strip()
        if not helyes_telepules:
            raise ValueError("A település megadása kötelező!")
        return helyes_telepules

    def kozterulet_beallitasa(self,kozterulet_neve):
        if type(kozterulet_neve) is not str:
            raise ValueError("A közterület neve csak szöveg lehet!")
        helyes_kozterulet_neve = kozterulet_neve.strip()
        if not helyes_kozterulet_neve:
            raise ValueError("A közterület nevének megadása kötelező!")
        return helyes_kozterulet_neve

    def hazszam_beallitasa(self, hazszam):
        if type(hazszam) is not str:
            raise ValueError("A házszám csak szöveg lehet!")
        helyes_hazszam = hazszam.strip()
        if not helyes_hazszam:
            raise ValueError("A házszám megadása kötelező!")
        return helyes_hazszam

    def __str__(self):
        return f"{self.iranyitoszam} {self.telepules}, {self.kozterulet_neve} {self.hazszam}."

class Szallashelyek(list):
    def __init__(self):
        super().__init__()

    def szallashely_hozzaadasa(self):
        azonosito = input("Azonosító: ")
        for szallashely in self:
            if azonosito == szallashely.azonosito:
                print("A szálláshely már létezik.")
                logging.warning("A megadott azonosító már létezik.")
                return

        fajta = input("Fajta: ")

        try:
            iranyitoszam = int(input("Irányítószám: "))
        except ValueError:
            print("Az irányítószám csak számokból állhat!")
            logging.warning("Irányítószám. Hibás bemenet(szöveg).")
            return
        varos = input("Város: ")
        kozterulet_neve = input("Közterület neve: ")
        hazszam = input("Házszám: ")
        try:
            uj_cim = Cim(iranyitoszam, varos, kozterulet_neve, hazszam)
        except ValueError:
            print("Hiba! Cím létrehozása sikertelen!")
            logging.warning("Cím. Objektum létrehozása sikertelen.")
            return

        print("1 - Szálloda")
        print("2 - Panzió")
        print("3 - Camping")
        tipus = input("Válaszd ki a szálláshely típusát: ")

        if tipus == "1":
            tipus = "szálloda"
            try:
                ar = int(input("Ár: "))
            except ValueError:
                print("Az ár csak számokból állhat!")
                logging.warning("Ár. Hibás bemenet(szöveg).")
                return

            try:
                ertekeles = int(input("Értékelés: "))
            except ValueError:
                print("Az értékelés csak számokból állhat!")
                logging.warning("Értékelés. Hibás bemenet(szöveg).")
                return
            while True:
                wellness = input("Wellness (van/nincs): ").lower()

                if wellness == "van":
                    wellness = True
                    break
                elif wellness == "nincs":
                    wellness = False
                    break
                else:
                    print("Hibás választás! Csak a 'van' és a 'nincs' érték fogadható el.")
                    logging.warning("Wellness. Helytelen felhasználói bemenet.")

            try:
                uj_szallashely = Szalloda(
                    azonosito, fajta, uj_cim, ar, ertekeles, wellness
                    )
            except ValueError:
                print("Hiba! Objektum létrehozása sikertelen.")
                logging.warning("Hiba (Szálloda). Objektum létrehozása sikertelen.")
                return

        elif tipus == "2":
            tipus = "panzió"
            try:
                ar = int(input("Ár: "))
            except ValueError:
                print("Az ár csak számokból állhat!")
                logging.warning("Ár. Hibás bemenet(szöveg).")
                return

            try:
                ertekeles = int(input("Értékelés: "))
            except ValueError:
                print("Az értékelés csak számokból állhat!")
                logging.warning("Értékelés. Hibás bemenet(szöveg).")
                return
            while True:
                reggeli = input("Reggeli (van/nincs): ").lower()

                if reggeli == "van":
                    reggeli = True
                    break
                elif reggeli == "nincs":
                    reggeli = False
                    break
                else:
                    print("Hibás választás! Csak a 'van' és a 'nincs' érték fogadható el.")
                    logging.warning("Reggeli. Helytelen felhasználói bemenet.")

            try:
                uj_szallashely = Panzio(
                    azonosito, fajta, uj_cim, ar, ertekeles, reggeli
                    )
            except ValueError:
                print("Hiba! Objektum létrehozása sikertelen.")
                logging.warning("Hiba (Panzió). Objektum létrehozása sikertelen.")
                return

        elif tipus == "3":
            tipus = "camping"
            while True:
                vizpart = input("Vízpart (van/nincs): ").lower()

                if vizpart == "van":
                    vizpart = True
                    break
                elif vizpart == "nincs":
                    vizpart = False
                    break
                else:
                    print("Hibás választás! Csak a 'van' és a 'nincs' érték fogadható el.")
                    logging.warning("Vizpart. Helytelen felhasználói bemenet.")

            try:
                uj_szallashely = Camping(
                    azonosito, fajta, uj_cim, vizpart
                    )
            except ValueError:
                print("Hiba! Objektum létrehozása sikertelen.")
                logging.warning("Hiba (Camping). Objektum létrehozása sikertelen.")
                return

        else:
            print("Hibás választás!")
            logging.warning("Hibás típus választás.")
            return

        try:
            cur.execute("""
                INSERT INTO szallashelyek.szallashelyek
                    (azonosito, fajta, tipus)
                VALUES (%s, %s, %s)
            """, (uj_szallashely.azonosito, uj_szallashely.fajta, tipus))

            cur.execute("""
                INSERT INTO szallashelyek.cimek
                    (szallashely_id, iranyitoszam, varos, utca, hazszam)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                uj_szallashely.azonosito,
                uj_cim.iranyitoszam,
                uj_cim.telepules,
                uj_cim.kozterulet_neve,
                uj_cim.hazszam
            ))

            if tipus == "szálloda":
                cur.execute("""
                    INSERT INTO szallashelyek.epitett_szallashely
                        (szallashely_id, ar, ertekeles)
                    VALUES (%s, %s, %s)
                    RETURNING id
                """, (
                    uj_szallashely.azonosito,
                    uj_szallashely.ar,
                    uj_szallashely.ertekeles
                ))

                epitett_id = cur.fetchone()[0]

                cur.execute("""
                    INSERT INTO szallashelyek.szalloda
                        (epitett_szallashely_id, wellness)
                    VALUES (%s, %s)
                """, (epitett_id, uj_szallashely.wellness))

            elif tipus == "panzió":
                cur.execute("""
                    INSERT INTO szallashelyek.epitett_szallashely
                        (szallashely_id, ar, ertekeles)
                    VALUES (%s, %s, %s)
                    RETURNING id
                """, (
                    uj_szallashely.azonosito,
                    uj_szallashely.ar,
                    uj_szallashely.ertekeles
                ))

                epitett_id = cur.fetchone()[0]

                cur.execute("""
                    INSERT INTO szallashelyek.panzio
                        (epitett_szallashely_id, reggeli)
                    VALUES (%s, %s)
                """, (epitett_id, uj_szallashely.reggeli))

            elif tipus == "camping":
                cur.execute("""
                    INSERT INTO szallashelyek.camping
                        (szallashely_id, vizpart)
                    VALUES (%s, %s)
                """, (uj_szallashely.azonosito, uj_szallashely.vizpart))

            conn.commit()
            self.append(uj_szallashely)
            print("A szálláshely sikeresen hozzáadva!")

        except psycopg2.Error:
            conn.rollback()
            print("Adatbázisba mentés sikertelen.")
            logging.exception("Adatbázisba mentés sikertelen.")
            return

    def szallashely_torlese(self):
        azonosito = input("A törlendő szálláshely azonosítója: ").strip()

        for szallashely in self:
            if szallashely.azonosito == azonosito:

                valasz = input(
                    "Biztosan törölni szeretnéd ezt a szálláshelyet? (i/n): "
                ).strip().lower()

                if valasz == "n":
                    print("A törlés megszakítva.")
                    return

                elif valasz != "i":
                    print("Hibás választás.")
                    return

                try:
                    cur.execute("""
                        SELECT id
                        FROM szallashelyek.epitett_szallashely
                        WHERE szallashely_id = %s
                    """, (azonosito,))

                    eredmeny = cur.fetchone()

                    if eredmeny:
                        epitett_id = eredmeny[0]

                        cur.execute("""
                            DELETE FROM szallashelyek.szalloda
                            WHERE epitett_szallashely_id = %s
                        """, (epitett_id,))

                        cur.execute("""
                            DELETE FROM szallashelyek.panzio
                            WHERE epitett_szallashely_id = %s
                        """, (epitett_id,))

                        cur.execute("""
                            DELETE FROM szallashelyek.epitett_szallashely
                            WHERE id = %s
                        """, (epitett_id,))

                    cur.execute("""
                        DELETE FROM szallashelyek.cimek
                        WHERE szallashely_id = %s
                    """, (azonosito,))

                    cur.execute("""
                        DELETE FROM szallashelyek.camping
                        WHERE szallashely_id = %s
                    """, (azonosito,))

                    cur.execute("""
                        DELETE FROM szallashelyek.szallashelyek
                        WHERE azonosito = %s
                    """, (azonosito,))

                    conn.commit()

                    self.remove(szallashely)

                    print("A szálláshely sikeresen törölve.")
                    logging.info(
                        f"Szálláshely törölve. Azonosító: {azonosito}"
                    )

                except psycopg2.Error as e:
                    conn.rollback()
                    print("Hiba történt a szálláshely törlése során.")
                    logging.error(f"Adatbázishiba törlés közben: {e}")

                return

        print("Nem található ilyen azonosítójú szálláshely.")


    def szallashelyek_listazasa(self, kedvezmenyek, szallashely=None):
        if szallashely is None:
            print("\n- - - Szálláshelyek - - -")
            print("-------------------------")
            for szallashely in self:
                print(f"\nAzonosító: {szallashely.azonosito}")
                if isinstance(szallashely, Szalloda):
                    print("Típus: Szálloda")
                elif isinstance(szallashely, Panzio):
                    print("Típus: Panzió")
                elif isinstance(szallashely, Camping):
                    print("Típus: Camping")
                print(f"Fajta: {szallashely.fajta}")
                print(f"Cím: {szallashely.cim}")
                if isinstance(szallashely, Szalloda):
                    print(f"Ár: {szallashely.ar_szamitasa(kedvezmenyek)}")
                    print(f"Értekeles: {szallashely.ertekeles}")
                    print(f"Wellness: {'van' if szallashely.wellness else 'nincs'}")
                elif isinstance(szallashely, Panzio):
                    print(f"Ár: {szallashely.ar_szamitasa(kedvezmenyek)}")
                    print(f"Értekeles: {szallashely.ertekeles}")
                    print(f"Reggeli: {'van' if szallashely.reggeli else 'nincs'}")
                elif isinstance(szallashely, Camping):
                    print(f"Ár: {szallashely.ar_szamitasa(kedvezmenyek)}")
                    print(f"Vízpart: {'van' if szallashely.vizpart else 'nincs'}")
                print("-" * 40)

        elif isinstance(szallashely, list):
            print("\n- - - Szálláshelyek - - -")
            print("-------------------------")
            for szallashely in szallashely:
                print(f"\nAzonosító: {szallashely.azonosito}")
                if isinstance(szallashely, Szalloda):
                    print("Típus: Szálloda")
                elif isinstance(szallashely, Panzio):
                    print("Típus: Panzió")
                elif isinstance(szallashely, Camping):
                    print("Típus: Camping")
                print(f"Fajta: {szallashely.fajta}")
                print(f"Cím: {szallashely.cim}")
                if isinstance(szallashely, Szalloda):
                    print(f"Ár: {szallashely.ar_szamitasa(kedvezmenyek)}")
                    print(f"Értekeles: {szallashely.ertekeles}")
                    print(f"Wellness: {'van' if szallashely.wellness else 'nincs'}")
                elif isinstance(szallashely, Panzio):
                    print(f"Ár: {szallashely.ar_szamitasa(kedvezmenyek)}")
                    print(f"Értekeles: {szallashely.ertekeles}")
                    print(f"Reggeli: {'van' if szallashely.reggeli else 'nincs'}")
                elif isinstance(szallashely, Camping):
                    print(f"Ár: {szallashely.ar_szamitasa(kedvezmenyek)}")
                    print(f"Vízpart: {'van' if szallashely.vizpart else 'nincs'}")
                print("-" * 40)

        else:
            szallashely = [szallashely]
            print("\n- - - Szálláshelyek - - -")
            print("-------------------------")
            for szallashely in szallashely:
                print(f"\nAzonosító: {szallashely.azonosito}")
                if isinstance(szallashely, Szalloda):
                    print("Típus: Szálloda")
                elif isinstance(szallashely, Panzio):
                    print("Típus: Panzió")
                elif isinstance(szallashely, Camping):
                    print("Típus: Camping")
                print(f"Fajta: {szallashely.fajta}")
                print(f"Cím: {szallashely.cim}")
                if isinstance(szallashely, Szalloda):
                    print(f"Ár: {szallashely.ar_szamitasa(kedvezmenyek)}")
                    print(f"Értekeles: {szallashely.ertekeles}")
                    print(f"Wellness: {'van' if szallashely.wellness else 'nincs'}")
                elif isinstance(szallashely, Panzio):
                    print(f"Ár: {szallashely.ar_szamitasa(kedvezmenyek)}")
                    print(f"Értekeles: {szallashely.ertekeles}")
                    print(f"Reggeli: {'van' if szallashely.reggeli else 'nincs'}")
                elif isinstance(szallashely, Camping):
                    print(f"Ár: {szallashely.ar_szamitasa(kedvezmenyek)}")
                    print(f"Vízpart: {'van' if szallashely.vizpart else 'nincs'}")
                print("-" * 40)

    def szallashely_keresese(self, kedvezmenyek):
        azonosito = input("Azonosito: ")
        for szallashely in self:
            if azonosito == szallashely.azonosito:
                self.szallashelyek_listazasa(kedvezmenyek, szallashely)
                return
        else:
            print("Azonosító nem található.")
        return

    def szallashely_modositasa(self):
        azonosito = input("Azonosító: ").strip()
        for szallashely in self:
            if azonosito == szallashely.azonosito:
                print("1 - Azonosító")
                print("2 - Fajta")
                print("3 - Cím")
                if isinstance(szallashely, Szalloda):
                    print("4 - Ár")
                    print("5 - Értékelés")
                    print("6 - Wellness")
                elif isinstance(szallashely, Panzio):
                    print("4 - Ár")
                    print("5 - Értékelés")
                    print("6 - Reggeli")
                elif isinstance(szallashely, Camping):
                    print("4 - Vízpart")

                modositas = input("Mit szeretnél módosítani?")

                if modositas == "1":
                    uj_azonosito = input("Új azonosító: ")
                    for elem in self:
                        if elem is not szallashely and uj_azonosito == elem.azonosito:
                            print("Az azonosító már használatban van!")
                            logging.warning("Módosítás. Hiba. Használt azonosító.")
                            return
                    try:
                        uj_azonosito = szallashely.azonosito_beallitasa(uj_azonosito)
                    except ValueError:
                        print("Hiba! Azonosító nem megfelelő.")
                        logging.warning("Módosítás. Azonosító nem megfelelő.")
                        return

                    try:
                        cur.execute("""
                            UPDATE szallashelyek.szallashelyek
                            SET azonosito = %s
                            WHERE azonosito = %s
                        """, (uj_azonosito, szallashely.azonosito))
                        conn.commit()
                    except psycopg2.Error:
                        conn.rollback()
                        print("Azonosító módosítása sikertelen.")
                        logging.exception("Módosítás. Azonosító. Adatbázishiba.")
                        return

                    szallashely.azonosito = uj_azonosito
                    return

                elif modositas == "2":
                    uj_fajta = input("Új fajta: ")
                    if uj_fajta != szallashely.fajta:
                        try:
                            uj_fajta = szallashely.fajta_beallitasa(uj_fajta)
                        except ValueError:
                            print("Hibás választás!")
                            logging.warning("Módosítás, fajta. Hibás választás.")
                            return
                        try:
                            cur.execute("""
                                UPDATE szallashelyek.szallashelyek
                                SET fajta = %s
                                WHERE azonosito = %s
                            """, (uj_fajta, szallashely.azonosito))
                            conn.commit()
                        except psycopg2.Error:
                            conn.rollback()
                            print("Módosítás sikertelen.")
                            logging.exception("Módosítás sikertelen.")
                            return
                        szallashely.fajta = uj_fajta
                        return
                    else:
                        print("Ugyanaz a fajta nem adható meg!")
                        return

                elif modositas == "3":
                    try:
                        iranyitoszam = int(input("Új irányítószám: "))
                    except ValueError:
                        print("Csak számok adhatóak meg!")
                        logging.warning("Módosítás. Irányítószám. Hiba.")
                        return
                    telepules = input("Új település: ")
                    kozterulet_neve = input("Új közterület neve: ")
                    hazszam = input("Új házszám: ")
                    try:
                        uj_cim = Cim(iranyitoszam, telepules, kozterulet_neve, hazszam)
                    except ValueError:
                        print("Hiba! Objektum létrehozása sikertelen.")
                        logging.warning("Módosítás. Objektum létrehozása sikertelen.")
                        return
                    if (uj_cim.iranyitoszam != szallashely.cim.iranyitoszam or
                            uj_cim.telepules != szallashely.cim.telepules or
                            uj_cim.kozterulet_neve != szallashely.cim.kozterulet_neve or
                            uj_cim.hazszam != szallashely.cim.hazszam):
                        try:
                            cur.execute("""
                                UPDATE szallashelyek.cimek
                                SET iranyitoszam = %s,
                                    varos = %s,
                                    utca = %s,
                                    hazszam = %s
                                WHERE szallashely_id = %s
                            """, (uj_cim.iranyitoszam, uj_cim.telepules,
                                  uj_cim.kozterulet_neve, uj_cim.hazszam,
                                  szallashely.azonosito))
                            conn.commit()
                        except psycopg2.Error:
                            conn.rollback()
                            print("Módosítás sikertelen.")
                            logging.exception("Módosítás sikertelen.")
                            return
                        szallashely.cim = uj_cim
                        return
                    else:
                        print("Ugyanaz a cím nem adható meg!")
                        return

                elif modositas == "4":
                    if isinstance(szallashely, Szalloda) or isinstance(szallashely, Panzio):
                        try:
                            uj_ar = int(input("Új ár: "))
                        except ValueError:
                            print("Hiba! Csak egész szám adható meg!")
                            logging.warning("Módosítás. Ár. Hibás bemenet.")
                            return
                        if uj_ar != szallashely.ar:
                            try:
                                uj_ar = szallashely.ar_beallitasa(uj_ar)
                            except ValueError:
                                print("Hiba! Csak pozitív szám adható meg.")
                                logging.warning("Módosítás. Ár. Hibás bemenet.")
                                return
                            try:
                                cur.execute("""
                                    UPDATE szallashelyek.epitett_szallashely
                                    SET ar = %s
                                    WHERE szallashely_id = %s
                                """, (uj_ar, szallashely.azonosito))
                                conn.commit()
                            except psycopg2.Error:
                                conn.rollback()
                                print("Módosítás sikertelen.")
                                logging.exception("Módosítás sikertelen.")
                                return
                            szallashely.ar = uj_ar
                            return
                        else:
                            print("Ugyanaz az ár nem adható meg!")
                            return

                    elif isinstance(szallashely, Camping):
                        uj_vizpart = input("Vízpart: ")
                        if uj_vizpart == "van":
                            uj_vizpart = True
                        elif uj_vizpart == "nincs":
                            uj_vizpart = False
                        else:
                            print("Hibás választás!")
                            logging.warning("Módosítás. Vízpart. Hibás bemenet.")
                            return
                        if uj_vizpart != szallashely.vizpart:
                            uj_vizpart = szallashely.vizpart_beallitasa(uj_vizpart)

                            try:
                                cur.execute("""
                                    UPDATE szallashelyek.camping
                                    SET vizpart = %s
                                    WHERE szallashely_id = %s
                                """, (uj_vizpart, szallashely.azonosito))
                                conn.commit()
                            except psycopg2.Error:
                                conn.rollback()
                                print("Módosítás sikertelen.")
                                logging.exception("Módosítás sikertelen.")
                                return
                            szallashely.vizpart = uj_vizpart
                            return
                        else:
                            print("Ugyanaz nem adható meg!")
                            return

                elif modositas == "5":
                    if isinstance(szallashely, Szalloda) or isinstance(szallashely, Panzio):
                        try:
                            uj_ertekeles = int(input("Új értekeles: "))
                        except ValueError:
                            print("Hiba! Csak egész szám adható meg!")
                            logging.warning("Módosítás. Értékelés. Hibás bemenet.")
                            return
                        if uj_ertekeles != szallashely.ertekeles:
                            try:
                                uj_ertekeles = szallashely.ertekeles_beallitasa(uj_ertekeles)
                            except ValueError:
                                print("Hiba! Az értékelés csak 1 és 5 közötti egész szám lehet!")
                                logging.warning("Módosítás.Értékelés. Hibás bemenet.")
                                return

                            try:
                                cur.execute("""
                                    UPDATE szallashelyek.epitett_szallashely
                                    SET ertekeles = %s
                                    WHERE szallashely_id = %s
                                """, (uj_ertekeles, szallashely.azonosito))
                                conn.commit()
                            except psycopg2.Error:
                                conn.rollback()
                                print("Módosítás sikertelen.")
                                logging.exception("Módosítás sikertelen.")
                                return
                            szallashely.ertekeles = uj_ertekeles
                            return
                        else:
                            print("Ugyanaz az értékelés nem adható meg!")
                            return

                elif modositas == "6":
                    if isinstance(szallashely, Szalloda):
                        uj_wellness = input("Wellness: ")
                        if uj_wellness == "van":
                            uj_wellness = True
                        elif uj_wellness == "nincs":
                            uj_wellness = False
                        else:
                            print("Hibás választás!")
                            logging.warning("Módosítás. Wellness. Hibás bemenet.")
                            return
                        if uj_wellness != szallashely.wellness:
                            uj_wellness = szallashely.wellness_beallitasa(uj_wellness)
                            try:
                                cur.execute("""
                                    UPDATE szallashelyek.szalloda
                                    SET wellness = %s
                                    WHERE epitett_szallashely_id = (
                                        SELECT id
                                            FROM szallashelyek.epitett_szallashely
                                        WHERE szallashely_id = %s)
                                """, (uj_wellness, szallashely.azonosito))
                                conn.commit()
                            except psycopg2.Error:
                                conn.rollback()
                                print("Módosítás sikertelen.")
                                logging.exception("Módosítás sikertelen.")
                                return
                            szallashely.wellness = uj_wellness
                            return
                        else:
                            print("Ugyanaz nem adható meg!")
                            return
                    elif isinstance(szallashely, Panzio):
                        uj_reggeli = input("Reggeli: ")
                        if uj_reggeli == "van":
                            uj_reggeli = True
                        elif uj_reggeli == "nincs":
                            uj_reggeli = False
                        else:
                            print("Hibás választás!")
                            logging.warning("Módosítás. Reggeli. Hibás bemenet.")
                            return
                        if uj_reggeli != szallashely.reggeli:
                            uj_reggeli = szallashely.reggeli_beallitasa(uj_reggeli)
                            try:
                                cur.execute("""
                                    UPDATE szallashelyek.panzio
                                    SET reggeli = %s
                                    WHERE epitett_szallashely_id = (
                                        SELECT id
                                                FROM szallashelyek.epitett_szallashely
                                        WHERE szallashely_id = %s)
                                    """, (uj_reggeli, szallashely.azonosito))
                                conn.commit()
                            except psycopg2.Error:
                                conn.rollback()
                                print("Módosítás sikertelen.")
                                logging.exception("Módosítás sikertelen.")
                                return
                            szallashely.reggeli = uj_reggeli
                            return
                        else:
                            print("Ugyanaz nem adható meg!")
                            return
                else:
                    print("Hibás választás!")
                    logging.warning("Módosítás. Menü. Hibás bemenet.")

        else:
            print("Azonosító nem található.")
            logging.warning("Módosítás. Hiba. Nem létező azonosító.")

    def szallashelyek_rendezese(self, kedvezmenyek):
        print("1 - Azonosító szerint")
        print("2 - Fajta szerint")
        rendezes = input("Add meg a rendezés szempontját: ")

        if rendezes == "1":
            rendezett_azonosito = sorted(self, key=lambda x:x.azonosito, reverse=False)
            self.szallashelyek_listazasa(kedvezmenyek, rendezett_azonosito)
        elif rendezes == "2":
            rendezett_fajta = sorted(self, key=lambda x:x.fajta, reverse=False)
            self.szallashelyek_listazasa(kedvezmenyek, rendezett_fajta)

    def szallashelyek_szurese(self, kedvezmenyek):
        szuresi_feltetelek = {
            "1": (
                "Azonosító: ",
                lambda szallashely, ertek: szallashely.azonosito == ertek
            ),
            "2": (
                "Fajta: ",
                lambda szallashely, ertek: szallashely.fajta == ertek
            ),
            "3": (
                "Típus (Szalloda/Panzio/Camping): ",
                lambda szallashely, ertek: (
                        (ertek == "Szalloda" and isinstance(szallashely, Szalloda))
                        or (ertek == "Panzio" and isinstance(szallashely, Panzio))
                        or (ertek == "Camping" and isinstance(szallashely, Camping))
                )
            )
        }

        print("1 - Azonosító alapján")
        print("2 - Fajta alapján")
        print("3 - Típus alapján")

        szures = input("Válassz: ")

        if szures not in szuresi_feltetelek:
            print("Érvénytelen választás!")
            return

        bekero_szoveg, szuro_feltetel = szuresi_feltetelek[szures]

        keresett_ertek = input(bekero_szoveg).strip()

        if szures == "2":
            keresett_ertek = keresett_ertek.lower()

        if szures == "3":
            keresett_ertek = keresett_ertek.capitalize()

        talalatok = []

        for szallashely in self:
            if szuro_feltetel(szallashely, keresett_ertek):
                talalatok.append(szallashely)

        if talalatok:
            self.szallashelyek_listazasa(kedvezmenyek, talalatok)
        else:
            print("Nincs találat a megadott feltételre.")

    def szallashelyek_statisztikaja(self, kedvezmenyek):
        szalloda_db = 0
        panzio_db = 0
        camping_db = 0
        epitett_arak = []

        for szallashely in self:
            if isinstance(szallashely, Szalloda):
                szalloda_db += 1
                epitett_arak.append(szallashely.ar_szamitasa(kedvezmenyek))

            elif isinstance(szallashely, Panzio):
                panzio_db += 1
                epitett_arak.append(szallashely.ar_szamitasa(kedvezmenyek))

            elif isinstance(szallashely, Camping):
                camping_db += 1

        print(f"+--------------------+-----------+")
        print(f"| Szálláshely típusa | Darabszám |")
        print(f"+--------------------+-----------+")
        print(f"|Összes szálláshely  |{len(self):>11}|")
        print(f"|Szálloda            |{szalloda_db:>11}|")
        print(f"|Panzió              |{panzio_db:>11}|")
        print(f"|Camping             |{camping_db:>11}|")
        print(f"+--------------------+-----------+")

        # Épített szálláshelyek átlagos ára
        if epitett_arak:
            atlagar = sum(epitett_arak) / len(epitett_arak)
            print(f"Épített szálláshelyek átlagos ára: {atlagar:.2f} Ft")
        else:
            print("Nincs épített szálláshely.")

        # Leggyakoribb szálláshelytípus
        leggyakoribb_db = max(szalloda_db, panzio_db, camping_db)

        if leggyakoribb_db == 0:
            print("Nincs még szálláshely.")
        else:
            leggyakoribb = []

            if szalloda_db == leggyakoribb_db:
                leggyakoribb.append("Szálloda")

            if panzio_db == leggyakoribb_db:
                leggyakoribb.append("Panzió")

            if camping_db == leggyakoribb_db:
                leggyakoribb.append("Camping")

            print(f"Leggyakoribb szálláshelytípus: {', '.join(leggyakoribb)}")

        while True:
            varos = input("Város neve: ").strip().lower()

            if not varos:
                print("Nem adtál meg városnevet.")
                return

            if any(kar.isdigit() for kar in varos):
                print("A város nevében nem szerepelhet szám!")
                logging.warning("Város statisztika. Számot tartalmazó bemenet.")
                continue

            break

        if varos:
            varos_db = 0

            for szallashely in self:
                if szallashely.cim.telepules.lower() == varos:
                    varos_db += 1

            print(f"{varos.capitalize()} városában található szálláshelyek: {varos_db}")
        else:
            print("Nem adtál meg városnevet.")

    def szallashelyek_betoltese(self):
        try:
            cur.execute("""
                SELECT *
                FROM szallashelyek.szallashelyek
                INNER JOIN szallashelyek.cimek
                ON szallashelyek.szallashelyek.azonosito = szallashelyek.cimek.szallashely_id
            """)
            adatok = cur.fetchall()
            for adat in adatok:
                cim = Cim((adat[5]), (adat[6]), (adat[7]), (adat[8]))
                if adat[2] == "szálloda":
                    cur.execute("""
                        SELECT
                            szallashelyek.szallashelyek.azonosito,
                            szallashelyek.epitett_szallashely.ar,
                            szallashelyek.epitett_szallashely.ertekeles,
                            szallashelyek.szalloda.wellness
                        FROM szallashelyek.epitett_szallashely
                        INNER JOIN szallashelyek.szallashelyek
                            ON szallashelyek.epitett_szallashely.szallashely_id = szallashelyek.szallashelyek.azonosito
                        INNER JOIN szallashelyek.szalloda
                            ON szallashelyek.epitett_szallashely.id = szallashelyek.szalloda.epitett_szallashely_id
                        WHERE szallashelyek.epitett_szallashely.szallashely_id = %s
                    """, (adat[0],))
                    szalloda = cur.fetchone()
                    szalloda = Szalloda((szalloda[0]), (adat[1]), cim, (szalloda[1]), (szalloda[2]), (szalloda[3]))
                    self.append(szalloda)
                elif adat[2] == "panzió":
                    cur.execute("""
                        SELECT
                            szallashelyek.szallashelyek.azonosito,
                            szallashelyek.epitett_szallashely.ar,
                            szallashelyek.epitett_szallashely.ertekeles,
                            szallashelyek.panzio.reggeli
                        FROM szallashelyek.epitett_szallashely
                        INNER JOIN szallashelyek.szallashelyek
                            ON szallashelyek.epitett_szallashely.szallashely_id = szallashelyek.szallashelyek.azonosito
                        INNER JOIN szallashelyek.panzio
                            ON szallashelyek.epitett_szallashely.id = szallashelyek.panzio.epitett_szallashely_id
                        WHERE szallashelyek.epitett_szallashely.szallashely_id = %s
                    """, (adat[0],))
                    panzio = cur.fetchone()
                    panzio = Panzio((panzio[0]), (adat[1]), cim, (panzio[1]), (panzio[2]), (panzio[3]))
                    self.append(panzio)
                elif adat[2] == "camping":
                    cur.execute("""
                        SELECT
                            szallashelyek.szallashelyek.azonosito,
                            szallashelyek.camping.vizpart
                        FROM szallashelyek.szallashelyek
                        INNER JOIN szallashelyek.camping
                            ON szallashelyek.szallashelyek.azonosito = szallashelyek.camping.szallashely_id
                        WHERE szallashelyek.szallashelyek.azonosito = %s
                    """, (adat[0],))
                    camping = cur.fetchone()
                    camping = Camping((camping[0]), (adat[1]), cim, (camping[1]))
                    self.append(camping)
        except psycopg2.Error:
            conn.rollback()
            print("Adatbázis betöltése sikertelen.")
            logging.exception("Adatbázis betöltése sikertelen.")
            return

    def append(self, szallashely):
        if not isinstance(szallashely, (Szalloda, Panzio, Camping)):
            raise TypeError("Csak szálloda, panzió vagy camping adható a listához!")

        super().append(szallashely)

class Foglalas():
    def __init__(self,
                 id,
                 szallashely_id,
                 foglalo_neve,
                 foglalo_telefonszam,
                 foglalo_email,
                 foglalas_kezdete,
                 foglalas_vege
                 ):
        self.id = id
        self.szallashely_id = szallashely_id
        self.foglalo_neve = foglalo_neve
        self.foglalo_telefonszam = foglalo_telefonszam
        self.foglalo_email = foglalo_email
        self.foglalas_kezdete = foglalas_kezdete
        self.foglalas_vege = foglalas_vege

class Foglalasok(list):
    def __init__(self):
        super().__init__()

    def foglalas_hozzaadasa(self):
        szallashely_id = input("Szálláshely azonosítója: ")
        foglalo_neve = input("Név: ")

        while True:
            foglalo_telefonszam = input("Telefonszám: ").strip()

            if foglalo_telefonszam:
                break

            print("A telefonszám megadása kötelező!")

        foglalo_email = input("Email: ")
        foglalas_kezdete = input("Foglalás kezdete: ")
        foglalas_vege = input("Foglalás vége: ")

        try:
            foglalas_kezdete = date.fromisoformat(foglalas_kezdete)
            foglalas_vege = date.fromisoformat(foglalas_vege)

            if foglalas_kezdete >= foglalas_vege:
                print("A foglalás kezdete nem lehet későbbi, mint a vége.")
                return

        except ValueError:
            print("Hibás dátumformátum.")
            return

        if not foglalo_neve or not foglalo_email:
            print("A név és az email cím megadása kötelező!")
            return

        try:
            cur.execute("""
                SELECT azonosito
                FROM szallashelyek.szallashelyek
                WHERE azonosito = %s
            """, (szallashely_id,))

            foglalas = cur.fetchone()

            if foglalas is None:
                print("Azonosító nem található.")
                logging.warning("Foglalás. Nem létező azonosító.")
                return

            # Ütközésvizsgálat
            cur.execute("""
                SELECT id
                FROM szallashelyek.foglalasok
                WHERE szallashely_id = %s
                AND foglalas_kezdete < %s
                AND foglalas_vege > %s
            """, (
                szallashely_id,
                foglalas_vege,
                foglalas_kezdete
            ))

            utkozes = cur.fetchone()

            if utkozes:
                print("A szálláshely a megadott időszakban már foglalt!")
                logging.warning(
                    f"Ütköző foglalás. Szálláshely: {szallashely_id}"
                )
                return

            cur.execute("""
                INSERT INTO szallashelyek.foglalasok(
                    szallashely_id,
                    foglalo_neve,
                    foglalo_telefonszam,
                    foglalo_email,
                    foglalas_kezdete,
                    foglalas_vege
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (
                szallashely_id,
                foglalo_neve,
                foglalo_telefonszam,
                foglalo_email,
                foglalas_kezdete,
                foglalas_vege
            ))

            foglalas_id = cur.fetchone()[0]
            conn.commit()

            uj_foglalas = Foglalas(
                foglalas_id,
                szallashely_id,
                foglalo_neve,
                foglalo_telefonszam,
                foglalo_email,
                foglalas_kezdete,
                foglalas_vege
            )

            self.append(uj_foglalas)

            print("A foglalás sikeresen hozzáadva.")

        except psycopg2.Error:
            conn.rollback()
            print("Adatbázisba mentés sikertelen.")
            logging.exception("Adatbázisba mentés sikertelen.")
            return

    def foglalas_torlese(self):
        try:
            azonosito = int(input("Azonosító: "))
        except ValueError:
            print("Hibás azonosító.")
            logging.warning("Foglalás törlése. Hibás bemenet.")
            return

        for foglalas in self:
            if azonosito == foglalas.id:
                try:
                    cur.execute("""
                        DELETE FROM szallashelyek.foglalasok
                        WHERE id = %s
                    """, (foglalas.id,))
                    conn.commit()
                    self.remove(foglalas)
                    return
                except psycopg2.Error:
                    conn.rollback()
                    print("Törlés sikertelen.")
                    logging.exception("Törlés sikertelen.")
                    return
        else:
            print("Azonosító nem található")
            logging.warning("Foglalas törlése. Azonosító nem létezik.")

    def foglalasok_listazasa(self):
        if not self:
            print("Nem található foglalás a rendszerben.")
            return
        for foglalas in self:
            print(f"Foglalás azonosítója: {foglalas.id}")
            print(f"Szálláshely azonosítója: {foglalas.szallashely_id}")
            print(f"Foglaló neve: {foglalas.foglalo_neve}")
            print(f"        telefonszáma: {foglalas.foglalo_telefonszam}")
            print(f"        email címe: {foglalas.foglalo_email}")
            print(f"Foglalás kezdete: {foglalas.foglalas_kezdete}")
            print(f"Foglalás vége: {foglalas.foglalas_vege}")
            print("-" * 40)

    def foglalasok_listazasa_idoszak_szerint(self):
        kezdet = input("Időszak kezdete (ÉÉÉÉ-HH-NN): ")
        veg = input("Időszak vége (ÉÉÉÉ-HH-NN): ")

        try:
            cur.execute("""
                SELECT *
                    FROM szallashelyek.foglalasok
                WHERE foglalas_kezdete < %s AND foglalas_vege > %s
                ORDER BY foglalas_kezdete
            """, (veg, kezdet,))

            foglalasok = cur.fetchall()

            if not foglalasok:
                print("A megadott időszakban nincs foglalás.")
                return

            for foglalas in foglalasok:
                print(f"Foglalás azonosítója: {foglalas[0]}")
                print(f"Szálláshely azonosítója: {foglalas[1]}")
                print(f"Foglaló neve: {foglalas[2]}")
                print(f"        telefonszáma: {foglalas[3]}")
                print(f"        email címe: {foglalas[4]}")
                print(f"Foglalás kezdete: {foglalas[5]}")
                print(f"Foglalás vége: {foglalas[6]}")
                print("-" * 40)

        except psycopg2.Error:
            conn.rollback()
            print("Foglalások lekérdezése sikertelen.")
            logging.exception("Foglalások lekérdezése sikertelen.")
            return

    def szallashely_foglalhatosaganak_ellenorzese(self):
        szallashely_id = input("Szálláshely azonosítója: ")
        kezdet = input("Foglalás kezdete (ÉÉÉÉ-HH-NN): ")
        veg = input(("Foglalás vége (ÉÉÉÉ-HH-NN): "))

        try:
            cur.execute("""
                SELECT azonosito
                    FROM szallashelyek.szallashelyek
                WHERE azonosito = %s
            """, (szallashely_id,))

            if cur.fetchone() is None:
                print("Szálláshely nem található.")
                logging.warning("Foglalhatóság ellenőrzése. Azonosító nem található.")
                return

            cur.execute("""
                SELECT id
                    FROM szallashelyek.foglalasok
                WHERE szallashely_id = %s AND foglalas_kezdete < %s AND foglalas_vege > %s
            """, (szallashely_id, veg, kezdet))

            foglalas = cur.fetchone()

            if foglalas is None:
                print("A szálláshely a megadott időszakban foglalható.")
            else:
                print("A szálláshely a megadott időszakban már foglalt.")

        except psycopg2.Error:
            conn.rollback()
            print("Ellenőrzés sikertelen.")
            logging.exception("Foglalhatóság ellenőrzése sikertelen.")
            return

    def foglalasok_betoltese(self):
        try:
            cur.execute("""
                SELECT *
                    FROM szallashelyek.foglalasok
            """)
            foglalasok = cur.fetchall()

            for foglalas in foglalasok:
                uj_foglalas = Foglalas(
                    foglalas[0],
                    foglalas[1],
                    foglalas[2],
                    foglalas[3],
                    foglalas[4],
                    foglalas[5],
                    foglalas[6]
                )
                self.append(uj_foglalas)

        except psycopg2.Error:
            conn.rollback()
            print("Foglalások betöltése sikertelen.")
            logging.exception("Foglalások betöltése sikertelen.")
            return

class Kedvezmeny:
    def __init__(self,
                 id,
                 szallashely_id,
                 szazalek,
                 kedvezmeny_kezdete,
                 kedvezmeny_vege):
        self.id = id
        self.szallashely_id = szallashely_id
        self.szazalek = szazalek
        self.kedvezmeny_kezdete = kedvezmeny_kezdete
        self.kedvezmeny_vege = kedvezmeny_vege

class Kedvezmenyek(list):
    def __init__(self):
        super().__init__()

    def kedvezmeny_hozzaadasa(self):
        szallashely_id = input("Szálláshely azonosítója: ")
        try:
            szazalek = int(input("Kedvezmény mértéke (%): "))
        except ValueError:
            print("Hiba! Csak egész szám adható meg!")
            logging.warning("Kedvezmény hozzáadása. Hibás bemenet.")
        try:
            kedvezmeny_kezdete = date.fromisoformat(
                input("Kedvezmény kezdete (ÉÉÉÉ-HH-NN): ")
            )
            kedvezmeny_vege = date.fromisoformat(
                input("Kedvezmény vége (ÉÉÉÉ-HH-NN): ")
            )
        except ValueError:
            print("Hibás dátumformátum.")
            logging.warning("Kedvezmény hozzáadása. Hibás dátum.")
            return
        try:
            cur.execute("""
                SELECT azonosito
                    FROM szallashelyek.szallashelyek
                WHERE azonosito = %s
            """, (szallashely_id,))

            if cur.fetchone() is None:
                print("Szálláshely nem található.")
                logging.warning("kedvezmény hozzáadása. Nem létező szálláshely.")
                return

            cur.execute("""
                SELECT id
                FROM szallashelyek.kedvezmenyek
                WHERE szallashely_id = %s
                AND kedvezmeny_kezdete < %s
                AND kedvezmeny_vege > %s
            """, (szallashely_id, kedvezmeny_vege, kedvezmeny_kezdete))

            if cur.fetchone() is not None:
                print("Erre az időszakra már van kedvezmény rögzítve.")
                logging.warning("Átfedő kedvezmény rögzítésének kísérlete.")
                return

            cur.execute("""
                INSERT INTO szallashelyek.kedvezmenyek(
                    szallashely_id,
                    szazalek,
                    kedvezmeny_kezdete,
                    kedvezmeny_vege
                )
                VALUES (%s, %s, %s, %s)
                RETURNING id
            """, (
                szallashely_id,
                szazalek,
                kedvezmeny_kezdete,
                kedvezmeny_vege
            ))

            kedvezmeny_id = cur.fetchone()[0]
            conn.commit()

            uj_kedvezmeny = Kedvezmeny(
                kedvezmeny_id,
                szallashely_id,
                szazalek,
                kedvezmeny_kezdete,
                kedvezmeny_vege
            )

            self.append(uj_kedvezmeny)

            print("Kedvezmény sikeresen hozzáadva.")

        except psycopg2.Error:
            conn.rollback()
            print("A kedvezmény mentése sikertelen.")
            logging.exception("A kedvezmény mentése sikertelen.")
            return

    def kedvezmeny_torlese(self):
        try:
            azonosito = int(input("Kedvezmény azonosítója: "))

            for kedvezmeny in self:
                if azonosito == kedvezmeny.id:
                    cur.execute("""
                        DELETE FROM szallashelyek.kedvezmenyek
                        WHERE id = %s
                    """, (kedvezmeny.id,))

                    conn.commit()
                    self.remove(kedvezmeny)

                    print("Kedvezmény törlése sikeres.")
                    return

            else:
                print("Kedvezmény nem található.")
                logging.warning("Kedvezmény törlése. Nem létező kedvezmény.")

        except ValueError:
            print("Érvénytelen azonosító.")
            logging.warning("Kedvezmény törlése. Érvénytelen azonosító.")

        except psycopg2.Error:
            conn.rollback()
            print("Kedvezmény törlése sikertelen.")
            logging.exception("Kedvezmény törlése sikertelen.")
            return

    def kedvezmenyek_listazasa(self):
        if not self:
            print("Nem található kedvezmény a rendszerben.")
            return

        for kedvezmeny in self:
            print(f"Kedvezmény azonosítója: {kedvezmeny.id}")
            print(f"Szálláshely azonosítója: {kedvezmeny.szallashely_id}")
            print(f"Kedvezmény mértéke: {kedvezmeny.szazalek}%")
            print(f"Kedvezmény kezdete: {kedvezmeny.kedvezmeny_kezdete}")
            print(f"Kedvezmény vége: {kedvezmeny.kedvezmeny_vege}")
            print("-" * 40)

    def kedvezmenyek_betoltese(self):
        try:
            cur.execute("""
                SELECT *
                    FROM szallashelyek.kedvezmenyek
            """)

            kedvezmenyek = cur.fetchall()

            for kedvezmeny in kedvezmenyek:
                uj_kedvezmeny = Kedvezmeny(
                    kedvezmeny[0],
                    kedvezmeny[1],
                    kedvezmeny[2],
                    kedvezmeny[3],
                    kedvezmeny[4]
                )

                self.append(uj_kedvezmeny)

        except psycopg2.Error:
            conn.rollback()
            print("Kedvezmények betöltése sikertelen.")
            logging.exception("kedvezmények betöltése eikertelen.")
            return

    def ervenyes_kedvezmeny(self, szallashely_id):
        mai_datum = date.today()

        for kedvezmeny in self:
            if kedvezmeny.szallashely_id == szallashely_id:
                if kedvezmeny.kedvezmeny_kezdete <= mai_datum <= kedvezmeny.kedvezmeny_vege:
                    return kedvezmeny.szazalek
        return 0

class Felhasznalo():
    def __init__(self, id, felhasznalonev, jelszo, jogosultsag):
        self.id = id
        self.felhasznalonev = felhasznalonev
        self.jelszo = jelszo
        self.jogosultsag = jogosultsag

class Felhasznalok(list):
    def __init__(self):
        super().__init__()

    def felhasznalo_letrehozasa(self):
        print(" - Felhasználó létrehozása - ")

        try:
            felhasznalonev = input("\nFelhasználónév: ")
            if not felhasznalonev.strip():
                print("A felhasználónév nem lehet üres.")
                return
            felhasznalonev = felhasznalonev.strip()

            cur.execute("""
            SELECT id
                FROM szallashelyek.felhasznalok
            WHERE felhasznalonev = %s
            """, (felhasznalonev,))

            if cur.fetchone() is not None:
                print("Ez a felhasználónév már foglalt.")
                logging.warning("Hiba. Már létező felhasználónév.")
                return
            jelszo = input("Jelszó: ")
            jelszo_hash = bcrypt.hashpw(
                jelszo.encode("utf-8"),
                bcrypt.gensalt()
            ).decode("utf-8")
            jogosultsag = input("Jogosultság (admin/felhasznalo): ")
            jogosultsag = jogosultsag.strip().lower()

            if jogosultsag not in ("admin", "felhasznalo"):
                print("Érvénytelen jogosultság.")
                logging.warning("Hiba. Érvénytelen jogosultság megadása.")
                return


            cur.execute("""
                INSERT INTO szallashelyek.felhasznalok(
                felhasznalonev, jelszo, jogosultsag)
                VALUES (%s, %s, %s)
                RETURNING id
            """, (felhasznalonev, jelszo_hash, jogosultsag))
            felhasznalo_id = cur.fetchone()[0]
            conn.commit()

            uj_felhasznalo = Felhasznalo(
                felhasznalo_id,
                felhasznalonev,
                jelszo_hash,
                jogosultsag
            )
            self.append(uj_felhasznalo)
        except psycopg2.Error:
            conn.rollback()
            print("Felhasználó létrehozása sikertelen.")
            logging.exception("Felhasználó létrehozása sikertelen.")
            return

    def bejelentkezes(self):
        print(" - Bejelentkezés - ")

        felhasznalonev = input("\nFelhasználónév: ").strip()
        jelszo = input("Jelszó: ")

        try:
            cur.execute("""
                SELECT id, felhasznalonev, jelszo, jogosultsag
                FROM szallashelyek.felhasznalok
                WHERE felhasznalonev = %s
            """, (felhasznalonev,))

            adat = cur.fetchone()

            if adat is None:
                print("Hibás felhasználónév vagy jelszó.")
                logging.warning("Sikertelen bejelentkezési kísérlet.")
                return None

            if not bcrypt.checkpw(jelszo.encode("utf-8"), adat[2].encode("utf-8")):
                print("Hibás felhasználónév vagy jelszó.")
                logging.warning("Sikertelen bejelentkezési kísérlet.")
                return None

            felhasznalo = Felhasznalo(
                adat[0],
                adat[1],
                adat[2],
                adat[3]
            )

            print(f"Sikeres bejelentkezés! Üdvözöllek, {felhasznalo.felhasznalonev}!")
            logging.info(f"Sikeres bejelentkezés: {felhasznalo.felhasznalonev}")

            return felhasznalo

        except psycopg2.Error:
            conn.rollback()
            print("Bejelentkezés sikertelen adatbázishiba miatt.")
            logging.exception("Bejelentkezés. Adatbázishiba.")
            return None

    def felhasznalok_betoltese(self):
        try:
            cur.execute("""
            SELECT * FROM szallashelyek.felhasznalok
        """)
            adatok = cur.fetchall()
            for adat in adatok:
                felhasznalo = Felhasznalo(adat[0], adat[1], adat[2], adat[3])
                self.append(felhasznalo)
        except psycopg2.Error:
            conn.rollback()
            print("Felhasználók betöltése sikertelen.")
            logging.exception("Felhasználók betöltése sikertelen.")
            return

    def felhasznalok_listazasa(self):
        if not self:
            print("Nem található felhasználó a rendszerben.")
            return

        for felhasznalo in self:
            print(f"Azonosító: {felhasznalo.id}")
            print(f"Felhasználónév: {felhasznalo.felhasznalonev}")
            print(f"Jogosultság: {felhasznalo.jogosultsag}")
            print("-" * 40)



cim1 = Cim(1014, "Budapest", "Úri utca", "45")
cim2 = Cim(1221, "Budapest", "Kocsis utca", "32/A")
cim3 = Cim(2324, "Fonyód", "Kossuth utca", "21-22")
szalloda1 = Szalloda("SZAL0001", "üzleti", cim1, 20000, 5, True)
panzio1 = Panzio("PANZ0001", "sport", cim2, 18000, 4, True )
camping1 = Camping("CAMP0001", "egyéb", cim3, False)

def menu():
    szallashelyek = Szallashelyek()
    foglalasok = Foglalasok()
    kedvezmenyek = Kedvezmenyek()
    felhasznalok = Felhasznalok()

    szallashelyek.szallashelyek_betoltese()
    foglalasok.foglalasok_betoltese()
    kedvezmenyek.kedvezmenyek_betoltese()
    felhasznalok.felhasznalok_betoltese()
    szallashelyek.szallashelyek_listazasa(kedvezmenyek)
    #felhasznalok.felhasznalo_letrehozasa()

    # admin: egri, jelszo: lala
    # felhasznalo: dani, jelszo: bubu

    bejelentkezett_felhasznalo = felhasznalok.bejelentkezes()
    if bejelentkezett_felhasznalo is None:
        return

    jogosultsag = bejelentkezett_felhasznalo.jogosultsag

    while True:
        print("------------------------------")
        print("- - - SZÁLLÁSHELY KEZELŐ - - -")
        print("------------------------------")
        print("\n1 - Szálláshelyek kezelése")
        print("2 - Foglalások kezelése")

        if jogosultsag == "admin":
            print("3 - Kedvezmények kezelése")
            print("4 - Statisztika")
            print("5 - Felhasználók kezelése")

        print("\n0 - Kilépés")

        valasztas = input("\nVálassz: ")

        if valasztas == "1":
            szallashelyek_menu(szallashelyek, kedvezmenyek, jogosultsag)
        elif valasztas == "2":
            foglalasok_menu(foglalasok, jogosultsag)
        elif valasztas == "3" and jogosultsag == "admin":
            kedvezmenyek_menu(kedvezmenyek, jogosultsag)
        elif valasztas == "4" and jogosultsag == "admin":
            szallashelyek.szallashelyek_statisztikaja(kedvezmenyek)
        elif valasztas == "5" and jogosultsag == "admin":
            felhasznalok_menu(felhasznalok)
        elif valasztas == "0":
            megerosites = input(
                "Biztosan ki szeretnél lépni? (i/n): "
            ).strip().lower()

            if megerosites == "i":
                print("Kilépés...")
                logging.info("A program sikeresen bezárult.")
                cur.close()
                conn.close()
                break
            elif megerosites == "n":
                print("Visszatérés a főmenübe.")
            else:
                print("Érvénytelen választás!")
        else:
            print("Hibás választás!")
            logging.warning("Hibás választás!")

def szallashelyek_menu(szallashelyek, kedvezmenyek, jogosultsag):
    while True:
        print("\n- - - Szálláshelyek - - -")

        if jogosultsag == "admin":
            print("\n1 - Szálláshely hozzáadása")
            print("2 - Szálláshely törlése")

        print("3 - Szálláshelyek listázása")
        print("4 - Szálláshely keresése")

        if jogosultsag == "admin":
            print("5 - Szálláshely módosítása")

        print("6 - Szálláshelyek rendezése")
        print("7 - Szálláshelyek szűrése")
        print("\n0 - Vissza a főmenübe")

        valasztas = input("\nVálassz: ")

        if valasztas == "1" and jogosultsag == "admin":
            szallashelyek.szallashely_hozzaadasa()
        elif valasztas == "2" and jogosultsag == "admin":
            szallashelyek.szallashely_torlese()
        elif valasztas == "3":
            szallashelyek.szallashelyek_listazasa(kedvezmenyek)
        elif valasztas == "4":
            szallashelyek.szallashely_keresese(kedvezmenyek)
        elif valasztas == "5" and jogosultsag == "admin":
            szallashelyek.szallashely_modositasa()
        elif valasztas == "6":
            szallashelyek.szallashelyek_rendezese(kedvezmenyek)
        elif valasztas == "7":
            szallashelyek.szallashelyek_szurese(kedvezmenyek)
        elif valasztas == "0":
            return
        else:
            print("Hibás választás!")
            logging.warning("Hibás választás!")

def foglalasok_menu(foglalasok, jogosultsag):
    while True:
        print("\n- - - Foglalások - - -")

        if jogosultsag == "admin":
            print("\n1 - Foglalás hozzáadása")
            print("2 - Foglalás törlése")

        print("3 - Foglalások listázása")
        print("4 - Foglalások listázása időszak szerint")
        print("5 - Szálláshely foglalhatóságának ellenőrzése")
        print("\n0 - Vissza a főmenübe")

        valasztas = input("\nVálassz: ")

        if valasztas == "1" and jogosultsag == "admin":
            foglalasok.foglalas_hozzaadasa()
        elif valasztas == "2" and jogosultsag == "admin":
            foglalasok.foglalas_torlese()
        elif valasztas == "3":
            foglalasok.foglalasok_listazasa()
        elif valasztas == "4":
            foglalasok.foglalasok_listazasa_idoszak_szerint()
        elif valasztas == "5":
            foglalasok.szallashely_foglalhatosaganak_ellenorzese()
        elif valasztas == "0":
            return
        else:
            print("Hibás választás!")
            logging.warning("Hibás választás!")

def kedvezmenyek_menu(kedvezmenyek, jogosultsag):
    while True:
        print("\n- - - Kedvezmények - - -")

        if jogosultsag == "admin":
            print("\n1 - Kedvezmény hozzáadása")
            print("2 - Kedvezmény törlése")

        print("3 - Kedvezmények listázása")
        print("\n0 - Vissza a főmenübe")

        valasztas = input("Válassz: ")

        if valasztas == "1" and jogosultsag == "admin":
            kedvezmenyek.kedvezmeny_hozzaadasa()
        elif valasztas == "2" and jogosultsag == "admin":
            kedvezmenyek.kedvezmeny_torlese()
        elif valasztas == "3":
            kedvezmenyek.kedvezmenyek_listazasa()
        elif valasztas == "0":
            return
        else:
            print("Hibás választás!")
            logging.warning("Hibás választás!")

def felhasznalok_menu(felhasznalok):
    while True:
        print("\n- - - Felhasználók kezelése - - -")
        print("\n1 - Új felhasználó létrehozása")
        print("2 - Felhasználók listázása")
        print("\n0 - Vissza a főmenübe")

        valasztas = input("\nVálassz: ")

        if valasztas == "1":
            felhasznalok.felhasznalo_letrehozasa()
        elif valasztas == "2":
            felhasznalok.felhasznalok_listazasa()
        elif valasztas == "0":
            break
        else:
            print("Hibás választás!")
            logging.warning("Hibás választás a felhasználókezelési menüben.")

menu()


