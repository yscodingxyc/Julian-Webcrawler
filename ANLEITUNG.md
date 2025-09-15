# Google Maps Business Scraper - Anleitung

## Installation

1. **Python installieren** (falls noch nicht vorhanden):
   - Laden Sie Python 3.8+ von https://python.org herunter
   - Installieren Sie Python mit "Add to PATH" Option

2. **Chrome Browser installieren** (falls noch nicht vorhanden):
   - Laden Sie Google Chrome herunter und installieren Sie ihn

3. **ChromeDriver installieren**:
   - Gehen Sie zu https://chromedriver.chromium.org/
   - Laden Sie die Version herunter, die zu Ihrer Chrome-Version passt
   - Entpacken Sie chromedriver.exe in einen Ordner, der in Ihrem PATH ist

4. **Abhängigkeiten installieren**:
   ```
   pip install -r requirements.txt
   ```

## Verwendung

1. **Programm starten**:
   ```
   python google_maps_scraper.py
   ```

2. **Sucheinstellungen**:
   - **Suchbegriff**: z.B. "Restaurant", "Friseur", "Zahnarzt"
   - **Ort**: z.B. "Berlin, Deutschland", "München"
   - **Anzahl Ergebnisse**: Wie viele Unternehmen gefunden werden sollen

3. **Scraping starten**:
   - Klicken Sie auf "Scraping starten"
   - Das Programm öffnet automatisch Chrome und beginnt die Suche
   - Der Fortschritt wird angezeigt

4. **Ergebnisse exportieren**:
   - Nach dem Scraping klicken Sie auf "Nach Excel exportieren"
   - Wählen Sie den Speicherort für die Excel-Datei

## Exportierte Daten

Die Excel-Datei enthält folgende Spalten:
- **Geschäftsname**: Name des Unternehmens
- **Telefonnummer**: Telefonnummer (falls verfügbar)
- **Website vorhanden**: Ja/Nein
- **Website URL**: Vollständige Website-Adresse
- **Adresse**: Vollständige Geschäftsadresse
- **Bewertung**: Google Maps Bewertung
- **Geschäftsführer**: (Wird derzeit nicht automatisch extrahiert)

## Wichtige Hinweise

- Das Programm verwendet Selenium WebDriver, um Google Maps zu automatisieren
- Respektieren Sie die Nutzungsbedingungen von Google
- Verwenden Sie das Tool verantwortungsvoll und nicht für Spam
- Bei großen Datenmengen können Pausen zwischen Anfragen auftreten
- Das Programm funktioniert am besten mit einer stabilen Internetverbindung

## Fehlerbehebung

**Chrome startet nicht**:
- Überprüfen Sie, ob ChromeDriver installiert und im PATH ist
- Stellen Sie sicher, dass Chrome Browser installiert ist

**Keine Daten gefunden**:
- Versuchen Sie spezifischere Suchbegriffe
- Überprüfen Sie Ihre Internetverbindung
- Reduzieren Sie die Anzahl der gewünschten Ergebnisse

**Programm friert ein**:
- Klicken Sie auf "Stoppen" und starten Sie erneut
- Reduzieren Sie die Anzahl der Ergebnisse