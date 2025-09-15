# 🌐 Business Scraper API Pro - Vollständige Anleitung

## ✨ Überblick

**Business Scraper API Pro** nutzt **kostenlose und Premium APIs** anstatt Browser-Automatisierung. Das Tool kombiniert mehrere Datenquellen für maximale Abdeckung und Genauigkeit.

## 🔧 Verfügbare APIs

### 🆓 **Komplett kostenlose APIs** (Standardmäßig aktiviert)

#### 1. 🗺️ **OpenStreetMap (Overpass API)**
- **Kosten**: 100% kostenlos
- **Limit**: 10.000 Anfragen/Tag
- **Daten**: Geschäftsname, Telefon, Website, Adresse
- **Vorteil**: Keine Registrierung erforderlich

#### 2. 📍 **Nominatim Geocoding**
- **Kosten**: 100% kostenlos
- **Limit**: 1.000 Anfragen/Tag
- **Funktion**: Umwandlung von Adressen in GPS-Koordinaten
- **Vorteil**: Keine API-Keys erforderlich

### 💳 **Premium APIs** (Optional, bessere Datenqualität)

#### 3. 🔍 **Google Places API**
- **Kosten**: $17 pro 1.000 Anfragen
- **Limit**: 1.000 kostenlose Anfragen/Monat
- **Daten**: Sehr hochwertig, Öffnungszeiten, Bewertungen
- **Anmeldung**: [Google Cloud Console](https://console.cloud.google.com/)

#### 4. 🍽️ **Yelp Fusion API**
- **Kosten**: 5.000 Anfragen/Tag kostenlos
- **Limit**: Dann kostenpflichtig
- **Daten**: Bewertungen, Fotos, detaillierte Infos
- **Anmeldung**: [Yelp Developers](https://www.yelp.com/developers)

#### 5. 📍 **Foursquare Places API**
- **Kosten**: 950 Anfragen/Tag kostenlos
- **Limit**: Dann kostenpflichtig
- **Daten**: Check-ins, Kategorien, Tipps
- **Anmeldung**: [Foursquare Developers](https://developer.foursquare.com/)

## 🚀 Schnellstart (100% kostenlos)

1. **Tool starten:**
   ```bash
   pip install -r requirements.txt
   python business_scraper_api.py
   ```

2. **Sofort loslegen:**
   - OpenStreetMap und Nominatim sind bereits aktiviert
   - Keine API-Keys erforderlich
   - Einfach Suchbegriff und Ort eingeben
   - "Suche starten" klicken

## ⚙️ API-Keys einrichten (für Premium-Features)

### 🔍 Google Places API einrichten

1. **Google Cloud Console öffnen:**
   - Zu [console.cloud.google.com](https://console.cloud.google.com/) gehen
   - Neues Projekt erstellen

2. **Places API aktivieren:**
   - "APIs & Services" → "Library"
   - "Places API" suchen und aktivieren
   - "Maps JavaScript API" ebenfalls aktivieren

3. **API-Key erstellen:**
   - "APIs & Services" → "Credentials"
   - "Create Credentials" → "API Key"
   - Key kopieren

4. **Im Tool konfigurieren:**
   - "🔑 API Keys konfigurieren" klicken
   - Google Places API Key eingeben
   - Speichern

### 🍽️ Yelp API einrichten

1. **Yelp Developer Account:**
   - Zu [yelp.com/developers](https://www.yelp.com/developers) gehen
   - Account erstellen (kostenlos)

2. **App erstellen:**
   - "Create New App" klicken
   - App-Details ausfüllen
   - API Key wird generiert

3. **Im Tool konfigurieren:**
   - API Key in Yelp-Feld eingeben

### 📍 Foursquare API einrichten

1. **Foursquare Developer:**
   - Zu [developer.foursquare.com](https://developer.foursquare.com/) gehen
   - Account erstellen

2. **App erstellen:**
   - Neue App registrieren
   - API Key erhalten

3. **Im Tool konfigurieren:**
   - API Key eingeben

## 🎯 Bedienungsanleitung

### 🔍 **Tab 1: Suchkonfiguration**

#### **Sucheinstellungen:**
- **Geschäftstyp**: z.B. "Restaurant", "Zahnarzt", "Friseur"
- **Standort**: Stadt oder Adresse (z.B. "Berlin", "München Innenstadt")
- **Radius**: 1-50 km Suchradius
- **Max. Ergebnisse**: Anzahl gewünschter Ergebnisse

#### **API-Auswahl:**
- **OpenStreetMap**: Immer aktiviert (kostenlos)
- **Nominatim**: Für Geocoding (kostenlos)
- **Google Places**: Nur mit API Key
- **Yelp**: Nur mit API Key
- **Foursquare**: Nur mit API Key

### 📊 **Tab 2: Ergebnisse**

**Live-Tabelle** mit folgenden Spalten:
- **Nr.**: Laufende Nummer
- **Name**: Geschäftsname
- **Telefon**: Telefonnummer
- **Website**: Website-Status (✅/❌)
- **Adresse**: Vollständige Adresse
- **Bewertung**: Sterne-Bewertung
- **API-Quelle**: Datenherkunft

**Funktionen:**
- 🗑️ Ergebnisse löschen
- 📊 Excel Export

### 🔧 **Tab 3: API Status**

**Übersicht über:**
- Aktive APIs
- API-Key Status
- Tägliche Nutzungslimits
- Request-Zähler

### 💾 **Tab 4: Export**

**Export-Optionen:**
- **Excel** (.xlsx) - Empfohlen
- **CSV** (.csv) - Für weitere Bearbeitung
- **JSON** (.json) - Für Entwickler

**Konfigurierbare Felder:**
- ✅ Geschäftsname
- ✅ Telefonnummer
- ✅ Website
- ✅ Adresse
- ✅ Bewertung
- 🔧 API-Quelle
- 📍 GPS-Koordinaten
- ⏰ Öffnungszeiten

## 🎯 Datenqualität nach API

| API | Namen | Telefon | Website | Adresse | Bewertung |
|-----|-------|---------|---------|---------|-----------|
| **OpenStreetMap** | 90% | 60% | 70% | 85% | ❌ |
| **Google Places** | 95% | 85% | 80% | 95% | 98% |
| **Yelp** | 95% | 70% | 90% | 90% | 95% |
| **Foursquare** | 90% | 50% | 60% | 85% | ❌ |

## 💡 Tipps für beste Ergebnisse

### 🎯 **Suchoptimierung:**
1. **Spezifische Begriffe**: "Pizza Restaurant" statt nur "Restaurant"
2. **Lokale Variationen**: "Zahnarzt", "Dental", "Dentist" testen
3. **Kleinere Radien**: 5-15km für städtische Gebiete
4. **Multiple APIs**: Kombinieren für vollständige Abdeckung

### ⚡ **Performance-Tipps:**
1. **Batch-Größe**: 20-50 Ergebnisse pro Suche
2. **API-Rotation**: Verschiedene APIs für verschiedene Branchen
3. **Cache nutzen**: Gleiche Suchen vermeiden
4. **Limits beachten**: Kostenlose Limits nicht überschreiten

### 🔧 **Fehlerbehandlung:**
- **Timeout-Fehler**: Internetverbindung prüfen
- **API-Fehler**: API Keys überprüfen
- **Keine Ergebnisse**: Suchradius vergrößern

## 📈 Kostenvergleich

### 💰 **Komplett kostenlos (empfohlen für den Start):**
- OpenStreetMap: ∞ kostenlos
- Nominatim: ∞ kostenlos
- **Gesamt**: 0€/Monat

### 💳 **Mit Premium APIs:**
- Google Places: ~17€/1000 Suchanfragen
- Yelp: 5000/Tag kostenlos, dann kostenpflichtig
- Foursquare: 950/Tag kostenlos
- **Gesamt für Hobby**: ~10-30€/Monat

### 🏢 **Für Unternehmen:**
- Alle APIs unbegrenzt
- **Gesamt**: 100-500€/Monat

## 🛠️ Fehlerbehebung

### ❌ **"Standort nicht gefunden"**
```
Lösung:
- Vollständigen Ortsnamen verwenden
- "Deutschland" hinzufügen
- GPS-Koordinaten direkt eingeben
```

### ❌ **"API Key ungültig"**
```
Lösung:
- API Key nochmals kopieren/einfügen
- Leerzeichen am Anfang/Ende entfernen
- API in der Console aktiviert?
```

### ❌ **"Keine Ergebnisse"**
```
Lösung:
- Suchradius vergrößern
- Andere Suchbegriffe verwenden
- Andere APIs aktivieren
```

### ❌ **"Zu viele Anfragen"**
```
Lösung:
- 24h warten (kostenlose Limits)
- Premium-Plan upgraden
- Andere APIs verwenden
```

## 🔄 Updates & Features

### ✅ **Aktuell verfügbar:**
- 5 verschiedene APIs
- Automatische Duplikat-Erkennung
- Export in 3 Formaten
- Moderne UI mit Dark Theme
- API-Limit Tracking

### 🚧 **Geplante Features:**
- WhatsApp/Telegram Export
- Automatische Kategorie-Erkennung
- Business-Stunden Extraktion
- Foto-Download
- CRM-Integration

## 📞 Support

**Bei Problemen:**
1. API Status-Tab prüfen
2. Internetverbindung testen
3. API Keys validieren
4. Kleinere Batch-Größen versuchen

**Für technischen Support:**
- Konsolen-Log überprüfen
- API-Limits kontrollieren
- Alternative APIs testen