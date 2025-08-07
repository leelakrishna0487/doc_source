
import { Link, useLocation } from 'react-router-dom'
import {
  Breadcrumb,
  BreadcrumbList,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { IconFileAi, IconChartBar, IconMedicalCross, IconShield, IconFileText, IconScale } from '@tabler/icons-react'

const dociqRoutes = {
  '/dociq/financial': {
    title: 'Financial',
    icon: IconChartBar,
  },
  '/dociq/healthcare': {
    title: 'Healthcare',
    icon: IconMedicalCross,
  },
  '/dociq/insurance': {
    title: 'Insurance',
    icon: IconShield,
  },
  '/dociq/contract': {
    title: 'Contract',
    icon: IconFileText,
  },
  '/dociq/legal': {
    title: 'Legal',
    icon: IconScale,
  },
}

const DocIQBreadcrumb = () => {
  const location = useLocation()
  const currentRoute = dociqRoutes[location.pathname as keyof typeof dociqRoutes]

  if (!currentRoute) {
    return null
  }

  const CurrentIcon = currentRoute.icon

  return (
    <Breadcrumb className="mb-6">
      <BreadcrumbList>
        <BreadcrumbItem>
          <BreadcrumbLink asChild>
            <Link to="/dashboard" className="flex items-center space-x-1">
              <span>Dashboard</span>
            </Link>
          </BreadcrumbLink>
        </BreadcrumbItem>
        <BreadcrumbSeparator />
        <BreadcrumbItem>
          <BreadcrumbLink asChild>
            <Link to="/dociq/financial" className="flex items-center space-x-1">
              <IconFileAi className="h-4 w-4" />
              <span>DocIQ™</span>
            </Link>
          </BreadcrumbLink>
        </BreadcrumbItem>
        <BreadcrumbSeparator />
        <BreadcrumbItem>
          <BreadcrumbPage className="flex items-center space-x-1">
            <CurrentIcon className="h-4 w-4" />
            <span>{currentRoute.title}</span>
          </BreadcrumbPage>
        </BreadcrumbItem>
      </BreadcrumbList>
    </Breadcrumb>
  )
}

export default DocIQBreadcrumb