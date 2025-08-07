import { AppSidebar } from '@/components/app-sidebar'
import { SidebarProvider, SidebarInset, SidebarTrigger } from '@/components/ui/sidebar'
import { Separator } from '@/components/ui/separator'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { IconTool, IconBell, IconArrowLeft } from '@tabler/icons-react'
import { Link } from 'react-router-dom'

interface ComingSoonProps {
  documentType: string
  description: string
  icon: React.ComponentType<{ className?: string }>
}

const ComingSoon: React.FC<ComingSoonProps> = ({ documentType, description, icon: Icon }) => {
  return (
    <SidebarProvider>
      <AppSidebar />
      <SidebarInset>
        <header className="flex h-16 shrink-0 items-center gap-2 transition-[width,height] ease-linear group-has-[[data-collapsible=icon]]/sidebar-wrapper:h-12">
          <div className="flex items-center gap-2 px-4">
            <SidebarTrigger className="-ml-1" />
            <Separator orientation="vertical" className="mr-2 h-4" />
            <Breadcrumb>
              <BreadcrumbList>
                <BreadcrumbItem className="hidden md:block">
                  <BreadcrumbLink href="/dashboard">
                    Document Sourcing
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="hidden md:block" />
                <BreadcrumbItem className="hidden md:block">
                  <BreadcrumbLink href="/dociq/financial">
                    DocIQ™
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="hidden md:block" />
                <BreadcrumbItem>
                  <BreadcrumbPage>{documentType}</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          </div>
        </header>
        <div className="flex flex-1 flex-col gap-4 p-4 pt-0">
          <div className="@container/main min-h-[100vh] flex-1 rounded-xl bg-muted/50 md:min-h-min">
            <div className="flex-1 space-y-4 p-4 md:p-8 pt-6">
              {/* Header */}
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  <Button variant="ghost" size="sm" asChild>
                    <Link to="/dociq/financial">
                      <IconArrowLeft className="h-4 w-4 mr-2" />
                      Back to DocIQ™
                    </Link>
                  </Button>
                  <div>
                    <div className="flex items-center space-x-2">
                      <Icon className="h-8 w-8 text-muted-foreground" />
                      <h1 className="text-3xl font-bold">DocIQ™ {documentType}</h1>
                      <Badge variant="secondary">Coming Soon</Badge>
                    </div>
                    <p className="text-muted-foreground">{description}</p>
                  </div>
                </div>
              </div>

              {/* Coming Soon Card */}
              <div className="flex justify-center">
          <Card className="w-full max-w-2xl">
            <CardHeader className="text-center">
              <div className="flex justify-center mb-4">
                <IconTool className="h-16 w-16 text-muted-foreground/50" />
              </div>
              <CardTitle className="text-2xl">Coming Soon</CardTitle>
            </CardHeader>
            <CardContent className="text-center space-y-6">
              <p className="text-muted-foreground">
                DocIQ™ {documentType} is currently under development. This module will provide 
                advanced document intelligence and extraction capabilities specifically designed 
                for {documentType.toLowerCase()} documents.
              </p>

              <div className="space-y-4">
                <h3 className="font-semibold">Planned Features:</h3>
                <div className="grid gap-3 text-sm text-muted-foreground">
                  <div className="flex items-center space-x-2">
                    <Badge variant="outline" className="w-2 h-2 p-0 rounded-full" />
                    <span>Intelligent document processing and extraction</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Badge variant="outline" className="w-2 h-2 p-0 rounded-full" />
                    <span>Structured data validation with Pydantic schemas</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Badge variant="outline" className="w-2 h-2 p-0 rounded-full" />
                    <span>Vector embeddings for semantic search</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Badge variant="outline" className="w-2 h-2 p-0 rounded-full" />
                    <span>Change detection and comparison tools</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Badge variant="outline" className="w-2 h-2 p-0 rounded-full" />
                    <span>Natural language Q&A interface</span>
                  </div>
                </div>
              </div>

              <div className="pt-4">
                <Button>
                  <IconBell className="mr-2 h-4 w-4" />
                  Notify Me When Available
                </Button>
              </div>

              <div className="pt-4 border-t">
                <p className="text-xs text-muted-foreground">
                  In the meantime, you can explore DocIQ™ Financial which is currently available.
                </p>
                <Button variant="outline" className="mt-2" asChild>
                  <Link to="/dociq/financial">
                    Try DocIQ™ Financial
                  </Link>
                </Button>
              </div>
            </CardContent>
          </Card>
              </div>
            </div>
          </div>
        </div>
      </SidebarInset>
    </SidebarProvider>
  )
}

export default ComingSoon