// Canonical step definitions for both CreateJob and EditJobWizard
export const FORM_STEPS = [
  {
    id: 'basic',
    title: 'Basic Information',
    description: 'Job name, description, and type',
  },
  {
    id: 'urls',
    title: 'URLs & Sources',
    description: 'Target URLs and crawling configuration',
  },
  {
    id: 'filters',
    title: 'Filters & Rules',
    description: 'Content filtering and processing rules',
  },
  {
    id: 'schedule',
    title: 'Schedule & Notifications',
    description: 'Scheduling and notification settings',
  },
  {
    id: 'review',
    title: 'Review & Submit',
    description: 'Review configuration and submit job',
  },
];

// Debug: Log the steps configuration
console.log('📋 FORM_STEPS configuration:', FORM_STEPS.map((step, index) => `${index}: ${step.title}`));
