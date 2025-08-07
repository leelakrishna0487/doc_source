
import { ScheduleFrequency } from '@/types/job'
import { FormField } from '@/components/forms/FormField'
import { Input } from '@/components/ui/input'
// Temporary: using old Select API until components are fully updated
const Select = ({ options, value, onChange, error }: any) => (
  <select 
    value={value} 
    onChange={onChange}
    className={`w-full px-3 py-2 border rounded-md ${error ? 'border-red-500' : 'border-gray-300'}`}
  >
    {options.map((option: any) => (
      <option key={option.value} value={option.value}>
        {option.label}
      </option>
    ))}
  </select>
)
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Checkbox } from '@/components/ui/checkbox'
import { useState } from 'react'

interface ScheduleNotificationsStepProps {
  form: any
}

const FREQUENCY_OPTIONS = [
  { value: ScheduleFrequency.HOURLY, label: 'Hourly' },
  { value: ScheduleFrequency.DAILY, label: 'Daily' },
  { value: ScheduleFrequency.WEEKLY, label: 'Weekly' },
  { value: ScheduleFrequency.MONTHLY, label: 'Monthly' }
]

const TIMEZONE_OPTIONS = [
  { value: 'UTC', label: 'UTC' },
  { value: 'America/New_York', label: 'Eastern Time' },
  { value: 'America/Chicago', label: 'Central Time' },
  { value: 'America/Denver', label: 'Mountain Time' },
  { value: 'America/Los_Angeles', label: 'Pacific Time' },
  { value: 'Europe/London', label: 'London' },
  { value: 'Europe/Paris', label: 'Paris' },
  { value: 'Asia/Tokyo', label: 'Tokyo' },
  { value: 'Asia/Shanghai', label: 'Shanghai' }
]

export function ScheduleNotificationsStep({ form }: ScheduleNotificationsStepProps) {
  const { register, watch, setValue, formState: { errors } } = form
  const [newEmailRecipient, setNewEmailRecipient] = useState('')

  const schedule = watch('schedule')
  const notifications = watch('notifications')

  const emailRecipients = notifications?.email_recipients || []

  const handleAddEmail = () => {
    if (newEmailRecipient.trim() && newEmailRecipient.includes('@')) {
      setValue('notifications.email_recipients', [...emailRecipients, newEmailRecipient.trim()])
      setNewEmailRecipient('')
    }
  }

  const handleRemoveEmail = (index: number) => {
    const newEmails = emailRecipients.filter((_: any, i: number) => i !== index)
    setValue('notifications.email_recipients', newEmails)
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      e.preventDefault()
      handleAddEmail()
    }
  }

  return (
    <div className="space-y-6">
      {/* Schedule Configuration */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Schedule Configuration</CardTitle>
              <p className="text-sm text-muted-foreground">
                Set up automatic job execution
              </p>
            </div>
            <Checkbox
              checked={schedule?.enabled ?? false}
              onCheckedChange={(checked) => 
                setValue('schedule.enabled', checked)
              }
            />
          </div>
        </CardHeader>
        {schedule?.enabled && (
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <FormField
                label="Frequency"
                required
                error={errors.schedule?.frequency?.message}
                description="How often should the job run"
              >
                <Select
                  {...register('schedule.frequency')}
                  options={FREQUENCY_OPTIONS}
                  error={errors.schedule?.frequency?.message}
                />
              </FormField>

              <FormField
                label="Timezone"
                required
                error={errors.schedule?.timezone?.message}
                description="Timezone for scheduling"
              >
                <Select
                  {...register('schedule.timezone')}
                  options={TIMEZONE_OPTIONS}
                  error={errors.schedule?.timezone?.message}
                />
              </FormField>

              <FormField
                label="Start Time"
                error={errors.schedule?.start_time?.message}
                description="Time to start execution (HH:MM)"
              >
                <Input
                  type="time"
                  {...register('schedule.start_time')}
                  error={errors.schedule?.start_time?.message}
                />
              </FormField>

              <FormField
                label="Start Date"
                error={errors.schedule?.start_date?.message}
                description="Date to start scheduling"
              >
                <Input
                  type="date"
                  {...register('schedule.start_date')}
                  error={errors.schedule?.start_date?.message}
                />
              </FormField>

              <FormField
                label="End Date"
                error={errors.schedule?.end_date?.message}
                description="Optional end date for scheduling"
              >
                <Input
                  type="date"
                  {...register('schedule.end_date')}
                  error={errors.schedule?.end_date?.message}
                />
              </FormField>

              <FormField
                label="Max Retries"
                error={errors.schedule?.max_retries?.message}
                description="Maximum retry attempts on failure"
              >
                <Input
                  type="number"
                  min="0"
                  max="10"
                  {...register('schedule.max_retries', { valueAsNumber: true })}
                  error={errors.schedule?.max_retries?.message}
                />
              </FormField>
            </div>

            {schedule.frequency === ScheduleFrequency.HOURLY && (
              <FormField
                label="Interval (minutes)"
                error={errors.schedule?.interval_minutes?.message}
                description="Interval in minutes for hourly frequency"
              >
                <Input
                  type="number"
                  min="1"
                  max="1440"
                  {...register('schedule.interval_minutes', { valueAsNumber: true })}
                  error={errors.schedule?.interval_minutes?.message}
                />
              </FormField>
            )}

            {schedule.frequency === ScheduleFrequency.WEEKLY && (
              <FormField
                label="Days of Week"
                description="Select days of the week (0=Sunday, 6=Saturday)"
              >
                <div className="grid grid-cols-7 gap-2">
                  {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map((day, index) => (
                    <label key={day} className="flex flex-col items-center space-y-1">
                      <Checkbox
                        checked={schedule.days_of_week?.includes(index) ?? false}
                        onCheckedChange={(checked) => {
                          const current = schedule.days_of_week || []
                          const updated = checked 
                            ? [...current, index]
                            : current.filter((d: any) => d !== index)
                          setValue('schedule.days_of_week', updated)
                        }}
                      />
                      <span className="text-xs">{day}</span>
                    </label>
                  ))}
                </div>
              </FormField>
            )}

            {schedule.frequency === ScheduleFrequency.MONTHLY && (
              <FormField
                label="Day of Month"
                error={errors.schedule?.day_of_month?.message}
                description="Day of the month to run (1-31)"
              >
                <Input
                  type="number"
                  min="1"
                  max="31"
                  {...register('schedule.day_of_month', { valueAsNumber: true })}
                  error={errors.schedule?.day_of_month?.message}
                />
              </FormField>
            )}
          </CardContent>
        )}
      </Card>

      {/* Notification Configuration */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Notification Configuration</CardTitle>
              <p className="text-sm text-muted-foreground">
                Configure alerts and notifications
              </p>
            </div>
            <Checkbox
              checked={notifications?.enabled ?? false}
              onCheckedChange={(checked) => 
                setValue('notifications.enabled', checked)
              }
            />
          </div>
        </CardHeader>
        {notifications?.enabled && (
          <CardContent className="space-y-6">
            {/* Email Notifications */}
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h4 className="font-medium">Email Notifications</h4>
                <Checkbox
                  checked={notifications.email_enabled ?? false}
                  onCheckedChange={(checked) => 
                    setValue('notifications.email_enabled', checked)
                  }
                />
              </div>

              {notifications.email_enabled && (
                <div className="space-y-4">
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Email Recipients</label>
                    <div className="flex gap-2">
                      <Input
                        type="email"
                        value={newEmailRecipient}
                        onChange={(e) => setNewEmailRecipient(e.target.value)}
                        onKeyPress={handleKeyPress}
                        placeholder="user@example.com"
                        className="flex-1"
                      />
                      <Button type="button" onClick={handleAddEmail}>
                        Add
                      </Button>
                    </div>
                    {emailRecipients.map((email: unknown, index: number) => (
                      <div key={index} className="flex items-center gap-2 p-2 border rounded">
                        <span className="flex-1 text-sm">{String(email)}</span>
                        <Button
                          type="button"
                          variant="outline"
                          size="sm"
                          onClick={() => handleRemoveEmail(index)}
                        >
                          Remove
                        </Button>
                      </div>
                    ))}
                  </div>

                  <div className="space-y-2">
                    <label className="text-sm font-medium">Email Events</label>
                    <div className="space-y-2">
                      <label className="flex items-center space-x-2">
                        <Checkbox
                          checked={notifications.notify_on_start ?? false}
                          onCheckedChange={(checked) => 
                            setValue('notifications.notify_on_start', checked)
                          }
                        />
                        <span className="text-sm">Notify on job start</span>
                      </label>

                      <label className="flex items-center space-x-2">
                        <Checkbox
                          checked={notifications.notify_on_success ?? false}
                          onCheckedChange={(checked) => 
                            setValue('notifications.notify_on_success', checked)
                          }
                        />
                        <span className="text-sm">Notify on job success</span>
                      </label>

                      <label className="flex items-center space-x-2">
                        <Checkbox
                          checked={notifications.notify_on_failure ?? true}
                          onCheckedChange={(checked) => 
                            setValue('notifications.notify_on_failure', checked)
                          }
                        />
                        <span className="text-sm">Notify on job failure</span>
                      </label>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Webhook Notifications */}
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h4 className="font-medium">Webhook Notifications</h4>
                <Checkbox
                  checked={notifications.webhook_enabled ?? false}
                  onCheckedChange={(checked) => 
                    setValue('notifications.webhook_enabled', checked)
                  }
                />
              </div>

              {notifications.webhook_enabled && (
                <FormField
                  label="Webhook URL"
                  error={errors.notifications?.webhook_url?.message}
                  description="URL to send webhook notifications"
                >
                  <Input
                    type="url"
                    {...register('notifications.webhook_url')}
                    placeholder="https://your-webhook-url.com/endpoint"
                    error={errors.notifications?.webhook_url?.message}
                  />
                </FormField>
              )}
            </div>

            {/* Slack Notifications */}
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h4 className="font-medium">Slack Notifications</h4>
                <Checkbox
                  checked={notifications.slack_enabled ?? false}
                  onCheckedChange={(checked) => 
                    setValue('notifications.slack_enabled', checked)
                  }
                />
              </div>

              {notifications.slack_enabled && (
                <div className="space-y-4">
                  <FormField
                    label="Slack Webhook URL"
                    error={errors.notifications?.slack_webhook_url?.message}
                    description="Slack webhook URL for notifications"
                  >
                    <Input
                      type="url"
                      {...register('notifications.slack_webhook_url')}
                      placeholder="https://hooks.slack.com/services/..."
                      error={errors.notifications?.slack_webhook_url?.message}
                    />
                  </FormField>

                  <FormField
                    label="Slack Channel"
                    description="Optional channel name (e.g., #alerts)"
                  >
                    <Input
                      {...register('notifications.slack_channel')}
                      placeholder="#alerts"
                    />
                  </FormField>
                </div>
              )}
            </div>
          </CardContent>
        )}
      </Card>
    </div>
  )
}