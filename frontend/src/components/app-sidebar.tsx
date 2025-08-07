import * as React from "react"
import {
  IconCamera,
  IconChartBar,
  IconDashboard,
  IconDatabase,
  IconFileAi,
  IconFileDescription,
  IconFileText,
  IconFileWord,
  IconHelp,
  IconInnerShadowTop,
  IconListDetails,
  IconMedicalCross,
  IconReport,
  IconScale,
  IconSettings,
  IconShield,
} from "@tabler/icons-react"

import { NavDocuments } from "@/components/nav-documents"
import { NavMain } from "@/components/nav-main"
import { NavSecondary } from "@/components/nav-secondary"
import { NavUser } from "@/components/nav-user"
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from "@/components/ui/sidebar"

const data = {
  user: {
    name: "Document Sourcing",
    email: "admin@docsourcing.com",
    avatar: "/avatars/user.jpg",
  },
  navMain: [
    {
      title: "Dashboard",
      url: "/dashboard",
      icon: IconDashboard,
    },
    {
      title: "CrawlMaster™",
      url: "/create-job/list",
      icon: IconListDetails,
      items: [
        {
          title: "CrawlMaster Jobs",
          url: "/create-job/list",
        },
        {
          title: "Create Job",
          url: "/create-job",
        },
      ],
    },
    {
      title: "DOCIQ™",
      url: "/dociq/financial",
      icon: IconFileAi,
      items: [
        {
          title: "Financial",
          url: "/dociq/financial",
          icon: IconChartBar,
        },
        {
          title: "Healthcare",
          url: "/dociq/healthcare",
          icon: IconMedicalCross,
        },
        {
          title: "Insurance",
          url: "/dociq/insurance",
          icon: IconShield,
        },
        {
          title: "Contract",
          url: "/dociq/contract",
          icon: IconFileText,
        },
        {
          title: "Legal",
          url: "/dociq/legal",
          icon: IconScale,
        },
      ],
    },
    {
      title: "InsightAgent™",
      url: "/analytics",
      icon: IconChartBar,
    },
    {
      title: "Settings",
      url: "/settings",
      icon: IconSettings,
    },
  ],
  navSecondary: [
    {
      title: "Support",
      url: "#",
      icon: IconHelp,
    },
    {
      title: "Feedback",
      url: "#",
      icon: IconReport,
    },
  ],
  documents: [
    {
      name: "Capture",
      icon: IconCamera,
      url: "#",
    },
    {
      name: "Proposal",
      icon: IconFileDescription,
      url: "#",
    },
    {
      name: "Prompts",
      icon: IconFileAi,
      url: "#",
    },
  ],
  tools: [
    {
      name: "Data Library",
      url: "#",
      icon: IconDatabase,
    },
    {
      name: "Reports",
      url: "#",
      icon: IconReport,
    },
    {
      name: "Word Assistant",
      url: "#",
      icon: IconFileWord,
    },
  ],
}

export function AppSidebar({ ...props }: React.ComponentProps<typeof Sidebar>) {
  return (
    <Sidebar collapsible="offcanvas" {...props}>
      <SidebarHeader>
        <SidebarMenu>
          <SidebarMenuItem>
            <SidebarMenuButton
              asChild
              className="data-[slot=sidebar-menu-button]:!p-1.5"
            >
              <a href="#">
                <IconInnerShadowTop className="!size-5" />
                <span className="text-base font-semibold">SynTheX</span>
              </a>
            </SidebarMenuButton>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarHeader>
      <SidebarContent>
        <NavMain items={data.navMain} />
        <NavDocuments items={data.documents} />
        <NavSecondary items={data.navSecondary} className="mt-auto" />
      </SidebarContent>
      <SidebarFooter>
        <NavUser user={data.user} />
      </SidebarFooter>
    </Sidebar>
  )
}
