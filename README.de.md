# Leasing Mileage für Home Assistant

**Leasing Mileage** ist eine Home-Assistant Custom Integration, die Leasing-Strecken für ein oder mehrere Fahrzeuge berechnet und die zugehörigen Sensoren pro Fahrzeug gruppiert.

Die Integration wird vollständig über die Home-Assistant Oberfläche eingerichtet. Du gibst pro Fahrzeug die Fahrzeugbezeichnung, den Leasingzeitraum, die Kilometerstand-/Meilenstand-Entität, das Einheitensystem, die vertraglich vereinbarte Gesamtstrecke, die Mehrkilometer-Freigrenze, den Preis pro Mehr-Strecke und die Währung an.

## Funktionen

Pro Leasingfahrzeug wird ein eigenes Gerät in Home Assistant erstellt. Zu diesem Gerät gehören mehrere Sensoren:

| Sensor | Beschreibung |
|---|---|
| Hochrechnung Leasingende | Prognostizierter Tachostand am Leasingende auf Basis der bisher gefahrenen Strecke pro Tag. |
| Strecke pro Tag | Durchschnittlich gefahrene Strecke pro Tag seit Leasingstart. |
| Prognose Mehrstrecke | Erwartete Mehrstrecke gegenüber der vereinbarten Leasing-Strecke. |
| Leasing Nachzahlung | Geschätzte Nachzahlung: 0 bis einschließlich Freigrenze, darüber alle Mehrkilometer zum vereinbarten Preis. |
| Reststrecke Leasing | Verbleibende Strecke bis zur nachzahlungsfreien Grenze (Vertragsstrecke + Freigrenze); negativ bei Überschreitung. |
| Reststrecke pro Tag | Nachzahlungsfreie Reststrecke pro verbleibendem Tag. |
| Resttage Leasing | Anzahl der verbleibenden Tage bis Leasingende. |

## Beispielkonfiguration in Kilometern

| Feld | Beispiel |
|---|---:|
| Bezeichnung Leasing-Fahrzeug | `Cupra` |
| Leasing Start | `2024-11-01` |
| Leasing Ende | `2027-10-30` |
| Einheitensystem | `Metrisch (km)` |
| Aktueller Kilometerstand | `sensor.garage_homeassistant_kilometerstand` |
| Tachostand zu Leasingstart | `0` |
| Vertraglich vereinbarte Gesamtstrecke | `30000` |
| Mehrkilometer-Freigrenze (km / mi) | `2500` |
| Preis pro Mehr-Strecke bei Überschreitung | `0.10` |
| Währung | `Euro (€)` |

## Beispielkonfiguration in Meilen

| Feld | Beispiel |
|---|---:|
| Einheitensystem | `Imperial (Meilen)` |
| Aktueller Meilenstand | `sensor.car_odometer_miles` |
| Tachostand zu Leasingstart | `0` |
| Vertraglich vereinbarte Gesamtstrecke | `20000` |
| Mehrkilometer-Freigrenze (km / mi) | `1000` |
| Preis pro Mehr-Strecke bei Überschreitung | `0.15` |
| Währung | `US Dollar ($)` |

Wichtig: Die Integration rechnet nicht automatisch zwischen km und mi um. Die Werte für Tachostand, Start-Tachostand und inklusive Leasing-Strecke müssen zur ausgewählten Einheit passen.

Du kannst als Tachostand-Entität entweder einen normalen `sensor` oder einen `input_number` auswählen. Das ist praktisch, wenn du den Wert manuell pflegen möchtest.

Wenn deine Tachostand-Entität den kompletten Tachostand des Autos liefert und das Auto bei Leasingstart nicht bei 0 km bzw. 0 mi war, trage bei **Tachostand zu Leasingstart** den damaligen Tachostand ein.

### Freigrenze statt Freibetrag

Beispiel: Vertragsstrecke 30.000 km, Freigrenze 2.500 km, Mehrkilometerpreis 0,10 €/km.

| Prognose zum Leasingende | Mehrkilometer | Nachzahlung |
|---:|---:|---:|
| 32.499 km | 2.499 km | 0,00 € |
| 32.500 km | 2.500 km | 0,00 € |
| 32.501 km | 2.501 km | 250,10 € |
| 33.000 km | 3.000 km | 300,00 € |

Die Freigrenze ist eine echte Schwelle: Wird sie überschritten, werden **alle** Mehrkilometer ab der vertraglichen Gesamtstrecke berechnet. Die Mehrstrecken-Prognose bleibt die tatsächliche Überschreitung der Vertragsstrecke. Die Reststrecke und Reststrecke pro Tag beziehen sich auf die nachzahlungsfreie Grenze. Die Freigrenze gilt in der ausgewählten Einheit. Für Verträge ohne Toleranz 0 eintragen.

**Update von 1.1.x:** Bestehende Fahrzeuge, Vertragswerte, Optionen und Entitäts-IDs bleiben erhalten; die neue Freigrenze ist zunächst 0. Falls bisher z. B. 32.500 km einschließlich Toleranz eingetragen waren, bitte unter Einstellungen → Geräte & Dienste → Leasing Mileage → Konfigurieren in 30.000 km Vertragsstrecke und 2.500 km Freigrenze aufteilen. Es erfolgt bewusst keine automatische Vertragsannahme.

## Einheiten und Währung

Beim Einrichten oder Bearbeiten eines Fahrzeugs kannst du auswählen:

- **Metrisch (km)**: alle Strecken-Sensoren zeigen `km` bzw. `km/Tag`.
- **Imperial (Meilen)**: alle Strecken-Sensoren zeigen `mi` bzw. `mi/Tag`.

Für den Nachzahlungs-Sensor kannst du auswählen:

- Euro (`€`)
- US Dollar (`$`)
- British Pound (`£`)
- Swiss Franc (`CHF`)

## Installation über HACS als Custom Repository

1. Repository in GitHub erstellen, zum Beispiel `home-assistant-leasing-mileage`.
2. Alle Dateien aus diesem Projekt in das Repository hochladen.
3. In Home Assistant HACS öffnen.
4. Drei Punkte oben rechts → **Custom repositories**.
5. Repository-URL einfügen.
6. Kategorie **Integration** auswählen.
7. Integration installieren.
8. Home Assistant neu starten.
9. **Einstellungen → Geräte & Dienste → Integration hinzufügen → Leasing Mileage** öffnen.

## Manuelle Installation

Kopiere diesen Ordner:

```text
custom_components/leasing_mileage
```

nach:

```text
/config/custom_components/leasing_mileage
```

Danach Home Assistant neu starten und die Integration über die Home-Assistant Oberfläche hinzufügen.

## Mehrere Fahrzeuge

Du kannst die Integration mehrfach hinzufügen. Jedes Fahrzeug bekommt einen eigenen Config Entry und ein eigenes Gerät in Home Assistant.

## Berechnungslogik

```text
gefahrene_strecke = aktueller_tachostand - tachostand_zu_leasingstart
tage_bisher = heute - leasing_start
tage_gesamt = leasing_ende - leasing_start
strecke_pro_tag = gefahrene_strecke / tage_bisher
hochrechnung_gefahrene_strecke = strecke_pro_tag * tage_gesamt
hochrechnung_tachostand = tachostand_zu_leasingstart + hochrechnung_gefahrene_strecke
mehrstrecke = max(hochrechnung_gefahrene_strecke - vertragsstrecke, 0)
abrechenbare_mehrstrecke = mehrstrecke wenn mehrstrecke > freigrenze, sonst 0
nachzahlung = abrechenbare_mehrstrecke * preis_pro_mehr_strecke
reststrecke = vertragsstrecke + freigrenze - gefahrene_strecke
```

Die Sensoren aktualisieren sich, wenn sich die Tachostand-Entität ändert, und zusätzlich einmal täglich kurz nach Mitternacht.

## GitHub Repository-Beschreibung

```text
Home Assistant custom integration to track lease mileage, projected distance at lease end, excess distance and estimated excess distance fees per vehicle.
```
