"""
DocIQ™ Orchestrator Agent with PydanticAI Integration

Intelligent workflow orchestrator for DocIQ™ document processing pipeline.
Uses PydanticAI for intelligent workflow management, parallel processing,
and comprehensive error handling.

Features:
- PydanticAI agent with structured workflow orchestration
- Document processing workflow with proper error handling
- Extraction orchestration with parallel processing capabilities
- Embedding generation and storage coordination
- Job management with unique identifiers and status updates
- Concurrent job management with configurable limits
- Job cancellation and cleanup functionality
- Comprehensive job logging and audit trails
"""

import os
import uuid
import asyncio
from typing import Dict, Any, List, Optional, Union, Tuple
from datetime import datetime, timezone
from pathlib import Path
from enum import Enum

from pydantic_ai import Agent
from pydantic_ai.tools import Tool
from pydantic import BaseModel, Field

from app.agents.base import BaseAgent, AgentStatus
from app.agents.dociq_financial_extraction_agent import DocIQFinancialExtractionAgent
from app.agents.embedding_agent import EmbeddingAgent
from app.agents.change_detection_agent import ChangeDetectionAgent
from app.agents.qa_agent import QAAgent
from app.models.pydantic.dociq_settings_models import DocIQSettingsModel
from app.models.pydantic.financial_models import DocIQExtractionResult
from app.services.dociq_settings_service import DocIQSettingsService
from app.db.chromadb_client import DocIQChromaDBClient
from app.db.mongodb import get_database
from app.utils.logger import get_logger
from app.utils.dociq_errors import DocIQProcessingError, DocIQErrorHandler


class DocIQJobType(str, Enum):
    """DocIQ™ job types"""
    DOCUMENT_UPLOAD = "document_upload"
    FINANCIAL_EXTRACTION = "financial_extraction"
    EMBEDDING_GENERATION = "embedding_generation"
    CHANGE_DETECTION = "change_detection"
    QA_PROCESSING = "qa_processing"
    FULL_PIPELINE = "full_pipeline"


class DocIQJobStatus(str, Enum):
    """DocIQ™ job status enumeration"""
    PENDING = "pending"
    STARTING = "starting"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class DocIQJobPriority(str, Enum):
    """DocIQ™ job priority levels"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class DocIQJobConfig(BaseModel):
    """Configuration for DocIQ™ job execution"""
    job_type: DocIQJobType
    priority: DocIQJobPriority = DocIQJobPriority.NORMAL
    document_paths: List[str] = Field(default_factory=list)
    document_ids: List[str] = Field(default_factory=list)
    extraction_options: Dict[str, Any] = Field(default_factory=dict)
    embedding_options: Dict[str, Any] = Field(default_factory=dict)
    comparison_options: Dict[str, Any] = Field(default_factory=dict)
    qa_options: Dict[str, Any] = Field(default_factory=dict)
    parallel_processing: bool = True
    max_concurrent_documents: int = 3
    timeout_seconds: int = 3600
    retry_attempts: int = 3
    created_by: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DocIQJobResult(BaseModel):
    """Result of DocIQ™ job execution"""
    job_id: str
    job_type: DocIQJobType
    status: DocIQJobStatus
    started_at: datetime
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    documents_processed: int = 0
    documents_successful: int = 0
    documents_failed: int = 0
    extraction_results: List[DocIQExtractionResult] = Field(default_factory=list)
    embedding_results: List[Dict[str, Any]] = Field(default_factory=list)
    comparison_results: List[Dict[str, Any]] = Field(default_factory=list)
    qa_results: List[Dict[str, Any]] = Field(default_factory=list)
    error_summary: Dict[str, Any] = Field(default_factory=dict)
    performance_metrics: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DocIQJobProgress(BaseModel):
    """Progress tracking for DocIQ™ jobs"""
    job_id: str
    current_step: str
    total_steps: int
    completed_steps: int
    current_document: Optional[str] = None
    documents_processed: int = 0
    total_documents: int = 0
    percentage: float = 0.0
    estimated_remaining_seconds: Optional[float] = None
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class DocIQOrchestrator(BaseAgent):
    """
    DocIQ™ orchestrator agent using PydanticAI for intelligent workflow management.
    
    This orchestrator provides:
    - Intelligent workflow orchestration using PydanticAI
    - Document processing workflow with proper error handling
    - Extraction orchestration with parallel processing capabilities
    - Embedding generation and storage coordination
    - Job management with unique identifiers and status updates
    - Concurrent job management with configurable limits
    - Job cancellation and cleanup functionality
    - Comprehensive job logging and audit trails
    """
    
    def __init__(self, settings: Optional[DocIQSettingsModel] = None):
        super().__init__("DocIQOrchestrator")
        
        # Store settings or use defaults
        self.settings = settings or DocIQSettingsModel()
        
        # Initialize logger
        self.logger = get_logger(self.name)
        
        # Job management
        self.active_jobs: Dict[str, Dict[str, Any]] = {}
        self.job_progress: Dict[str, DocIQJobProgress] = {}
        self.max_concurrent_jobs = self.settings.processing.max_concurrent_jobs
        
        # Initialize database connections
        self.db = None
        self.chromadb_client = None
        
        # Initialize agents
        self.extraction_agent = None
        self.embedding_agent = None
        self.change_detection_agent = None
        self.qa_agent = None
        
        # Initialize PydanticAI agent for workflow orchestration
        self.pydantic_agent = self._initialize_pydantic_agent()
        
        self.log_info(f"Initialized DocIQ™ orchestrator with max concurrent jobs: {self.max_concurrent_jobs}")
    
    async def _initialize_dependencies(self):
        """Initialize database connections and agents"""
        if self.db is None:
            self.db = await get_database()
        
        if self.chromadb_client is None:
            self.chromadb_client = DocIQChromaDBClient(
                host=self.settings.chromadb.host,
                port=self.settings.chromadb.port,
                persist_directory=self.settings.chromadb.persist_directory
            )
            await self.chromadb_client.initialize()
        
        # Initialize agents if not already done
        if self.extraction_agent is None:
            self.extraction_agent = DocIQFinancialExtractionAgent(self.settings)
        
        if self.embedding_agent is None:
            self.embedding_agent = EmbeddingAgent(self.chromadb_client, self.settings)
        
        if self.change_detection_agent is None:
            self.change_detection_agent = ChangeDetectionAgent(self.settings)
        
        if self.qa_agent is None:
            self.qa_agent = QAAgent(self.chromadb_client, self.settings)
    
    def _initialize_pydantic_agent(self) -> Agent:
        """Initialize PydanticAI agent with tools and configuration"""
        
        # Create model configuration based on settings
        model_config = f"{self.settings.llm.provider}:{self.settings.llm.model}"
        
        # Initialize agent with orchestration tools
        agent = Agent(
            model=model_config,
            output_type=DocIQJobResult,
            system_prompt=self._get_orchestration_system_prompt(),
            tools=[
                self._create_document_processing_tool(),
                self._create_extraction_tool(),
                self._create_embedding_tool(),
                self._create_change_detection_tool(),
                self._create_qa_tool(),
                self._create_job_management_tool()
            ]
        )
        
        return agent
    
    def _get_orchestration_system_prompt(self) -> str:
        """Get system prompt for workflow orchestration"""
        return """
You are an intelligent DocIQ™ workflow orchestrator responsible for managing complex document processing pipelines.

Your primary responsibilities:
1. Orchestrate multi-step document processing workflows
2. Coordinate between specialized agents (extraction, embedding, change detection, Q&A)
3. Manage parallel processing and resource allocation
4. Handle errors gracefully with appropriate retry logic
5. Track job progress and provide status updates
6. Optimize workflow execution based on document types and requirements

Key principles:
- Prioritize data quality and accuracy over speed
- Use parallel processing when beneficial but respect resource limits
- Provide detailed progress tracking and error reporting
- Implement intelligent retry logic for transient failures
- Coordinate agent interactions efficiently
- Maintain comprehensive audit trails

Available tools:
- document_processing: Handle document upload and validation
- financial_extraction: Extract structured financial data
- embedding_generation: Generate and store document embeddings
- change_detection: Compare documents and detect changes
- qa_processing: Process Q&A queries and generate answers
- job_management: Manage job lifecycle and status

When orchestrating workflows:
1. Validate input documents and configuration
2. Plan optimal execution strategy based on job type and resources
3. Execute workflow steps with appropriate error handling
4. Monitor progress and update status regularly
5. Coordinate between agents efficiently
6. Handle failures gracefully with retry logic
7. Generate comprehensive results and reports

Always prioritize reliability and data integrity in all operations.
"""
    
    async def execute(self, job_config: DocIQJobConfig, *args, **kwargs) -> DocIQJobResult:
        """
        Execute a DocIQ™ job with intelligent orchestration.
        
        Args:
            job_config: Configuration for the job to execute
            
        Returns:
            DocIQJobResult: Comprehensive job execution results
        """
        job_id = str(uuid.uuid4())
        self.set_job_id(job_id)
        
        await self.start()
        
        try:
            # Initialize dependencies
            await self._initialize_dependencies()
            
            self.set_status(AgentStatus.RUNNING)
            self.log_info(f"Starting DocIQ™ job: {job_id} (type: {job_config.job_type})")
            
            # Initialize job tracking
            job_start_time = datetime.now(timezone.utc)
            self.active_jobs[job_id] = {
                "config": job_config,
                "status": DocIQJobStatus.RUNNING,
                "start_time": job_start_time,
                "progress": DocIQJobProgress(
                    job_id=job_id,
                    current_step="initializing",
                    total_steps=self._calculate_total_steps(job_config),
                    completed_steps=0,
                    total_documents=len(job_config.document_paths) + len(job_config.document_ids)
                )
            }
            
            # Check concurrent job limits
            if len(self.active_jobs) > self.max_concurrent_jobs:
                raise DocIQProcessingError(
                    f"Maximum concurrent jobs limit reached: {self.max_concurrent_jobs}",
                    details={"active_jobs": len(self.active_jobs)}
                )
            
            # Use PydanticAI for intelligent workflow orchestration
            result = await self.pydantic_agent.run(
                user_prompt=f"Execute DocIQ™ job with configuration: {job_config.dict()}",
                message_history=[],
                deps={
                    'job_id': job_id,
                    'job_config': job_config,
                    'orchestrator': self
                }
            )
            
            # Update job completion
            job_end_time = datetime.now(timezone.utc)
            duration = (job_end_time - job_start_time).total_seconds()
            
            final_result = result.data
            final_result.completed_at = job_end_time
            final_result.duration_seconds = duration
            
            # Update job tracking
            self.active_jobs[job_id]["status"] = DocIQJobStatus.COMPLETED
            self.active_jobs[job_id]["end_time"] = job_end_time
            self.active_jobs[job_id]["result"] = final_result
            
            self.set_status(AgentStatus.COMPLETED)
            self._emit_event("job_completed", {
                "job_id": job_id,
                "job_type": job_config.job_type,
                "duration_seconds": duration,
                "documents_processed": final_result.documents_processed
            })
            
            self.log_info(f"DocIQ™ job completed: {job_id} in {duration:.2f}s")
            
            return final_result
            
        except Exception as e:
            self.log_error(f"DocIQ™ job failed: {job_id}", e)
            self.set_status(AgentStatus.FAILED)
            
            # Update job tracking
            if job_id in self.active_jobs:
                self.active_jobs[job_id]["status"] = DocIQJobStatus.FAILED
                self.active_jobs[job_id]["error"] = str(e)
            
            # Create error result
            error_result = DocIQJobResult(
                job_id=job_id,
                job_type=job_config.job_type,
                status=DocIQJobStatus.FAILED,
                started_at=job_start_time,
                completed_at=datetime.now(timezone.utc),
                error_summary={"error": str(e), "type": type(e).__name__}
            )
            
            DocIQErrorHandler.handle_exception(
                e,
                context={"job_id": job_id, "job_type": job_config.job_type},
                reraise=False
            )
            
            return error_result
            
        finally:
            await self.stop()
    
    def _calculate_total_steps(self, job_config: DocIQJobConfig) -> int:
        """Calculate total steps for progress tracking"""
        steps = 1  # Initialization
        
        if job_config.job_type in [DocIQJobType.FINANCIAL_EXTRACTION, DocIQJobType.FULL_PIPELINE]:
            steps += len(job_config.document_paths) + len(job_config.document_ids)
        
        if job_config.job_type in [DocIQJobType.EMBEDDING_GENERATION, DocIQJobType.FULL_PIPELINE]:
            steps += 1  # Embedding generation
        
        if job_config.job_type in [DocIQJobType.CHANGE_DETECTION, DocIQJobType.FULL_PIPELINE]:
            steps += 1  # Change detection
        
        if job_config.job_type in [DocIQJobType.QA_PROCESSING, DocIQJobType.FULL_PIPELINE]:
            steps += 1  # Q&A processing
        
        return steps
    
    def _create_document_processing_tool(self) -> Tool:
        """Create PydanticAI tool for document processing"""
        
        @Tool
        async def process_document(
            document_path: str,
            job_id: str,
            orchestrator: 'DocIQOrchestrator'
        ) -> Dict[str, Any]:
            """
            Process uploaded document and validate content.
            
            Args:
                document_path: Path to the document file
                job_id: Job identifier for tracking
                orchestrator: Reference to orchestrator instance
                
            Returns:
                Dict with processing results
            """
            try:
                orchestrator.log_info(f"Processing document: {document_path}")
                
                # Validate document exists and is readable
                if not os.path.exists(document_path):
                    raise FileNotFoundError(f"Document not found: {document_path}")
                
                # Get file information
                file_stats = os.stat(document_path)
                file_size_mb = file_stats.st_size / (1024 * 1024)
                
                # Check file size limits
                if file_size_mb > orchestrator.settings.processing.max_file_size_mb:
                    raise DocIQProcessingError(
                        f"File size {file_size_mb:.2f}MB exceeds limit of {orchestrator.settings.processing.max_file_size_mb}MB"
                    )
                
                # Update progress
                if job_id in orchestrator.job_progress:
                    progress = orchestrator.job_progress[job_id]
                    progress.current_document = os.path.basename(document_path)
                    progress.current_step = "processing_document"
                    progress.last_updated = datetime.now(timezone.utc)
                
                return {
                    "status": "success",
                    "document_path": document_path,
                    "file_size_mb": file_size_mb,
                    "file_extension": Path(document_path).suffix.lower(),
                    "processed_at": datetime.now(timezone.utc).isoformat()
                }
                
            except Exception as e:
                orchestrator.log_error(f"Document processing failed: {document_path}", e)
                return {
                    "status": "error",
                    "document_path": document_path,
                    "error": str(e),
                    "error_type": type(e).__name__
                }
        
        return process_document
    
    def _create_extraction_tool(self) -> Tool:
        """Create PydanticAI tool for financial extraction"""
        
        @Tool
        async def extract_financial_data(
            document_path: str,
            job_id: str,
            orchestrator: 'DocIQOrchestrator'
        ) -> Dict[str, Any]:
            """
            Extract structured financial data from document.
            
            Args:
                document_path: Path to the document file
                job_id: Job identifier for tracking
                orchestrator: Reference to orchestrator instance
                
            Returns:
                Dict with extraction results
            """
            try:
                orchestrator.log_info(f"Extracting financial data from: {document_path}")
                
                # Update progress
                if job_id in orchestrator.job_progress:
                    progress = orchestrator.job_progress[job_id]
                    progress.current_step = "financial_extraction"
                    progress.current_document = os.path.basename(document_path)
                    progress.last_updated = datetime.now(timezone.utc)
                
                # Execute financial extraction
                extraction_result = await orchestrator.extraction_agent.extract_with_validation(document_path)
                
                # Update progress
                if job_id in orchestrator.job_progress:
                    progress = orchestrator.job_progress[job_id]
                    progress.documents_processed += 1
                    progress.completed_steps += 1
                    progress.percentage = (progress.completed_steps / progress.total_steps) * 100
                    progress.last_updated = datetime.now(timezone.utc)
                
                return {
                    "status": "success",
                    "document_path": document_path,
                    "extraction_result": extraction_result.dict(),
                    "extracted_at": datetime.now(timezone.utc).isoformat()
                }
                
            except Exception as e:
                orchestrator.log_error(f"Financial extraction failed: {document_path}", e)
                return {
                    "status": "error",
                    "document_path": document_path,
                    "error": str(e),
                    "error_type": type(e).__name__
                }
        
        return extract_financial_data
    
    def _create_embedding_tool(self) -> Tool:
        """Create PydanticAI tool for embedding generation"""
        
        @Tool
        async def generate_embeddings(
            document_id: str,
            content: str,
            job_id: str,
            orchestrator: 'DocIQOrchestrator'
        ) -> Dict[str, Any]:
            """
            Generate and store document embeddings.
            
            Args:
                document_id: Document identifier
                content: Document content for embedding
                job_id: Job identifier for tracking
                orchestrator: Reference to orchestrator instance
                
            Returns:
                Dict with embedding results
            """
            try:
                orchestrator.log_info(f"Generating embeddings for document: {document_id}")
                
                # Update progress
                if job_id in orchestrator.job_progress:
                    progress = orchestrator.job_progress[job_id]
                    progress.current_step = "embedding_generation"
                    progress.current_document = document_id
                    progress.last_updated = datetime.now(timezone.utc)
                
                # Generate embeddings
                embedding_result = await orchestrator.embedding_agent.generate_document_embeddings(
                    document_id, content
                )
                
                # Update progress
                if job_id in orchestrator.job_progress:
                    progress = orchestrator.job_progress[job_id]
                    progress.completed_steps += 1
                    progress.percentage = (progress.completed_steps / progress.total_steps) * 100
                    progress.last_updated = datetime.now(timezone.utc)
                
                return {
                    "status": "success",
                    "document_id": document_id,
                    "embedding_result": embedding_result,
                    "generated_at": datetime.now(timezone.utc).isoformat()
                }
                
            except Exception as e:
                orchestrator.log_error(f"Embedding generation failed: {document_id}", e)
                return {
                    "status": "error",
                    "document_id": document_id,
                    "error": str(e),
                    "error_type": type(e).__name__
                }
        
        return generate_embeddings
    
    def _create_change_detection_tool(self) -> Tool:
        """Create PydanticAI tool for change detection"""
        
        @Tool
        async def detect_changes(
            document_ids: List[str],
            job_id: str,
            orchestrator: 'DocIQOrchestrator'
        ) -> Dict[str, Any]:
            """
            Detect changes between document versions.
            
            Args:
                document_ids: List of document IDs to compare
                job_id: Job identifier for tracking
                orchestrator: Reference to orchestrator instance
                
            Returns:
                Dict with change detection results
            """
            try:
                orchestrator.log_info(f"Detecting changes between documents: {document_ids}")
                
                # Update progress
                if job_id in orchestrator.job_progress:
                    progress = orchestrator.job_progress[job_id]
                    progress.current_step = "change_detection"
                    progress.last_updated = datetime.now(timezone.utc)
                
                # Perform change detection
                if len(document_ids) >= 2:
                    change_result = await orchestrator.change_detection_agent.compare_financial_statements(
                        document_ids[0], document_ids[1]
                    )
                else:
                    change_result = {"status": "skipped", "reason": "Insufficient documents for comparison"}
                
                # Update progress
                if job_id in orchestrator.job_progress:
                    progress = orchestrator.job_progress[job_id]
                    progress.completed_steps += 1
                    progress.percentage = (progress.completed_steps / progress.total_steps) * 100
                    progress.last_updated = datetime.now(timezone.utc)
                
                return {
                    "status": "success",
                    "document_ids": document_ids,
                    "change_result": change_result.dict() if hasattr(change_result, 'dict') else change_result,
                    "detected_at": datetime.now(timezone.utc).isoformat()
                }
                
            except Exception as e:
                orchestrator.log_error(f"Change detection failed: {document_ids}", e)
                return {
                    "status": "error",
                    "document_ids": document_ids,
                    "error": str(e),
                    "error_type": type(e).__name__
                }
        
        return detect_changes
    
    def _create_qa_tool(self) -> Tool:
        """Create PydanticAI tool for Q&A processing"""
        
        @Tool
        async def process_qa(
            question: str,
            document_ids: List[str],
            job_id: str,
            orchestrator: 'DocIQOrchestrator'
        ) -> Dict[str, Any]:
            """
            Process Q&A queries against documents.
            
            Args:
                question: Question to answer
                document_ids: List of document IDs to search
                job_id: Job identifier for tracking
                orchestrator: Reference to orchestrator instance
                
            Returns:
                Dict with Q&A results
            """
            try:
                orchestrator.log_info(f"Processing Q&A: {question}")
                
                # Update progress
                if job_id in orchestrator.job_progress:
                    progress = orchestrator.job_progress[job_id]
                    progress.current_step = "qa_processing"
                    progress.last_updated = datetime.now(timezone.utc)
                
                # Process Q&A
                qa_result = await orchestrator.qa_agent.answer_question(question, document_ids)
                
                # Update progress
                if job_id in orchestrator.job_progress:
                    progress = orchestrator.job_progress[job_id]
                    progress.completed_steps += 1
                    progress.percentage = (progress.completed_steps / progress.total_steps) * 100
                    progress.last_updated = datetime.now(timezone.utc)
                
                return {
                    "status": "success",
                    "question": question,
                    "document_ids": document_ids,
                    "qa_result": qa_result.dict(),
                    "processed_at": datetime.now(timezone.utc).isoformat()
                }
                
            except Exception as e:
                orchestrator.log_error(f"Q&A processing failed: {question}", e)
                return {
                    "status": "error",
                    "question": question,
                    "document_ids": document_ids,
                    "error": str(e),
                    "error_type": type(e).__name__
                }
        
        return process_qa
    
    def _create_job_management_tool(self) -> Tool:
        """Create PydanticAI tool for job management"""
        
        @Tool
        async def manage_job(
            job_id: str,
            action: str,
            orchestrator: 'DocIQOrchestrator'
        ) -> Dict[str, Any]:
            """
            Manage job lifecycle and status.
            
            Args:
                job_id: Job identifier
                action: Management action (pause, resume, cancel, status)
                orchestrator: Reference to orchestrator instance
                
            Returns:
                Dict with management results
            """
            try:
                orchestrator.log_info(f"Managing job {job_id}: {action}")
                
                if job_id not in orchestrator.active_jobs:
                    return {
                        "status": "error",
                        "error": f"Job not found: {job_id}"
                    }
                
                job_info = orchestrator.active_jobs[job_id]
                
                if action == "pause":
                    job_info["status"] = DocIQJobStatus.PAUSED
                elif action == "resume":
                    job_info["status"] = DocIQJobStatus.RUNNING
                elif action == "cancel":
                    job_info["status"] = DocIQJobStatus.CANCELLED
                elif action == "status":
                    pass  # Just return current status
                else:
                    return {
                        "status": "error",
                        "error": f"Unknown action: {action}"
                    }
                
                return {
                    "status": "success",
                    "job_id": job_id,
                    "action": action,
                    "job_status": job_info["status"],
                    "managed_at": datetime.now(timezone.utc).isoformat()
                }
                
            except Exception as e:
                orchestrator.log_error(f"Job management failed: {job_id}", e)
                return {
                    "status": "error",
                    "job_id": job_id,
                    "action": action,
                    "error": str(e),
                    "error_type": type(e).__name__
                }
        
        return manage_job
    
    # Job Management Methods
    
    async def cancel_job(self, job_id: str) -> bool:
        """
        Cancel a running job.
        
        Args:
            job_id: Job identifier to cancel
            
        Returns:
            bool: True if job was cancelled successfully
        """
        try:
            if job_id not in self.active_jobs:
                self.log_warning(f"Cannot cancel job - not found: {job_id}")
                return False
            
            job_info = self.active_jobs[job_id]
            
            if job_info["status"] in [DocIQJobStatus.COMPLETED, DocIQJobStatus.FAILED, DocIQJobStatus.CANCELLED]:
                self.log_warning(f"Cannot cancel job - already finished: {job_id}")
                return False
            
            # Update job status
            job_info["status"] = DocIQJobStatus.CANCELLED
            job_info["cancelled_at"] = datetime.now(timezone.utc)
            
            self.log_info(f"Job cancelled: {job_id}")
            
            self._emit_event("job_cancelled", {
                "job_id": job_id,
                "cancelled_at": job_info["cancelled_at"].isoformat()
            })
            
            return True
            
        except Exception as e:
            self.log_error(f"Error cancelling job: {job_id}", e)
            return False
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get current job status and progress.
        
        Args:
            job_id: Job identifier
            
        Returns:
            Dict with job status information or None if not found
        """
        if job_id not in self.active_jobs:
            return None
        
        job_info = self.active_jobs[job_id].copy()
        
        # Add progress information if available
        if job_id in self.job_progress:
            job_info["progress"] = self.job_progress[job_id].dict()
        
        return job_info
    
    def list_active_jobs(self) -> List[Dict[str, Any]]:
        """
        List all active jobs with their status.
        
        Returns:
            List of active job information
        """
        active_jobs = []
        
        for job_id, job_info in self.active_jobs.items():
            if job_info["status"] in [DocIQJobStatus.PENDING, DocIQJobStatus.STARTING, DocIQJobStatus.RUNNING]:
                job_summary = {
                    "job_id": job_id,
                    "job_type": job_info["config"].job_type,
                    "status": job_info["status"],
                    "start_time": job_info["start_time"].isoformat(),
                    "documents_count": len(job_info["config"].document_paths) + len(job_info["config"].document_ids)
                }
                
                # Add progress if available
                if job_id in self.job_progress:
                    progress = self.job_progress[job_id]
                    job_summary["progress"] = {
                        "percentage": progress.percentage,
                        "current_step": progress.current_step,
                        "documents_processed": progress.documents_processed,
                        "total_documents": progress.total_documents
                    }
                
                active_jobs.append(job_summary)
        
        return active_jobs
    
    def get_job_progress(self, job_id: str) -> Optional[DocIQJobProgress]:
        """
        Get detailed progress information for a job.
        
        Args:
            job_id: Job identifier
            
        Returns:
            DocIQJobProgress or None if not found
        """
        return self.job_progress.get(job_id)
    
    async def cleanup_completed_jobs(self, max_age_hours: int = 24):
        """
        Clean up completed jobs older than specified age.
        
        Args:
            max_age_hours: Maximum age in hours for completed jobs
        """
        try:
            current_time = datetime.now(timezone.utc)
            jobs_to_remove = []
            
            for job_id, job_info in self.active_jobs.items():
                if job_info["status"] in [DocIQJobStatus.COMPLETED, DocIQJobStatus.FAILED, DocIQJobStatus.CANCELLED]:
                    job_age_hours = (current_time - job_info["start_time"]).total_seconds() / 3600
                    
                    if job_age_hours > max_age_hours:
                        jobs_to_remove.append(job_id)
            
            # Remove old jobs
            for job_id in jobs_to_remove:
                del self.active_jobs[job_id]
                if job_id in self.job_progress:
                    del self.job_progress[job_id]
                
                self.log_info(f"Cleaned up completed job: {job_id}")
            
            if jobs_to_remove:
                self.log_info(f"Cleaned up {len(jobs_to_remove)} completed jobs")
            
        except Exception as e:
            self.log_error("Error during job cleanup", e)
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """
        Get system performance metrics.
        
        Returns:
            Dict with system metrics
        """
        try:
            total_jobs = len(self.active_jobs)
            active_jobs = len([j for j in self.active_jobs.values() 
                             if j["status"] in [DocIQJobStatus.RUNNING, DocIQJobStatus.STARTING]])
            completed_jobs = len([j for j in self.active_jobs.values() 
                                if j["status"] == DocIQJobStatus.COMPLETED])
            failed_jobs = len([j for j in self.active_jobs.values() 
                             if j["status"] == DocIQJobStatus.FAILED])
            
            # Calculate average processing time for completed jobs
            completed_job_times = []
            for job_info in self.active_jobs.values():
                if job_info["status"] == DocIQJobStatus.COMPLETED and "end_time" in job_info:
                    duration = (job_info["end_time"] - job_info["start_time"]).total_seconds()
                    completed_job_times.append(duration)
            
            avg_processing_time = sum(completed_job_times) / len(completed_job_times) if completed_job_times else 0
            
            return {
                "total_jobs": total_jobs,
                "active_jobs": active_jobs,
                "completed_jobs": completed_jobs,
                "failed_jobs": failed_jobs,
                "success_rate": completed_jobs / total_jobs if total_jobs > 0 else 0,
                "average_processing_time_seconds": avg_processing_time,
                "max_concurrent_jobs": self.max_concurrent_jobs,
                "system_status": "healthy" if active_jobs < self.max_concurrent_jobs else "at_capacity",
                "last_updated": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            self.log_error("Error getting system metrics", e)
            return {
                "error": str(e),
                "last_updated": datetime.now(timezone.utc).isoformat()
            }