import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import customtkinter as ctk
import pandas as pd
import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import re
import threading
from datetime import datetime
import json
import os

# Modern theme setup
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class ModernGoogleMapsScraper:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("🗺️ Google Maps Business Scraper Pro")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 600)

        self.driver = None
        self.scraped_data = []
        self.is_scraping = False
        self.current_progress = 0
        self.total_results = 0

        self.setup_modern_ui()
        self.load_settings()

    def setup_modern_ui(self):
        # Main container with sidebar
        self.main_frame = ctk.CTkFrame(self.root, corner_radius=0, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Sidebar
        self.sidebar = ctk.CTkFrame(self.main_frame, width=300, corner_radius=15)
        self.sidebar.pack(side="left", fill="y", padx=(0, 10))
        self.sidebar.pack_propagate(False)

        # Main content
        self.content_frame = ctk.CTkFrame(self.main_frame, corner_radius=15)
        self.content_frame.pack(side="right", fill="both", expand=True)

        self.setup_sidebar()
        self.setup_content_area()

    def setup_sidebar(self):
        # Title
        title = ctk.CTkLabel(self.sidebar, text="🗺️ Maps Scraper Pro",
                           font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(pady=(30, 20))

        # Search settings frame
        settings_frame = ctk.CTkFrame(self.sidebar, corner_radius=10)
        settings_frame.pack(fill="x", padx=20, pady=(0, 20))

        ctk.CTkLabel(settings_frame, text="🔍 Sucheinstellungen",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(15, 10))

        # Search query
        ctk.CTkLabel(settings_frame, text="Suchbegriff:").pack(anchor="w", padx=15)
        self.search_query = ctk.CTkEntry(settings_frame, placeholder_text="z.B. Restaurant Berlin")
        self.search_query.pack(fill="x", padx=15, pady=(5, 10))
        self.search_query.insert(0, "Restaurant Berlin")

        # Location
        ctk.CTkLabel(settings_frame, text="Standort:").pack(anchor="w", padx=15)
        self.location = ctk.CTkEntry(settings_frame, placeholder_text="z.B. Berlin, Deutschland")
        self.location.pack(fill="x", padx=15, pady=(5, 10))
        self.location.insert(0, "Berlin, Deutschland")

        # Number of results
        ctk.CTkLabel(settings_frame, text="Anzahl Ergebnisse:").pack(anchor="w", padx=15)
        self.num_results = ctk.CTkEntry(settings_frame, placeholder_text="20")
        self.num_results.pack(fill="x", padx=15, pady=(5, 15))
        self.num_results.insert(0, "20")

        # Auto-analysis toggle
        self.auto_analysis = ctk.CTkSwitch(settings_frame, text="🤖 Auto-Analyse")
        self.auto_analysis.pack(pady=10)
        self.auto_analysis.select()

        # Control buttons
        self.start_button = ctk.CTkButton(self.sidebar, text="🚀 Scraping starten",
                                         command=self.start_scraping, height=40,
                                         font=ctk.CTkFont(size=16, weight="bold"))
        self.start_button.pack(fill="x", padx=20, pady=5)

        self.stop_button = ctk.CTkButton(self.sidebar, text="⏹️ Stoppen",
                                        command=self.stop_scraping, height=40,
                                        fg_color="red", hover_color="darkred")
        self.stop_button.pack(fill="x", padx=20, pady=5)

        self.export_button = ctk.CTkButton(self.sidebar, text="📊 Excel Export",
                                          command=self.export_to_excel, height=40,
                                          fg_color="green", hover_color="darkgreen")
        self.export_button.pack(fill="x", padx=20, pady=5)

        # Progress section
        progress_frame = ctk.CTkFrame(self.sidebar, corner_radius=10)
        progress_frame.pack(fill="x", padx=20, pady=(20, 0))

        ctk.CTkLabel(progress_frame, text="📈 Fortschritt",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(15, 10))

        self.progress_label = ctk.CTkLabel(progress_frame, text="Bereit zum Starten")
        self.progress_label.pack(pady=5)

        self.progress_bar = ctk.CTkProgressBar(progress_frame)
        self.progress_bar.pack(fill="x", padx=15, pady=(5, 15))
        self.progress_bar.set(0)

        # Statistics
        self.stats_label = ctk.CTkLabel(progress_frame, text="Gefunden: 0")
        self.stats_label.pack(pady=(0, 15))

    def setup_content_area(self):
        # Header with tabs
        header_frame = ctk.CTkFrame(self.content_frame, corner_radius=10, height=60)
        header_frame.pack(fill="x", padx=20, pady=(20, 10))
        header_frame.pack_propagate(False)

        self.tab_view = ctk.CTkTabview(self.content_frame, corner_radius=10)
        self.tab_view.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Results tab
        self.results_tab = self.tab_view.add("📊 Ergebnisse")
        self.setup_results_tab()

        # Analysis tab
        self.analysis_tab = self.tab_view.add("🔍 Analyse")
        self.setup_analysis_tab()

        # Export tab
        self.export_tab = self.tab_view.add("💾 Export")
        self.setup_export_tab()

    def setup_results_tab(self):
        # Results table frame
        table_frame = ctk.CTkFrame(self.results_tab, corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Create treeview with modern styling
        style = ttk.Style()
        style.theme_use("clam")

        # Configure modern dark theme for treeview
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

        columns = ('Nr.', 'Geschäftsname', 'Telefon', 'Website', 'Adresse', 'Bewertung', 'Status')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings',
                                style="Modern.Treeview", height=15)

        # Configure columns
        column_widths = [50, 200, 120, 80, 250, 80, 100]
        for i, (col, width) in enumerate(zip(columns, column_widths)):
            self.tree.heading(col, text=col, anchor="center")
            self.tree.column(col, width=width, anchor="center" if i in [0, 2, 5, 6] else "w")

        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        # Pack treeview and scrollbars
        self.tree.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")

    def setup_analysis_tab(self):
        # Analysis content
        analysis_frame = ctk.CTkScrollableFrame(self.analysis_tab)
        analysis_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.analysis_label = ctk.CTkLabel(analysis_frame,
                                          text="🔍 Automatische Analyse wird nach dem Scraping angezeigt",
                                          font=ctk.CTkFont(size=14))
        self.analysis_label.pack(pady=20)

        self.analysis_text = ctk.CTkTextbox(analysis_frame, height=400)
        self.analysis_text.pack(fill="both", expand=True, pady=10)

    def setup_export_tab(self):
        export_frame = ctk.CTkFrame(self.export_tab)
        export_frame.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(export_frame, text="💾 Export Optionen",
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)

        # Export format selection
        format_frame = ctk.CTkFrame(export_frame)
        format_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(format_frame, text="Format auswählen:").pack(anchor="w", padx=15, pady=(15, 5))

        self.export_format = ctk.CTkOptionMenu(format_frame,
                                              values=["Excel (.xlsx)", "CSV (.csv)", "JSON (.json)"])
        self.export_format.pack(fill="x", padx=15, pady=(0, 15))

        # Export statistics
        self.export_stats = ctk.CTkLabel(export_frame, text="Keine Daten verfügbar")
        self.export_stats.pack(pady=20)

    def setup_driver(self):
        try:
            chrome_options = Options()
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument('--disable-logging')
            chrome_options.add_argument('--disable-gpu-logging')
            chrome_options.add_argument('--silent')
            chrome_options.add_argument('--log-level=3')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            return True
        except Exception as e:
            messagebox.showerror("Fehler", f"Chrome WebDriver konnte nicht gestartet werden: {str(e)}")
            return False

    def start_scraping(self):
        if self.is_scraping:
            return

        if not self.search_query.get().strip():
            messagebox.showerror("Fehler", "Bitte geben Sie einen Suchbegriff ein.")
            return

        self.is_scraping = True
        self.start_button.configure(state="disabled")
        self.progress_bar.set(0)

        # Clear previous results
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.scraped_data = []

        # Start scraping in separate thread
        thread = threading.Thread(target=self.scrape_google_maps)
        thread.daemon = True
        thread.start()

    def stop_scraping(self):
        self.is_scraping = False
        if self.driver:
            self.driver.quit()
            self.driver = None
        self.progress_bar.set(0)
        self.progress_label.configure(text="Scraping gestoppt")
        self.start_button.configure(state="normal")

    def scrape_google_maps(self):
        if not self.setup_driver():
            self.is_scraping = False
            self.start_button.configure(state="normal")
            return

        try:
            query = f"{self.search_query.get()} {self.location.get()}"
            self.progress_label.configure(text=f"🔍 Suche: {query[:30]}...")

            # Navigate to Google Maps
            self.driver.get("https://www.google.com/maps")
            time.sleep(3)

            # Accept cookies if present
            try:
                cookie_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Alle akzeptieren') or contains(text(), 'Accept all')]")
                cookie_button.click()
                time.sleep(2)
            except:
                pass

            # Search for the query
            search_box = WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.ID, "searchboxinput"))
            )
            search_box.clear()
            search_box.send_keys(query)
            search_box.submit()

            time.sleep(5)

            # Wait for results to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[role='feed']"))
            )

            self.total_results = int(self.num_results.get())
            results_count = 0
            processed_names = set()  # Avoid duplicates

            while results_count < self.total_results and self.is_scraping:
                # Find all business cards
                business_cards = self.driver.find_elements(By.CSS_SELECTOR,
                    "[role='feed'] > div[jsaction]:not([jsaction=''])")

                for i, card in enumerate(business_cards):
                    if results_count >= self.total_results or not self.is_scraping:
                        break

                    try:
                        # Scroll card into view
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", card)
                        time.sleep(0.5)

                        # Click on the business card
                        self.driver.execute_script("arguments[0].click();", card)
                        time.sleep(random.uniform(2, 4))

                        business_data = self.extract_business_data_improved()

                        if business_data and business_data['Name'] not in processed_names:
                            processed_names.add(business_data['Name'])
                            self.scraped_data.append(business_data)
                            self.update_results_table(business_data, results_count + 1)
                            results_count += 1

                            # Update progress
                            progress = results_count / self.total_results
                            self.progress_bar.set(progress)
                            self.progress_label.configure(text=f"📊 Extrahiert: {results_count}/{self.total_results}")
                            self.stats_label.configure(text=f"Gefunden: {results_count}")

                    except Exception as e:
                        print(f"Fehler beim Extrahieren von Karte {i}: {e}")
                        continue

                # Scroll down to load more results
                if results_count < self.total_results:
                    feed_element = self.driver.find_element(By.CSS_SELECTOR, "[role='feed']")
                    self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", feed_element)
                    time.sleep(3)

                    # Check if we have new results
                    new_cards = self.driver.find_elements(By.CSS_SELECTOR,
                        "[role='feed'] > div[jsaction]:not([jsaction=''])")
                    if len(new_cards) <= len(business_cards):
                        break  # No new results loaded

            self.progress_label.configure(text=f"✅ Abgeschlossen! {len(self.scraped_data)} Unternehmen")

            if self.auto_analysis.get():
                self.perform_analysis()

        except Exception as e:
            self.progress_label.configure(text=f"❌ Fehler: {str(e)[:30]}...")
            messagebox.showerror("Fehler", f"Scraping fehlgeschlagen: {str(e)}")

        finally:
            if self.driver:
                self.driver.quit()
                self.driver = None
            self.is_scraping = False
            self.start_button.configure(state="normal")

    def extract_business_data_improved(self):
        try:
            data = {
                'Name': '',
                'Telefon': '',
                'Website': '',
                'Adresse': '',
                'Bewertung': '',
                'Öffnungszeiten': '',
                'Kategorie': ''
            }

            # Wait for the sidebar to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[role='main']"))
            )

            # Extract business name - multiple selectors
            name_selectors = [
                "h1[data-attrid='title']",
                "h1.DUwDvf",
                "[data-attrid='title'] h1",
                "h1",
                ".x3AX1-LfntMc-header-title-title",
                ".SPZz6b h1"
            ]

            for selector in name_selectors:
                try:
                    name_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    name_text = name_element.text.strip()
                    if name_text and name_text not in ['Erfolgreich', 'Success', 'Loading...']:
                        data['Name'] = name_text
                        break
                except:
                    continue

            # If no name found, try alternative method
            if not data['Name']:
                try:
                    # Try to get from page title or meta
                    title_candidates = self.driver.find_elements(By.TAG_NAME, "h1")
                    for candidate in title_candidates:
                        text = candidate.text.strip()
                        if text and len(text) > 2 and text not in ['Erfolgreich', 'Success']:
                            data['Name'] = text
                            break
                except:
                    pass

            # Extract phone number
            phone_selectors = [
                "[data-item-id*='phone'] .Io6YTe",
                "button[data-item-id*='phone']",
                "[aria-label*='telefon']",
                "[aria-label*='phone']"
            ]

            for selector in phone_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        text = element.get_attribute('aria-label') or element.text
                        phone_match = re.search(r'[\+]?[1-9]?[\d\s\-\(\)]{8,}', text)
                        if phone_match:
                            data['Telefon'] = phone_match.group().strip()
                            break
                    if data['Telefon']:
                        break
                except:
                    continue

            # Extract website
            website_selectors = [
                "[data-item-id*='authority'] a",
                "a[href*='http']:not([href*='google']):not([href*='maps'])",
                "[aria-label*='website']"
            ]

            for selector in website_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        href = element.get_attribute('href')
                        if href and 'http' in href and 'google' not in href and 'maps' not in href:
                            data['Website'] = href
                            break
                    if data['Website']:
                        break
                except:
                    continue

            # Extract address
            address_selectors = [
                "[data-item-id*='address'] .Io6YTe",
                "button[data-item-id*='address']",
                "[aria-label*='adresse']",
                "[aria-label*='address']"
            ]

            for selector in address_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        text = element.get_attribute('aria-label') or element.text
                        if text and ('straße' in text.lower() or 'str.' in text.lower() or
                                   len(text.split()) > 2):
                            data['Adresse'] = text.replace('Adresse: ', '').strip()
                            break
                    if data['Adresse']:
                        break
                except:
                    continue

            # Extract rating
            rating_selectors = [
                ".MW4etd",
                "[aria-label*='stern']",
                ".fontDisplayLarge"
            ]

            for selector in rating_selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    rating_text = element.text.strip()
                    if re.match(r'^\d[,.]?\d?$', rating_text):
                        data['Bewertung'] = rating_text
                        break
                except:
                    continue

            return data if data['Name'] else None

        except Exception as e:
            print(f"Fehler beim Extrahieren der Daten: {e}")
            return None

    def update_results_table(self, data, index):
        website_status = "✅ Ja" if data['Website'] else "❌ Nein"
        phone_status = "📞" if data['Telefon'] else "❌"

        self.tree.insert('', 'end', values=(
            index,
            data['Name'][:50] + "..." if len(data['Name']) > 50 else data['Name'],
            data['Telefon'][:20] if data['Telefon'] else "Nicht verfügbar",
            website_status,
            data['Adresse'][:40] + "..." if len(data['Adresse']) > 40 else data['Adresse'],
            data['Bewertung'] if data['Bewertung'] else "N/A",
            "✅ Vollständig" if all([data['Name'], data['Telefon'], data['Website']]) else "⚠️ Teilweise"
        ))
        self.root.update()

    def perform_analysis(self):
        if not self.scraped_data:
            return

        analysis = []
        analysis.append("🔍 AUTOMATISCHE DATENANALYSE")
        analysis.append("=" * 50)
        analysis.append(f"📊 Analysezeitpunkt: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
        analysis.append(f"🔍 Suchbegriff: {self.search_query.get()}")
        analysis.append(f"📍 Standort: {self.location.get()}")
        analysis.append("")

        # Basic statistics
        total = len(self.scraped_data)
        with_phone = sum(1 for item in self.scraped_data if item['Telefon'])
        with_website = sum(1 for item in self.scraped_data if item['Website'])
        with_rating = sum(1 for item in self.scraped_data if item['Bewertung'])

        analysis.append("📈 GRUNDLEGENDE STATISTIKEN:")
        analysis.append(f"   • Gesamt gefundene Unternehmen: {total}")
        analysis.append(f"   • Mit Telefonnummer: {with_phone} ({with_phone/total*100:.1f}%)")
        analysis.append(f"   • Mit Website: {with_website} ({with_website/total*100:.1f}%)")
        analysis.append(f"   • Mit Bewertung: {with_rating} ({with_rating/total*100:.1f}%)")
        analysis.append("")

        # Rating analysis
        ratings = [float(item['Bewertung'].replace(',', '.'))
                  for item in self.scraped_data
                  if item['Bewertung'] and re.match(r'^\d[,.]?\d?$', item['Bewertung'])]

        if ratings:
            avg_rating = sum(ratings) / len(ratings)
            analysis.append("⭐ BEWERTUNGSANALYSE:")
            analysis.append(f"   • Durchschnittsbewertung: {avg_rating:.2f} Sterne")
            analysis.append(f"   • Höchste Bewertung: {max(ratings)}")
            analysis.append(f"   • Niedrigste Bewertung: {min(ratings)}")
            analysis.append("")

        # Data quality
        complete_data = sum(1 for item in self.scraped_data
                           if all([item['Name'], item['Telefon'], item['Website']]))

        analysis.append("✅ DATENQUALITÄT:")
        analysis.append(f"   • Vollständige Datensätze: {complete_data} ({complete_data/total*100:.1f}%)")
        analysis.append(f"   • Unvollständige Datensätze: {total-complete_data} ({(total-complete_data)/total*100:.1f}%)")
        analysis.append("")

        # Recommendations
        analysis.append("💡 EMPFEHLUNGEN:")
        if with_phone/total < 0.5:
            analysis.append("   ⚠️  Wenige Telefonnummern gefunden - eventuell andere Suchbegriffe verwenden")
        if with_website/total < 0.3:
            analysis.append("   ⚠️  Wenige Websites gefunden - könnte auf lokale/kleine Betriebe hindeuten")
        if avg_rating > 4.0 if ratings else False:
            analysis.append("   ✅ Hohe durchschnittliche Bewertungen - qualitativ gute Unternehmen")

        analysis_text = "\n".join(analysis)
        self.analysis_text.delete("1.0", "end")
        self.analysis_text.insert("1.0", analysis_text)

        # Update export stats
        self.export_stats.configure(text=f"📊 {total} Unternehmen bereit für Export")

    def export_to_excel(self):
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
                # Prepare data for export
                export_data = []
                for i, item in enumerate(self.scraped_data, 1):
                    export_data.append({
                        'Nr.': i,
                        'Geschäftsname': item['Name'],
                        'Telefonnummer': item['Telefon'],
                        'Website vorhanden': 'Ja' if item['Website'] else 'Nein',
                        'Website URL': item['Website'],
                        'Adresse': item['Adresse'],
                        'Bewertung': item['Bewertung'],
                        'Datenqualität': 'Vollständig' if all([item['Name'], item['Telefon'], item['Website']]) else 'Unvollständig',
                        'Exportdatum': datetime.now().strftime('%d.%m.%Y %H:%M:%S')
                    })

                if file_path.endswith('.xlsx'):
                    df = pd.DataFrame(export_data)
                    with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                        df.to_excel(writer, sheet_name='Unternehmensdaten', index=False)

                        # Add analysis sheet if available
                        analysis_text = self.analysis_text.get("1.0", "end-1c")
                        if analysis_text.strip():
                            analysis_df = pd.DataFrame({'Analyse': [analysis_text]})
                            analysis_df.to_excel(writer, sheet_name='Analyse', index=False)

                elif file_path.endswith('.csv'):
                    df = pd.DataFrame(export_data)
                    df.to_csv(file_path, index=False, encoding='utf-8-sig')

                elif file_path.endswith('.json'):
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(export_data, f, ensure_ascii=False, indent=2)

                messagebox.showinfo("✅ Erfolg", f"Daten erfolgreich exportiert:\n{file_path}")

            except Exception as e:
                messagebox.showerror("❌ Fehler", f"Export fehlgeschlagen: {str(e)}")

    def load_settings(self):
        # Load settings from config file if exists
        try:
            if os.path.exists('scraper_config.json'):
                with open('scraper_config.json', 'r') as f:
                    config = json.load(f)
                    self.search_query.insert(0, config.get('last_search', ''))
                    self.location.insert(0, config.get('last_location', ''))
        except:
            pass

    def save_settings(self):
        # Save current settings
        try:
            config = {
                'last_search': self.search_query.get(),
                'last_location': self.location.get(),
                'last_export': datetime.now().isoformat()
            }
            with open('scraper_config.json', 'w') as f:
                json.dump(config, f)
        except:
            pass

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

    def on_closing(self):
        self.save_settings()
        if self.driver:
            self.driver.quit()
        self.root.destroy()


def main():
    try:
        app = ModernGoogleMapsScraper()
        app.run()
    except Exception as e:
        print(f"Fehler beim Starten der Anwendung: {e}")
        messagebox.showerror("Fehler", f"Anwendung konnte nicht gestartet werden: {e}")


if __name__ == "__main__":
    main()