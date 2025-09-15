from excel_designer import ModernExcelDesigner
from datetime import datetime

def create_demo_excel():
    """Create a demonstration Excel file to show the modern design"""

    # Demo data
    demo_data = [
        {
            'name': 'Restaurant Bella Vista',
            'phone': '+49 30 12345678',
            'website': 'https://bellavista-berlin.de',
            'address': 'Unter den Linden 10, 10117 Berlin',
            'rating': '4.5',
            'api_source': 'Google Places',
            'coordinates': '52.5170,13.3888'
        },
        {
            'name': 'Café Zentral',
            'phone': '+49 30 87654321',
            'website': '',
            'address': 'Alexanderplatz 5, 10178 Berlin',
            'rating': '4.2',
            'api_source': 'OpenStreetMap',
            'coordinates': '52.5219,13.4132'
        },
        {
            'name': 'Pizzeria Mario',
            'phone': '',
            'website': 'https://mario-pizza.com',
            'address': 'Friedrichstraße 20, 10117 Berlin',
            'rating': '3.8',
            'api_source': 'Yelp',
            'coordinates': '52.5065,13.3907'
        },
        {
            'name': 'Burger Palace',
            'phone': '+49 30 55555555',
            'website': 'https://burger-palace.de',
            'address': 'Potsdamer Platz 1, 10785 Berlin',
            'rating': '4.7',
            'api_source': 'Google Places',
            'coordinates': '52.5096,13.3760'
        },
        {
            'name': 'Sushi Sakura',
            'phone': '+49 30 99999999',
            'website': '',
            'address': 'Kurfürstendamm 100, 10711 Berlin',
            'rating': '4.0',
            'api_source': 'Foursquare',
            'coordinates': '52.5001,13.3251'
        },
        {
            'name': 'Thai Garden',
            'phone': '',
            'website': '',
            'address': 'Hackescher Markt 8, 10178 Berlin',
            'rating': '',
            'api_source': 'OpenStreetMap',
            'coordinates': '52.5225,13.4037'
        },
        {
            'name': 'Steakhouse Premium',
            'phone': '+49 30 77777777',
            'website': 'https://steakhouse-premium.de',
            'address': 'Gendarmenmarkt 3, 10117 Berlin',
            'rating': '4.9',
            'api_source': 'Google Places',
            'coordinates': '52.5136,13.3921'
        },
        {
            'name': 'Bäckerei Müller',
            'phone': '+49 30 44444444',
            'website': '',
            'address': 'Kastanienallee 15, 10435 Berlin',
            'rating': '4.3',
            'api_source': 'OpenStreetMap',
            'coordinates': '52.5338,13.4018'
        }
    ]

    search_info = {
        'query': 'Restaurant',
        'location': 'Berlin, Deutschland',
        'radius': 15,
        'max_results': '50'
    }

    # Create Excel file
    designer = ModernExcelDesigner()
    filename = 'DEMO_Modern_Business_Export.xlsx'
    designer.create_modern_excel(demo_data, filename, search_info)

    print(f"Demo Excel-Datei erstellt: {filename}")
    print("Enthaelt 3 Sheets:")
    print("   - Geschaeftsdaten (moderne Tabelle)")
    print("   - Zusammenfassung (Dashboard mit KPIs)")
    print("   - Analyse (detaillierte Empfehlungen)")
    print("Professionelles Design mit Farben und Formatierung")

if __name__ == "__main__":
    create_demo_excel()