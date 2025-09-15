from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.formatting.rule import ColorScaleRule, CellIsRule
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.drawing.image import Image
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.worksheet.table import Table, TableStyleInfo
import pandas as pd
from datetime import datetime
import io
import base64


class ModernExcelDesigner:
    def __init__(self):
        # Modern color palette
        self.colors = {
            'primary': '1f538d',          # Professional Blue
            'secondary': '2c3e50',        # Dark Blue-Gray
            'accent': '3498db',           # Light Blue
            'success': '27ae60',          # Green
            'warning': 'f39c12',          # Orange
            'danger': 'e74c3c',           # Red
            'light': 'ecf0f1',           # Light Gray
            'dark': '2c3e50',            # Dark Gray
            'white': 'ffffff',           # White
            'gradient1': '667eea',        # Purple-Blue
            'gradient2': '764ba2'         # Purple
        }

        # Font styles
        self.fonts = {
            'title': Font(name='Segoe UI', size=20, bold=True, color='ffffff'),
            'header': Font(name='Segoe UI', size=12, bold=True, color='ffffff'),
            'subheader': Font(name='Segoe UI', size=11, bold=True, color='2c3e50'),
            'body': Font(name='Segoe UI', size=10, color='2c3e50'),
            'small': Font(name='Segoe UI', size=9, color='7f8c8d')
        }

        # Borders
        self.borders = {
            'thin': Border(
                left=Side(style='thin', color='bdc3c7'),
                right=Side(style='thin', color='bdc3c7'),
                top=Side(style='thin', color='bdc3c7'),
                bottom=Side(style='thin', color='bdc3c7')
            ),
            'medium': Border(
                left=Side(style='medium', color='2c3e50'),
                right=Side(style='medium', color='2c3e50'),
                top=Side(style='medium', color='2c3e50'),
                bottom=Side(style='medium', color='2c3e50')
            )
        }

    def create_modern_excel(self, data, filename, search_info=None):
        """Create a modern, professional Excel file"""
        wb = Workbook()

        # Remove default sheet and create custom sheets
        wb.remove(wb.active)

        # Create main data sheet
        ws_data = wb.create_sheet("📊 Geschäftsdaten")
        self.design_data_sheet(ws_data, data, search_info)

        # Create summary sheet
        ws_summary = wb.create_sheet("📈 Zusammenfassung")
        self.design_summary_sheet(ws_summary, data, search_info)

        # Create analysis sheet
        ws_analysis = wb.create_sheet("🔍 Analyse")
        self.design_analysis_sheet(ws_analysis, data)

        # Set active sheet to summary
        wb.active = ws_summary

        # Save workbook
        wb.save(filename)
        return filename

    def design_data_sheet(self, ws, data, search_info):
        """Design the main data sheet with modern styling"""

        # Set column widths
        column_widths = {
            'A': 8,   # Nr
            'B': 25,  # Name
            'C': 18,  # Telefon
            'D': 12,  # Website Status
            'E': 35,  # Adresse
            'F': 12,  # Bewertung
            'G': 15,  # API Quelle
            'H': 20,  # GPS Koordinaten
            'I': 18,  # Export Datum
            'J': 15   # Status
        }

        for col, width in column_widths.items():
            ws.column_dimensions[col].width = width

        # Title section
        ws.merge_cells('A1:J3')
        title_cell = ws['A1']
        title_cell.value = f"🗺️ BUSINESS SCRAPER PRO - DATENEXPORT"
        title_cell.font = self.fonts['title']
        title_cell.fill = PatternFill(start_color=self.colors['primary'],
                                     end_color=self.colors['primary'], fill_type='solid')
        title_cell.alignment = Alignment(horizontal='center', vertical='center')

        # Search info section
        if search_info:
            ws.merge_cells('A4:J5')
            info_cell = ws['A4']
            info_text = f"🔍 Suche: {search_info.get('query', 'N/A')} | 📍 Ort: {search_info.get('location', 'N/A')} | 📅 {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            info_cell.value = info_text
            info_cell.font = Font(name='Segoe UI', size=11, color='2c3e50', bold=True)
            info_cell.fill = PatternFill(start_color=self.colors['light'],
                                        end_color=self.colors['light'], fill_type='solid')
            info_cell.alignment = Alignment(horizontal='center', vertical='center')

        # Headers
        headers = [
            "Nr.", "🏢 Geschäftsname", "📞 Telefon", "🌐 Website",
            "📍 Adresse", "⭐ Bewertung", "🔧 API-Quelle",
            "🗺️ GPS-Koordinaten", "📅 Export-Datum", "✅ Status"
        ]

        header_row = 7 if search_info else 5

        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=header_row, column=col, value=header)
            cell.font = self.fonts['header']
            cell.fill = PatternFill(start_color=self.colors['secondary'],
                                   end_color=self.colors['secondary'], fill_type='solid')
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = self.borders['medium']

        # Data rows
        start_row = header_row + 1

        for idx, business in enumerate(data, 1):
            row = start_row + idx - 1

            # Determine status and colors
            has_phone = bool(business.get('phone', ''))
            has_website = bool(business.get('website', ''))
            has_address = bool(business.get('address', ''))

            if has_phone and has_website and has_address:
                status = "✅ Vollständig"
                status_color = self.colors['success']
            elif (has_phone and has_website) or (has_phone and has_address):
                status = "⚠️ Gut"
                status_color = self.colors['warning']
            else:
                status = "❌ Unvollständig"
                status_color = self.colors['danger']

            # Data values
            values = [
                idx,
                business.get('name', 'Unbekannt'),
                business.get('phone', 'Nicht verfügbar'),
                "✅ Ja" if has_website else "❌ Nein",
                business.get('address', 'Nicht verfügbar'),
                business.get('rating', 'N/A'),
                business.get('api_source', 'Unbekannt'),
                business.get('coordinates', 'N/A'),
                datetime.now().strftime('%d.%m.%Y %H:%M'),
                status
            ]

            for col, value in enumerate(values, 1):
                cell = ws.cell(row=row, column=col, value=value)
                cell.font = self.fonts['body']
                cell.alignment = Alignment(horizontal='left' if col in [2, 5] else 'center',
                                         vertical='center')
                cell.border = self.borders['thin']

                # Alternating row colors
                if idx % 2 == 0:
                    cell.fill = PatternFill(start_color='f8f9fa', end_color='f8f9fa', fill_type='solid')

                # Special formatting for specific columns
                if col == 4:  # Website column
                    if "✅" in str(value):
                        cell.font = Font(name='Segoe UI', size=10, color=self.colors['success'], bold=True)
                    else:
                        cell.font = Font(name='Segoe UI', size=10, color=self.colors['danger'], bold=True)

                elif col == 6:  # Rating column
                    if value != 'N/A' and str(value).replace('.', '').replace(',', '').isdigit():
                        rating = float(str(value).replace(',', '.'))
                        if rating >= 4.0:
                            cell.font = Font(name='Segoe UI', size=10, color=self.colors['success'], bold=True)
                        elif rating >= 3.0:
                            cell.font = Font(name='Segoe UI', size=10, color=self.colors['warning'], bold=True)
                        else:
                            cell.font = Font(name='Segoe UI', size=10, color=self.colors['danger'], bold=True)

                elif col == 10:  # Status column
                    cell.font = Font(name='Segoe UI', size=10, color=status_color, bold=True)

        # Add table formatting
        table_range = f"A{header_row}:J{start_row + len(data) - 1}"
        table = Table(displayName="BusinessData", ref=table_range)
        style = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False
        )
        table.tableStyleInfo = style
        ws.add_table(table)

        # Freeze panes
        ws.freeze_panes = f"A{start_row}"

    def design_summary_sheet(self, ws, data, search_info):
        """Create a modern summary dashboard"""

        # Set column widths
        for col in ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']:
            ws.column_dimensions[col].width = 15

        # Title
        ws.merge_cells('A1:H3')
        title_cell = ws['A1']
        title_cell.value = "📈 BUSINESS ANALYTICS DASHBOARD"
        title_cell.font = Font(name='Segoe UI', size=18, bold=True, color='ffffff')
        title_cell.fill = PatternFill(start_color=self.colors['gradient1'],
                                     end_color=self.colors['gradient2'], fill_type='solid')
        title_cell.alignment = Alignment(horizontal='center', vertical='center')

        # Summary stats
        total_businesses = len(data)
        with_phone = sum(1 for b in data if b.get('phone'))
        with_website = sum(1 for b in data if b.get('website'))
        with_rating = sum(1 for b in data if b.get('rating') and b.get('rating') != 'N/A')

        # KPI Cards
        kpis = [
            ("📊 GESAMT GEFUNDEN", total_businesses, self.colors['primary']),
            ("📞 MIT TELEFON", with_phone, self.colors['success']),
            ("🌐 MIT WEBSITE", with_website, self.colors['accent']),
            ("⭐ MIT BEWERTUNG", with_rating, self.colors['warning'])
        ]

        start_row = 5
        for idx, (label, value, color) in enumerate(kpis):
            col_start = idx * 2 + 1
            col_end = col_start + 1

            # Merge cells for KPI card
            ws.merge_cells(f"{chr(64 + col_start)}{start_row}:{chr(64 + col_end)}{start_row + 2}")

            kpi_cell = ws[f"{chr(64 + col_start)}{start_row}"]
            kpi_cell.value = f"{label}\n{value}"
            kpi_cell.font = Font(name='Segoe UI', size=12, bold=True, color='ffffff')
            kpi_cell.fill = PatternFill(start_color=color, end_color=color, fill_type='solid')
            kpi_cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            kpi_cell.border = self.borders['medium']

        # Percentage calculations
        percentage_row = start_row + 4
        percentages = [
            ("📞 Telefon-Rate", f"{(with_phone/total_businesses*100):.1f}%"),
            ("🌐 Website-Rate", f"{(with_website/total_businesses*100):.1f}%"),
            ("⭐ Bewertungs-Rate", f"{(with_rating/total_businesses*100):.1f}%"),
            ("✅ Vollständigkeits-Rate", f"{(sum(1 for b in data if b.get('phone') and b.get('website')))/total_businesses*100:.1f}%")
        ]

        for idx, (label, percentage) in enumerate(percentages):
            col_start = idx * 2 + 1
            col_end = col_start + 1

            ws.merge_cells(f"{chr(64 + col_start)}{percentage_row}:{chr(64 + col_end)}{percentage_row + 1}")

            perc_cell = ws[f"{chr(64 + col_start)}{percentage_row}"]
            perc_cell.value = f"{label}\n{percentage}"
            perc_cell.font = Font(name='Segoe UI', size=11, bold=True, color='2c3e50')
            perc_cell.fill = PatternFill(start_color=self.colors['light'],
                                        end_color=self.colors['light'], fill_type='solid')
            perc_cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            perc_cell.border = self.borders['thin']

        # API Source breakdown
        api_breakdown_row = percentage_row + 3
        ws.merge_cells(f'A{api_breakdown_row}:H{api_breakdown_row}')
        api_header = ws[f'A{api_breakdown_row}']
        api_header.value = "🔧 DATENQUELLEN ÜBERSICHT"
        api_header.font = Font(name='Segoe UI', size=14, bold=True, color='ffffff')
        api_header.fill = PatternFill(start_color=self.colors['secondary'],
                                     end_color=self.colors['secondary'], fill_type='solid')
        api_header.alignment = Alignment(horizontal='center', vertical='center')

        # Count by API source
        api_counts = {}
        for business in data:
            api_source = business.get('api_source', 'Unbekannt')
            api_counts[api_source] = api_counts.get(api_source, 0) + 1

        api_row = api_breakdown_row + 2
        for idx, (api, count) in enumerate(api_counts.items()):
            col = idx * 2 + 1
            ws.merge_cells(f"{chr(64 + col)}{api_row}:{chr(64 + col + 1)}{api_row}")

            api_cell = ws[f"{chr(64 + col)}{api_row}"]
            api_cell.value = f"{api}\n{count} Unternehmen"
            api_cell.font = Font(name='Segoe UI', size=10, bold=True, color='2c3e50')
            api_cell.fill = PatternFill(start_color='e8f4f8', end_color='e8f4f8', fill_type='solid')
            api_cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            api_cell.border = self.borders['thin']

        # Add export information
        info_row = api_row + 3
        ws.merge_cells(f'A{info_row}:H{info_row + 2}')
        info_cell = ws[f'A{info_row}']

        if search_info:
            info_text = f"""📊 EXPORT INFORMATIONEN
🔍 Suchbegriff: {search_info.get('query', 'N/A')}
📍 Standort: {search_info.get('location', 'N/A')}
📅 Erstellt am: {datetime.now().strftime('%d.%m.%Y um %H:%M:%S')}
🌐 Generiert mit: Business Scraper API Pro"""
        else:
            info_text = f"""📊 EXPORT INFORMATIONEN
📅 Erstellt am: {datetime.now().strftime('%d.%m.%Y um %H:%M:%S')}
🌐 Generiert mit: Business Scraper API Pro
✨ Moderne Excel-Formatierung aktiviert"""

        info_cell.value = info_text
        info_cell.font = Font(name='Segoe UI', size=10, color='2c3e50')
        info_cell.fill = PatternFill(start_color='f8f9fa', end_color='f8f9fa', fill_type='solid')
        info_cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
        info_cell.border = self.borders['thin']

    def design_analysis_sheet(self, ws, data):
        """Create detailed analysis with recommendations"""

        # Set column widths
        for col in ['A', 'B', 'C', 'D']:
            ws.column_dimensions[col].width = 25

        # Title
        ws.merge_cells('A1:D2')
        title_cell = ws['A1']
        title_cell.value = "🔍 DETAILLIERTE GESCHÄFTSANALYSE"
        title_cell.font = Font(name='Segoe UI', size=16, bold=True, color='ffffff')
        title_cell.fill = PatternFill(start_color=self.colors['dark'],
                                     end_color=self.colors['dark'], fill_type='solid')
        title_cell.alignment = Alignment(horizontal='center', vertical='center')

        current_row = 4

        # Data Quality Analysis
        ws.merge_cells(f'A{current_row}:D{current_row}')
        quality_header = ws[f'A{current_row}']
        quality_header.value = "📊 DATENQUALITÄTS-ANALYSE"
        quality_header.font = Font(name='Segoe UI', size=12, bold=True, color='ffffff')
        quality_header.fill = PatternFill(start_color=self.colors['accent'],
                                         end_color=self.colors['accent'], fill_type='solid')
        quality_header.alignment = Alignment(horizontal='center', vertical='center')

        current_row += 2

        # Quality metrics
        total = len(data)
        quality_metrics = [
            ("✅ Vollständige Datensätze", sum(1 for b in data if all([b.get('name'), b.get('phone'), b.get('website')])), self.colors['success']),
            ("⚠️ Teilweise vollständig", sum(1 for b in data if sum([bool(b.get('name')), bool(b.get('phone')), bool(b.get('website'))]) == 2), self.colors['warning']),
            ("❌ Unvollständige Datensätze", sum(1 for b in data if sum([bool(b.get('name')), bool(b.get('phone')), bool(b.get('website'))]) <= 1), self.colors['danger'])
        ]

        for metric, count, color in quality_metrics:
            ws[f'A{current_row}'] = metric
            ws[f'B{current_row}'] = count
            ws[f'C{current_row}'] = f"{(count/total*100):.1f}%"
            ws[f'D{current_row}'] = "█" * int(count/total*20) if total > 0 else ""

            for col in ['A', 'B', 'C', 'D']:
                cell = ws[f'{col}{current_row}']
                cell.font = Font(name='Segoe UI', size=10, color='2c3e50', bold=True if col == 'A' else False)
                cell.border = self.borders['thin']
                if col == 'D':
                    cell.font = Font(name='Segoe UI', size=12, color=color)

            current_row += 1

        current_row += 2

        # Recommendations
        ws.merge_cells(f'A{current_row}:D{current_row}')
        rec_header = ws[f'A{current_row}']
        rec_header.value = "💡 EMPFEHLUNGEN & INSIGHTS"
        rec_header.font = Font(name='Segoe UI', size=12, bold=True, color='ffffff')
        rec_header.fill = PatternFill(start_color=self.colors['warning'],
                                     end_color=self.colors['warning'], fill_type='solid')
        rec_header.alignment = Alignment(horizontal='center', vertical='center')

        current_row += 2

        # Generate recommendations based on data
        recommendations = self.generate_recommendations(data)

        for rec in recommendations:
            ws.merge_cells(f'A{current_row}:D{current_row + 1}')
            rec_cell = ws[f'A{current_row}']
            rec_cell.value = rec
            rec_cell.font = Font(name='Segoe UI', size=10, color='2c3e50')
            rec_cell.fill = PatternFill(start_color='f8f9fa', end_color='f8f9fa', fill_type='solid')
            rec_cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
            rec_cell.border = self.borders['thin']
            current_row += 2

        # Add best performing businesses
        current_row += 1
        ws.merge_cells(f'A{current_row}:D{current_row}')
        best_header = ws[f'A{current_row}']
        best_header.value = "🏆 TOP UNTERNEHMEN (Vollständige Daten)"
        best_header.font = Font(name='Segoe UI', size=12, bold=True, color='ffffff')
        best_header.fill = PatternFill(start_color=self.colors['success'],
                                      end_color=self.colors['success'], fill_type='solid')
        best_header.alignment = Alignment(horizontal='center', vertical='center')

        current_row += 2

        # Find best businesses (with complete data)
        complete_businesses = [b for b in data if all([b.get('name'), b.get('phone'), b.get('website')])][:10]

        headers = ["🏢 Name", "📞 Telefon", "🌐 Website", "⭐ Bewertung"]
        for col, header in enumerate(headers):
            cell = ws.cell(row=current_row, column=col+1, value=header)
            cell.font = Font(name='Segoe UI', size=10, bold=True, color='ffffff')
            cell.fill = PatternFill(start_color=self.colors['secondary'],
                                   end_color=self.colors['secondary'], fill_type='solid')
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = self.borders['thin']

        current_row += 1

        for business in complete_businesses:
            values = [
                business.get('name', 'N/A')[:30],
                business.get('phone', 'N/A'),
                "✅ Verfügbar" if business.get('website') else "❌ Fehlt",
                business.get('rating', 'N/A')
            ]

            for col, value in enumerate(values):
                cell = ws.cell(row=current_row, column=col+1, value=value)
                cell.font = Font(name='Segoe UI', size=9, color='2c3e50')
                cell.border = self.borders['thin']
                cell.alignment = Alignment(horizontal='left', vertical='center')

                if current_row % 2 == 0:
                    cell.fill = PatternFill(start_color='f8f9fa', end_color='f8f9fa', fill_type='solid')

            current_row += 1

    def generate_recommendations(self, data):
        """Generate smart recommendations based on data analysis"""
        total = len(data)
        with_phone = sum(1 for b in data if b.get('phone'))
        with_website = sum(1 for b in data if b.get('website'))

        recommendations = []

        if with_phone / total < 0.5:
            recommendations.append("📞 TELEFONNUMMERN: Nur {:.1f}% der Unternehmen haben Telefonnummern. Erwägen Sie die Nutzung zusätzlicher APIs wie Google Places oder Yelp für bessere Kontaktdaten.".format(with_phone/total*100))

        if with_website / total < 0.3:
            recommendations.append("🌐 WEBSITES: Geringe Website-Abdeckung ({:.1f}%). Dies könnte auf lokale/traditionelle Betriebe hindeuten. Überprüfen Sie diese manuell für versteckte Online-Präsenzen.".format(with_website/total*100))

        # API source analysis
        api_counts = {}
        for business in data:
            api_source = business.get('api_source', 'Unbekannt')
            api_counts[api_source] = api_counts.get(api_source, 0) + 1

        if len(api_counts) == 1:
            recommendations.append("🔧 API-DIVERSIFIKATION: Alle Daten stammen aus einer Quelle. Aktivieren Sie weitere APIs für umfassendere Ergebnisse und bessere Datenqualität.")

        # Rating analysis
        ratings = []
        for business in data:
            if business.get('rating') and business.get('rating') != 'N/A':
                try:
                    rating = float(business.get('rating').replace(',', '.'))
                    ratings.append(rating)
                except:
                    pass

        if ratings:
            avg_rating = sum(ratings) / len(ratings)
            if avg_rating > 4.0:
                recommendations.append("⭐ QUALITÄT: Hohe durchschnittliche Bewertung ({:.1f} Sterne). Diese Unternehmen sind gut etabliert und kundenorientiert - ideale Kontakte für Geschäftspartnerschaften.".format(avg_rating))
            elif avg_rating < 3.0:
                recommendations.append("⭐ VORSICHT: Niedrige durchschnittliche Bewertung ({:.1f} Sterne). Prüfen Sie diese Unternehmen sorgfältig vor Geschäftskontakten.".format(avg_rating))

        if total > 50:
            recommendations.append("📊 UMFANGREICHE DATEN: Große Datenmenge erfasst. Erwägen Sie eine Segmentierung nach Bewertungen, Vollständigkeit oder geografischen Gebieten für gezielte Kontaktaufnahme.")

        if not recommendations:
            recommendations.append("✅ GUTE DATENQUALITÄT: Die erfassten Daten zeigen eine ausgewogene Verteilung. Nutzen Sie die vollständigen Datensätze für primäre Kontakte und ergänzen Sie unvollständige Daten manuell.")

        return recommendations