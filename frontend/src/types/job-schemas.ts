import { z } from 'zod'

export const jobConfigSchema = z.object({
  name: z.string().min(1, 'Job name is required'),
  description: z.string().optional(),
  urls: z
    .array(z.string().url({ message: 'Must be a valid URL' }))
    .min(1, 'At least one URL is required'),
  schedule: z.string().optional(),
  filters: z
    .array(
      z.object({
        type: z.enum(['include', 'exclude']),
        pattern: z.string().min(1, 'Pattern is required'),
        field: z.enum(['url', 'content', 'title']),
      })
    )
    .optional(),
  extractionRules: z
    .array(
      z.object({
        name: z.string().min(1, 'Rule name is required'),
        selector: z.string().min(1, 'CSS selector is required'),
        attribute: z.string().optional(),
        required: z.boolean(),
      })
    )
    .optional(),
  notificationSettings: z
    .object({
      email: z.array(z.string().email()).optional(),
      webhook: z.string().url().optional(),
      onSuccess: z.boolean(),
      onFailure: z.boolean(),
      onChange: z.boolean(),
    })
    .optional(),
})

export type JobConfigSchema = z.infer<typeof jobConfigSchema>
