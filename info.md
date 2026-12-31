# Leasing Mileage

## Deutsch

Home-Assistant Custom Integration für Leasingfahrzeuge. Sie berechnet pro Fahrzeug die bisher gefahrene Strecke pro Tag, den prognostizierten Tachostand zum Leasingende, erwartete Mehrstrecke, geschätzte Nachzahlung, Reststrecke und Resttage.

Vertragsstrecke und Mehrkilometer-Freigrenze werden getrennt erfasst. Nach Überschreiten der Freigrenze wird die gesamte Mehrstrecke ab der Vertragsstrecke berechnet.

Die Einrichtung erfolgt über die Home-Assistant Oberfläche. Unterstützt werden `sensor` und `input_number` als Tachostand-Quelle. Zusätzlich können Einheitensystem (**km** oder **mi**) und Währung (**€**, **$**, **£**, **CHF**) ausgewählt werden.

## English

Home Assistant custom integration for lease vehicles. It calculates distance driven per day, projected odometer at lease end, expected excess distance, estimated excess fee, remaining distance and remaining lease days per vehicle.

Contracted distance and the free excess allowance are configured separately. Once the allowance is exceeded, all excess beyond the contract is charged.

Setup is done from the Home Assistant UI. The odometer source can be a `sensor` or an `input_number`. Unit system (**km** or **mi**) and currency (**€**, **$**, **£**, **CHF**) can be selected.
