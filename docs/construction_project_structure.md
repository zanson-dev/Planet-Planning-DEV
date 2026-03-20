
# Construction Project Structure (Enterprise Level)
### Example structure inspired by large contractors such as NCC / Skanska / Peab

This document describes a **typical enterprise project structure** for a large construction company.  
It can be used as a conceptual architecture for systems like **Planet Planner** or other construction ERP platforms.

---

# 1. Corporate Structure

Large construction companies normally organize work in multiple layers.

```
Corporation
│
├─ Business Area
│   ├─ Region
│   │   ├─ Department / Division
│   │   │   ├─ Project Portfolio
│   │   │   │   ├─ Project
```

### Example

```
NCC Group
│
├─ Building Sweden
│   ├─ Region West
│   │   ├─ Göteborg Department
│   │   │   ├─ Residential Portfolio
│   │   │   │   ├─ Project: Gothenburg Housing Block A
│   │   │   │   ├─ Project: Gothenburg Housing Block B
```

---

# 2. Project Command Structure

Each project normally has its own internal hierarchy.

```
Project
│
├─ Governance
├─ Contract
├─ Finance
├─ Planning
├─ Procurement
├─ Production
├─ Quality & Safety
├─ Documents & Drawings
├─ Resources
├─ Risks
└─ Reporting
```

---

# 3. Typical Project Roles

```
Executive / Business Level
│
├─ Business Area Manager
├─ Regional Manager
└─ Department Manager
```

```
Project Management
│
├─ Project Manager
├─ Production Manager
├─ Site Manager
├─ Project Engineer
└─ Project Controller
```

```
Specialist Roles
│
├─ Estimator
├─ Procurement Manager
├─ HSE / Safety Manager
├─ Design Manager
├─ Planning Engineer
└─ Document Controller
```

```
Execution
│
├─ Workers / Craftsmen
├─ Subcontractors
├─ Equipment Operators
└─ Suppliers
```

---

# 4. Work Breakdown Structure (WBS)

Large construction projects are normally divided into hierarchical work packages.

```
Project
│
├─ Phase
│   ├─ Sub Area
│   │   ├─ Work Package
│   │   │   ├─ Activity
│   │   │   └─ Task
```

Example:

```
Project: Hospital Expansion
│
├─ Phase: Ground Works
│   ├─ Area: Foundation
│   │   ├─ Work Package: Piling
│   │   │   ├─ Activity: Drill Piles
│   │   │   └─ Activity: Reinforcement
```

---

# 5. Financial Structure

Projects normally have a structured cost hierarchy.

```
Project Finance
│
├─ Budget
│   ├─ Cost Codes
│   │   ├─ Labor
│   │   ├─ Materials
│   │   ├─ Equipment
│   │   └─ Subcontractors
│
├─ Actual Costs
│
├─ Forecast
│
└─ Invoices
```

---

# 6. Project Lifecycle

Typical lifecycle in a large construction company.

```
Market / Opportunity
        │
        ▼
Tender / Estimating
        │
        ▼
Contract Signing
        │
        ▼
Project Start
        │
        ▼
Planning
        │
        ▼
Procurement
        │
        ▼
Production
        │
        ▼
Monitoring & Reporting
        │
        ▼
Completion
        │
        ▼
Warranty / Aftermarket
```

---

# 7. Suggested System Module Structure

If implemented in a system like **Planet Planner**, a project could be structured like this:

```
/project/{project_id}
│
├─ overview
├─ team
├─ contract
│
├─ finance
│   ├─ budget
│   ├─ actual
│   ├─ forecast
│   └─ invoices
│
├─ planning
│   ├─ gantt
│   ├─ milestones
│   └─ lookahead
│
├─ production
│   ├─ daily_logs
│   ├─ site_reports
│   └─ checklists
│
├─ procurement
│   ├─ suppliers
│   ├─ purchase_orders
│   └─ subcontractors
│
├─ documents
│   ├─ drawings
│   ├─ revisions
│   └─ approvals
│
├─ quality
│   ├─ deviations
│   ├─ incidents
│   └─ safety
│
├─ changes
│   ├─ ata
│   └─ change_orders
│
├─ resources
│   ├─ staffing
│   ├─ machines
│   └─ materials
│
└─ reporting
    ├─ dashboards
    ├─ kpis
    └─ history
```

---

# 8. Enterprise Data Model (Core Objects)

Core objects that normally exist in a construction ERP:

```
Company
BusinessArea
Region
Department
Project
Contract
Customer
Supplier
User
Role
Task
Activity
CostCode
Invoice
Document
Drawing
ChangeOrder
Risk
Resource
Machine
Timesheet
```

---

# 9. Project Command Center Concept

When opening a project in the system, users should see a **Project Command Center**.

```
Project Dashboard
│
├─ Project Overview
├─ Financial Status
├─ Schedule Status
├─ Risks & Deviations
├─ Team & Resources
├─ Latest Documents
├─ Recent Activity
├─ Pending Approvals
└─ AI Project Summary
```

---

# 10. Summary

Large contractors structure projects across **four main levels**:

```
1. Corporate Governance
2. Project Management
3. Production Execution
4. Financial & Strategic Control
```

A modern construction platform should support **all four layers simultaneously**.

---

End of document
