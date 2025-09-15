import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import customtkinter as ctk
import pandas as pd
import requests
import json
import time
import threading
from datetime import datetime
import os
import re
from typing import List, Dict, Optional

# Modern theme setup
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class BusinessScraperAPI:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("🌐 Business Scraper API Pro")
        self.root.geometry("1300x900")
        self.root.minsize(1100, 700)

        self.scraped_data = []
        self.is_scraping = False
        self.current_progress = 0
        self.total_results = 0

        # API configurations
        self.api_configs = {
            'google_places': {'enabled': False, 'key': '', 'requests_made': 0, 'daily_limit': 1000},
            'yelp': {'enabled': False, 'key': '', 'requests_made': 0, 'daily_limit': 5000},
            'foursquare': {'enabled': False, 'key': '', 'requests_made': 0, 'daily_limit': 950},
            'overpass': {'enabled': True, 'requests_made': 0, 'daily_limit': 10000},  # OpenStreetMap
            'nominatim': {'enabled': True, 'requests_made': 0, 'daily_limit': 1000}   # Free geocoding
        }

        self.setup_modern_ui()
        self.load_api_keys()

    def setup_modern_ui(self):
        # Main container
        self.main_frame = ctk.CTkFrame(self.root, corner_radius=0, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Top navigation
        self.nav_frame = ctk.CTkFrame(self.main_frame, height=80, corner_radius=15)
        self.nav_frame.pack(fill="x", pady=(0, 10))
        self.nav_frame.pack_propagate(False)

        # Title with API status
        title_frame = ctk.CTkFrame(self.nav_frame, fg_color="transparent")
        title_frame.pack(side="left", padx=20, pady=15)

        ctk.CTkLabel(title_frame, text="🌐 Business Scraper API Pro",
                    font=ctk.CTkFont(size=24, weight="bold")).pack(anchor="w")

        self.api_status_label = ctk.CTkLabel(title_frame, text="📡 APIs: Loading...",
                                           font=ctk.CTkFont(size=12))
        self.api_status_label.pack(anchor="w")

        # Quick stats
        self.stats_frame = ctk.CTkFrame(self.nav_frame, fg_color="transparent")
        self.stats_frame.pack(side="right", padx=20, pady=15)

        # Content area
        content_container = ctk.CTkFrame(self.main_frame, corner_radius=15)
        content_container.pack(fill="both", expand=True)

        # Left sidebar for controls
        self.sidebar = ctk.CTkFrame(content_container, width=350, corner_radius=15)
        self.sidebar.pack(side="left", fill="y", padx=10, pady=10)
        self.sidebar.pack_propagate(False)

        # Right content area
        self.content_frame = ctk.CTkFrame(content_container, corner_radius=15)
        self.content_frame.pack(side="right", fill="both", expand=True, padx=(0, 10), pady=10)

        self.setup_sidebar()
        self.setup_content_area()
        self.update_api_status()

    def setup_sidebar(self):
        # Search Configuration
        search_frame = ctk.CTkFrame(self.sidebar, corner_radius=10)
        search_frame.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(search_frame, text="🔍 Suchkonfiguration",
                    font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(15, 10))

        # Business type
        ctk.CTkLabel(search_frame, text="Geschäftstyp:").pack(anchor="w", padx=15, pady=(5, 0))
        self.business_type = ctk.CTkEntry(search_frame, placeholder_text="Restaurant, Hotel, Zahnarzt...")
        self.business_type.pack(fill="x", padx=15, pady=5)
        self.business_type.insert(0, "Restaurant")

        # Location
        ctk.CTkLabel(search_frame, text="Standort:").pack(anchor="w", padx=15, pady=(10, 0))
        self.location = ctk.CTkEntry(search_frame, placeholder_text="Berlin, München, Hamburg...")
        self.location.pack(fill="x", padx=15, pady=5)
        self.location.insert(0, "Berlin, Deutschland")

        # Radius
        ctk.CTkLabel(search_frame, text="Radius (km):").pack(anchor="w", padx=15, pady=(10, 0))
        self.radius = ctk.CTkSlider(search_frame, from_=1, to=50, number_of_steps=49)
        self.radius.pack(fill="x", padx=15, pady=5)
        self.radius.set(10)
        self.radius_label = ctk.CTkLabel(search_frame, text="10 km")
        self.radius_label.pack(pady=(0, 5))
        self.radius.configure(command=self.update_radius_label)

        # Max results
        ctk.CTkLabel(search_frame, text="Max. Ergebnisse:").pack(anchor="w", padx=15, pady=(10, 0))
        self.max_results = ctk.CTkEntry(search_frame, placeholder_text="50")
        self.max_results.pack(fill="x", padx=15, pady=(5, 15))
        self.max_results.insert(0, "50")

        # API Selection
        api_frame = ctk.CTkFrame(self.sidebar, corner_radius=10)
        api_frame.pack(fill="x", padx=15, pady=(0, 15))

        ctk.CTkLabel(api_frame, text="🔑 API Quellen",
                    font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(15, 10))

        # API toggles
        self.api_toggles = {}
        api_info = [
            ("overpass", "🗺️ OpenStreetMap (Kostenlos)", True),
            ("nominatim", "📍 Nominatim Geocoding (Kostenlos)", True),
            ("google_places", "🔍 Google Places API", False),
            ("yelp", "🍽️ Yelp API", False),
            ("foursquare", "📍 Foursquare API", False)
        ]

        for api_key, label, default in api_info:
            toggle = ctk.CTkSwitch(api_frame, text=label, command=lambda k=api_key: self.toggle_api(k))
            toggle.pack(anchor="w", padx=15, pady=2)
            if default:
                toggle.select()
            self.api_toggles[api_key] = toggle

        # API Keys button
        self.api_keys_button = ctk.CTkButton(api_frame, text="🔑 API Keys konfigurieren",
                                           command=self.show_api_config)
        self.api_keys_button.pack(fill="x", padx=15, pady=(10, 15))

        # Control buttons
        control_frame = ctk.CTkFrame(self.sidebar, corner_radius=10)
        control_frame.pack(fill="x", padx=15, pady=(0, 15))

        self.start_button = ctk.CTkButton(control_frame, text="🚀 Suche starten",
                                         command=self.start_scraping, height=50,
                                         font=ctk.CTkFont(size=16, weight="bold"))
        self.start_button.pack(fill="x", padx=15, pady=15)

        self.stop_button = ctk.CTkButton(control_frame, text="⏹️ Stoppen",
                                        command=self.stop_scraping, height=40,
                                        fg_color="red", hover_color="darkred")
        self.stop_button.pack(fill="x", padx=15, pady=(0, 15))

        # Progress
        progress_frame = ctk.CTkFrame(self.sidebar, corner_radius=10)
        progress_frame.pack(fill="x", padx=15)

        ctk.CTkLabel(progress_frame, text="📊 Fortschritt",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(15, 5))

        self.progress_label = ctk.CTkLabel(progress_frame, text="Bereit für API-Suche")
        self.progress_label.pack(pady=5)

        self.progress_bar = ctk.CTkProgressBar(progress_frame)
        self.progress_bar.pack(fill="x", padx=15, pady=5)
        self.progress_bar.set(0)

        self.results_count_label = ctk.CTkLabel(progress_frame, text="Gefunden: 0")
        self.results_count_label.pack(pady=(0, 15))

    def setup_content_area(self):
        # Tab system
        self.tab_view = ctk.CTkTabview(self.content_frame, corner_radius=10)
        self.tab_view.pack(fill="both", expand=True, padx=10, pady=10)

        # Results tab
        self.results_tab = self.tab_view.add("📊 Ergebnisse")
        self.setup_results_tab()

        # API Status tab
        self.api_tab = self.tab_view.add("🔧 API Status")
        self.setup_api_tab()

        # Export tab
        self.export_tab = self.tab_view.add("💾 Export")
        self.setup_export_tab()

    def setup_results_tab(self):
        # Results table
        table_frame = ctk.CTkFrame(self.results_tab, corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Modern treeview styling
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Modern.Treeview",
                       background="#2b2b2b",
                       foreground="white",
                       fieldbackground="#2b2b2b",
                       borderwidth=0,
                       font=('Arial', 10))
        style.configure("Modern.Treeview.Heading",
                       background="#1f538d",
                       foreground="white",
                       borderwidth=1,
                       font=('Arial', 11, 'bold'))

        columns = ('Nr.', 'Name', 'Telefon', 'Website', 'Adresse', 'Bewertung', 'API-Quelle')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings',
                                style="Modern.Treeview", height=20)

        column_widths = [50, 200, 120, 80, 250, 80, 100]
        for i, (col, width) in enumerate(zip(columns, column_widths)):
            self.tree.heading(col, text=col, anchor="center")
            self.tree.column(col, width=width, anchor="center" if i in [0, 2, 5, 6] else "w")

        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")

        # Export button
        export_frame = ctk.CTkFrame(self.results_tab, corner_radius=10, height=60)
        export_frame.pack(fill="x", padx=10, pady=(0, 10))
        export_frame.pack_propagate(False)

        self.export_button = ctk.CTkButton(export_frame, text="📊 Nach Excel exportieren",
                                          command=self.export_to_excel, height=40,
                                          fg_color="green", hover_color="darkgreen")
        self.export_button.pack(side="right", padx=15, pady=10)

        self.clear_button = ctk.CTkButton(export_frame, text="🗑️ Ergebnisse löschen",
                                         command=self.clear_results, height=40,
                                         fg_color="orange", hover_color="darkorange")
        self.clear_button.pack(side="right", padx=15, pady=10)

    def setup_api_tab(self):
        api_status_frame = ctk.CTkScrollableFrame(self.api_tab)
        api_status_frame.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(api_status_frame, text="🔧 API Status & Limits",
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)

        self.api_status_text = ctk.CTkTextbox(api_status_frame, height=400)
        self.api_status_text.pack(fill="both", expand=True, pady=10)

        refresh_button = ctk.CTkButton(api_status_frame, text="🔄 Status aktualisieren",
                                      command=self.update_api_status)
        refresh_button.pack(pady=10)

    def setup_export_tab(self):
        export_frame = ctk.CTkFrame(self.export_tab)
        export_frame.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(export_frame, text="💾 Export Konfiguration",
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)

        # Export format
        format_frame = ctk.CTkFrame(export_frame)
        format_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(format_frame, text="Format:").pack(anchor="w", padx=15, pady=(15, 5))
        self.export_format = ctk.CTkOptionMenu(format_frame,
                                              values=["Excel (.xlsx)", "CSV (.csv)", "JSON (.json)"])
        self.export_format.pack(fill="x", padx=15, pady=(0, 15))

        # Export fields selection
        fields_frame = ctk.CTkFrame(export_frame)
        fields_frame.pack(fill="both", expand=True, padx=20, pady=10)

        ctk.CTkLabel(fields_frame, text="Zu exportierende Felder:",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(15, 10))

        self.export_fields = {}
        fields = [
            ("name", "Geschäftsname", True),
            ("phone", "Telefonnummer", True),
            ("website", "Website", True),
            ("address", "Adresse", True),
            ("rating", "Bewertung", True),
            ("api_source", "API-Quelle", False),
            ("coordinates", "GPS-Koordinaten", False),
            ("opening_hours", "Öffnungszeiten", False)
        ]

        for field_key, label, default in fields:
            checkbox = ctk.CTkCheckBox(fields_frame, text=label)
            checkbox.pack(anchor="w", padx=15, pady=2)
            if default:
                checkbox.select()
            self.export_fields[field_key] = checkbox

    def update_radius_label(self, value):
        self.radius_label.configure(text=f"{int(value)} km")

    def toggle_api(self, api_key):
        is_enabled = self.api_toggles[api_key].get()
        self.api_configs[api_key]['enabled'] = is_enabled
        self.update_api_status()

    def show_api_config(self):
        # API configuration window
        config_window = ctk.CTkToplevel(self.root)
        config_window.title("🔑 API Konfiguration")
        config_window.geometry("600x500")
        config_window.transient(self.root)

        # Scroll frame for API configs
        scroll_frame = ctk.CTkScrollableFrame(config_window)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)

        api_entries = {}

        api_info = {
            'google_places': {
                'name': '🔍 Google Places API',
                'description': 'Google Places API Key (kostenpflichtig)',
                'link': 'https://developers.google.com/places/web-service/get-api-key'
            },
            'yelp': {
                'name': '🍽️ Yelp Fusion API',
                'description': 'Yelp API Key (kostenlos mit Limits)',
                'link': 'https://www.yelp.com/developers/v3/manage_app'
            },
            'foursquare': {
                'name': '📍 Foursquare Places API',
                'description': 'Foursquare API Key (kostenlos mit Limits)',
                'link': 'https://developer.foursquare.com/'
            }
        }

        for api_key, info in api_info.items():
            frame = ctk.CTkFrame(scroll_frame)
            frame.pack(fill="x", pady=10)

            ctk.CTkLabel(frame, text=info['name'],
                        font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(15, 5))

            ctk.CTkLabel(frame, text=info['description']).pack(pady=5)

            entry = ctk.CTkEntry(frame, placeholder_text="API Key eingeben...", width=400)
            entry.pack(pady=5)
            entry.insert(0, self.api_configs[api_key]['key'])
            api_entries[api_key] = entry

            link_button = ctk.CTkButton(frame, text="🔗 API Key erhalten",
                                       command=lambda url=info['link']: os.system(f'start {url}'),
                                       height=30)
            link_button.pack(pady=(5, 15))

        # Save button
        def save_api_keys():
            for api_key, entry in api_entries.items():
                self.api_configs[api_key]['key'] = entry.get().strip()
            self.save_api_keys()
            self.update_api_status()
            config_window.destroy()
            messagebox.showinfo("✅ Erfolg", "API Keys gespeichert!")

        save_button = ctk.CTkButton(config_window, text="💾 Speichern",
                                   command=save_api_keys, height=40)
        save_button.pack(pady=20)

    def update_api_status(self):
        enabled_apis = [name for name, config in self.api_configs.items() if config['enabled']]
        status_text = f"📡 Aktive APIs: {len(enabled_apis)} ({', '.join(enabled_apis)})"
        self.api_status_label.configure(text=status_text)

        # Update detailed API status
        status_details = []
        status_details.append("🔧 API STATUS ÜBERSICHT")
        status_details.append("=" * 50)
        status_details.append(f"📅 Stand: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
        status_details.append("")

        for api_name, config in self.api_configs.items():
            status = "✅ AKTIV" if config['enabled'] else "❌ DEAKTIVIERT"
            has_key = "🔑 Key verfügbar" if config.get('key') else "⚠️ Key fehlt"
            usage = f"{config['requests_made']}/{config['daily_limit']}"

            status_details.append(f"📊 {api_name.upper()}")
            status_details.append(f"   Status: {status}")
            status_details.append(f"   API Key: {has_key}")
            status_details.append(f"   Nutzung heute: {usage}")
            status_details.append("")

        if hasattr(self, 'api_status_text'):
            self.api_status_text.delete("1.0", "end")
            self.api_status_text.insert("1.0", "\n".join(status_details))

    def start_scraping(self):
        if self.is_scraping:
            return

        if not self.business_type.get().strip():
            messagebox.showerror("Fehler", "Bitte geben Sie einen Geschäftstyp ein.")
            return

        if not any(config['enabled'] for config in self.api_configs.values()):
            messagebox.showerror("Fehler", "Bitte aktivieren Sie mindestens eine API.")
            return

        self.is_scraping = True
        self.start_button.configure(state="disabled")
        self.progress_bar.set(0)

        # Start scraping in separate thread
        thread = threading.Thread(target=self.scrape_with_apis)
        thread.daemon = True
        thread.start()

    def stop_scraping(self):
        self.is_scraping = False
        self.progress_label.configure(text="🛑 Suche gestoppt")
        self.start_button.configure(state="normal")

    def scrape_with_apis(self):
        try:
            self.progress_label.configure(text="🌍 Geodaten abrufen...")

            # Get coordinates for location
            coordinates = self.get_coordinates(self.location.get())
            if not coordinates:
                messagebox.showerror("Fehler", "Standort konnte nicht gefunden werden.")
                return

            lat, lng = coordinates
            radius = int(self.radius.get()) * 1000  # Convert to meters
            max_results = int(self.max_results.get())

            self.progress_label.configure(text="🔍 Geschäfte suchen...")

            all_businesses = []

            # Try each enabled API
            if self.api_configs['overpass']['enabled']:
                self.progress_label.configure(text="🗺️ OpenStreetMap durchsuchen...")
                osm_businesses = self.search_overpass(lat, lng, radius, self.business_type.get())
                all_businesses.extend(osm_businesses)
                self.progress_bar.set(0.2)

            if self.api_configs['google_places']['enabled'] and self.api_configs['google_places']['key']:
                self.progress_label.configure(text="🔍 Google Places durchsuchen...")
                google_businesses = self.search_google_places(lat, lng, radius, self.business_type.get())
                all_businesses.extend(google_businesses)
                self.progress_bar.set(0.4)

            if self.api_configs['yelp']['enabled'] and self.api_configs['yelp']['key']:
                self.progress_label.configure(text="🍽️ Yelp durchsuchen...")
                yelp_businesses = self.search_yelp(lat, lng, radius, self.business_type.get())
                all_businesses.extend(yelp_businesses)
                self.progress_bar.set(0.6)

            if self.api_configs['foursquare']['enabled'] and self.api_configs['foursquare']['key']:
                self.progress_label.configure(text="📍 Foursquare durchsuchen...")
                fs_businesses = self.search_foursquare(lat, lng, radius, self.business_type.get())
                all_businesses.extend(fs_businesses)
                self.progress_bar.set(0.8)

            # Remove duplicates and limit results
            unique_businesses = self.deduplicate_businesses(all_businesses)
            limited_businesses = unique_businesses[:max_results]

            # Update UI
            self.scraped_data = limited_businesses
            self.update_results_display()

            self.progress_bar.set(1.0)
            self.progress_label.configure(text=f"✅ Fertig! {len(limited_businesses)} Unternehmen gefunden")

        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Durchsuchen: {str(e)}")
        finally:
            self.is_scraping = False
            self.start_button.configure(state="normal")

    def get_coordinates(self, location: str) -> Optional[tuple]:
        """Get coordinates using Nominatim (free)"""
        try:
            url = "https://nominatim.openstreetmap.org/search"
            params = {
                'q': location,
                'format': 'json',
                'limit': 1,
                'addressdetails': 1
            }
            headers = {'User-Agent': 'BusinessScraperApp/1.0'}

            response = requests.get(url, params=params, headers=headers, timeout=10)
            data = response.json()

            if data:
                return float(data[0]['lat']), float(data[0]['lon'])
            return None
        except Exception as e:
            print(f"Geocoding error: {e}")
            return None

    def search_overpass(self, lat: float, lng: float, radius: int, business_type: str) -> List[Dict]:
        """Search OpenStreetMap using Overpass API"""
        businesses = []
        try:
            # Map business types to OSM amenities
            amenity_map = {
                'restaurant': ['restaurant', 'cafe', 'fast_food'],
                'hotel': ['hotel', 'motel', 'hostel'],
                'zahnarzt': ['dentist'],
                'arzt': ['doctors', 'clinic', 'hospital'],
                'bank': ['bank', 'atm'],
                'shop': ['shop'],
                'friseur': ['hairdresser']
            }

            amenities = amenity_map.get(business_type.lower(), ['restaurant'])

            for amenity in amenities:
                query = f"""
                [out:json][timeout:25];
                (
                  node["amenity"="{amenity}"](around:{radius},{lat},{lng});
                  way["amenity"="{amenity}"](around:{radius},{lat},{lng});
                  relation["amenity"="{amenity}"](around:{radius},{lat},{lng});
                );
                out body;
                """

                url = "https://overpass-api.de/api/interpreter"
                response = requests.post(url, data=query, timeout=30)
                data = response.json()

                for element in data.get('elements', []):
                    tags = element.get('tags', {})
                    name = tags.get('name', 'Unbekannt')

                    if name and name != 'Unbekannt':
                        business = {
                            'name': name,
                            'phone': tags.get('phone', ''),
                            'website': tags.get('website', ''),
                            'address': self.format_address(tags),
                            'rating': '',
                            'api_source': 'OpenStreetMap',
                            'coordinates': f"{element.get('lat', '')},{element.get('lon', '')}"
                        }
                        businesses.append(business)

                if len(businesses) >= 50:  # Limit per API
                    break

        except Exception as e:
            print(f"Overpass API error: {e}")

        return businesses

    def search_google_places(self, lat: float, lng: float, radius: int, business_type: str) -> List[Dict]:
        """Search using Google Places API"""
        businesses = []
        try:
            api_key = self.api_configs['google_places']['key']
            url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"

            params = {
                'location': f"{lat},{lng}",
                'radius': min(radius, 50000),  # Google max radius
                'keyword': business_type,
                'key': api_key
            }

            response = requests.get(url, params=params, timeout=15)
            data = response.json()

            for place in data.get('results', []):
                # Get detailed info
                details = self.get_place_details(place['place_id'], api_key)

                business = {
                    'name': place.get('name', ''),
                    'phone': details.get('formatted_phone_number', ''),
                    'website': details.get('website', ''),
                    'address': place.get('vicinity', ''),
                    'rating': str(place.get('rating', '')),
                    'api_source': 'Google Places',
                    'coordinates': f"{place['geometry']['location']['lat']},{place['geometry']['location']['lng']}"
                }
                businesses.append(business)

        except Exception as e:
            print(f"Google Places API error: {e}")

        return businesses

    def get_place_details(self, place_id: str, api_key: str) -> Dict:
        """Get detailed place information from Google Places"""
        try:
            url = "https://maps.googleapis.com/maps/api/place/details/json"
            params = {
                'place_id': place_id,
                'fields': 'formatted_phone_number,website,opening_hours',
                'key': api_key
            }

            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            return data.get('result', {})
        except:
            return {}

    def search_yelp(self, lat: float, lng: float, radius: int, business_type: str) -> List[Dict]:
        """Search using Yelp API"""
        businesses = []
        try:
            api_key = self.api_configs['yelp']['key']
            url = "https://api.yelp.com/v3/businesses/search"

            headers = {'Authorization': f'Bearer {api_key}'}
            params = {
                'latitude': lat,
                'longitude': lng,
                'radius': min(radius, 40000),  # Yelp max radius
                'term': business_type,
                'limit': 50
            }

            response = requests.get(url, headers=headers, params=params, timeout=15)
            data = response.json()

            for business in data.get('businesses', []):
                business_data = {
                    'name': business.get('name', ''),
                    'phone': business.get('phone', ''),
                    'website': business.get('url', ''),
                    'address': ', '.join([
                        business.get('location', {}).get('address1', ''),
                        business.get('location', {}).get('city', '')
                    ]).strip(', '),
                    'rating': str(business.get('rating', '')),
                    'api_source': 'Yelp',
                    'coordinates': f"{business.get('coordinates', {}).get('latitude', '')},{business.get('coordinates', {}).get('longitude', '')}"
                }
                businesses.append(business_data)

        except Exception as e:
            print(f"Yelp API error: {e}")

        return businesses

    def search_foursquare(self, lat: float, lng: float, radius: int, business_type: str) -> List[Dict]:
        """Search using Foursquare API"""
        businesses = []
        try:
            api_key = self.api_configs['foursquare']['key']
            url = "https://api.foursquare.com/v3/places/search"

            headers = {
                'Authorization': api_key,
                'Accept': 'application/json'
            }
            params = {
                'll': f"{lat},{lng}",
                'radius': min(radius, 100000),  # Foursquare max radius
                'query': business_type,
                'limit': 50
            }

            response = requests.get(url, headers=headers, params=params, timeout=15)
            data = response.json()

            for place in data.get('results', []):
                business = {
                    'name': place.get('name', ''),
                    'phone': '',  # Need separate API call
                    'website': '',  # Need separate API call
                    'address': place.get('location', {}).get('formatted_address', ''),
                    'rating': '',
                    'api_source': 'Foursquare',
                    'coordinates': f"{place.get('geocodes', {}).get('main', {}).get('latitude', '')},{place.get('geocodes', {}).get('main', {}).get('longitude', '')}"
                }
                businesses.append(business)

        except Exception as e:
            print(f"Foursquare API error: {e}")

        return businesses

    def format_address(self, tags: Dict) -> str:
        """Format OSM address from tags"""
        parts = []
        if 'addr:street' in tags and 'addr:housenumber' in tags:
            parts.append(f"{tags['addr:street']} {tags['addr:housenumber']}")
        elif 'addr:street' in tags:
            parts.append(tags['addr:street'])

        if 'addr:postcode' in tags and 'addr:city' in tags:
            parts.append(f"{tags['addr:postcode']} {tags['addr:city']}")
        elif 'addr:city' in tags:
            parts.append(tags['addr:city'])

        return ', '.join(parts) if parts else ''

    def deduplicate_businesses(self, businesses: List[Dict]) -> List[Dict]:
        """Remove duplicate businesses based on name and address"""
        seen = set()
        unique = []

        for business in businesses:
            key = (business['name'].lower(), business['address'].lower())
            if key not in seen and business['name']:
                seen.add(key)
                unique.append(business)

        return unique

    def update_results_display(self):
        """Update the results table"""
        # Clear existing results
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Add new results
        for i, business in enumerate(self.scraped_data, 1):
            website_status = "✅ Ja" if business['website'] else "❌ Nein"

            self.tree.insert('', 'end', values=(
                i,
                business['name'][:50] + "..." if len(business['name']) > 50 else business['name'],
                business['phone'] if business['phone'] else "Nicht verfügbar",
                website_status,
                business['address'][:40] + "..." if len(business['address']) > 40 else business['address'],
                business['rating'] if business['rating'] else "N/A",
                business['api_source']
            ))

        self.results_count_label.configure(text=f"Gefunden: {len(self.scraped_data)}")
        self.root.update()

    def clear_results(self):
        """Clear all results"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.scraped_data = []
        self.results_count_label.configure(text="Gefunden: 0")

    def export_to_excel(self):
        """Export results to modern Excel with professional design"""
        if not self.scraped_data:
            messagebox.showwarning("Warnung", "Keine Daten zum Exportieren vorhanden.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("CSV files", "*.csv"), ("JSON files", "*.json")],
            title="Datei speichern"
        )

        if file_path:
            try:
                if file_path.endswith('.xlsx'):
                    # Use modern Excel designer
                    from excel_designer import ModernExcelDesigner

                    designer = ModernExcelDesigner()
                    search_info = {
                        'query': self.business_type.get(),
                        'location': self.location.get(),
                        'radius': int(self.radius.get()),
                        'max_results': self.max_results.get()
                    }

                    designer.create_modern_excel(self.scraped_data, file_path, search_info)

                elif file_path.endswith('.csv'):
                    # Prepare export data for CSV
                    export_data = []
                    for i, business in enumerate(self.scraped_data, 1):
                        row = {'Nr.': i}

                        if self.export_fields['name'].get():
                            row['Geschäftsname'] = business['name']
                        if self.export_fields['phone'].get():
                            row['Telefonnummer'] = business['phone']
                        if self.export_fields['website'].get():
                            row['Website'] = business['website']
                        if self.export_fields['address'].get():
                            row['Adresse'] = business['address']
                        if self.export_fields['rating'].get():
                            row['Bewertung'] = business['rating']
                        if self.export_fields['api_source'].get():
                            row['API-Quelle'] = business['api_source']
                        if self.export_fields['coordinates'].get():
                            row['GPS-Koordinaten'] = business['coordinates']

                        row['Export-Datum'] = datetime.now().strftime('%d.%m.%Y %H:%M:%S')
                        export_data.append(row)

                    df = pd.DataFrame(export_data)
                    df.to_csv(file_path, index=False, encoding='utf-8-sig')

                elif file_path.endswith('.json'):
                    # Prepare export data for JSON
                    export_data = []
                    for i, business in enumerate(self.scraped_data, 1):
                        row = {
                            'nr': i,
                            'export_info': {
                                'datum': datetime.now().strftime('%d.%m.%Y %H:%M:%S'),
                                'suchbegriff': self.business_type.get(),
                                'standort': self.location.get(),
                                'radius_km': int(self.radius.get())
                            }
                        }

                        if self.export_fields['name'].get():
                            row['geschäftsname'] = business['name']
                        if self.export_fields['phone'].get():
                            row['telefonnummer'] = business['phone']
                        if self.export_fields['website'].get():
                            row['website'] = business['website']
                        if self.export_fields['address'].get():
                            row['adresse'] = business['address']
                        if self.export_fields['rating'].get():
                            row['bewertung'] = business['rating']
                        if self.export_fields['api_source'].get():
                            row['api_quelle'] = business['api_source']
                        if self.export_fields['coordinates'].get():
                            row['gps_koordinaten'] = business['coordinates']

                        export_data.append(row)

                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(export_data, f, ensure_ascii=False, indent=2)

                messagebox.showinfo("✅ Erfolg",
                    f"Moderne Excel-Datei erfolgreich erstellt!\n\n"
                    f"📊 Enthält: {len(self.scraped_data)} Unternehmen\n"
                    f"📈 3 Sheets: Daten, Dashboard, Analyse\n"
                    f"🎨 Professionelles Design mit Farben\n"
                    f"💡 Automatische Empfehlungen\n\n"
                    f"Datei: {file_path}")

            except Exception as e:
                messagebox.showerror("❌ Fehler",
                    f"Export fehlgeschlagen: {str(e)}\n\n"
                    f"Möglicherweise ist excel_designer.py nicht verfügbar.\n"
                    f"Versuchen Sie es mit CSV oder JSON Export.")

    def save_api_keys(self):
        """Save API keys to config file"""
        try:
            config_data = {
                'api_keys': {key: config['key'] for key, config in self.api_configs.items()},
                'last_updated': datetime.now().isoformat()
            }
            with open('api_config.json', 'w') as f:
                json.dump(config_data, f, indent=2)
        except Exception as e:
            print(f"Error saving API keys: {e}")

    def load_api_keys(self):
        """Load API keys from config file"""
        try:
            if os.path.exists('api_config.json'):
                with open('api_config.json', 'r') as f:
                    config_data = json.load(f)
                    api_keys = config_data.get('api_keys', {})
                    for key, value in api_keys.items():
                        if key in self.api_configs:
                            self.api_configs[key]['key'] = value
        except Exception as e:
            print(f"Error loading API keys: {e}")

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

    def on_closing(self):
        self.save_api_keys()
        self.root.destroy()


def main():
    try:
        app = BusinessScraperAPI()
        app.run()
    except Exception as e:
        print(f"Fehler beim Starten der Anwendung: {e}")
        messagebox.showerror("Fehler", f"Anwendung konnte nicht gestartet werden: {e}")


if __name__ == "__main__":
    main()