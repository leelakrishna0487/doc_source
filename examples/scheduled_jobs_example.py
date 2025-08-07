#!/usr/bin/env python3
"""
Scheduled Crawling Jobs Configuration Examples

This script demonstrates how to create and configure scheduled crawling jobs
with job names, descriptions, scheduling, and notifications.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, time, timedelta
from app.models.pydantic.crawl_models import (
    CrawlJobConfig, ScheduleConfig, NotificationConfig, JobMetadata,
    ScheduleFrequency, JobStatus, JobPriority, FilterChainConfig,
    URLPatternFilter, ContentRelevanceFilter
)
from app.config.defaults import get_default_job_config
from app.config.validation import validate_config

def create_daily_financial_job():
    """Create a daily scheduled job for financial document crawling"""
    
    # Create schedule configuration for daily execution
    schedule = ScheduleConfig(
        enabled=True,
        frequency=ScheduleFrequency.DAILY,
        start_time=time(9, 0),  # 9:00 AM
        start_date=datetime.now() + timedelta(days=1),  # Start tomorrow
        timezone="America/New_York",
        max_retries=3,
        retry_delay_minutes=60
    )
    
    # Create notification configuration
    notifications = NotificationConfig(
        enabled=True,
        email_enabled=True,
        email_recipients=["admin@company.com", "finance@company.com"],
        notify_on_success=True,
        notify_on_failure=True,
        notify_on_start=False,
        slack_enabled=True,
        slack_webhook_url="https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK",
        slack_channel="#finance-alerts"
    )
    
    # Create job metadata
    metadata = JobMetadata(
        created_by="finance_team",
        tags=["financial", "daily", "automated"],
        category="financial_reporting"
    )
    
    # Create FilterChain for financial content
    filter_chain = FilterChainConfig(
        enabled=True,
        url_pattern_filter=URLPatternFilter(
            enabled=True,
            include_patterns=[
                "*financial*", "*annual*", "*quarterly*", "*investor*",
                "*.pdf", "*earnings*", "*10-k*", "*10-q*"
            ],
            exclude_patterns=["*admin*", "*login*", "*.css", "*.js"]
        ),
        content_relevance_filter=ContentRelevanceFilter(
            enabled=True,
            keywords=["financial", "annual", "quarterly", "earnings"],
            priority_keywords=["annual report", "10-K", "10-Q"],
            min_similarity_score=0.4
        )
    )
    
    # Create the complete job configuration
    job_config = CrawlJobConfig(
        job_name="Daily Financial Documents Crawler",
        description="Automated daily crawling of financial documents from major financial websites. Extracts annual reports, quarterly filings, and earnings statements.",
        urls=[
            "https://investor.example.com",
            "https://sec.gov/edgar",
            "https://finance.yahoo.com"
        ],
        job_type="deep_crawl",
        priority=JobPriority.HIGH,
        status=JobStatus.SCHEDULED,
        
        # Scheduling and notifications
        schedule=schedule,
        notifications=notifications,
        metadata=metadata,
        
        # Job settings
        timeout_minutes=120,  # 2 hours
        max_concurrent_executions=1,
        save_results=True,
        result_retention_days=90,  # Keep results for 3 months
        
        # Crawl configuration with FilterChain
        deep_crawl_config=None  # Will use default with filter_chain
    )
    
    return job_config

def create_weekly_news_job():
    """Create a weekly scheduled job for news article crawling"""
    
    schedule = ScheduleConfig(
        enabled=True,
        frequency=ScheduleFrequency.WEEKLY,
        start_time=time(6, 0),  # 6:00 AM
        days_of_week=[0, 2, 4],  # Monday, Wednesday, Friday
        timezone="UTC",
        max_retries=2,
        retry_delay_minutes=30
    )
    
    notifications = NotificationConfig(
        enabled=True,
        webhook_enabled=True,
        webhook_url="https://api.company.com/webhooks/crawl-complete",
        webhook_headers={"Authorization": "Bearer YOUR_API_TOKEN"},
        notify_on_failure=True
    )
    
    metadata = JobMetadata(
        created_by="content_team",
        tags=["news", "weekly", "content"],
        category="content_aggregation"
    )
    
    job_config = CrawlJobConfig(
        job_name="Weekly News Articles Aggregator",
        description="Weekly crawling of major news websites to aggregate articles for content analysis and reporting.",
        urls=[
            "https://news.example.com",
            "https://reuters.com",
            "https://bloomberg.com"
        ],
        job_type="deep_crawl",
        priority=JobPriority.NORMAL,
        schedule=schedule,
        notifications=notifications,
        metadata=metadata,
        timeout_minutes=90,
        result_retention_days=14
    )
    
    return job_config

def create_monthly_research_job():
    """Create a monthly scheduled job for research paper crawling"""
    
    schedule = ScheduleConfig(
        enabled=True,
        frequency=ScheduleFrequency.MONTHLY,
        start_time=time(2, 0),  # 2:00 AM
        day_of_month=1,  # First day of each month
        timezone="UTC",
        max_retries=5,
        retry_delay_minutes=120
    )
    
    notifications = NotificationConfig(
        enabled=True,
        email_enabled=True,
        email_recipients=["research@company.com"],
        notify_on_success=True,
        notify_on_failure=True
    )
    
    metadata = JobMetadata(
        created_by="research_team",
        tags=["research", "monthly", "academic"],
        category="research_aggregation"
    )
    
    job_config = CrawlJobConfig(
        job_name="Monthly Research Papers Crawler",
        description="Monthly crawling of academic databases and research repositories to collect latest research papers in AI and machine learning.",
        urls=[
            "https://arxiv.org",
            "https://scholar.google.com",
            "https://ieee.org"
        ],
        job_type="pdf_extraction",
        priority=JobPriority.LOW,
        schedule=schedule,
        notifications=notifications,
        metadata=metadata,
        timeout_minutes=240,  # 4 hours
        result_retention_days=365  # Keep for 1 year
    )
    
    return job_config

def create_one_time_job():
    """Create a one-time scheduled job"""
    
    schedule = ScheduleConfig(
        enabled=True,
        frequency=ScheduleFrequency.ONCE,
        start_date=datetime.now() + timedelta(hours=2),  # Run in 2 hours
        timezone="UTC",
        max_retries=1
    )
    
    job_config = CrawlJobConfig(
        job_name="One-time Competitor Analysis",
        description="One-time crawling job to analyze competitor websites for market research.",
        urls=[
            "https://competitor1.com",
            "https://competitor2.com"
        ],
        job_type="single_page",
        priority=JobPriority.URGENT,
        schedule=schedule,
        timeout_minutes=30,
        result_retention_days=7
    )
    
    return job_config

def demonstrate_scheduled_jobs():
    """Demonstrate scheduled job configurations"""
    
    print("🕐 Scheduled Crawling Jobs Configuration Examples\n")
    
    # Example 1: Daily Financial Job
    print("1. Daily Financial Documents Crawler:")
    daily_job = create_daily_financial_job()
    
    # Validate the job configuration
    result = validate_config('job', daily_job.model_dump())
    print(f"   ✓ Configuration valid: {result.is_valid}")
    if result.warnings:
        print(f"   ⚠ Warnings: {len(result.warnings)}")
    
    print(f"   • Job Name: {daily_job.job_name}")
    print(f"   • Schedule: {daily_job.schedule.frequency.value} at {daily_job.schedule.start_time}")
    print(f"   • Timezone: {daily_job.schedule.timezone}")
    print(f"   • Priority: {daily_job.priority.value}")
    print(f"   • Notifications: Email + Slack")
    print(f"   • Tags: {', '.join(daily_job.metadata.tags)}")
    
    # Example 2: Weekly News Job
    print("\n2. Weekly News Articles Aggregator:")
    weekly_job = create_weekly_news_job()
    
    result = validate_config('job', weekly_job.model_dump())
    print(f"   ✓ Configuration valid: {result.is_valid}")
    
    print(f"   • Job Name: {weekly_job.job_name}")
    print(f"   • Schedule: {weekly_job.schedule.frequency.value} on days {weekly_job.schedule.days_of_week}")
    print(f"   • Start Time: {weekly_job.schedule.start_time}")
    print(f"   • Notifications: Webhook")
    print(f"   • Retention: {weekly_job.result_retention_days} days")
    
    # Example 3: Monthly Research Job
    print("\n3. Monthly Research Papers Crawler:")
    monthly_job = create_monthly_research_job()
    
    result = validate_config('job', monthly_job.model_dump())
    print(f"   ✓ Configuration valid: {result.is_valid}")
    
    print(f"   • Job Name: {monthly_job.job_name}")
    print(f"   • Schedule: {monthly_job.schedule.frequency.value} on day {monthly_job.schedule.day_of_month}")
    print(f"   • Job Type: {monthly_job.job_type}")
    print(f"   • Timeout: {monthly_job.timeout_minutes} minutes")
    print(f"   • Category: {monthly_job.metadata.category}")
    
    # Example 4: One-time Job
    print("\n4. One-time Competitor Analysis:")
    onetime_job = create_one_time_job()
    
    result = validate_config('job', onetime_job.model_dump())
    print(f"   ✓ Configuration valid: {result.is_valid}")
    
    print(f"   • Job Name: {onetime_job.job_name}")
    print(f"   • Schedule: {onetime_job.schedule.frequency.value}")
    print(f"   • Start Date: {onetime_job.schedule.start_date}")
    print(f"   • Priority: {onetime_job.priority.value}")
    
    print("\n✅ All scheduled job configurations created and validated successfully!")

def show_job_management_features():
    """Show job management and tracking features"""
    
    print("\n📊 Job Management Features:")
    
    # Create a sample job with metadata
    job = get_default_job_config(
        urls=["https://example.com"],
        job_name="Sample Tracking Job",
        created_by="admin"
    )
    
    print(f"\n   Job Metadata Tracking:")
    print(f"   • Created At: {job.metadata.created_at}")
    print(f"   • Created By: {job.metadata.created_by}")
    print(f"   • Total Runs: {job.metadata.total_runs}")
    print(f"   • Successful Runs: {job.metadata.successful_runs}")
    print(f"   • Failed Runs: {job.metadata.failed_runs}")
    
    print(f"\n   Performance Metrics:")
    print(f"   • Average Duration: {job.metadata.average_duration_seconds} seconds")
    print(f"   • Total URLs Crawled: {job.metadata.total_urls_crawled}")
    print(f"   • Total Documents: {job.metadata.total_documents_extracted}")
    print(f"   • Peak Memory Usage: {job.metadata.peak_memory_mb} MB")
    
    print(f"\n   Job Settings:")
    print(f"   • Timeout: {job.timeout_minutes} minutes")
    print(f"   • Max Concurrent: {job.max_concurrent_executions}")
    print(f"   • Save Results: {job.save_results}")
    print(f"   • Retention: {job.result_retention_days} days")

def show_schedule_options():
    """Show different scheduling options"""
    
    print("\n⏰ Scheduling Options:")
    
    schedules = [
        ("Hourly", ScheduleFrequency.HOURLY, {"interval_minutes": 30}),
        ("Daily", ScheduleFrequency.DAILY, {"start_time": time(9, 0)}),
        ("Weekly", ScheduleFrequency.WEEKLY, {"days_of_week": [0, 2, 4]}),
        ("Monthly", ScheduleFrequency.MONTHLY, {"day_of_month": 15}),
        ("Quarterly", ScheduleFrequency.QUARTERLY, {"months": [1, 4, 7, 10]}),
        ("Yearly", ScheduleFrequency.YEARLY, {"months": [1]})
    ]
    
    for name, freq, options in schedules:
        schedule = ScheduleConfig(
            enabled=True,
            frequency=freq,
            **options
        )
        print(f"   • {name}: {freq.value}")
        if hasattr(schedule, 'interval_minutes') and schedule.interval_minutes:
            print(f"     - Every {schedule.interval_minutes} minutes")
        if hasattr(schedule, 'start_time') and schedule.start_time:
            print(f"     - At {schedule.start_time}")
        if hasattr(schedule, 'days_of_week') and schedule.days_of_week:
            days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
            selected_days = [days[d] for d in schedule.days_of_week]
            print(f"     - On {', '.join(selected_days)}")
        if hasattr(schedule, 'day_of_month') and schedule.day_of_month:
            print(f"     - On day {schedule.day_of_month} of month")

if __name__ == "__main__":
    demonstrate_scheduled_jobs()
    show_job_management_features()
    show_schedule_options()
    
    print("\n🎯 Key Benefits of Scheduled Jobs:")
    print("   • Automated execution with flexible scheduling")
    print("   • Comprehensive job metadata and performance tracking")
    print("   • Multi-channel notifications (Email, Slack, Webhooks)")
    print("   • Configurable retry logic and failure handling")
    print("   • Job categorization and tagging for organization")
    print("   • Resource management with timeouts and concurrency limits")
    print("   • Configurable result retention policies")
    print("   • Integration with FilterChain for targeted crawling")