import type { Alert, AuditEvent, CaseRecord, Customer, Detection, Transaction } from "@/src/types"

export const transactions: Transaction[] = [
  { id: "TXN-9042187", sender: "Northstar Imports LLC", senderId: "CUS-00814", receiver: "Meridian Trade Group", receiverId: "CUS-00418", amount: 48250, currency: "USD", type: "International wire", country: "Hong Kong", risk: 94, status: "New", time: "09:42:18", rule: "Rapid cross-border movement" },
  { id: "TXN-9042179", sender: "Elena Vasquez", senderId: "CUS-00241", receiver: "Vasquez Consulting Ltd", receiverId: "CUS-00891", amount: 9850, currency: "USD", type: "Wire transfer", country: "United Kingdom", risk: 88, status: "In review", time: "09:38:51", rule: "Potential structuring" },
  { id: "TXN-9042151", sender: "Pacific Crest Holdings", senderId: "CUS-00908", receiver: "Al Noor Exchange", receiverId: "CUS-00302", amount: 125000, currency: "EUR", type: "SWIFT transfer", country: "United Arab Emirates", risk: 82, status: "Escalated", time: "09:31:06", rule: "High-risk counterparty" },
  { id: "TXN-9042132", sender: "James Whitmore", senderId: "CUS-00603", receiver: "Whitmore Family Trust", receiverId: "CUS-00604", amount: 24500, currency: "USD", type: "ACH transfer", country: "United States", risk: 71, status: "New", time: "09:24:43", rule: "Unusual transaction amount" },
  { id: "TXN-9042104", sender: "Baltic Logistics OÜ", senderId: "CUS-00197", receiver: "Danube Freight GmbH", receiverId: "CUS-00278", amount: 76500, currency: "GBP", type: "International wire", country: "Latvia", risk: 67, status: "In review", time: "09:17:12", rule: "Transaction velocity" },
  { id: "TXN-9042088", sender: "Amina Diallo", senderId: "CUS-00712", receiver: "Sahara Commodities SARL", receiverId: "CUS-00319", amount: 7400, currency: "USD", type: "Wire transfer", country: "Senegal", risk: 59, status: "New", time: "09:11:34", rule: "Geographic activity anomaly" },
  { id: "TXN-9042059", sender: "Cedar Ridge Capital", senderId: "CUS-00072", receiver: "Stonegate Partners", receiverId: "CUS-00903", amount: 210000, currency: "USD", type: "SWIFT transfer", country: "Switzerland", risk: 42, status: "Resolved", time: "09:04:27", rule: "Unusual transaction amount" },
  { id: "TXN-9042011", sender: "Luca Moretti", senderId: "CUS-00451", receiver: "Moretti Design Studio", receiverId: "CUS-00460", amount: 3200, currency: "EUR", type: "Card payment", country: "Italy", risk: 18, status: "Resolved", time: "08:56:03", rule: "Behavioral baseline deviation" },
  { id: "TXN-9041986", sender: "Atlas Energy Trading", senderId: "CUS-00404", receiver: "Caspian Petrochem FZE", receiverId: "CUS-00952", amount: 87500, currency: "USD", type: "International wire", country: "Azerbaijan", risk: 91, status: "New", time: "08:49:19", rule: "High-risk counterparty" },
  { id: "TXN-9041941", sender: "Silverline Ventures", senderId: "CUS-00146", receiver: "Silverline Holdings BV", receiverId: "CUS-00149", amount: 12100, currency: "EUR", type: "Wire transfer", country: "Netherlands", risk: 76, status: "In review", time: "08:42:55", rule: "Potential structuring" },
  { id: "TXN-9041902", sender: "Harborview Properties", senderId: "CUS-00473", receiver: "Crown Isle Realty", receiverId: "CUS-00622", amount: 350000, currency: "USD", type: "SWIFT transfer", country: "British Virgin Islands", risk: 86, status: "Escalated", time: "08:35:42", rule: "Unusual geographic activity" },
  { id: "TXN-9041865", sender: "Maya Chen", senderId: "CUS-00566", receiver: "Chen Family Office", receiverId: "CUS-00571", amount: 6700, currency: "USD", type: "ACH transfer", country: "Singapore", risk: 33, status: "Resolved", time: "08:28:10", rule: "Transaction velocity" },
]

export const alerts: Alert[] = [
  { id: "ALT-2026-04182", transactionId: "TXN-9042187", customer: "Northstar Imports LLC", rule: "Rapid cross-border movement", risk: 94, severity: "Critical", analyst: "Unassigned", status: "New", time: "09:42:18", rationale: "Four outgoing wires totaling $182,400 were sent to newly added beneficiaries within 22 minutes. Recipient jurisdiction differs from the customer’s established trade corridor." },
  { id: "ALT-2026-04179", transactionId: "TXN-9042179", customer: "Elena Vasquez", rule: "Potential structuring", risk: 88, severity: "High", analyst: "M. Chen", status: "In review", time: "09:38:51", rationale: "Three deposits fell just below the $10,000 reporting threshold over a 48-hour period across two branches." },
  { id: "ALT-2026-04151", transactionId: "TXN-9042151", customer: "Pacific Crest Holdings", rule: "High-risk counterparty", risk: 82, severity: "High", analyst: "D. Okafor", status: "Escalated", time: "09:31:06", rationale: "Payment destination is associated with a high-risk intermediary network and has no prior relationship to this customer." },
  { id: "ALT-2026-04132", transactionId: "TXN-9042132", customer: "James Whitmore", rule: "Unusual transaction amount", risk: 71, severity: "Medium", analyst: "L. Patel", status: "New", time: "09:24:43", rationale: "Transfer is 6.4× above the customer’s 90-day median outgoing payment and is directed to a recently opened related account." },
  { id: "ALT-2026-04104", transactionId: "TXN-9042104", customer: "Baltic Logistics OÜ", rule: "Transaction velocity", risk: 67, severity: "Medium", analyst: "S. Walker", status: "In review", time: "09:17:12", rationale: "Eight outbound payments were initiated within 35 minutes, representing a 4.2× increase over the normal daily frequency." },
  { id: "ALT-2026-04088", transactionId: "TXN-9042088", customer: "Amina Diallo", rule: "Geographic activity anomaly", risk: 59, severity: "Low", analyst: "Unassigned", status: "New", time: "09:11:34", rationale: "Transaction originates from a location not seen on the account in the previous 12 months." },
]

export const customers: Customer[] = [
  { id: "CUS-00814", name: "Northstar Imports LLC", accountType: "Commercial · Trade finance", country: "United States", transactions: 1842, risk: 94, category: "Critical", status: "Under review", alerts: 8, joined: "Mar 18, 2021" },
  { id: "CUS-00241", name: "Elena Vasquez", accountType: "Individual · Premium", country: "United States", transactions: 398, risk: 88, category: "High", status: "Active", alerts: 5, joined: "Jun 02, 2019" },
  { id: "CUS-00908", name: "Pacific Crest Holdings", accountType: "Business · Corporate", country: "Singapore", transactions: 612, risk: 82, category: "High", status: "Restricted", alerts: 4, joined: "Nov 29, 2022" },
  { id: "CUS-00603", name: "James Whitmore", accountType: "Individual · Private banking", country: "United Kingdom", transactions: 219, risk: 71, category: "Medium", status: "Active", alerts: 2, joined: "Aug 11, 2018" },
  { id: "CUS-00197", name: "Baltic Logistics OÜ", accountType: "Business · SME", country: "Estonia", transactions: 756, risk: 67, category: "Medium", status: "Under review", alerts: 3, joined: "Jan 05, 2023" },
  { id: "CUS-00712", name: "Amina Diallo", accountType: "Individual · Standard", country: "Senegal", transactions: 92, risk: 59, category: "Medium", status: "Active", alerts: 1, joined: "Feb 14, 2024" },
  { id: "CUS-00072", name: "Cedar Ridge Capital", accountType: "Business · Institutional", country: "Switzerland", transactions: 2941, risk: 42, category: "Low", status: "Active", alerts: 1, joined: "Jul 20, 2017" },
  { id: "CUS-00451", name: "Luca Moretti", accountType: "Individual · Standard", country: "Italy", transactions: 164, risk: 18, category: "Standard", status: "Active", alerts: 0, joined: "Sep 09, 2021" },
]

export const cases: CaseRecord[] = [
  { id: "CAS-2026-00847", title: "Northstar Imports · Cross-border movement", priority: "Critical", category: "Layering", analyst: "M. Chen", created: "Nov 27, 2026", due: "Nov 30, 2026", status: "In progress", customer: "Northstar Imports LLC", transaction: "TXN-9042187" },
  { id: "CAS-2026-00842", title: "Vasquez · Repeated sub-threshold deposits", priority: "High", category: "Structuring", analyst: "L. Patel", created: "Nov 26, 2026", due: "Dec 02, 2026", status: "Open", customer: "Elena Vasquez", transaction: "TXN-9042179" },
  { id: "CAS-2026-00831", title: "Pacific Crest · Counterparty review", priority: "High", category: "High-risk counterparty", analyst: "D. Okafor", created: "Nov 24, 2026", due: "Dec 01, 2026", status: "In progress", customer: "Pacific Crest Holdings", transaction: "TXN-9042151" },
  { id: "CAS-2026-00816", title: "Baltic Logistics · Payment velocity", priority: "Medium", category: "Velocity", analyst: "S. Walker", created: "Nov 22, 2026", due: "Dec 04, 2026", status: "Open", customer: "Baltic Logistics OÜ", transaction: "TXN-9042104" },
  { id: "CAS-2026-00794", title: "Harborview · Beneficial ownership review", priority: "High", category: "Geographic risk", analyst: "M. Chen", created: "Nov 19, 2026", due: "Nov 28, 2026", status: "Escalated", customer: "Harborview Properties", transaction: "TXN-9041902" },
]

export const detections: Detection[] = [
  { name: "Structuring", description: "Repeated transactions potentially designed to avoid reporting thresholds.", conditions: ["3 deposits within 48 hours", "Each transaction below $10,000", "Aggregate exceeds $25,000"], severity: "High", score: 88, transactionId: "TXN-9042179", time: "09:38:51", rationale: "Three cash deposits of $9,850, $9,600, and $9,750 were made over two days. Their combined value is materially above the reporting threshold." },
  { name: "Rapid cross-border movement", description: "Funds move through newly added international beneficiaries at unusual speed.", conditions: ["4 outbound wires in 22 minutes", "Beneficiary added within 24 hours", "Unseen destination corridor"], severity: "Critical", score: 94, transactionId: "TXN-9042187", time: "09:42:18", rationale: "Recent beneficiary changes and a compressed series of wires exceed this customer’s established activity pattern." },
  { name: "Transaction velocity", description: "A sharp increase in transaction frequency over the customer baseline.", conditions: ["8 payments within 35 minutes", "4.2× normal daily frequency"], severity: "Medium", score: 67, transactionId: "TXN-9042104", time: "09:17:12", rationale: "Payment frequency is significantly above the rolling 90-day profile for this customer." },
  { name: "Unusual transaction amount", description: "A payment is materially different from the customer’s historic transaction profile.", conditions: ["6.4× 90-day median", "Newly opened linked account"], severity: "Medium", score: 71, transactionId: "TXN-9042132", time: "09:24:43", rationale: "The payment is an outlier compared with the account’s normal activity and is directed to a recently opened linked account." },
  { name: "High-risk counterparty", description: "Payment involves a counterparty with elevated internal risk indicators.", conditions: ["Elevated intermediary network", "No prior relationship"], severity: "High", score: 82, transactionId: "TXN-9042151", time: "09:31:06", rationale: "The receiving institution is connected to a high-risk intermediary network and has no observed historical link to this customer." },
]

export const auditEvents: AuditEvent[] = [
  { analyst: "M. Chen", action: "Escalated alert", resource: "ALT-2026-04151", time: "09:46:02", description: "Escalated high-risk counterparty review to investigation." },
  { analyst: "L. Patel", action: "Added analyst note", resource: "CAS-2026-00842", time: "09:40:28", description: "Requested prior 90-day cash deposit history." },
  { analyst: "D. Okafor", action: "Updated case status", resource: "CAS-2026-00831", time: "09:33:14", description: "Changed status from Open to In progress." },
  { analyst: "S. Walker", action: "Reviewed transaction", resource: "TXN-9042104", time: "09:19:51", description: "Reviewed velocity alert and attached payment schedule." },
]

export const volumeSeries = [
  { time: "00:00", volume: 182, flagged: 8 }, { time: "02:00", volume: 146, flagged: 6 }, { time: "04:00", volume: 128, flagged: 4 }, { time: "06:00", volume: 224, flagged: 11 }, { time: "08:00", volume: 385, flagged: 19 }, { time: "10:00", volume: 528, flagged: 31 }, { time: "12:00", volume: 476, flagged: 26 }, { time: "14:00", volume: 612, flagged: 38 }, { time: "16:00", volume: 584, flagged: 34 }, { time: "18:00", volume: 428, flagged: 22 }, { time: "20:00", volume: 342, flagged: 17 }, { time: "22:00", volume: 241, flagged: 12 },
]
export const severityData = [{ name: "Critical", value: 8, color: "#ef4444" }, { name: "High", value: 23, color: "#f59e0b" }, { name: "Medium", value: 41, color: "#3b82f6" }, { name: "Low", value: 26, color: "#22d3ee" }]
export const riskData = [{ label: "Low (0–29)", value: 12840, color: "#22d3ee" }, { label: "Medium (30–59)", value: 9240, color: "#3b82f6" }, { label: "High (60–79)", value: 3621, color: "#f59e0b" }, { label: "Critical (80+)", value: 1842, color: "#ef4444" }]
export const geoData = [{ country: "United States", code: "US", volume: 12842, risk: "Low" }, { country: "United Kingdom", code: "GB", volume: 5840, risk: "Low" }, { country: "Singapore", code: "SG", volume: 3291, risk: "Medium" }, { country: "United Arab Emirates", code: "AE", volume: 2408, risk: "High" }, { country: "Hong Kong", code: "HK", volume: 1826, risk: "High" }]
export const analysts = ["M. Chen", "L. Patel", "D. Okafor", "S. Walker", "A. Rivera"]
