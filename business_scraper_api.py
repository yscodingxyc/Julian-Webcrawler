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
import webbrowser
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
        self.current_hovered_item = None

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

        # Business type with suggestions
        ctk.CTkLabel(search_frame, text="Geschäftstyp:").pack(anchor="w", padx=15, pady=(5, 0))
        
        # Create a frame for the business type input and suggestions
        business_type_frame = ctk.CTkFrame(search_frame, fg_color="transparent")
        business_type_frame.pack(fill="x", padx=15, pady=5)
        
        self.business_type = ctk.CTkEntry(business_type_frame, placeholder_text="z.B. fußpflege, kfz, restaurant...")
        self.business_type.pack(fill="x", pady=(0, 5))
        self.business_type.insert(0, "fußpflege")
        
        # Add suggestions dropdown
        self.business_suggestions = ctk.CTkOptionMenu(
            business_type_frame,
            values=self.get_common_business_types(),
            command=self.on_suggestion_selected
        )
        self.business_suggestions.pack(fill="x")
        self.business_suggestions.set("💡 Häufige Suchbegriffe...")

        # Location
        ctk.CTkLabel(search_frame, text="Standort:").pack(anchor="w", padx=15, pady=(10, 0))
        self.location = ctk.CTkEntry(search_frame, placeholder_text="Amstetten, Berlin, München...")
        self.location.pack(fill="x", padx=15, pady=5)
        self.location.insert(0, "Amstetten")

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
        self.max_results = ctk.CTkEntry(search_frame, placeholder_text="100")
        self.max_results.pack(fill="x", padx=15, pady=(5, 15))
        self.max_results.insert(0, "100")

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

        # Bind events for interaction
        self.tree.bind("<Button-3>", self.on_right_click)  # Right-click
        self.tree.bind("<Control-Button-1>", self.on_ctrl_click)  # Ctrl+Click
        self.tree.bind("<Button-1>", self.on_left_click)  # Regular click
        self.tree.bind("<Motion>", self.on_mouse_motion)  # Track mouse movement
        
        self.tree.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")

        # Filter and control frame
        filter_frame = ctk.CTkFrame(self.results_tab, corner_radius=10, height=60)
        filter_frame.pack(fill="x", padx=10, pady=(0, 10))
        filter_frame.pack_propagate(False)

        # Filter checkbox
        self.filter_no_website = ctk.CTkCheckBox(filter_frame, text="Nur Unternehmen ohne Website anzeigen",
                                                 command=self.apply_filter)
        self.filter_no_website.pack(side="left", padx=15, pady=15)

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

    def get_common_business_types(self) -> List[str]:
        """Get list of common business types for suggestions dropdown"""
        return [
            "💡 Häufige Suchbegriffe...",
            "🦶 fußpflege",
            "🦶 podologie",
            "✂️ friseur",
            "💄 kosmetik",
            "🚗 kfz",
            "🔧 autowerkstatt",
            "🏪 autohaus",
            "⛽ tankstelle",
            "🍽️ restaurant",
            "🏨 hotel",
            "🥖 bäckerei",
            "🥩 metzgerei",
            "👨‍⚕️ arzt",
            "🦷 zahnarzt",
            "💊 apotheke",
            "⚖️ anwalt",
            "📊 steuerberater",
            "🏠 immobilien",
            "🛒 supermarkt",
            "🌸 blumen",
            "📚 buchhandlung"
        ]

    def on_suggestion_selected(self, selected_value: str):
        """Handle selection from business type suggestions dropdown"""
        if selected_value and not selected_value.startswith("💡"):
            # Extract the business type (remove emoji and spaces)
            business_type = selected_value.split(" ", 1)[1] if " " in selected_value else selected_value
            self.business_type.delete(0, "end")
            self.business_type.insert(0, business_type)
            # Reset dropdown to default
            self.business_suggestions.set("💡 Häufige Suchbegriffe...")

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
                self.progress_label.configure(text="❌ Standort nicht gefunden")
                messagebox.showerror("Fehler",
                    f"Standort '{self.location.get()}' konnte nicht gefunden werden.\n\n"
                    f"Versuchen Sie:\n"
                    f"• Vollständige Ortsnamen (z.B. 'Berlin, Deutschland')\n"
                    f"• Postleitzahl + Ort (z.B. '10115 Berlin')\n"
                    f"• Bekannte Städte oder Gemeinden")
                return

            lat, lng = coordinates
            radius = int(self.radius.get()) * 1000  # Convert to meters
            max_results = int(self.max_results.get())
            business_type = self.business_type.get().strip()

            self.progress_label.configure(text="🔍 Geschäfte suchen...")

            all_businesses = []
            api_results = {}

            # Try each enabled API
            if self.api_configs['overpass']['enabled']:
                self.progress_label.configure(text="🗺️ OpenStreetMap durchsuchen...")
                osm_businesses = self.search_overpass(lat, lng, radius, business_type)
                all_businesses.extend(osm_businesses)
                api_results['OpenStreetMap'] = len(osm_businesses)
                self.progress_bar.set(0.2)

            if self.api_configs['google_places']['enabled'] and self.api_configs['google_places']['key']:
                self.progress_label.configure(text="🔍 Google Places durchsuchen...")
                google_businesses = self.search_google_places(lat, lng, radius, business_type)
                all_businesses.extend(google_businesses)
                api_results['Google Places'] = len(google_businesses)
                self.progress_bar.set(0.4)

            if self.api_configs['yelp']['enabled'] and self.api_configs['yelp']['key']:
                self.progress_label.configure(text="🍽️ Yelp durchsuchen...")
                yelp_businesses = self.search_yelp(lat, lng, radius, business_type)
                all_businesses.extend(yelp_businesses)
                api_results['Yelp'] = len(yelp_businesses)
                self.progress_bar.set(0.6)

            if self.api_configs['foursquare']['enabled'] and self.api_configs['foursquare']['key']:
                self.progress_label.configure(text="📍 Foursquare durchsuchen...")
                fs_businesses = self.search_foursquare(lat, lng, radius, business_type)
                all_businesses.extend(fs_businesses)
                api_results['Foursquare'] = len(fs_businesses)
                self.progress_bar.set(0.8)

            # Remove duplicates and limit results
            unique_businesses = self.deduplicate_businesses(all_businesses)
            limited_businesses = unique_businesses[:max_results]

            # Update UI
            self.scraped_data = limited_businesses
            self.update_results_display()

            self.progress_bar.set(1.0)
            
            # Provide detailed feedback
            if not limited_businesses:
                self.progress_label.configure(text="❌ Keine passenden Ergebnisse gefunden")
                self.show_no_results_feedback(business_type, api_results)
            else:
                self.progress_label.configure(text=f"✅ Fertig! {len(limited_businesses)} Unternehmen gefunden")
                
                # Show API breakdown if multiple APIs were used
                if len([api for api, count in api_results.items() if count > 0]) > 1:
                    api_breakdown = ", ".join([f"{api}: {count}" for api, count in api_results.items() if count > 0])
                    print(f"API Ergebnisse: {api_breakdown}")

        except Exception as e:
            self.progress_label.configure(text="❌ Fehler beim Durchsuchen")
            error_msg = str(e)
            if "timeout" in error_msg.lower():
                messagebox.showerror("Timeout Fehler",
                    f"Die Suche hat zu lange gedauert.\n\n"
                    f"Versuchen Sie:\n"
                    f"• Kleineren Suchradius wählen\n"
                    f"• Spezifischere Suchbegriffe verwenden\n"
                    f"• Später erneut versuchen")
            elif "connection" in error_msg.lower():
                messagebox.showerror("Verbindungsfehler",
                    f"Keine Internetverbindung oder API nicht erreichbar.\n\n"
                    f"Überprüfen Sie:\n"
                    f"• Internetverbindung\n"
                    f"• Firewall-Einstellungen\n"
                    f"• API-Verfügbarkeit")
            else:
                messagebox.showerror("Fehler", f"Unerwarteter Fehler beim Durchsuchen:\n{error_msg}")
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

    def show_no_results_feedback(self, business_type: str, api_results: dict):
        """Show helpful feedback when no results are found"""
        suggestions = self.get_search_suggestions(business_type)
        
        # Create detailed feedback message
        feedback_parts = [
            f"Für '{business_type}' wurden keine Ergebnisse gefunden.",
            "",
            "📊 API Ergebnisse:"
        ]
        
        for api, count in api_results.items():
            feedback_parts.append(f"  • {api}: {count} Ergebnisse")
        
        feedback_parts.extend([
            "",
            "💡 Verbesserungsvorschläge:",
            "  • Größeren Suchradius wählen",
            "  • Allgemeinere Begriffe verwenden",
            "  • Alternative Schreibweisen probieren"
        ])
        
        if suggestions:
            feedback_parts.extend([
                "",
                "🔍 Ähnliche Suchbegriffe:",
                f"  • {', '.join(suggestions[:5])}"
            ])
        
        messagebox.showinfo("Keine Ergebnisse", "\n".join(feedback_parts))

    def get_search_suggestions(self, business_type: str) -> List[str]:
        """Generate search suggestions for similar business types"""
        business_lower = business_type.lower().strip()
        
        # Common suggestion mappings
        suggestion_map = {
            'fußpflege': ['podologie', 'nagelstudio', 'kosmetik', 'wellness'],
            'podologie': ['fußpflege', 'nagelstudio', 'physiotherapie'],
            'friseur': ['kosmetik', 'nagelstudio', 'wellness', 'barbier'],
            'kfz': ['autowerkstatt', 'autohaus', 'tankstelle', 'reifenservice'],
            'autowerkstatt': ['kfz', 'autohaus', 'reifenservice'],
            'restaurant': ['cafe', 'imbiss', 'gaststätte', 'bistro'],
            'hotel': ['pension', 'gasthof', 'unterkunft'],
            'arzt': ['zahnarzt', 'apotheke', 'physiotherapie', 'klinik'],
            'zahnarzt': ['arzt', 'apotheke', 'klinik'],
            'supermarkt': ['lebensmittel', 'markt', 'bäckerei'],
            'anwalt': ['steuerberater', 'notar', 'kanzlei'],
            'immobilien': ['makler', 'hausverwaltung', 'bauunternehmen']
        }
        
        # Direct suggestions
        if business_lower in suggestion_map:
            return suggestion_map[business_lower]
        
        # Partial match suggestions
        suggestions = []
        for key, values in suggestion_map.items():
            if key in business_lower or business_lower in key:
                suggestions.extend(values)
                break
        
        # Category-based suggestions
        if not suggestions:
            if any(term in business_lower for term in ['auto', 'fahrzeug', 'motor']):
                suggestions = ['kfz', 'autowerkstatt', 'autohaus', 'tankstelle']
            elif any(term in business_lower for term in ['beauty', 'schönheit', 'wellness']):
                suggestions = ['friseur', 'kosmetik', 'massage', 'nagelstudio']
            elif any(term in business_lower for term in ['essen', 'food', 'gastronomie']):
                suggestions = ['restaurant', 'cafe', 'imbiss', 'bäckerei']
            elif any(term in business_lower for term in ['gesundheit', 'medizin', 'health']):
                suggestions = ['arzt', 'zahnarzt', 'apotheke', 'physiotherapie']
        
        return suggestions[:5]  # Limit to 5 suggestions

    def get_search_keywords(self, business_type: str) -> List[str]:
        """Generate search keywords and synonyms for better matching"""
        keyword_map = {
            'fußpflege': ['fußpflege', 'podologie', 'fußpfleger', 'nagelstudio', 'pediküre', 'foot care'],
            'podologie': ['podologie', 'fußpflege', 'podologe', 'foot care'],
            'friseur': ['friseur', 'hairdresser', 'salon', 'barbier', 'coiffeur', 'hair'],
            'kosmetik': ['kosmetik', 'beauty', 'schönheit', 'kosmetikstudio', 'wellness'],
            'massage': ['massage', 'spa', 'wellness', 'entspannung', 'physiotherapie'],
            'physiotherapie': ['physiotherapie', 'physio', 'krankengymnastik', 'therapy'],
            'arzt': ['arzt', 'doctor', 'medizin', 'praxis', 'klinik'],
            'zahnarzt': ['zahnarzt', 'dentist', 'dental', 'zahnmedizin'],
            'apotheke': ['apotheke', 'pharmacy', 'medikamente', 'arzneimittel'],
            'kfz': ['kfz', 'auto', 'fahrzeug', 'werkstatt', 'garage', 'reparatur', 'service'],
            'autowerkstatt': ['autowerkstatt', 'werkstatt', 'garage', 'auto', 'kfz', 'reparatur'],
            'autohaus': ['autohaus', 'autohändler', 'car dealer', 'fahrzeughandel'],
            'tankstelle': ['tankstelle', 'fuel', 'benzin', 'diesel', 'gas station'],
            'reifenservice': ['reifen', 'tire', 'reifenservice', 'reifenhändler'],
            'restaurant': ['restaurant', 'gaststätte', 'lokal', 'imbiss', 'bistro'],
            'hotel': ['hotel', 'pension', 'gasthof', 'unterkunft', 'übernachtung'],
            'bäckerei': ['bäckerei', 'bakery', 'brot', 'backwaren'],
            'metzgerei': ['metzgerei', 'fleischerei', 'butcher', 'fleisch'],
            'anwalt': ['anwalt', 'rechtsanwalt', 'lawyer', 'kanzlei', 'recht'],
            'steuerberater': ['steuerberater', 'steuerbüro', 'tax', 'steuer'],
            'versicherung': ['versicherung', 'insurance', 'makler'],
            'bank': ['bank', 'sparkasse', 'volksbank', 'geldautomat'],
            'immobilien': ['immobilien', 'real estate', 'makler', 'hausverwaltung'],
            'supermarkt': ['supermarkt', 'markt', 'lebensmittel', 'grocery'],
            'blumen': ['blumen', 'florist', 'blumenladen', 'gärtnerei'],
            'buchhandlung': ['buchhandlung', 'books', 'bücher', 'bookstore']
        }
        
        # Return exact matches or similar terms
        business_lower = business_type.lower().strip()
        
        # Direct match
        if business_lower in keyword_map:
            return keyword_map[business_lower]
        
        # Partial match
        for key, keywords in keyword_map.items():
            if key in business_lower or business_lower in key:
                return keywords
        
        # Return original term if no match found
        return [business_lower]

    def get_relevant_amenities(self, business_type: str) -> List[str]:
        """Get relevant OSM amenities for business type"""
        amenity_map = {
            # Health & Beauty Services
            'fußpflege': ['healthcare', 'beauty'],
            'podologie': ['healthcare', 'beauty'],
            'friseur': ['hairdresser'],
            'kosmetik': ['beauty'],
            'massage': ['spa', 'healthcare'],
            'physiotherapie': ['healthcare'],
            'arzt': ['doctors', 'clinic', 'hospital'],
            'zahnarzt': ['dentist'],
            'apotheke': ['pharmacy'],
            
            # Automotive
            'kfz': ['car_repair', 'garage', 'fuel'],
            'autowerkstatt': ['car_repair', 'garage'],
            'autohaus': ['car_dealer'],
            'tankstelle': ['fuel'],
            'reifenservice': ['car_repair'],
            
            # Food & Hospitality
            'restaurant': ['restaurant', 'cafe', 'fast_food'],
            'hotel': ['hotel', 'motel', 'hostel'],
            'bäckerei': ['bakery'],
            'metzgerei': ['butcher'],
            
            # Professional Services
            'anwalt': ['lawyers'],
            'steuerberater': ['accountant'],
            'versicherung': ['insurance'],
            'bank': ['bank', 'atm'],
            'immobilien': ['estate_agent'],
            
            # Retail
            'supermarkt': ['supermarket'],
            'blumen': ['florist'],
            'buchhandlung': ['books']
        }
        
        business_lower = business_type.lower().strip()
        
        # Direct match
        if business_lower in amenity_map:
            return amenity_map[business_lower]
        
        # Partial match
        for key, amenities in amenity_map.items():
            if key in business_lower or business_lower in key:
                return amenities
        
        # Fallback - try to infer from keywords
        keywords = self.get_search_keywords(business_type)
        for keyword in keywords:
            if keyword in amenity_map:
                return amenity_map[keyword]
        
        # Default fallback based on common categories
        if any(term in business_lower for term in ['auto', 'kfz', 'fahrzeug', 'werkstatt']):
            return ['car_repair', 'garage']
        elif any(term in business_lower for term in ['arzt', 'medizin', 'gesundheit']):
            return ['healthcare', 'clinic']
        elif any(term in business_lower for term in ['essen', 'restaurant', 'gastronomie']):
            return ['restaurant', 'cafe']
        
        # Last resort - return empty list to trigger shop-based search
        return []

    def get_relevant_shops(self, business_type: str) -> List[str]:
        """Get relevant OSM shop types for business type"""
        shop_map = {
            'fußpflege': ['beauty', 'massage'],
            'kosmetik': ['beauty', 'cosmetics'],
            'friseur': ['hairdresser'],
            'kfz': ['car', 'car_repair', 'car_parts'],
            'autowerkstatt': ['car_repair', 'car_parts'],
            'autohaus': ['car'],
            'reifenservice': ['car_repair', 'tyres'],
            'bäckerei': ['bakery'],
            'metzgerei': ['butcher'],
            'supermarkt': ['supermarket', 'convenience'],
            'apotheke': ['chemist'],
            'blumen': ['florist'],
            'buchhandlung': ['books'],
            'immobilien': ['estate_agent']
        }
        
        business_lower = business_type.lower().strip()
        
        # Direct match
        if business_lower in shop_map:
            return shop_map[business_lower]
        
        # Partial match
        for key, shops in shop_map.items():
            if key in business_lower or business_lower in key:
                return shops
        
        return []

    def search_overpass(self, lat: float, lng: float, radius: int, business_type: str) -> List[Dict]:
        """Improved OpenStreetMap search with better accuracy"""
        businesses = []
        search_keywords = self.get_search_keywords(business_type)
        
        try:
            # Try amenity-based search first
            amenities = self.get_relevant_amenities(business_type)
            for amenity in amenities:
                query = f"""
                [out:json][timeout:15];
                (
                  node["amenity"="{amenity}"](around:{radius},{lat},{lng});
                  way["amenity"="{amenity}"](around:{radius},{lat},{lng});
                );
                out body;
                """
                businesses.extend(self.execute_overpass_query(query, search_keywords))
                if len(businesses) >= 30:  # Limit per amenity type
                    break
            
            # Try shop-based search if needed
            if len(businesses) < 20:  # If we don't have enough results
                shop_types = self.get_relevant_shops(business_type)
                for shop in shop_types:
                    query = f"""
                    [out:json][timeout:15];
                    (
                      node["shop"="{shop}"](around:{radius},{lat},{lng});
                      way["shop"="{shop}"](around:{radius},{lat},{lng});
                    );
                    out body;
                    """
                    businesses.extend(self.execute_overpass_query(query, search_keywords))
                    if len(businesses) >= 50:  # Total limit
                        break
            
            # Filter results by relevance
            filtered_businesses = self.filter_relevant_businesses(businesses, search_keywords)
            return filtered_businesses
            
        except Exception as e:
            print(f"Overpass API error: {e}")
            return []

    def execute_overpass_query(self, query: str, search_keywords: List[str]) -> List[Dict]:
        """Execute a single Overpass API query and return formatted results"""
        businesses = []
        try:
            url = "https://overpass-api.de/api/interpreter"
            
            # Add small delay to avoid rate limiting
            time.sleep(0.5)
            
            response = requests.post(url, data=query, timeout=30)
            
            # Check for rate limiting or other errors
            if response.status_code == 429:
                print("Rate limited, skipping query...")
                return []
            elif response.status_code != 200:
                print(f"HTTP error {response.status_code}, skipping query...")
                return []
            
            # Handle empty responses
            try:
                data = response.json()
            except ValueError:
                print("Invalid JSON response, skipping query...")
                return []

            for element in data.get('elements', []):
                tags = element.get('tags', {})
                name = tags.get('name', '')

                # Skip if no name
                if not name or name == 'Unbekannt':
                    continue

                # Create business object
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

        except Exception as e:
            print(f"Query execution error: {e}")
        
        return businesses

    def filter_relevant_businesses(self, businesses: List[Dict], keywords: List[str]) -> List[Dict]:
        """Filter businesses by keyword relevance"""
        if not keywords:
            return businesses
            
        filtered = []
        for business in businesses:
            name_lower = business['name'].lower()
            
            # Check if business name contains relevant keywords
            is_relevant = any(keyword.lower() in name_lower for keyword in keywords)
            
            # Also check for partial matches and common variations
            if not is_relevant:
                # Check for common German business suffixes/prefixes
                business_indicators = ['praxis', 'studio', 'center', 'service', 'shop', 'laden', 'haus', 'hof']
                has_business_indicator = any(indicator in name_lower for indicator in business_indicators)
                
                if has_business_indicator:
                    # More lenient matching for businesses with clear indicators
                    is_relevant = any(
                        keyword.lower()[:3] in name_lower or name_lower[:3] in keyword.lower()
                        for keyword in keywords if len(keyword) >= 3
                    )
            
            if is_relevant:
                filtered.append(business)
        
        return filtered

    def old_search_overpass_method(self, lat: float, lng: float, radius: int, business_type: str) -> List[Dict]:
        """Legacy search method - kept for reference"""
        businesses = []
        try:
            # Legacy amenity mapping (kept for fallback)
            legacy_amenity_map = {
                'restaurant': ['restaurant', 'cafe', 'fast_food'],
                'hotel': ['hotel', 'motel', 'hostel'],
                'zahnarzt': ['dentist'],
                'arzt': ['doctors', 'clinic', 'hospital'],
                'bank': ['bank', 'atm'],
                'shop': ['shop'],
                'friseur': ['hairdresser'],
                'kfz': ['car_repair', 'car_wash', 'car_dealer', 'fuel', 'garage'],
                'auto': ['car_repair', 'car_wash', 'car_dealer', 'fuel', 'garage'],
                'fahrzeug': ['car_repair', 'car_wash', 'car_dealer', 'fuel', 'garage'],
                'werkstatt': ['car_repair', 'garage'],
                'tankstelle': ['fuel'],
                'autohaus': ['car_dealer'],
                'Autowerkstatt': ['car_repair', 'garage'],
                'taxiunternehmen': ['taxi'],
                'taxi': ['taxi']
            }

            # Get amenities for the business type, with fallback logic
            business_type_lower = business_type.lower().strip()
            amenities = legacy_amenity_map.get(business_type_lower, [])
            
            # If no exact match, try to find partial matches
            if not amenities:
                for key, value in legacy_amenity_map.items():
                    if key in business_type_lower or business_type_lower in key:
                        amenities = value
                        break
            
            # If still no match, use the business type as a keyword search
            if not amenities:
                amenities = ['restaurant']  # Default fallback

            for amenity in amenities:
                # Create query with additional filtering for specific business types
                if business_type_lower in ['kfz', 'auto', 'fahrzeug', 'werkstatt', 'tankstelle', 'autohaus', 'autowerkstatt']:
                    # For motor vehicle related searches, also include shops with relevant tags
                    query = f"""
                    [out:json][timeout:25];
                    (
                      node["amenity"="{amenity}"](around:{radius},{lat},{lng});
                      way["amenity"="{amenity}"](around:{radius},{lat},{lng});
                      relation["amenity"="{amenity}"](around:{radius},{lat},{lng});
                      node["shop"~"car|motorcycle|bicycle"](around:{radius},{lat},{lng});
                      way["shop"~"car|motorcycle|bicycle"](around:{radius},{lat},{lng});
                      relation["shop"~"car|motorcycle|bicycle"](around:{radius},{lat},{lng});
                    );
                    out body;
                    """
                elif business_type_lower in ['taxiunternehmen', 'taxi']:
                    # For taxi searches, use simpler query to avoid timeouts
                    query = f"""
                    [out:json][timeout:25];
                    (
                      node["amenity"="{amenity}"](around:{radius},{lat},{lng});
                      way["amenity"="{amenity}"](around:{radius},{lat},{lng});
                      relation["amenity"="{amenity}"](around:{radius},{lat},{lng});
                    );
                    out body;
                    """
                else:
                    # Standard query for other business types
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
                
                # Add small delay to avoid rate limiting
                time.sleep(0.5)
                
                response = requests.post(url, data=query, timeout=30)
                
                # Check for rate limiting or other errors
                if response.status_code == 429:
                    print(f"Rate limited for {amenity}, skipping...")
                    continue
                elif response.status_code != 200:
                    print(f"HTTP error {response.status_code} for {amenity}, skipping...")
                    continue
                
                # Handle empty responses
                try:
                    data = response.json()
                except ValueError:
                    print(f"Invalid JSON response for {amenity}, skipping...")
                    continue

                for element in data.get('elements', []):
                    tags = element.get('tags', {})
                    name = tags.get('name', 'Unbekannt')

                    # For taxi searches, be more lenient with names
                    if business_type_lower in ['taxiunternehmen', 'taxi']:
                        # Include businesses even if they don't have a name, as long as they have amenity=taxi
                        if not name or name == 'Unbekannt':
                            if tags.get('amenity') == 'taxi':
                                name = 'Taxi Service'  # Give it a default name
                            else:
                                continue  # Skip if no name and not a taxi amenity
                    elif not (name and name != 'Unbekannt'):
                        continue

                    # Additional filtering for Kfz/motor vehicle related searches
                    if business_type_lower in ['kfz', 'auto', 'fahrzeug', 'werkstatt', 'tankstelle', 'autohaus', 'autowerkstatt']:
                        # Check if this business is actually related to motor vehicles
                        is_vehicle_related = False
                        
                        # Check amenity type
                        amenity = tags.get('amenity', '')
                        if amenity in ['car_repair', 'car_wash', 'car_dealer', 'fuel', 'garage']:
                            is_vehicle_related = True
                        
                        # Check shop type
                        shop = tags.get('shop', '')
                        if shop in ['car', 'motorcycle', 'bicycle', 'car_repair', 'car_parts', 'motorcycle_repair']:
                            is_vehicle_related = True
                        
                        # Check name for vehicle-related keywords
                        name_lower = name.lower()
                        vehicle_keywords = ['auto', 'kfz', 'fahrzeug', 'werkstatt', 'garage', 'tankstelle', 'autohaus', 'reparatur', 'service', 'car', 'motor', 'bike', 'karosserie', 'performance', 'tuning', 'teile', 'reifen', 'quadcenter', 'zweirad']
                        if any(keyword in name_lower for keyword in vehicle_keywords):
                            is_vehicle_related = True
                        
                        # Only include if it's vehicle-related
                        if not is_vehicle_related:
                            continue
                    
                    # Additional filtering for taxi-related searches
                    elif business_type_lower in ['taxiunternehmen', 'taxi']:
                        # Check if this business is actually related to taxi services
                        is_taxi_related = False
                        
                        # Check amenity type
                        amenity = tags.get('amenity', '')
                        if amenity == 'taxi':
                            is_taxi_related = True
                        
                        # Check operator for taxi-related keywords
                        operator = tags.get('operator', '').lower()
                        if 'taxi' in operator:
                            is_taxi_related = True
                        
                        # Check name for taxi-related keywords
                        name_lower = name.lower()
                        taxi_keywords = ['taxi', 'taxiunternehmen', 'funk', 'ruf', 'mietwagen', 'transfer', 'shuttle', 'chauffeur', 'limousine']
                        if any(keyword in name_lower for keyword in taxi_keywords):
                            is_taxi_related = True
                        
                        # Only include if it's taxi-related
                        if not is_taxi_related:
                            continue

                    # Create business object for all valid businesses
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

        # Filter data if filter is enabled
        filtered_data = self.scraped_data
        if hasattr(self, 'filter_no_website') and self.filter_no_website.get():
            filtered_data = [business for business in self.scraped_data if not business.get('website', '')]

        # Add filtered results
        for i, business in enumerate(filtered_data, 1):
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

        # Update count to show filtered results
        display_count = len(filtered_data)
        total_count = len(self.scraped_data)
        
        if display_count != total_count:
            self.results_count_label.configure(text=f"Angezeigt: {display_count} von {total_count}")
        else:
            self.results_count_label.configure(text=f"Gefunden: {total_count}")
        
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
                'api_keys': {key: config.get('key', '') for key, config in self.api_configs.items()},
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

    def apply_filter(self):
        """Apply filter to show only companies without websites"""
        self.update_results_display()

    def on_right_click(self, event):
        """Handle right-click to show context menu"""
        # Get the item that was clicked
        item = self.tree.identify_row(event.y)
        if item:
            # Select the item
            self.tree.selection_set(item)
            
            # Get company data
            values = self.tree.item(item, 'values')
            if values:
                company_name = values[1]  # Company name is in column 1
                
                # Create context menu
                context_menu = tk.Menu(self.root, tearoff=0)
                context_menu.add_command(label=f"📋 '{company_name}' kopieren", 
                                       command=lambda: self.copy_to_clipboard(company_name))
                context_menu.add_command(label="📋 Telefonnummer kopieren", 
                                       command=lambda: self.copy_phone_to_clipboard(item))
                context_menu.add_command(label="📋 Adresse kopieren", 
                                       command=lambda: self.copy_address_to_clipboard(item))
                
                # Try to post the menu at the cursor position
                try:
                    context_menu.tk_popup(event.x_root, event.y_root)
                finally:
                    context_menu.grab_release()

    def on_mouse_motion(self, event):
        """Track mouse movement to identify hovered item"""
        item = self.tree.identify_row(event.y)
        self.current_hovered_item = item

    def on_ctrl_click(self, event):
        """Handle Ctrl+Click to open company in browser"""
        # Use the hovered item if available, otherwise fall back to click position
        item = self.current_hovered_item or self.tree.identify_row(event.y)
        
        if item:
            try:
                # Get company data from scraped_data
                values = self.tree.item(item, 'values')
                if values and len(values) > 0:
                    # Find the original company data by name (more reliable than index)
                    company_name = values[1]  # Company name is in column 1
                    
                    # Find the company in scraped_data by name
                    company = None
                    for business in self.scraped_data:
                        display_name = business['name'][:50] + "..." if len(business['name']) > 50 else business['name']
                        if display_name == company_name or business['name'] == company_name:
                            company = business
                            break
                    
                    if company:
                        # Create a Google search URL for the company
                        search_query = f"{company['name']} {company.get('address', '')}".strip()
                        search_url = f"https://www.google.com/search?q={requests.utils.quote(search_query)}"
                        
                        # Open in browser
                        webbrowser.open(search_url)
                        messagebox.showinfo("Browser geöffnet", f"Suche nach '{company['name']}' im Browser gestartet!")
                    else:
                        messagebox.showwarning("Fehler", "Unternehmensdaten nicht gefunden!")
            except Exception as e:
                messagebox.showerror("Fehler", f"Fehler beim Öffnen des Browsers: {str(e)}")

    def on_left_click(self, event):
        """Handle regular left-click (for selection)"""
        pass  # Let the tree handle selection normally

    def copy_to_clipboard(self, text):
        """Copy text to clipboard"""
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        messagebox.showinfo("Kopiert", f"'{text}' wurde in die Zwischenablage kopiert!")

    def copy_phone_to_clipboard(self, item):
        """Copy phone number to clipboard"""
        values = self.tree.item(item, 'values')
        if values:
            phone = values[2]  # Phone is in column 2
            if phone and phone != "Nicht verfügbar":
                self.root.clipboard_clear()
                self.root.clipboard_append(phone)
                messagebox.showinfo("Kopiert", f"Telefonnummer '{phone}' wurde kopiert!")
            else:
                messagebox.showwarning("Warnung", "Keine Telefonnummer verfügbar!")

    def copy_address_to_clipboard(self, item):
        """Copy address to clipboard"""
        values = self.tree.item(item, 'values')
        if values:
            address = values[4]  # Address is in column 4
            if address and address != "Nicht verfügbar":
                self.root.clipboard_clear()
                self.root.clipboard_append(address)
                messagebox.showinfo("Kopiert", f"Adresse '{address}' wurde kopiert!")
            else:
                messagebox.showwarning("Warnung", "Keine Adresse verfügbar!")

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