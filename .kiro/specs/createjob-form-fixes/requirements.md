# Requirements Document

## Introduction

This specification addresses critical issues in the CreateJob wizard where job creation is happening at the wrong step and form submission buttons are not working correctly. The CreateJob wizard should only create the job when the user clicks "Create Job" on the final ReviewStep, and all navigation buttons should be properly enabled based on form validation state.

## Requirements

### Requirement 1: Correct Job Creation Timing

**User Story:** As a user creating a job, I want the job to be created only when I click "Create Job" on the final review step, so that I can review all my configuration before committing to create the job.

#### Acceptance Criteria

1. WHEN the user is on any step other than the ReviewStep (step 4) THEN the system SHALL NOT attempt to create the job
2. WHEN the user clicks "Next" on steps 0-3 THEN the system SHALL only advance to the next step without creating a job
3. WHEN the user is on the ReviewStep (step 4) AND clicks "Create Job" THEN the system SHALL submit the form data to create the job
4. WHEN the user is on the ReviewStep (step 4) AND clicks "Previous" THEN the system SHALL navigate back to the ScheduleNotificationsStep without creating a job

### Requirement 2: Proper Button State Management

**User Story:** As a user filling out the CreateJob form, I want the navigation buttons to be enabled/disabled appropriately based on form validation and current step, so that I can navigate through the wizard smoothly.

#### Acceptance Criteria

1. WHEN the user is on the first step (step 0) THEN the "Previous" button SHALL be disabled
2. WHEN the user is on any step 0-3 AND the current step's required fields are valid THEN the "Next" button SHALL be enabled
3. WHEN the user is on any step 0-3 AND the current step has validation errors THEN the "Next" button SHALL be disabled
4. WHEN the user is on the final step (step 4) THEN the "Create Job" button SHALL be enabled if the entire form is valid
5. WHEN the user is on the final step (step 4) AND the form has validation errors THEN the "Create Job" button SHALL be disabled

### Requirement 3: Form Submission Flow Control

**User Story:** As a user, I want the form submission to behave differently based on which step I'm on, so that navigation and job creation are handled appropriately.

#### Acceptance Criteria

1. WHEN the user submits the form on steps 0-3 THEN the system SHALL validate the current step and advance to the next step
2. WHEN the user submits the form on step 4 (ReviewStep) THEN the system SHALL validate the entire form and create the job
3. WHEN form validation fails on any step THEN the system SHALL display validation errors and prevent navigation
4. WHEN job creation is in progress THEN the "Create Job" button SHALL show loading state and be disabled

### Requirement 4: Step Validation

**User Story:** As a user, I want each step to validate its specific fields before allowing me to proceed, so that I don't reach the review step with invalid data.

#### Acceptance Criteria

1. WHEN the user is on BasicInfoStep THEN the system SHALL validate job_name is required and not empty
2. WHEN the user is on UrlsConfigStep THEN the system SHALL validate that at least one URL is provided
3. WHEN the user is on FiltersStep THEN the system SHALL validate filter configurations if enabled
4. WHEN the user is on ScheduleNotificationsStep THEN the system SHALL validate schedule and notification configurations if enabled
5. WHEN validation fails on any step THEN the system SHALL prevent navigation to the next step and display error messages