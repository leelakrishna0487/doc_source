"""
DocIQ™ Export Service

Comprehensive export functionality for financial data with metadata inclusion.
Supports CSV, Excel, and JSON formats with metadata-based filtering and batch operations.
"""

import json
import csv
import io
import zipfile
from datetime import datetime, date
from decimal import Decimal
from typing import List, Dict, Any, Optional, Union, BinaryIO
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows

from app.models.pydantic.financial_models import (
    DocIQExtractionResult,
    DocumentMetadata,
    BalanceSheetSchema,
    IncomeStatementSchema,
    CashFlowStatementSchema,
    FilingType,
    PeriodType,
    CurrencyCode
)
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ExportFilter:
    """Filter criteria for export operations"""
    
    def __init__(
        self,
        filing_types: Optional[List[FilingType]] = None,
        period_types: Optional[List[PeriodType]] = None,
        languages: Optional[List[str]] = None,
        currencies: Optional[List[CurrencyCode]] = None,
        date_range: Optional[tuple[date, date]] = None,
        amendment_status: Optional[bool] = None,
        preliminary_status: Optional[bool] = None,
        audit_status: Optional[bool] = None,
        company_tickers: Optional[List[str]] = None,
        confidence_threshold: Optional[float] = None
    ):
        self.filing_types = filing_types or []
        self.period_types = period_types or []
        self.languages = languages or []
        self.currencies = currencies or []
        self.date_range = date_range
        self.amendment_status = amendment_status
        self.preliminary_status = preliminary_status
        self.audit_status = audit_status
        self.company_tickers = company_tickers or []
        self.confidence_threshold = confidence_threshold


class DocIQExportService:
    """Service for exporting DocIQ financial data with comprehensive metadata"""
    
    def __init__(self):
        self.logger = logger
    
    def export_single_document(
        self,
        data: DocIQExtractionResult,
        format: str,
        include_metadata: bool = True,
        include_validation_details: bool = True
    ) -> bytes:
        """
        Export a single document's financial data
        
        Args:
            data: DocIQ extraction result
            format: Export format ('csv', 'excel', 'json')
            include_metadata: Include comprehensive metadata
            include_validation_details: Include validation errors/warnings
            
        Returns:
            Exported data as bytes
        """
        try:
            if format.lower() == 'csv':
                return self._export_single_csv(data, include_metadata, include_validation_details)
            elif format.lower() == 'excel':
                return self._export_single_excel(data, include_metadata, include_validation_details)
            elif format.lower() == 'json':
                return self._export_single_json(data, include_metadata, include_validation_details)
            else:
                raise ValueError(f"Unsupported export format: {format}")
                
        except Exception as e:
            self.logger.error(f"Error exporting single document: {str(e)}")
            raise
    
    def export_batch_documents(
        self,
        documents: List[DocIQExtractionResult],
        format: str,
        export_filter: Optional[ExportFilter] = None,
        include_metadata: bool = True,
        aggregate_metadata: bool = True
    ) -> bytes:
        """
        Export multiple documents with optional filtering and metadata aggregation
        
        Args:
            documents: List of DocIQ extraction results
            format: Export format ('csv', 'excel', 'json')
            export_filter: Filter criteria for documents
            include_metadata: Include comprehensive metadata
            aggregate_metadata: Aggregate metadata across documents
            
        Returns:
            Exported data as bytes (ZIP for multiple files)
        """
        try:
            # Apply filters
            filtered_docs = self._apply_export_filter(documents, export_filter) if export_filter else documents
            
            if not filtered_docs:
                raise ValueError("No documents match the specified filter criteria")
            
            if format.lower() == 'csv':
                return self._export_batch_csv(filtered_docs, include_metadata, aggregate_metadata)
            elif format.lower() == 'excel':
                return self._export_batch_excel(filtered_docs, include_metadata, aggregate_metadata)
            elif format.lower() == 'json':
                return self._export_batch_json(filtered_docs, include_metadata, aggregate_metadata)
            else:
                raise ValueError(f"Unsupported export format: {format}")
                
        except Exception as e:
            self.logger.error(f"Error exporting batch documents: {str(e)}")
            raise
    
    def _apply_export_filter(
        self,
        documents: List[DocIQExtractionResult],
        filter_criteria: ExportFilter
    ) -> List[DocIQExtractionResult]:
        """Apply filter criteria to document list"""
        filtered = []
        
        for doc in documents:
            metadata = doc.document_metadata
            
            # Filing type filter
            if filter_criteria.filing_types and metadata.filing_type not in filter_criteria.filing_types:
                continue
            
            # Period type filter
            if filter_criteria.period_types and metadata.period_type not in filter_criteria.period_types:
                continue
            
            # Language filter
            if filter_criteria.languages and metadata.language not in filter_criteria.languages:
                continue
            
            # Currency filter
            if filter_criteria.currencies and metadata.currency_presentation not in filter_criteria.currencies:
                continue
            
            # Date range filter
            if filter_criteria.date_range and metadata.filing_date:
                start_date, end_date = filter_criteria.date_range
                if not (start_date <= metadata.filing_date <= end_date):
                    continue
            
            # Amendment status filter
            if filter_criteria.amendment_status is not None:
                if metadata.amendment_flag != filter_criteria.amendment_status:
                    continue
            
            # Preliminary status filter
            if filter_criteria.preliminary_status is not None:
                if metadata.preliminary_flag != filter_criteria.preliminary_status:
                    continue
            
            # Audit status filter
            if filter_criteria.audit_status is not None:
                if metadata.audit_report_indicator != filter_criteria.audit_status:
                    continue
            
            # Company ticker filter
            if filter_criteria.company_tickers and metadata.company_ticker not in filter_criteria.company_tickers:
                continue
            
            # Confidence threshold filter
            if filter_criteria.confidence_threshold is not None:
                if (metadata.confidence_score or 0) < filter_criteria.confidence_threshold:
                    continue
            
            filtered.append(doc)
        
        return filtered
    
    def _export_single_csv(
        self,
        data: DocIQExtractionResult,
        include_metadata: bool,
        include_validation_details: bool
    ) -> bytes:
        """Export single document to CSV format"""
        output = io.StringIO()
        
        # Create comprehensive CSV with multiple sections
        if include_metadata:
            self._write_metadata_csv(output, data.document_metadata, include_validation_details)
            output.write('\n')
        
        # Financial statements data
        if data.balance_sheet:
            self._write_balance_sheet_csv(output, data.balance_sheet, data.document_metadata)
            output.write('\n')
        
        if data.income_statement:
            self._write_income_statement_csv(output, data.income_statement, data.document_metadata)
            output.write('\n')
        
        if data.cash_flow_statement:
            self._write_cash_flow_csv(output, data.cash_flow_statement, data.document_metadata)
        
        return output.getvalue().encode('utf-8')
    
    def _export_single_excel(
        self,
        data: DocIQExtractionResult,
        include_metadata: bool,
        include_validation_details: bool
    ) -> bytes:
        """Export single document to Excel format"""
        wb = Workbook()
        
        # Remove default sheet
        wb.remove(wb.active)
        
        # Create sheets
        if include_metadata:
            self._create_metadata_sheet(wb, data.document_metadata, include_validation_details)
        
        if data.balance_sheet:
            self._create_balance_sheet_sheet(wb, data.balance_sheet, data.document_metadata)
        
        if data.income_statement:
            self._create_income_statement_sheet(wb, data.income_statement, data.document_metadata)
        
        if data.cash_flow_statement:
            self._create_cash_flow_sheet(wb, data.cash_flow_statement, data.document_metadata)
        
        # Save to bytes
        output = io.BytesIO()
        wb.save(output)
        return output.getvalue()
    
    def _export_single_json(
        self,
        data: DocIQExtractionResult,
        include_metadata: bool,
        include_validation_details: bool
    ) -> bytes:
        """Export single document to JSON format"""
        export_data = {}
        
        if include_metadata:
            export_data['document_metadata'] = self._serialize_metadata(
                data.document_metadata, include_validation_details
            )
        
        export_data['extraction_metadata'] = data.extraction_metadata.model_dump() if data.extraction_metadata else {}
        
        if data.balance_sheet:
            export_data['balance_sheet'] = self._serialize_financial_statement(data.balance_sheet)
        
        if data.income_statement:
            export_data['income_statement'] = self._serialize_financial_statement(data.income_statement)
        
        if data.cash_flow_statement:
            export_data['cash_flow_statement'] = self._serialize_financial_statement(data.cash_flow_statement)
        
        export_data['export_metadata'] = {
            'export_timestamp': datetime.utcnow().isoformat(),
            'export_format': 'json',
            'document_id': data.document_id,
            'extraction_id': data.extraction_id
        }
        
        return json.dumps(export_data, indent=2, default=self._json_serializer).encode('utf-8')
    
    def _export_batch_csv(
        self,
        documents: List[DocIQExtractionResult],
        include_metadata: bool,
        aggregate_metadata: bool
    ) -> bytes:
        """Export batch documents to CSV format (ZIP archive)"""
        zip_buffer = io.BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Individual document exports
            for i, doc in enumerate(documents):
                csv_data = self._export_single_csv(doc, include_metadata, True)
                filename = f"document_{i+1}_{doc.document_id[:8]}.csv"
                zip_file.writestr(filename, csv_data)
            
            # Aggregated metadata if requested
            if aggregate_metadata:
                agg_data = self._create_aggregated_metadata_csv(documents)
                zip_file.writestr("aggregated_metadata.csv", agg_data.encode('utf-8'))
            
            # Summary report
            summary_data = self._create_batch_summary_csv(documents)
            zip_file.writestr("batch_summary.csv", summary_data.encode('utf-8'))
        
        return zip_buffer.getvalue()
    
    def _export_batch_excel(
        self,
        documents: List[DocIQExtractionResult],
        include_metadata: bool,
        aggregate_metadata: bool
    ) -> bytes:
        """Export batch documents to Excel format"""
        wb = Workbook()
        wb.remove(wb.active)
        
        # Summary sheet
        self._create_batch_summary_sheet(wb, documents)
        
        # Aggregated metadata sheet
        if aggregate_metadata:
            self._create_aggregated_metadata_sheet(wb, documents)
        
        # Individual document sheets (limited to prevent file size issues)
        max_docs = 10  # Limit to prevent Excel file size issues
        for i, doc in enumerate(documents[:max_docs]):
            sheet_name = f"Doc_{i+1}_{doc.document_id[:8]}"
            
            if include_metadata:
                self._create_metadata_sheet(wb, doc.document_metadata, True, sheet_name + "_Meta")
            
            if doc.balance_sheet:
                self._create_balance_sheet_sheet(wb, doc.balance_sheet, doc.document_metadata, sheet_name + "_BS")
            
            if doc.income_statement:
                self._create_income_statement_sheet(wb, doc.income_statement, doc.document_metadata, sheet_name + "_IS")
            
            if doc.cash_flow_statement:
                self._create_cash_flow_sheet(wb, doc.cash_flow_statement, doc.document_metadata, sheet_name + "_CF")
        
        # Save to bytes
        output = io.BytesIO()
        wb.save(output)
        return output.getvalue()
    
    def _export_batch_json(
        self,
        documents: List[DocIQExtractionResult],
        include_metadata: bool,
        aggregate_metadata: bool
    ) -> bytes:
        """Export batch documents to JSON format"""
        export_data = {
            'batch_metadata': {
                'export_timestamp': datetime.utcnow().isoformat(),
                'export_format': 'json',
                'document_count': len(documents),
                'export_type': 'batch'
            },
            'documents': []
        }
        
        # Individual documents
        for doc in documents:
            doc_data = {
                'document_id': doc.document_id,
                'extraction_id': doc.extraction_id
            }
            
            if include_metadata:
                doc_data['document_metadata'] = self._serialize_metadata(doc.document_metadata, True)
            
            doc_data['extraction_metadata'] = doc.extraction_metadata.model_dump() if doc.extraction_metadata else {}
            
            if doc.balance_sheet:
                doc_data['balance_sheet'] = self._serialize_financial_statement(doc.balance_sheet)
            
            if doc.income_statement:
                doc_data['income_statement'] = self._serialize_financial_statement(doc.income_statement)
            
            if doc.cash_flow_statement:
                doc_data['cash_flow_statement'] = self._serialize_financial_statement(doc.cash_flow_statement)
            
            export_data['documents'].append(doc_data)
        
        # Aggregated metadata
        if aggregate_metadata:
            export_data['aggregated_metadata'] = self._create_aggregated_metadata_dict(documents)
        
        return json.dumps(export_data, indent=2, default=self._json_serializer).encode('utf-8')
    
    def _write_metadata_csv(
        self,
        output: io.StringIO,
        metadata: DocumentMetadata,
        include_validation_details: bool
    ):
        """Write metadata section to CSV"""
        writer = csv.writer(output)
        
        # Header
        writer.writerow(['DOCUMENT METADATA'])
        writer.writerow(['Field', 'Value'])
        
        # Basic information
        writer.writerow(['Document ID', metadata.document_id])
        writer.writerow(['Document Title', metadata.document_title or ''])
        writer.writerow(['Company Name', metadata.company_name or ''])
        writer.writerow(['Company Ticker', metadata.company_ticker or ''])
        writer.writerow(['Filing Date', metadata.filing_date.isoformat() if metadata.filing_date else ''])
        writer.writerow(['Filing Type', metadata.filing_type or ''])
        writer.writerow(['Period Ended On', metadata.period_ended_on.isoformat() if metadata.period_ended_on else ''])
        writer.writerow(['Period Type', metadata.period_type or ''])
        writer.writerow(['Language', metadata.language])
        writer.writerow(['Currency', metadata.currency_presentation or ''])
        
        # Regulatory flags
        writer.writerow(['Preliminary Flag', metadata.preliminary_flag])
        writer.writerow(['Amendment Flag', metadata.amendment_flag])
        writer.writerow(['Audit Report Indicator', metadata.audit_report_indicator])
        
        # Quality metrics
        writer.writerow(['Confidence Score', metadata.confidence_score or ''])
        writer.writerow(['Quality Score', metadata.quality_score or ''])
        
        # Validation details
        if include_validation_details:
            writer.writerow(['Validation Errors', '; '.join(metadata.validation_errors)])
            writer.writerow(['Validation Warnings', '; '.join(metadata.validation_warnings)])
    
    def _write_balance_sheet_csv(
        self,
        output: io.StringIO,
        balance_sheet: BalanceSheetSchema,
        metadata: DocumentMetadata
    ):
        """Write balance sheet data to CSV"""
        writer = csv.writer(output)
        
        # Header
        writer.writerow(['BALANCE SHEET'])
        writer.writerow(['Line Item', 'Current Period', 'Prior Period', 'Two Years Prior', 'Currency', 'Scale'])
        
        # Helper function to extract values
        def write_line_item(name: str, item):
            if item:
                current = item.current_period.value if item.current_period else ''
                prior = item.prior_period.value if item.prior_period else ''
                two_prior = item.two_years_prior.value if item.two_years_prior else ''
                currency = item.current_period.currency if item.current_period else balance_sheet.currency
                scale = item.current_period.scale if item.current_period else balance_sheet.scale
                writer.writerow([name, current, prior, two_prior, currency, scale])
        
        # Write all balance sheet line items
        write_line_item('Cash and Cash Equivalents', balance_sheet.cash_and_cash_equivalents)
        write_line_item('Short-term Investments', balance_sheet.short_term_investments)
        write_line_item('Accounts Receivable (Net)', balance_sheet.accounts_receivable_net)
        write_line_item('Inventory', balance_sheet.inventory_total)
        write_line_item('Total Current Assets', balance_sheet.total_current_assets)
        write_line_item('Property, Plant & Equipment (Net)', balance_sheet.property_plant_equipment_net)
        write_line_item('Goodwill', balance_sheet.goodwill)
        write_line_item('Intangible Assets (Net)', balance_sheet.intangible_assets_net)
        write_line_item('Total Assets', balance_sheet.total_assets)
        write_line_item('Accounts Payable', balance_sheet.accounts_payable)
        write_line_item('Short-term Debt', balance_sheet.short_term_debt)
        write_line_item('Total Current Liabilities', balance_sheet.total_current_liabilities)
        write_line_item('Long-term Debt', balance_sheet.long_term_debt)
        write_line_item('Total Liabilities', balance_sheet.total_liabilities)
        write_line_item('Common Stock', balance_sheet.common_stock)
        write_line_item('Retained Earnings', balance_sheet.retained_earnings)
        write_line_item('Total Stockholders Equity', balance_sheet.total_stockholders_equity)
        write_line_item('Total Liabilities and Equity', balance_sheet.total_liabilities_and_equity)
    
    def _write_income_statement_csv(
        self,
        output: io.StringIO,
        income_statement: IncomeStatementSchema,
        metadata: DocumentMetadata
    ):
        """Write income statement data to CSV"""
        writer = csv.writer(output)
        
        # Header
        writer.writerow(['INCOME STATEMENT'])
        writer.writerow(['Line Item', 'Current Period', 'Prior Period', 'Two Years Prior', 'Currency', 'Scale'])
        
        # Helper function to extract values
        def write_line_item(name: str, item):
            if item:
                current = item.current_period.value if item.current_period else ''
                prior = item.prior_period.value if item.prior_period else ''
                two_prior = item.two_years_prior.value if item.two_years_prior else ''
                currency = item.current_period.currency if item.current_period else income_statement.currency
                scale = item.current_period.scale if item.current_period else income_statement.scale
                writer.writerow([name, current, prior, two_prior, currency, scale])
        
        # Write income statement line items (using common fields)
        write_line_item('Revenue', getattr(income_statement, 'revenue', None))
        write_line_item('Cost of Revenue', getattr(income_statement, 'cost_of_revenue', None))
        write_line_item('Gross Profit', getattr(income_statement, 'gross_profit', None))
        write_line_item('Operating Expenses', getattr(income_statement, 'total_operating_expenses', None))
        write_line_item('Operating Income', getattr(income_statement, 'operating_income', None))
        write_line_item('Net Income', getattr(income_statement, 'net_income', None))
    
    def _write_cash_flow_csv(
        self,
        output: io.StringIO,
        cash_flow: CashFlowStatementSchema,
        metadata: DocumentMetadata
    ):
        """Write cash flow statement data to CSV"""
        writer = csv.writer(output)
        
        # Header
        writer.writerow(['CASH FLOW STATEMENT'])
        writer.writerow(['Line Item', 'Current Period', 'Prior Period', 'Two Years Prior', 'Currency', 'Scale'])
        
        # Helper function to extract values
        def write_line_item(name: str, item):
            if item:
                current = item.current_period.value if item.current_period else ''
                prior = item.prior_period.value if item.prior_period else ''
                two_prior = item.two_years_prior.value if item.two_years_prior else ''
                currency = item.current_period.currency if item.current_period else cash_flow.currency
                scale = item.current_period.scale if item.current_period else cash_flow.scale
                writer.writerow([name, current, prior, two_prior, currency, scale])
        
        # Write cash flow line items (using common fields)
        write_line_item('Net Income', getattr(cash_flow, 'net_income', None))
        write_line_item('Operating Cash Flow', getattr(cash_flow, 'net_cash_from_operating_activities', None))
        write_line_item('Investing Cash Flow', getattr(cash_flow, 'net_cash_from_investing_activities', None))
        write_line_item('Financing Cash Flow', getattr(cash_flow, 'net_cash_from_financing_activities', None))
        write_line_item('Net Change in Cash', getattr(cash_flow, 'net_change_in_cash', None))
    
    def _create_metadata_sheet(
        self,
        wb: Workbook,
        metadata: DocumentMetadata,
        include_validation_details: bool,
        sheet_name: str = "Metadata"
    ):
        """Create metadata sheet in Excel workbook"""
        ws = wb.create_sheet(title=sheet_name)
        
        # Header styling
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        
        # Add headers
        ws['A1'] = 'Field'
        ws['B1'] = 'Value'
        ws['A1'].font = header_font
        ws['A1'].fill = header_fill
        ws['B1'].font = header_font
        ws['B1'].fill = header_fill
        
        # Add metadata rows
        row = 2
        metadata_fields = [
            ('Document ID', metadata.document_id),
            ('Document Title', metadata.document_title or ''),
            ('Company Name', metadata.company_name or ''),
            ('Company Ticker', metadata.company_ticker or ''),
            ('Filing Date', metadata.filing_date.isoformat() if metadata.filing_date else ''),
            ('Filing Type', metadata.filing_type or ''),
            ('Period Ended On', metadata.period_ended_on.isoformat() if metadata.period_ended_on else ''),
            ('Period Type', metadata.period_type or ''),
            ('Language', metadata.language),
            ('Currency', metadata.currency_presentation or ''),
            ('Preliminary Flag', metadata.preliminary_flag),
            ('Amendment Flag', metadata.amendment_flag),
            ('Audit Report Indicator', metadata.audit_report_indicator),
            ('Confidence Score', metadata.confidence_score or ''),
            ('Quality Score', metadata.quality_score or ''),
        ]
        
        if include_validation_details:
            metadata_fields.extend([
                ('Validation Errors', '; '.join(metadata.validation_errors)),
                ('Validation Warnings', '; '.join(metadata.validation_warnings))
            ])
        
        for field, value in metadata_fields:
            ws[f'A{row}'] = field
            ws[f'B{row}'] = value
            row += 1
        
        # Auto-adjust column widths
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 50
    
    def _create_balance_sheet_sheet(
        self,
        wb: Workbook,
        balance_sheet: BalanceSheetSchema,
        metadata: DocumentMetadata,
        sheet_name: str = "Balance Sheet"
    ):
        """Create balance sheet sheet in Excel workbook"""
        ws = wb.create_sheet(title=sheet_name)
        
        # Headers
        headers = ['Line Item', 'Current Period', 'Prior Period', 'Two Years Prior', 'Currency', 'Scale']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        
        # Add balance sheet data
        row = 2
        balance_sheet_items = [
            ('Cash and Cash Equivalents', balance_sheet.cash_and_cash_equivalents),
            ('Short-term Investments', balance_sheet.short_term_investments),
            ('Accounts Receivable (Net)', balance_sheet.accounts_receivable_net),
            ('Inventory', balance_sheet.inventory_total),
            ('Total Current Assets', balance_sheet.total_current_assets),
            ('Property, Plant & Equipment (Net)', balance_sheet.property_plant_equipment_net),
            ('Goodwill', balance_sheet.goodwill),
            ('Intangible Assets (Net)', balance_sheet.intangible_assets_net),
            ('Total Assets', balance_sheet.total_assets),
            ('Accounts Payable', balance_sheet.accounts_payable),
            ('Short-term Debt', balance_sheet.short_term_debt),
            ('Total Current Liabilities', balance_sheet.total_current_liabilities),
            ('Long-term Debt', balance_sheet.long_term_debt),
            ('Total Liabilities', balance_sheet.total_liabilities),
            ('Common Stock', balance_sheet.common_stock),
            ('Retained Earnings', balance_sheet.retained_earnings),
            ('Total Stockholders Equity', balance_sheet.total_stockholders_equity),
            ('Total Liabilities and Equity', balance_sheet.total_liabilities_and_equity),
        ]
        
        for name, item in balance_sheet_items:
            if item:
                ws.cell(row=row, column=1, value=name)
                ws.cell(row=row, column=2, value=item.current_period.value if item.current_period else '')
                ws.cell(row=row, column=3, value=item.prior_period.value if item.prior_period else '')
                ws.cell(row=row, column=4, value=item.two_years_prior.value if item.two_years_prior else '')
                ws.cell(row=row, column=5, value=item.current_period.currency if item.current_period else balance_sheet.currency)
                ws.cell(row=row, column=6, value=item.current_period.scale if item.current_period else balance_sheet.scale)
                row += 1
        
        # Auto-adjust column widths
        for col in range(1, 7):
            ws.column_dimensions[chr(64 + col)].width = 20
    
    def _create_income_statement_sheet(
        self,
        wb: Workbook,
        income_statement: IncomeStatementSchema,
        metadata: DocumentMetadata,
        sheet_name: str = "Income Statement"
    ):
        """Create income statement sheet in Excel workbook"""
        ws = wb.create_sheet(title=sheet_name)
        
        # Headers
        headers = ['Line Item', 'Current Period', 'Prior Period', 'Two Years Prior', 'Currency', 'Scale']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        
        # Add income statement data
        row = 2
        income_items = [
            ('Revenue', getattr(income_statement, 'revenue', None)),
            ('Cost of Revenue', getattr(income_statement, 'cost_of_revenue', None)),
            ('Gross Profit', getattr(income_statement, 'gross_profit', None)),
            ('Operating Expenses', getattr(income_statement, 'total_operating_expenses', None)),
            ('Operating Income', getattr(income_statement, 'operating_income', None)),
            ('Net Income', getattr(income_statement, 'net_income', None)),
        ]
        
        for name, item in income_items:
            if item:
                ws.cell(row=row, column=1, value=name)
                ws.cell(row=row, column=2, value=item.current_period.value if item.current_period else '')
                ws.cell(row=row, column=3, value=item.prior_period.value if item.prior_period else '')
                ws.cell(row=row, column=4, value=item.two_years_prior.value if item.two_years_prior else '')
                ws.cell(row=row, column=5, value=item.current_period.currency if item.current_period else income_statement.currency)
                ws.cell(row=row, column=6, value=item.current_period.scale if item.current_period else income_statement.scale)
                row += 1
        
        # Auto-adjust column widths
        for col in range(1, 7):
            ws.column_dimensions[chr(64 + col)].width = 20
    
    def _create_cash_flow_sheet(
        self,
        wb: Workbook,
        cash_flow: CashFlowStatementSchema,
        metadata: DocumentMetadata,
        sheet_name: str = "Cash Flow"
    ):
        """Create cash flow sheet in Excel workbook"""
        ws = wb.create_sheet(title=sheet_name)
        
        # Headers
        headers = ['Line Item', 'Current Period', 'Prior Period', 'Two Years Prior', 'Currency', 'Scale']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        
        # Add cash flow data
        row = 2
        cash_flow_items = [
            ('Net Income', getattr(cash_flow, 'net_income', None)),
            ('Operating Cash Flow', getattr(cash_flow, 'net_cash_from_operating_activities', None)),
            ('Investing Cash Flow', getattr(cash_flow, 'net_cash_from_investing_activities', None)),
            ('Financing Cash Flow', getattr(cash_flow, 'net_cash_from_financing_activities', None)),
            ('Net Change in Cash', getattr(cash_flow, 'net_change_in_cash', None)),
        ]
        
        for name, item in cash_flow_items:
            if item:
                ws.cell(row=row, column=1, value=name)
                ws.cell(row=row, column=2, value=item.current_period.value if item.current_period else '')
                ws.cell(row=row, column=3, value=item.prior_period.value if item.prior_period else '')
                ws.cell(row=row, column=4, value=item.two_years_prior.value if item.two_years_prior else '')
                ws.cell(row=row, column=5, value=item.current_period.currency if item.current_period else cash_flow.currency)
                ws.cell(row=row, column=6, value=item.current_period.scale if item.current_period else cash_flow.scale)
                row += 1
        
        # Auto-adjust column widths
        for col in range(1, 7):
            ws.column_dimensions[chr(64 + col)].width = 20
    
    def _create_batch_summary_sheet(self, wb: Workbook, documents: List[DocIQExtractionResult]):
        """Create batch summary sheet"""
        ws = wb.create_sheet(title="Batch Summary")
        
        # Headers
        headers = ['Document ID', 'Company', 'Filing Type', 'Filing Date', 'Period Type', 'Status', 'Confidence']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        
        # Add document summary data
        for row, doc in enumerate(documents, 2):
            ws.cell(row=row, column=1, value=doc.document_id)
            ws.cell(row=row, column=2, value=doc.document_metadata.company_name or '')
            ws.cell(row=row, column=3, value=doc.document_metadata.filing_type or '')
            ws.cell(row=row, column=4, value=doc.document_metadata.filing_date.isoformat() if doc.document_metadata.filing_date else '')
            ws.cell(row=row, column=5, value=doc.document_metadata.period_type or '')
            ws.cell(row=row, column=6, value=doc.status)
            ws.cell(row=row, column=7, value=doc.document_metadata.confidence_score or '')
        
        # Auto-adjust column widths
        for col in range(1, 8):
            ws.column_dimensions[chr(64 + col)].width = 15
    
    def _create_aggregated_metadata_sheet(self, wb: Workbook, documents: List[DocIQExtractionResult]):
        """Create aggregated metadata sheet"""
        ws = wb.create_sheet(title="Aggregated Metadata")
        
        # Calculate aggregated statistics
        total_docs = len(documents)
        filing_types = {}
        companies = {}
        languages = {}
        currencies = {}
        
        for doc in documents:
            metadata = doc.document_metadata
            
            # Filing types
            filing_type = metadata.filing_type or 'Unknown'
            filing_types[filing_type] = filing_types.get(filing_type, 0) + 1
            
            # Companies
            company = metadata.company_name or 'Unknown'
            companies[company] = companies.get(company, 0) + 1
            
            # Languages
            language = metadata.language
            languages[language] = languages.get(language, 0) + 1
            
            # Currencies
            currency = metadata.currency_presentation or 'Unknown'
            currencies[currency] = currencies.get(currency, 0) + 1
        
        # Write aggregated data
        row = 1
        ws.cell(row=row, column=1, value="Metric")
        ws.cell(row=row, column=2, value="Value")
        ws.cell(row=row, column=3, value="Count")
        
        row += 1
        ws.cell(row=row, column=1, value="Total Documents")
        ws.cell(row=row, column=2, value=total_docs)
        
        row += 2
        ws.cell(row=row, column=1, value="Filing Types")
        for filing_type, count in filing_types.items():
            row += 1
            ws.cell(row=row, column=2, value=filing_type)
            ws.cell(row=row, column=3, value=count)
        
        row += 2
        ws.cell(row=row, column=1, value="Companies")
        for company, count in companies.items():
            row += 1
            ws.cell(row=row, column=2, value=company)
            ws.cell(row=row, column=3, value=count)
        
        # Auto-adjust column widths
        for col in range(1, 4):
            ws.column_dimensions[chr(64 + col)].width = 25
    
    def _create_aggregated_metadata_csv(self, documents: List[DocIQExtractionResult]) -> str:
        """Create aggregated metadata CSV"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Calculate statistics
        total_docs = len(documents)
        filing_types = {}
        companies = {}
        
        for doc in documents:
            metadata = doc.document_metadata
            filing_type = metadata.filing_type or 'Unknown'
            filing_types[filing_type] = filing_types.get(filing_type, 0) + 1
            
            company = metadata.company_name or 'Unknown'
            companies[company] = companies.get(company, 0) + 1
        
        # Write data
        writer.writerow(['AGGREGATED METADATA'])
        writer.writerow(['Total Documents', total_docs])
        writer.writerow([])
        
        writer.writerow(['Filing Types'])
        writer.writerow(['Type', 'Count'])
        for filing_type, count in filing_types.items():
            writer.writerow([filing_type, count])
        
        writer.writerow([])
        writer.writerow(['Companies'])
        writer.writerow(['Company', 'Count'])
        for company, count in companies.items():
            writer.writerow([company, count])
        
        return output.getvalue()
    
    def _create_batch_summary_csv(self, documents: List[DocIQExtractionResult]) -> str:
        """Create batch summary CSV"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Headers
        writer.writerow(['Document ID', 'Company', 'Filing Type', 'Filing Date', 'Period Type', 'Status', 'Confidence'])
        
        # Data
        for doc in documents:
            writer.writerow([
                doc.document_id,
                doc.document_metadata.company_name or '',
                doc.document_metadata.filing_type or '',
                doc.document_metadata.filing_date.isoformat() if doc.document_metadata.filing_date else '',
                doc.document_metadata.period_type or '',
                doc.status,
                doc.document_metadata.confidence_score or ''
            ])
        
        return output.getvalue()
    
    def _create_aggregated_metadata_dict(self, documents: List[DocIQExtractionResult]) -> Dict[str, Any]:
        """Create aggregated metadata dictionary"""
        total_docs = len(documents)
        filing_types = {}
        companies = {}
        languages = {}
        currencies = {}
        
        for doc in documents:
            metadata = doc.document_metadata
            
            filing_type = metadata.filing_type or 'Unknown'
            filing_types[filing_type] = filing_types.get(filing_type, 0) + 1
            
            company = metadata.company_name or 'Unknown'
            companies[company] = companies.get(company, 0) + 1
            
            language = metadata.language
            languages[language] = languages.get(language, 0) + 1
            
            currency = metadata.currency_presentation or 'Unknown'
            currencies[currency] = currencies.get(currency, 0) + 1
        
        return {
            'total_documents': total_docs,
            'filing_types': filing_types,
            'companies': companies,
            'languages': languages,
            'currencies': currencies,
            'aggregation_timestamp': datetime.utcnow().isoformat()
        }
    
    def _serialize_metadata(self, metadata: DocumentMetadata, include_validation_details: bool) -> Dict[str, Any]:
        """Serialize metadata to dictionary"""
        data = metadata.model_dump()
        
        # Convert dates to ISO format
        for field in ['filing_date', 'period_ended_on', 'period_start_date', 'original_filing_date', 'audit_report_date']:
            if data.get(field):
                data[field] = data[field].isoformat() if hasattr(data[field], 'isoformat') else str(data[field])
        
        # Convert datetime to ISO format
        if data.get('extraction_timestamp'):
            data['extraction_timestamp'] = data['extraction_timestamp'].isoformat() if hasattr(data['extraction_timestamp'], 'isoformat') else str(data['extraction_timestamp'])
        
        if not include_validation_details:
            data.pop('validation_errors', None)
            data.pop('validation_warnings', None)
        
        return data
    
    def _serialize_financial_statement(self, statement) -> Dict[str, Any]:
        """Serialize financial statement to dictionary"""
        return statement.model_dump() if hasattr(statement, 'model_dump') else {}
    
    def _json_serializer(self, obj):
        """Custom JSON serializer for special types"""
        if isinstance(obj, (date, datetime)):
            return obj.isoformat()
        elif isinstance(obj, Decimal):
            return float(obj)
        raise TypeError(f"Object of type {type(obj)} is not JSON serializable")