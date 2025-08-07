import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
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
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Switch } from '@/components/ui/switch'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Badge } from '@/components/ui/badge'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog'
import {
  Settings as SettingsIcon,
  Globe,
  Bell,
  Key,
  Save,
  RefreshCw,
  Eye,
  EyeOff,
  Plus,
  Trash2,
  CheckCircle,
  FileText
} from 'lucide-react'
import { SimpleToast } from '@/components/ui/SimpleToast'
import { DocIQSettings } from '@/components/Settings/DocIQSettings'
import { Toaster } from 'sonner'

// Schema definitions for form validation
const generalSettingsSchema = z.object({
  appName: z.string().min(1, 'Application name is required'),
  defaultLanguage: z.string(),
  timezone: z.string(),
  theme: z.enum(['light', 'dark', 'system']),
  enableAnalytics: z.boolean(),
  enableNotifications: z.boolean(),
  maxConcurrentJobs: z.number().min(1).max(20),
  defaultJobTimeout: z.number().min(30).max(3600),
})

type GeneralSettings = z.infer<typeof generalSettingsSchema>

interface ApiKey {
  id: string
  name: string
  key: string
  createdAt: string
  lastUsed?: string
  isActive: boolean
}

export default function Settings() {
  const [activeTab, setActiveTab] = useState('general')
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)
  const [showApiKey, setShowApiKey] = useState<{ [key: string]: boolean }>({})
  const [apiKeys, setApiKeys] = useState<ApiKey[]>([
    {
      id: '1',
      name: 'Production API Key',
      key: 'sk-1234567890abcdef1234567890abcdef',
      createdAt: '2024-01-15',
      lastUsed: '2024-01-26',
      isActive: true
    },
    {
      id: '2',
      name: 'Development API Key', 
      key: 'sk-abcdef1234567890abcdef1234567890',
      createdAt: '2024-01-10',
      lastUsed: '2024-01-25',
      isActive: true
    }
  ])
  const [newApiKeyName, setNewApiKeyName] = useState('')
  const [showNewApiKeyDialog, setShowNewApiKeyDialog] = useState(false)

  // Form configuration
  const generalForm = useForm<GeneralSettings>({
    resolver: zodResolver(generalSettingsSchema),
    defaultValues: {
      appName: 'Document Sourcing Platform',
      defaultLanguage: 'en',
      timezone: 'UTC',
      theme: 'system',
      enableAnalytics: true,
      enableNotifications: true,
      maxConcurrentJobs: 5,
      defaultJobTimeout: 300,
    }
  })

  const handleSaveSettings = (formType: string) => {
    setToast({ message: `${formType} settings saved successfully!`, type: 'success' })
  }

  const toggleApiKeyVisibility = (keyId: string) => {
    setShowApiKey(prev => ({ ...prev, [keyId]: !prev[keyId] }))
  }

  const generateApiKey = () => {
    if (!newApiKeyName.trim()) {
      setToast({ message: 'Please enter a name for the API key', type: 'error' })
      return
    }

    const newKey: ApiKey = {
      id: Date.now().toString(),
      name: newApiKeyName,
      key: `sk-${Math.random().toString(36).substring(2, 15)}${Math.random().toString(36).substring(2, 15)}`,
      createdAt: new Date().toISOString().split('T')[0],
      isActive: true
    }

    setApiKeys(prev => [...prev, newKey])
    setNewApiKeyName('')
    setShowNewApiKeyDialog(false)
    setToast({ message: 'API key generated successfully!', type: 'success' })
  }

  const deleteApiKey = (keyId: string) => {
    setApiKeys(prev => prev.filter(key => key.id !== keyId))
    setToast({ message: 'API key deleted successfully!', type: 'success' })
  }

  const toggleApiKeyStatus = (keyId: string) => {
    setApiKeys(prev => prev.map(key => 
      key.id === keyId ? { ...key, isActive: !key.isActive } : key
    ))
    setToast({ message: 'API key status updated!', type: 'success' })
  }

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
                  <BreadcrumbLink href="#">
                    Document Sourcing
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="hidden md:block" />
                <BreadcrumbItem>
                  <BreadcrumbPage>Settings</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          </div>
        </header>
        <div className="flex flex-1 flex-col gap-4 p-4 pt-0">
          <div className="@container/main min-h-[100vh] flex-1 rounded-xl bg-muted/50 md:min-h-min">
            <div className="space-y-6 p-4 md:p-8 pt-6">
              {/* Header */}
              <div>
                <h1 className="text-3xl font-bold">Settings</h1>
                <p className="text-muted-foreground">
                  Configure application settings and preferences
                </p>
              </div>

              {/* Settings Tabs */}
              <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-4">
                <TabsList className="grid w-full grid-cols-3 lg:grid-cols-5">
                  <TabsTrigger value="general" className="flex items-center gap-2">
                    <SettingsIcon className="h-4 w-4" />
                    General
                  </TabsTrigger>
                  <TabsTrigger value="crawling" className="flex items-center gap-2">
                    <Globe className="h-4 w-4" />
                    Crawling
                  </TabsTrigger>
                  <TabsTrigger value="dociq" className="flex items-center gap-2">
                    <FileText className="h-4 w-4" />
                    DocIQ™
                  </TabsTrigger>
                  <TabsTrigger value="notifications" className="flex items-center gap-2">
                    <Bell className="h-4 w-4" />
                    Notifications
                  </TabsTrigger>
                  <TabsTrigger value="api" className="flex items-center gap-2">
                    <Key className="h-4 w-4" />
                    API Keys
                  </TabsTrigger>
                </TabsList>

                {/* General Settings Tab */}
                <TabsContent value="general" className="space-y-4">
                  <Card>
                    <CardHeader>
                      <CardTitle>General Settings</CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-6">
                      <form onSubmit={generalForm.handleSubmit(() => handleSaveSettings('General'))} className="space-y-4">
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                          <div className="space-y-2">
                            <Label htmlFor="appName">Application Name</Label>
                            <Input
                              id="appName"
                              {...generalForm.register('appName')}
                              placeholder="Enter application name"
                            />
                            {generalForm.formState.errors.appName && (
                              <p className="text-sm text-red-500">{generalForm.formState.errors.appName.message}</p>
                            )}
                          </div>
                          <div className="space-y-2">
                            <Label htmlFor="theme">Theme</Label>
                            <Select value={generalForm.watch('theme')} onValueChange={(value) => generalForm.setValue('theme', value as 'light' | 'dark' | 'system')}>
                              <SelectTrigger>
                                <SelectValue placeholder="Select theme" />
                              </SelectTrigger>
                              <SelectContent>
                                <SelectItem value="light">Light</SelectItem>
                                <SelectItem value="dark">Dark</SelectItem>
                                <SelectItem value="system">System</SelectItem>
                              </SelectContent>
                            </Select>
                          </div>
                          <div className="space-y-2">
                            <Label htmlFor="maxConcurrentJobs">Max Concurrent Jobs</Label>
                            <Input
                              id="maxConcurrentJobs"
                              type="number"
                              min="1"
                              max="20"
                              {...generalForm.register('maxConcurrentJobs', { valueAsNumber: true })}
                            />
                          </div>
                          <div className="space-y-2">
                            <Label htmlFor="defaultJobTimeout">Default Job Timeout (seconds)</Label>
                            <Input
                              id="defaultJobTimeout"
                              type="number"
                              min="30"
                              max="3600"
                              {...generalForm.register('defaultJobTimeout', { valueAsNumber: true })}
                            />
                          </div>
                        </div>
                        
                        <div className="space-y-4">
                          <div className="flex items-center justify-between">
                            <div className="space-y-0.5">
                              <Label>Enable Analytics</Label>
                              <p className="text-sm text-muted-foreground">Collect usage analytics to improve the application</p>
                            </div>
                            <Switch
                              checked={generalForm.watch('enableAnalytics')}
                              onCheckedChange={(checked) => generalForm.setValue('enableAnalytics', checked)}
                            />
                          </div>
                          <div className="flex items-center justify-between">
                            <div className="space-y-0.5">
                              <Label>Enable Notifications</Label>
                              <p className="text-sm text-muted-foreground">Receive notifications about job status changes</p>
                            </div>
                            <Switch
                              checked={generalForm.watch('enableNotifications')}
                              onCheckedChange={(checked) => generalForm.setValue('enableNotifications', checked)}
                            />
                          </div>
                        </div>
                        
                        <div className="flex gap-2 pt-4">
                          <Button type="submit" className="flex items-center gap-2">
                            <Save className="h-4 w-4" />
                            Save Changes
                          </Button>
                          <Button 
                            type="button" 
                            variant="outline" 
                            onClick={() => handleSaveSettings('General')}
                            className="flex items-center gap-2"
                          >
                            <RefreshCw className="h-4 w-4" />
                            Reset to Defaults
                          </Button>
                        </div>
                      </form>
                    </CardContent>
                  </Card>
                </TabsContent>

                {/* DocIQ™ Settings Tab */}
                <TabsContent value="dociq" className="space-y-4">
                  <DocIQSettings 
                    onSave={() => handleSaveSettings('DocIQ™')}
                    onReset={() => handleSaveSettings('DocIQ™ reset')}
                  />
                </TabsContent>

                {/* API Keys Tab */}
                <TabsContent value="api" className="space-y-4">
                  <Card>
                    <CardHeader>
                      <div className="flex items-center justify-between">
                        <CardTitle>API Key Management</CardTitle>
                        <Dialog open={showNewApiKeyDialog} onOpenChange={setShowNewApiKeyDialog}>
                          <DialogTrigger asChild>
                            <Button className="flex items-center gap-2">
                              <Plus className="h-4 w-4" />
                              Generate New Key
                            </Button>
                          </DialogTrigger>
                          <DialogContent>
                            <DialogHeader>
                              <DialogTitle>Generate New API Key</DialogTitle>
                              <DialogDescription>
                                Create a new API key for accessing the Document Sourcing API.
                              </DialogDescription>
                            </DialogHeader>
                            <div className="space-y-4">
                              <div className="space-y-2">
                                <Label htmlFor="keyName">Key Name</Label>
                                <Input
                                  id="keyName"
                                  value={newApiKeyName}
                                  onChange={(e) => setNewApiKeyName(e.target.value)}
                                  placeholder="Enter a name for this API key"
                                />
                              </div>
                            </div>
                            <DialogFooter>
                              <Button variant="outline" onClick={() => setShowNewApiKeyDialog(false)}>
                                Cancel
                              </Button>
                              <Button onClick={generateApiKey}>
                                Generate Key
                              </Button>
                            </DialogFooter>
                          </DialogContent>
                        </Dialog>
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-4">
                      {apiKeys.map((apiKey) => (
                        <div key={apiKey.id} className="flex items-center justify-between p-4 border rounded-lg">
                          <div className="space-y-1">
                            <div className="flex items-center gap-2">
                              <h4 className="font-medium">{apiKey.name}</h4>
                              <Badge variant={apiKey.isActive ? 'default' : 'secondary'}>
                                {apiKey.isActive ? 'Active' : 'Inactive'}
                              </Badge>
                            </div>
                            <div className="flex items-center gap-2 text-sm text-muted-foreground">
                              <span>Created: {apiKey.createdAt}</span>
                              {apiKey.lastUsed && <span>• Last used: {apiKey.lastUsed}</span>}
                            </div>
                            <div className="flex items-center gap-2">
                              <code className="text-sm bg-muted px-2 py-1 rounded">
                                {showApiKey[apiKey.id] ? apiKey.key : `${apiKey.key.substring(0, 12)}...`}
                              </code>
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => toggleApiKeyVisibility(apiKey.id)}
                              >
                                {showApiKey[apiKey.id] ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                              </Button>
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            <Button
                              variant="outline"
                              size="sm"
                              onClick={() => toggleApiKeyStatus(apiKey.id)}
                            >
                              {apiKey.isActive ? 'Deactivate' : 'Activate'}
                            </Button>
                            <Button
                              variant="destructive"
                              size="sm"
                              onClick={() => deleteApiKey(apiKey.id)}
                            >
                              <Trash2 className="h-4 w-4" />
                            </Button>
                          </div>
                        </div>
                      ))}
                    </CardContent>
                  </Card>
                </TabsContent>

                {/* Placeholder tabs for other sections */}
                <TabsContent value="crawling" className="space-y-4">
                  <Card>
                    <CardHeader>
                      <CardTitle>Crawling Configuration</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="flex items-center gap-2 text-muted-foreground">
                        <CheckCircle className="h-5 w-5" />
                        <p>Crawling settings will be implemented in the next iteration.</p>
                      </div>
                    </CardContent>
                  </Card>
                </TabsContent>

                <TabsContent value="notifications" className="space-y-4">
                  <Card>
                    <CardHeader>
                      <CardTitle>Notification Settings</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="flex items-center gap-2 text-muted-foreground">
                        <CheckCircle className="h-5 w-5" />
                        <p>Notification settings will be implemented in the next iteration.</p>
                      </div>
                    </CardContent>
                  </Card>
                </TabsContent>
              </Tabs>

              {/* Toast notification */}
              {toast && (
                <SimpleToast
                  message={toast.message}
                  type={toast.type}
                  onClose={() => setToast(null)}
                />
              )}
            </div>
          </div>
        </div>
      </SidebarInset>
      <Toaster position="top-right" />
    </SidebarProvider>
  )
}