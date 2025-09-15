import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import requests
from bs4 import BeautifulSoup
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


class GoogleMapsScraper:
    def __init__(self, root):
        self.root = root
        self.root.title("Google Maps Business Scraper")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')

        self.driver = None
        self.scraped_data = []
        self.is_scraping = False

        self.setup_ui()

    def setup_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg='#2c3e50', height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)

        title_label = tk.Label(header_frame, text="Google Maps Business Scraper",
                              font=('Arial', 18, 'bold'), fg='white', bg='#2c3e50')
        title_label.pack(pady=15)

        # Main container
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Search section
        search_frame = tk.LabelFrame(main_frame, text="Sucheinstellungen",
                                   font=('Arial', 12, 'bold'), bg='#f0f0f0')
        search_frame.pack(fill='x', pady=(0, 15))

        # Search query
        tk.Label(search_frame, text="Suchbegriff:", bg='#f0f0f0').grid(row=0, column=0, sticky='w', padx=10, pady=5)
        self.search_query = tk.Entry(search_frame, width=40, font=('Arial', 10))
        self.search_query.grid(row=0, column=1, padx=10, pady=5)
        self.search_query.insert(0, "Restaurant Berlin")

        # Location
        tk.Label(search_frame, text="Ort:", bg='#f0f0f0').grid(row=1, column=0, sticky='w', padx=10, pady=5)
        self.location = tk.Entry(search_frame, width=40, font=('Arial', 10))
        self.location.grid(row=1, column=1, padx=10, pady=5)
        self.location.insert(0, "Berlin, Deutschland")

        # Number of results
        tk.Label(search_frame, text="Anzahl Ergebnisse:", bg='#f0f0f0').grid(row=2, column=0, sticky='w', padx=10, pady=5)
        self.num_results = tk.Spinbox(search_frame, from_=1, to=100, value=20, width=38, font=('Arial', 10))
        self.num_results.grid(row=2, column=1, padx=10, pady=5)

        # Control buttons
        control_frame = tk.Frame(main_frame, bg='#f0f0f0')
        control_frame.pack(fill='x', pady=(0, 15))

        self.start_button = tk.Button(control_frame, text="Scraping starten",
                                     command=self.start_scraping, bg='#27ae60', fg='white',
                                     font=('Arial', 12, 'bold'), height=2, width=15)
        self.start_button.pack(side='left', padx=5)

        self.stop_button = tk.Button(control_frame, text="Stoppen",
                                    command=self.stop_scraping, bg='#e74c3c', fg='white',
                                    font=('Arial', 12, 'bold'), height=2, width=15)
        self.stop_button.pack(side='left', padx=5)

        self.export_button = tk.Button(control_frame, text="Nach Excel exportieren",
                                      command=self.export_to_excel, bg='#3498db', fg='white',
                                      font=('Arial', 12, 'bold'), height=2, width=20)
        self.export_button.pack(side='left', padx=5)

        # Progress section
        progress_frame = tk.LabelFrame(main_frame, text="Fortschritt",
                                     font=('Arial', 12, 'bold'), bg='#f0f0f0')
        progress_frame.pack(fill='x', pady=(0, 15))

        self.progress_var = tk.StringVar(value="Bereit zum Starten")
        self.progress_label = tk.Label(progress_frame, textvariable=self.progress_var,
                                     bg='#f0f0f0', font=('Arial', 10))
        self.progress_label.pack(pady=10)

        self.progress_bar = ttk.Progressbar(progress_frame, mode='indeterminate')
        self.progress_bar.pack(fill='x', padx=10, pady=(0, 10))

        # Results section
        results_frame = tk.LabelFrame(main_frame, text="Ergebnisse",
                                    font=('Arial', 12, 'bold'), bg='#f0f0f0')
        results_frame.pack(fill='both', expand=True)

        # Treeview for results
        columns = ('Name', 'Telefon', 'Website', 'Adresse', 'Bewertung')
        self.tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=10)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)

        # Scrollbars
        v_scrollbar = ttk.Scrollbar(results_frame, orient='vertical', command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(results_frame, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.tree.pack(side='left', fill='both', expand=True)
        v_scrollbar.pack(side='right', fill='y')
        h_scrollbar.pack(side='bottom', fill='x')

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
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')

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
        self.start_button.config(state='disabled')
        self.progress_bar.start()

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
        self.progress_bar.stop()
        self.progress_var.set("Scraping gestoppt")
        self.start_button.config(state='normal')

    def scrape_google_maps(self):
        if not self.setup_driver():
            self.is_scraping = False
            self.start_button.config(state='normal')
            self.progress_bar.stop()
            return

        try:
            query = f"{self.search_query.get()} {self.location.get()}"
            self.progress_var.set(f"Suche nach: {query}")

            # Navigate to Google Maps
            self.driver.get("https://www.google.com/maps")
            time.sleep(2)

            # Search for the query
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "searchboxinput"))
            )
            search_box.clear()
            search_box.send_keys(query)

            search_button = self.driver.find_element(By.ID, "searchbox-searchbutton")
            search_button.click()

            time.sleep(3)

            # Wait for results to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[role='feed']"))
            )

            results_count = 0
            max_results = int(self.num_results.get())

            while results_count < max_results and self.is_scraping:
                # Find all business cards
                business_cards = self.driver.find_elements(By.CSS_SELECTOR, "[role='feed'] > div > div[jsaction]")

                for card in business_cards[results_count:]:
                    if results_count >= max_results or not self.is_scraping:
                        break

                    try:
                        # Click on the business card
                        self.driver.execute_script("arguments[0].click();", card)
                        time.sleep(2)

                        business_data = self.extract_business_data()
                        if business_data:
                            self.scraped_data.append(business_data)
                            self.update_results_table(business_data)
                            results_count += 1

                        self.progress_var.set(f"Extrahiert: {results_count}/{max_results}")

                    except Exception as e:
                        print(f"Fehler beim Extrahieren: {e}")
                        continue

                # Scroll down to load more results
                if results_count < max_results:
                    feed_element = self.driver.find_element(By.CSS_SELECTOR, "[role='feed']")
                    self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", feed_element)
                    time.sleep(2)

                    # Check if we have new results
                    new_cards = self.driver.find_elements(By.CSS_SELECTOR, "[role='feed'] > div > div[jsaction]")
                    if len(new_cards) == len(business_cards):
                        break  # No new results loaded

            self.progress_var.set(f"Scraping abgeschlossen! {len(self.scraped_data)} Unternehmen extrahiert")

        except Exception as e:
            self.progress_var.set(f"Fehler: {str(e)}")
            messagebox.showerror("Fehler", f"Scraping fehlgeschlagen: {str(e)}")

        finally:
            if self.driver:
                self.driver.quit()
                self.driver = None
            self.is_scraping = False
            self.start_button.config(state='normal')
            self.progress_bar.stop()

    def extract_business_data(self):
        try:
            data = {
                'Name': '',
                'Telefon': '',
                'Website': '',
                'Adresse': '',
                'Bewertung': '',
                'Geschäftsführer': ''
            }

            # Extract business name
            try:
                name_element = WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "h1"))
                )
                data['Name'] = name_element.text.strip()
            except:
                pass

            # Extract phone number
            try:
                phone_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-item-id*='phone']")
                for element in phone_elements:
                    phone_text = element.get_attribute('aria-label')
                    if phone_text and 'telefon' in phone_text.lower():
                        phone_match = re.search(r'[\+]?[1-9]?[\d\s\-\(\)]+', phone_text)
                        if phone_match:
                            data['Telefon'] = phone_match.group().strip()
                            break
            except:
                pass

            # Extract website
            try:
                website_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-item-id*='authority']")
                for element in website_elements:
                    href = element.get_attribute('href')
                    if href and 'http' in href:
                        data['Website'] = href
                        break
            except:
                pass

            # Extract address
            try:
                address_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-item-id*='address']")
                for element in address_elements:
                    address_text = element.get_attribute('aria-label')
                    if address_text and 'adresse' in address_text.lower():
                        data['Adresse'] = address_text.replace('Adresse: ', '').strip()
                        break
            except:
                pass

            # Extract rating
            try:
                rating_element = self.driver.find_element(By.CSS_SELECTOR, "span.MW4etd")
                data['Bewertung'] = rating_element.text.strip()
            except:
                pass

            return data if data['Name'] else None

        except Exception as e:
            print(f"Fehler beim Extrahieren der Daten: {e}")
            return None

    def update_results_table(self, data):
        self.tree.insert('', 'end', values=(
            data['Name'],
            data['Telefon'],
            'Ja' if data['Website'] else 'Nein',
            data['Adresse'],
            data['Bewertung']
        ))
        self.root.update()

    def export_to_excel(self):
        if not self.scraped_data:
            messagebox.showwarning("Warnung", "Keine Daten zum Exportieren vorhanden.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            title="Excel-Datei speichern"
        )

        if file_path:
            try:
                # Prepare data for Excel
                export_data = []
                for item in self.scraped_data:
                    export_data.append({
                        'Geschäftsname': item['Name'],
                        'Telefonnummer': item['Telefon'],
                        'Website vorhanden': 'Ja' if item['Website'] else 'Nein',
                        'Website URL': item['Website'],
                        'Adresse': item['Adresse'],
                        'Bewertung': item['Bewertung'],
                        'Geschäftsführer': item.get('Geschäftsführer', 'Nicht verfügbar')
                    })

                df = pd.DataFrame(export_data)
                df.to_excel(file_path, index=False, sheet_name='Google Maps Daten')

                messagebox.showinfo("Erfolg", f"Daten erfolgreich exportiert nach:\n{file_path}")

            except Exception as e:
                messagebox.showerror("Fehler", f"Export fehlgeschlagen: {str(e)}")


def main():
    root = tk.Tk()
    app = GoogleMapsScraper(root)
    root.mainloop()


if __name__ == "__main__":
    main()