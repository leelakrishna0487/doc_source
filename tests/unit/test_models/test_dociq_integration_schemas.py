"""
Unit tests for DocIQ integration schemas including extraction results, change detection, and Q&A.
Tests comprehensive validation and integration functionality.
"""

import pytest
from decimal import Decimal
from datetime import date, datetime
from app.models.pydantic.financial_models import (
    DocIQExtractionResult,
    ExtractionMetadata,
    ExtractionStatus,
    ValidationIssue,
    ValidationSeverity,
    ChangeDetectionResult,
    FinancialChange,
    ChangeType,
    ChangeSignificance,
    QAAnswer,
    CitationSource,
    DocumentVersion,
    DocumentVersionHistory,
    SchemaVersion,
    DocumentMetadata,
    FilingType,
    BalanceSheetSchema,
    IncomeStatementSchema,
    CashFlowStatementSchema,
    BalanceSheetLineItem,
    IncomeStatementLineItem,
    CashFlowLineItem,
    FinancialAmount,
    CurrencyCode
)


class TestExtractionMetadata:
    """Test ExtractionMetadata model"""
    
    def test_create_extraction_metadata_minimal(self):
        """Test creating extraction metadata with minimal data"""
        metadata = ExtractionMetadata(model_used="gpt-4")
        assert metadata.model_used == "gpt-4"
        assert metadata.agent_version == "2.0.0"
        assert metadata.model_provider == "openai"
        assert metadata.validation_passed is False
        assert len(metadata.validation_issues) == 0
        assert isinstance(metadata.extraction_timestamp, datetime)
    
    def test_add_validation_issue(self):
        """Test adding validation issues and counter updates"""
        metadata = ExtractionMetadata(model_used="gpt-4")
        
        # Add critical issue
        metadata.add_validation_issue(
            ValidationSeverity.CRITICAL,
            "BALANCE_EQUATION_FAILED",
            "Balance sheet equation does not balance",
            field_path="balance_sheet.total_assets",
            suggested_fix="Review asset calculations"
        )
        
        assert len(metadata.validation_issues) == 1
        assert metadata.critical_issues_count == 1
        assert metadata.error_issues_count == 0
        assert metadata.has_critical_issues() is True
        
        # Add error issue
        metadata.add_validation_issue(
            ValidationSeverity.ERROR,
            "MISSING_REQUIRED_FIELD",
            "Net income is missing from income statement"
        )
        
        assert len(metadata.validation_issues) == 2
        assert metadata.critical_issues_count == 1
        assert metadata.error_issues_count == 1
        
        # Add warning issue
        metadata.add_validation_issue(
            ValidationSeverity.WARNING,
            "UNUSUAL_VALUE",
            "Gross margin appears unusually high"
        )
        
        assert len(metadata.validation_issues) == 3
        assert metadata.warning_issues_count == 1
    
    def test_calculate_overall_confidence(self):
        """Test overall confidence calculation"""
        metadata = ExtractionMetadata(
            model_used="gpt-4",
            balance_sheet_confidence=0.9,
            income_statement_confidence=0.85,
            cash_flow_confidence=0.8,
            metadata_confidence=0.95
        )
        
        overall = metadata.calculate_overall_confidence()
        expected = (0.9 + 0.85 + 0.8 + 0.95) / 4
        assert overall == expected
        assert metadata.overall_confidence_score == expected
    
    def test_calculate_overall_confidence_partial(self):
        """Test overall confidence calculation with partial data"""
        metadata = ExtractionMetadata(
            model_used="gpt-4",
            balance_sheet_confidence=0.9,
            income_statement_confidence=0.85
            # Missing cash_flow_confidence and metadata_confidence
        )
        
        overall = metadata.calculate_overall_confidence()
        expected = (0.9 + 0.85) / 2
        assert overall == expected


class TestDocIQExtractionResult:
    """Test DocIQExtractionResult model"""
    
    def create_sample_extraction_result(self) -> DocIQExtractionResult:
        """Create a sample extraction result for testing"""
        document_metadata = DocumentMetadata(document_id="DOC-001")
        extraction_metadata = ExtractionMetadata(model_used="gpt-4")
        
        return DocIQExtractionResult(
            document_id="DOC-001",
            extraction_id="EXT-001",
            document_metadata=document_metadata,
            extraction_metadata=extraction_metadata,
            status=ExtractionStatus.COMPLETED
        )
    
    def test_create_extraction_result_minimal(self):
        """Test creating extraction result with minimal data"""
        document_metadata = DocumentMetadata(document_id="DOC-001")
        extraction_metadata = ExtractionMetadata(model_used="gpt-4")
        
        result = DocIQExtractionResult(
            document_id="DOC-001",
            extraction_id="EXT-001",
            document_metadata=document_metadata,
            extraction_metadata=extraction_metadata
        )
        
        assert result.document_id == "DOC-001"
        assert result.extraction_id == "EXT-001"
        assert result.status == ExtractionStatus.PENDING
        assert result.schema_version == "2.0.0"
        assert isinstance(result.created_at, datetime)
    
    def test_validate_cross_statement_consistency(self):
        """Test cross-statement consistency validation"""
        result = self.create_sample_extraction_result()
        
        # Add income statement and cash flow with matching net income
        result.income_statement = IncomeStatementSchema(
            net_income=IncomeStatementLineItem(
                name="Net Income",
                current_period=FinancialAmount(value=Decimal('100000'))
            )
        )
        
        result.cash_flow_statement = CashFlowStatementSchema(
            net_income=CashFlowLineItem(
                name="Net Income",
                current_period=FinancialAmount(value=Decimal('100000'))
            )
        )
        
        validation_results = result.validate_cross_statement_consistency()
        
        assert validation_results["overall_consistent"] is True
        assert "net_income_consistency" in validation_results["checks_performed"]
        assert len(validation_results["issues_found"]) == 0
    
    def test_validate_cross_statement_consistency_mismatch(self):
        """Test cross-statement consistency validation with mismatch"""
        result = self.create_sample_extraction_result()
        
        # Add income statement and cash flow with mismatched net income
        result.income_statement = IncomeStatementSchema(
            net_income=IncomeStatementLineItem(
                name="Net Income",
                current_period=FinancialAmount(value=Decimal('100000'))
            )
        )
        
        result.cash_flow_statement = CashFlowStatementSchema(
            net_income=CashFlowLineItem(
                name="Net Income",
                current_period=FinancialAmount(value=Decimal('95000'))  # 5% difference
            )
        )
        
        validation_results = result.validate_cross_statement_consistency(tolerance=0.01)  # 1% tolerance
        
        assert validation_results["overall_consistent"] is False
        assert len(validation_results["issues_found"]) == 1
        assert "net_income_consistency" in validation_results["issues_found"][0]["check"]
    
    def test_get_extraction_summary(self):
        """Test extraction summary generation"""
        result = self.create_sample_extraction_result()
        result.status = ExtractionStatus.COMPLETED
        result.extraction_metadata.overall_confidence_score = 0.92
        result.extraction_metadata.validation_passed = True
        result.extraction_metadata.extraction_duration_seconds = 45.5
        result.extraction_metadata.total_tokens_used = 8500
        
        # Add financial statements
        result.balance_sheet = BalanceSheetSchema()
        result.income_statement = IncomeStatementSchema()
        
        summary = result.get_extraction_summary()
        
        assert summary["document_id"] == "DOC-001"
        assert summary["extraction_id"] == "EXT-001"
        assert summary["status"] == ExtractionStatus.COMPLETED
        assert summary["statements_extracted"]["balance_sheet"] is True
        assert summary["statements_extracted"]["income_statement"] is True
        assert summary["statements_extracted"]["cash_flow_statement"] is False
        assert summary["confidence_scores"]["overall"] == 0.92
        assert summary["validation"]["passed"] is True
        assert summary["processing"]["duration_seconds"] == 45.5
        assert summary["processing"]["tokens_used"] == 8500


class TestFinancialChange:
    """Test FinancialChange model"""
    
    def test_create_financial_change(self):
        """Test creating a financial change"""
        change = FinancialChange(
            field_name="total_revenue",
            change_type=ChangeType.MODIFICATION,
            significance=ChangeSignificance.SIGNIFICANT,
            old_value=Decimal('1000000'),
            new_value=Decimal('1200000'),
            absolute_change=Decimal('200000'),
            percentage_change=20.0,
            statement_type="income_statement",
            period="2023",
            currency=CurrencyCode.USD,
            impact_assessment="Revenue increased significantly, indicating business growth",
            potential_reasons=["Market expansion", "New product launches"],
            requires_attention=True,
            detection_confidence=0.95
        )
        
        assert change.field_name == "total_revenue"
        assert change.change_type == ChangeType.MODIFICATION
        assert change.significance == ChangeSignificance.SIGNIFICANT
        assert change.absolute_change == Decimal('200000')
        assert change.percentage_change == 20.0
        assert change.requires_attention is True
        assert len(change.potential_reasons) == 2


class TestChangeDetectionResult:
    """Test ChangeDetectionResult model"""
    
    def test_create_change_detection_result(self):
        """Test creating change detection result"""
        result = ChangeDetectionResult(
            comparison_id="COMP-001",
            document_id_1="DOC-001",
            document_id_2="DOC-002",
            model_used="gpt-4"
        )
        
        assert result.comparison_id == "COMP-001"
        assert result.document_id_1 == "DOC-001"
        assert result.document_id_2 == "DOC-002"
        assert result.total_changes == 0
        assert result.significant_changes == 0
        assert result.material_changes == 0
        assert isinstance(result.comparison_timestamp, datetime)
    
    def test_add_change_and_counters(self):
        """Test adding changes and updating counters"""
        result = ChangeDetectionResult(
            comparison_id="COMP-001",
            document_id_1="DOC-001",
            document_id_2="DOC-002",
            model_used="gpt-4"
        )
        
        # Add significant change
        significant_change = FinancialChange(
            field_name="total_revenue",
            change_type=ChangeType.MODIFICATION,
            significance=ChangeSignificance.SIGNIFICANT,
            statement_type="income_statement"
        )
        
        result.add_change(significant_change)
        
        assert result.total_changes == 1
        assert result.significant_changes == 1
        assert result.material_changes == 0
        assert result.change_categories[ChangeType.MODIFICATION.value] == 1
        assert result.changes_by_statement["income_statement"] == 1
        assert result.changes_by_significance[ChangeSignificance.SIGNIFICANT.value] == 1
        assert len(result.income_statement_changes) == 1
        
        # Add material change
        material_change = FinancialChange(
            field_name="net_income",
            change_type=ChangeType.MODIFICATION,
            significance=ChangeSignificance.MATERIAL,
            statement_type="income_statement"
        )
        
        result.add_change(material_change)
        
        assert result.total_changes == 2
        assert result.significant_changes == 2  # Material is also significant
        assert result.material_changes == 1
        assert len(result.income_statement_changes) == 2
    
    def test_get_material_changes(self):
        """Test getting material changes across all statements"""
        result = ChangeDetectionResult(
            comparison_id="COMP-001",
            document_id_1="DOC-001",
            document_id_2="DOC-002",
            model_used="gpt-4"
        )
        
        # Add material changes to different statements
        material_change_1 = FinancialChange(
            field_name="total_assets",
            change_type=ChangeType.MODIFICATION,
            significance=ChangeSignificance.MATERIAL,
            statement_type="balance_sheet"
        )
        
        material_change_2 = FinancialChange(
            field_name="net_income",
            change_type=ChangeType.MODIFICATION,
            significance=ChangeSignificance.MATERIAL,
            statement_type="income_statement"
        )
        
        minor_change = FinancialChange(
            field_name="other_income",
            change_type=ChangeType.MODIFICATION,
            significance=ChangeSignificance.MINOR,
            statement_type="income_statement"
        )
        
        result.add_change(material_change_1)
        result.add_change(material_change_2)
        result.add_change(minor_change)
        
        material_changes = result.get_material_changes()
        assert len(material_changes) == 2
        assert all(c.significance == ChangeSignificance.MATERIAL for c in material_changes)


class TestQAAnswer:
    """Test QAAnswer model"""
    
    def test_create_qa_answer(self):
        """Test creating Q&A answer"""
        answer = QAAnswer(
            question_id="Q-001",
            question="What was the company's revenue in 2023?",
            answer="The company's revenue in 2023 was $1.2 billion, representing a 20% increase from the previous year.",
            confidence_score=0.92,
            model_used="gpt-4"
        )
        
        assert answer.question_id == "Q-001"
        assert answer.confidence_score == 0.92
        assert answer.model_used == "gpt-4"
        assert len(answer.citations) == 0
        assert len(answer.source_documents) == 0
        assert isinstance(answer.timestamp, datetime)
    
    def test_add_citation(self):
        """Test adding citations to Q&A answer"""
        answer = QAAnswer(
            question_id="Q-001",
            question="What was the company's revenue in 2023?",
            answer="The company's revenue in 2023 was $1.2 billion.",
            confidence_score=0.92,
            model_used="gpt-4"
        )
        
        answer.add_citation(
            document_id="DOC-001",
            page_number=25,
            section="Income Statement",
            text_excerpt="Total Revenue: $1,200,000 thousand",
            confidence=0.95
        )
        
        assert len(answer.citations) == 1
        assert len(answer.source_documents) == 1
        assert answer.source_documents[0] == "DOC-001"
        
        citation = answer.citations[0]
        assert citation.document_id == "DOC-001"
        assert citation.page_number == 25
        assert citation.section == "Income Statement"
        assert citation.confidence_score == 0.95
        
        # Add another citation from same document
        answer.add_citation(
            document_id="DOC-001",
            page_number=26,
            section="Notes to Financial Statements"
        )
        
        assert len(answer.citations) == 2
        assert len(answer.source_documents) == 1  # Should not duplicate document ID
    
    def test_qa_answer_with_feedback(self):
        """Test Q&A answer with user feedback"""
        answer = QAAnswer(
            question_id="Q-001",
            question="What was the company's revenue in 2023?",
            answer="The company's revenue in 2023 was $1.2 billion.",
            confidence_score=0.92,
            model_used="gpt-4",
            user_rating=4,
            user_feedback="Good answer but could include more context about growth drivers",
            feedback_timestamp=datetime.utcnow()
        )
        
        assert answer.user_rating == 4
        assert "growth drivers" in answer.user_feedback
        assert answer.feedback_timestamp is not None


class TestDocumentVersion:
    """Test DocumentVersion model"""
    
    def test_create_document_version(self):
        """Test creating document version"""
        version = DocumentVersion(
            version_id="VER-001",
            document_id="DOC-001",
            version_number=1,
            version_type="original",
            extraction_result_id="EXT-001",
            file_path="/documents/doc-001-v1.pdf",
            file_hash="sha256:abc123",
            created_by="system"
        )
        
        assert version.version_id == "VER-001"
        assert version.document_id == "DOC-001"
        assert version.version_number == 1
        assert version.version_type == "original"
        assert version.is_current is True
        assert version.is_archived is False
        assert isinstance(version.version_date, datetime)


class TestDocumentVersionHistory:
    """Test DocumentVersionHistory model"""
    
    def test_create_version_history(self):
        """Test creating document version history"""
        history = DocumentVersionHistory(document_id="DOC-001")
        
        assert history.document_id == "DOC-001"
        assert len(history.versions) == 0
        assert history.current_version_id is None
    
    def test_add_version(self):
        """Test adding versions to history"""
        history = DocumentVersionHistory(document_id="DOC-001")
        
        # Add first version
        version1 = DocumentVersion(
            version_id="VER-001",
            document_id="DOC-001",
            version_number=1,
            version_type="original"
        )
        
        history.add_version(version1)
        
        assert len(history.versions) == 1
        assert history.current_version_id == "VER-001"
        assert version1.is_current is True
        
        # Add second version (amendment)
        version2 = DocumentVersion(
            version_id="VER-002",
            document_id="DOC-001",
            version_number=2,
            version_type="amendment",
            supersedes_version_id="VER-001"
        )
        
        history.add_version(version2)
        
        assert len(history.versions) == 2
        assert history.current_version_id == "VER-002"
        assert version1.is_current is False  # Should be updated
        assert version2.is_current is True
    
    def test_get_current_version(self):
        """Test getting current version"""
        history = DocumentVersionHistory(document_id="DOC-001")
        
        # No versions yet
        current = history.get_current_version()
        assert current is None
        
        # Add version
        version = DocumentVersion(
            version_id="VER-001",
            document_id="DOC-001",
            version_number=1,
            version_type="original"
        )
        
        history.add_version(version)
        
        current = history.get_current_version()
        assert current is not None
        assert current.version_id == "VER-001"
    
    def test_get_version_by_id(self):
        """Test getting version by ID"""
        history = DocumentVersionHistory(document_id="DOC-001")
        
        version = DocumentVersion(
            version_id="VER-001",
            document_id="DOC-001",
            version_number=1,
            version_type="original"
        )
        
        history.add_version(version)
        
        found_version = history.get_version_by_id("VER-001")
        assert found_version is not None
        assert found_version.version_id == "VER-001"
        
        not_found = history.get_version_by_id("VER-999")
        assert not_found is None


class TestSchemaVersion:
    """Test SchemaVersion model"""
    
    def test_create_schema_version(self):
        """Test creating schema version"""
        schema_version = SchemaVersion(
            schema_name="DocIQ Financial Models",
            version="2.0.0",
            release_date=date(2024, 1, 15),
            backward_compatible=False,
            migration_required=True,
            deprecated_fields=["old_field_1", "old_field_2"],
            new_fields=["new_field_1", "new_field_2"],
            migration_script="migrate_v1_to_v2.py",
            migration_notes="Major update with breaking changes"
        )
        
        assert schema_version.schema_name == "DocIQ Financial Models"
        assert schema_version.version == "2.0.0"
        assert schema_version.backward_compatible is False
        assert schema_version.migration_required is True
        assert len(schema_version.deprecated_fields) == 2
        assert len(schema_version.new_fields) == 2
    
    def test_get_current_version(self):
        """Test getting current schema version"""
        current = SchemaVersion.get_current_version()
        
        assert current.schema_name == "DocIQ Financial Models"
        assert current.version == "2.0.0"
        assert current.release_date == date.today()
        assert current.migration_required is True
        assert len(current.new_fields) > 0


class TestIntegrationScenarios:
    """Test integration scenarios across multiple schemas"""
    
    def test_complete_extraction_workflow(self):
        """Test complete extraction workflow with all components"""
        # Create document metadata
        doc_metadata = DocumentMetadata(
            document_id="DOC-001",
            company_name="Test Corp",
            filing_type=FilingType.FORM_10K
        )
        
        # Create extraction metadata with validation issues
        ext_metadata = ExtractionMetadata(model_used="gpt-4")
        ext_metadata.add_validation_issue(
            ValidationSeverity.WARNING,
            "UNUSUAL_RATIO",
            "Debt-to-equity ratio is unusually high"
        )
        ext_metadata.balance_sheet_confidence = 0.92
        ext_metadata.income_statement_confidence = 0.88
        ext_metadata.calculate_overall_confidence()
        
        # Create extraction result
        extraction_result = DocIQExtractionResult(
            document_id="DOC-001",
            extraction_id="EXT-001",
            document_metadata=doc_metadata,
            extraction_metadata=ext_metadata,
            status=ExtractionStatus.COMPLETED
        )
        
        # Add financial statements
        extraction_result.balance_sheet = BalanceSheetSchema()
        extraction_result.income_statement = IncomeStatementSchema()
        
        # Validate cross-statement consistency
        consistency_results = extraction_result.validate_cross_statement_consistency()
        
        # Get summary
        summary = extraction_result.get_extraction_summary()
        
        # Assertions
        assert extraction_result.status == ExtractionStatus.COMPLETED
        assert ext_metadata.overall_confidence_score == 0.9  # (0.92 + 0.88) / 2
        assert ext_metadata.warning_issues_count == 1
        assert summary["statements_extracted"]["balance_sheet"] is True
        assert summary["statements_extracted"]["income_statement"] is True
        assert consistency_results is not None
    
    def test_change_detection_workflow(self):
        """Test change detection workflow"""
        # Create change detection result
        change_result = ChangeDetectionResult(
            comparison_id="COMP-001",
            document_id_1="DOC-001",
            document_id_2="DOC-002",
            model_used="gpt-4"
        )
        
        # Add various types of changes
        revenue_change = FinancialChange(
            field_name="total_revenue",
            change_type=ChangeType.MODIFICATION,
            significance=ChangeSignificance.SIGNIFICANT,
            old_value=Decimal('1000000'),
            new_value=Decimal('1200000'),
            percentage_change=20.0,
            statement_type="income_statement"
        )
        
        asset_change = FinancialChange(
            field_name="total_assets",
            change_type=ChangeType.MODIFICATION,
            significance=ChangeSignificance.MATERIAL,
            old_value=Decimal('5000000'),
            new_value=Decimal('6000000'),
            percentage_change=20.0,
            statement_type="balance_sheet"
        )
        
        change_result.add_change(revenue_change)
        change_result.add_change(asset_change)
        
        # Get material changes
        material_changes = change_result.get_material_changes()
        
        # Assertions
        assert change_result.total_changes == 2
        assert change_result.significant_changes == 2
        assert change_result.material_changes == 1
        assert len(material_changes) == 1
        assert material_changes[0].field_name == "total_assets"
    
    def test_qa_workflow(self):
        """Test Q&A workflow with citations"""
        # Create Q&A answer
        qa_answer = QAAnswer(
            question_id="Q-001",
            question="What was the company's net income in 2023?",
            answer="The company's net income in 2023 was $150 million, representing a 25% increase from 2022.",
            confidence_score=0.94,
            model_used="gpt-4",
            completeness_score=0.9,
            relevance_score=0.96
        )
        
        # Add citations
        qa_answer.add_citation(
            document_id="DOC-001",
            page_number=28,
            section="Consolidated Statements of Income",
            text_excerpt="Net income: $150,000 thousand",
            confidence=0.98
        )
        
        qa_answer.add_citation(
            document_id="DOC-002",
            page_number=15,
            section="Management Discussion and Analysis",
            text_excerpt="Net income increased 25% year-over-year",
            confidence=0.92
        )
        
        # Add follow-up questions
        qa_answer.follow_up_questions = [
            "What were the main drivers of the income increase?",
            "How does this compare to industry averages?"
        ]
        
        # Assertions
        assert len(qa_answer.citations) == 2
        assert len(qa_answer.source_documents) == 2
        assert qa_answer.confidence_score == 0.94
        assert len(qa_answer.follow_up_questions) == 2