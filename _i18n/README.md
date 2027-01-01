# Statische Sprachseiten

Im Stammverzeichnis mit Python 3.13 und Beautiful Soup 4 über `python -B -X utf8 _i18n/build.py` erzeugen. Das Skript benötigt keine Netzwerkverbindung. Mit `git diff --exit-code` nach dem Build auf Abweichungen prüfen.

Die acht Vorlagen unter `base` enthalten die ursprünglichen IDs, Inline-Stile und Interaktionen. Der Generator verwendet `original` als eindeutigen Textanker nach Vereinheitlichung von Leerraum. Die Schlüssel im Katalog bleiben bei Änderungen an Zieltexten stabil. Bei neuen Ausgangstexten den Anker und das Feld original zusammen ändern. Gleichlautende Anker teilen eine Übersetzung. page und tag benennen den ersten Fundort. src benennt die Ausgangssprache. Die vier Textfelder und status sind pro Schlüssel obligatorisch. sr wird als sr-Cyrl ausgeliefert. Die deutsche Datenschutzerklärung kommt direkt aus ihrer eigenen Vorlage. Dynamische Sondertexte stehen bei den Komponenten in build.py und knowledge.js.

Der Ordner enthält nur öffentliche Ausgangstexte und Werkzeuge. Für die lokale Vorschau das bereinigte Website-Verzeichnis der Übergabe verwenden. Bei einer späteren Freigabe den Ordner _i18n, src und lokale Arbeitsdateien von der Auslieferung ausschließen. Kein serverseitiger Build nötig.

Alle neuen Übersetzungen sind Entwürfe. Muttersprachliche und rechtliche Prüfung stehen aus.

Die vier HTML-Fragmente in noah-privacy liefern den App-Datenschutz getrennt von privacy.json. Die separate Datei noah-privacy/privacy.json liefert Version und SHA-256 der Originaltexte. Bei einem Austausch alle vier Fragmente und das Manifest gemeinsam prüfen. Die persönliche Freigabe bleibt separat. Die neutrale Adresse verwendet wie Noah Games den deutschen Inhalt und Canonical. Die Sitemap führt die Sprachseiten.
