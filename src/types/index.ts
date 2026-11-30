export type Severity = "Critical" | "High" | "Medium" | "Low"
export type WorkStatus = "New" | "In review" | "Escalated" | "Resolved" | "Open" | "In progress" | "Closed"
export type NavSection = "Dashboard" | "Transactions" | "Transaction Monitoring" | "Alerts" | "Customers" | "Risk Analysis" | "Investigations" | "Cases" | "Sanctions Screening" | "Reports" | "Audit Logs" | "Settings"

export interface Transaction { id: string; sender: string; senderId: string; receiver: string; receiverId: string; amount: number; currency: string; type: string; country: string; risk: number; status: WorkStatus; time: string; rule: string }
export interface Alert { id: string; transactionId: string; customer: string; rule: string; risk: number; severity: Severity; analyst: string; status: WorkStatus; time: string; rationale: string }
export interface Customer { id: string; name: string; accountType: string; country: string; transactions: number; risk: number; category: Severity | "Standard"; status: "Active" | "Restricted" | "Under review"; alerts: number; joined: string }
export interface CaseRecord { id: string; title: string; priority: Severity; category: string; analyst: string; created: string; due: string; status: WorkStatus; customer: string; transaction: string }
export interface Detection { name: string; description: string; conditions: string[]; severity: Severity; score: number; transactionId: string; time: string; rationale: string }
export interface AuditEvent { analyst: string; action: string; resource: string; time: string; description: string }
