---
inclusion: manual
---

# 🚨 shadcn/ui Enforcement Summary

## CRITICAL: This is MANDATORY for ALL frontend development

### Quick Reference Card

#### ✅ ALWAYS DO

```typescript
// Use shadcn/ui components
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

// Use proper shadcn/ui patterns
const MyComponent = () => (
  <Card>
    <CardHeader>
      <CardTitle>Title</CardTitle>
    </CardHeader>
    <CardContent>
      <Button variant="default">Click me</Button>
    </CardContent>
  </Card>
);
```

#### ❌ NEVER DO

```typescript
// FORBIDDEN: Custom UI components
const CustomButton = () => <button>...</button>;
const CustomInput = () => <input>...</input>;
const CustomCard = () => <div className="card">...</div>;

// FORBIDDEN: Wrong import paths
import { Button } from "@/components/ui/Button"; // Capital B is wrong
import { Card } from "@/components/ui/Card"; // Capital C is wrong
```

## Installation Commands (MANDATORY)

### Core Components (Install First)

```bash
npx shadcn@latest init
npx shadcn@latest add button input label textarea
npx shadcn@latest add card badge progress tabs
npx shadcn@latest add select checkbox radio-group switch
```

### Layout Components

```bash
npx shadcn@latest add table separator breadcrumb
npx shadcn@latest add dropdown-menu sheet dialog
npx shadcn@latest add sidebar navigation-menu
npx shadcn@latest add accordion collapsible
```

### shadcn/ui Blocks (HIGHLY RECOMMENDED)

```bash
# Dashboard Blocks - Use these for complete dashboard layouts
npx shadcn@latest add dashboard-01  # Complete dashboard with sidebar
npx shadcn@latest add dashboard-02  # Alternative dashboard layout
npx shadcn@latest add dashboard-03  # Minimal dashboard layout

# Sidebar Blocks - Use these for navigation layouts
npx shadcn@latest add sidebar-01    # Basic sidebar layout
npx shadcn@latest add sidebar-02    # Advanced sidebar with collapsible sections
npx shadcn@latest add sidebar-03    # Minimal sidebar

# Authentication Blocks
npx shadcn@latest add authentication-01  # Login/signup forms
npx shadcn@latest add authentication-02  # Alternative auth layout
```

### Form Components

```bash
npx shadcn@latest add form calendar date-picker
npx shadcn@latest add slider toggle
```

### Feedback Components

```bash
npx shadcn@latest add toast alert skeleton
```

## Code Review Checklist (MANDATORY)

### Before Submitting PR

- [ ] No custom UI components created when shadcn/ui alternative exists
- [ ] All imports use lowercase paths (`@/components/ui/button`)
- [ ] Components follow shadcn/ui composition patterns
- [ ] Forms use shadcn/ui form components with react-hook-form
- [ ] Tables use shadcn/ui Table components
- [ ] Layouts use shadcn/ui blocks where applicable
- [ ] No custom styling that overrides shadcn/ui components
- [ ] Proper TypeScript types used with shadcn/ui components

### Reviewer Checklist

- [ ] Verify no custom UI components when shadcn/ui exists
- [ ] Check import paths are lowercase
- [ ] Ensure proper shadcn/ui patterns are followed
- [ ] Verify accessibility is maintained (shadcn/ui provides this)
- [ ] Check responsive design follows shadcn/ui patterns

## Common Patterns (REFERENCE)

### Dashboard Layout (RECOMMENDED: Use shadcn/ui Blocks)

#### Option 1: Use Complete Dashboard Block (PREFERRED)

```bash
# Install complete dashboard block
npx shadcn@latest add dashboard-01

# This provides a complete dashboard layout with:
# - Sidebar navigation
# - Header with user menu
# - Main content area with metrics cards
# - Responsive design
# - Dark/light mode support
```

#### Option 2: Use Sidebar Block + Custom Content

```bash
# Install sidebar block
npx shadcn@latest add sidebar-02

# Then compose with dashboard content
```

#### Option 3: Manual Composition (Only if blocks don't fit)

```typescript
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";

const Dashboard = () => (
  <div className="space-y-6">
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">Total Jobs</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">1,234</div>
          <p className="text-xs text-muted-foreground">
            +20.1% from last month
          </p>
        </CardContent>
      </Card>
    </div>
  </div>
);
```

### Form Layout

```typescript
import { useForm } from "react-hook-form";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const JobForm = () => {
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm();

  return (
    <Card>
      <CardHeader>
        <CardTitle>Create Job</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="space-y-2">
          <Label htmlFor="name">Job Name</Label>
          <Input
            id="name"
            {...register("name", { required: true })}
            placeholder="Enter job name"
            className={errors.name ? "border-red-500" : ""}
          />
          {errors.name && (
            <p className="text-sm text-red-500">Job name is required</p>
          )}
        </div>
        <Button type="submit" className="w-full">
          Create Job
        </Button>
      </CardContent>
    </Card>
  );
};
```

### Data Table

```typescript
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

const JobsTable = ({ jobs }) => (
  <Table>
    <TableHeader>
      <TableRow>
        <TableHead>Name</TableHead>
        <TableHead>Status</TableHead>
        <TableHead>Actions</TableHead>
      </TableRow>
    </TableHeader>
    <TableBody>
      {jobs.map((job) => (
        <TableRow key={job.id}>
          <TableCell>{job.name}</TableCell>
          <TableCell>
            <Badge>{job.status}</Badge>
          </TableCell>
          <TableCell>
            <Button size="sm">View</Button>
          </TableCell>
        </TableRow>
      ))}
    </TableBody>
  </Table>
);
```

## Enforcement Rules (NON-NEGOTIABLE)

### PR Rejection Criteria

**Pull requests will be IMMEDIATELY REJECTED if they contain:**

- Custom UI components when shadcn/ui alternatives exist
- Incorrect import paths using capital letters
- Custom styling that overrides shadcn/ui components
- Forms not using shadcn/ui form components
- Tables not using shadcn/ui Table components
- Any custom Button, Input, Card, Select, Dialog, or other UI components

### Exception Process (RARE)

**If shadcn/ui doesn't provide a needed component:**

1. **Verify** component doesn't exist in shadcn/ui documentation
2. **Check** if it can be composed from existing shadcn/ui components
3. **Get approval** from tech lead before creating custom component
4. **Follow** shadcn/ui design patterns in custom component
5. **Plan** migration when shadcn/ui adds the component

## Resources (MANDATORY READING)

- **shadcn/ui Documentation**: https://ui.shadcn.com
- **shadcn/ui Components**: https://ui.shadcn.com/docs/components
- **shadcn/ui Blocks**: https://ui.shadcn.com/blocks
- **Radix UI Documentation**: https://www.radix-ui.com
- **Tailwind CSS**: https://tailwindcss.com

## Getting Help

1. Check shadcn/ui documentation first
2. Look for similar patterns in existing codebase
3. Ask in team chat for shadcn/ui specific questions
4. Create GitHub issue if shadcn/ui component is missing

---

**Remember: This is not optional. All UI components must use shadcn/ui.**

_Last Updated: 2025-01-25_
_Version: 1.0.0 - Initial shadcn/ui Enforcement_
