# Design Document

## Overview

This design addresses the CreateJob wizard form submission and navigation issues by implementing proper step-based validation, controlled form submission flow, and correct button state management. The solution separates navigation logic from job creation logic and implements step-specific validation.

## Architecture

### Current Issues Analysis

1. **Form Submission Timing**: The `handleSubmit` function in CreateJob.tsx is being called on every step, causing job creation attempts before the review step
2. **Button State Management**: The StepperNavigation component doesn't receive form validation state, causing buttons to appear disabled
3. **Step Validation**: No step-specific validation is implemented, allowing users to proceed with invalid data

### Proposed Solution Architecture

```
CreateJob Component
├── Form State Management (react-hook-form)
├── Step Navigation Logic
├── Step-Specific Validation
├── Job Creation Logic (only on final step)
└── Button State Management

StepperNavigation Component
├── Receives validation state from parent
├── Handles navigation vs submission logic
└── Displays appropriate button states

Individual Step Components
├── Step-specific validation rules
├── Field validation feedback
└── Step completion status
```

## Components and Interfaces

### Modified CreateJob Component

**Key Changes:**
- Separate `handleNext()` from `handleSubmit()`
- Implement step-specific validation
- Control job creation timing
- Pass validation state to StepperNavigation

**New Methods:**
```typescript
// Step-specific validation
const validateCurrentStep = async (): Promise<boolean>

// Navigation without form submission
const handleNext = async (): Promise<void>

// Form submission only on final step
const handleFormSubmit = (): Promise<void>

// Check if current step is valid
const isCurrentStepValid = (): boolean
```

### Enhanced StepperNavigation Component

**New Props:**
```typescript
interface StepperNavigationProps {
  // ... existing props
  isCurrentStepValid?: boolean
  canProceed?: boolean
  formErrors?: Record<string, any>
}
```

### Step Validation Interface

**Step Validation Rules:**
```typescript
interface StepValidationRules {
  basicInfo: {
    required: ['job_name']
    custom: [(data) => boolean]
  }
  urlsConfig: {
    required: ['urls']
    custom: [(data) => data.urls.length > 0]
  }
  filters: {
    conditional: true // Only validate if filters are enabled
  }
  scheduleNotifications: {
    conditional: true // Only validate if schedule/notifications are enabled
  }
}
```

## Data Models

### Form State Management

**Current Form Structure:** (No changes to existing JobConfigFormData)

**New Validation State:**
```typescript
interface StepValidationState {
  currentStepValid: boolean
  stepErrors: Record<number, string[]>
  canProceedToNext: boolean
  canSubmitForm: boolean
}
```

### Step Configuration

```typescript
interface FormStep {
  id: string
  title: string
  description: string
  validationRules: ValidationRule[]
  requiredFields: string[]
  conditionalValidation?: (formData: any) => boolean
}
```

## Error Handling

### Step Validation Errors

1. **Field-Level Validation**: Display errors inline with form fields
2. **Step-Level Validation**: Show summary of step errors before navigation
3. **Form-Level Validation**: Comprehensive validation before job creation

### Navigation Error Handling

1. **Prevent Invalid Navigation**: Block navigation when current step is invalid
2. **Error Feedback**: Clear error messages for validation failures
3. **Recovery**: Allow users to fix errors and retry navigation

### Job Creation Error Handling

1. **API Error Handling**: Display server-side validation errors
2. **Network Error Handling**: Handle connection issues gracefully
3. **Loading States**: Show progress during job creation

## Testing Strategy

### Unit Tests

1. **Step Validation Logic**
   - Test each step's validation rules
   - Test conditional validation scenarios
   - Test error message generation

2. **Navigation Logic**
   - Test step advancement with valid data
   - Test navigation blocking with invalid data
   - Test form submission on final step only

3. **Button State Management**
   - Test button enabled/disabled states
   - Test loading states during submission
   - Test step-specific button behavior

### Integration Tests

1. **Complete Form Flow**
   - Test full wizard completion
   - Test navigation between steps
   - Test form submission and job creation

2. **Error Scenarios**
   - Test validation error handling
   - Test API error scenarios
   - Test network failure recovery

3. **User Experience**
   - Test responsive behavior
   - Test accessibility compliance
   - Test keyboard navigation

### Manual Testing Scenarios

1. **Happy Path**: Complete form with valid data
2. **Validation Errors**: Try to proceed with invalid data
3. **Navigation**: Test back/forward navigation
4. **Job Creation**: Verify job is created only on final step
5. **Error Recovery**: Fix validation errors and retry

## Implementation Approach

### Phase 1: Form Submission Control
1. Separate navigation from form submission in CreateJob.tsx
2. Implement step-specific validation logic
3. Control job creation timing to final step only

### Phase 2: Button State Management
1. Enhance StepperNavigation with validation state props
2. Implement proper button enabled/disabled logic
3. Add loading states for form submission

### Phase 3: Step Validation
1. Implement validation rules for each step
2. Add step-specific error handling
3. Integrate validation with navigation logic

### Phase 4: Testing and Polish
1. Add comprehensive test coverage
2. Test user experience flows
3. Fix any remaining edge cases

## Security Considerations

1. **Client-Side Validation**: All validation is supplemented by server-side validation
2. **Data Sanitization**: Form data is sanitized before submission
3. **Error Information**: Validation errors don't expose sensitive system information

## Performance Considerations

1. **Validation Efficiency**: Step validation runs only when needed
2. **Form State**: Efficient form state management with react-hook-form
3. **Re-rendering**: Minimize unnecessary component re-renders during validation

## Accessibility Considerations

1. **Error Announcements**: Screen readers announce validation errors
2. **Focus Management**: Proper focus handling during navigation
3. **Keyboard Navigation**: Full keyboard accessibility for form navigation
4. **ARIA Labels**: Proper ARIA labels for form steps and validation states