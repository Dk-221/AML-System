"use client"

import { useCallback, useEffect, useState } from "react"
import { alerts, cases, customers, transactions } from "@/src/data/mock-data"
import { alertService, caseService, customerService, transactionService } from "@/src/services"
import type { Alert, CaseRecord, Customer, Transaction } from "@/src/types"

export function useAmlData() {
  const [transactionRows, setTransactionRows] = useState<Transaction[]>(transactions)
  const [alertRows, setAlertRows] = useState<Alert[]>(alerts)
  const [customerRows, setCustomerRows] = useState<Customer[]>(customers)
  const [caseRows, setCaseRows] = useState<CaseRecord[]>(cases)
  const [caseNotes, setCaseNotes] = useState<Record<string, string[]>>({})
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const reload = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const [txs, alts, custs, cs, notes] = await Promise.allSettled([
        transactionService.list(),
        alertService.list(),
        customerService.list(),
        caseService.list(),
        caseService.getAllNotes(),
      ])

      if (txs.status === "fulfilled" && txs.value?.length) {
        setTransactionRows(txs.value)
      }
      if (alts.status === "fulfilled" && alts.value?.length) {
        setAlertRows(alts.value)
      }
      if (custs.status === "fulfilled" && custs.value?.length) {
        setCustomerRows(custs.value)
      }
      if (cs.status === "fulfilled" && cs.value?.length) {
        setCaseRows(cs.value)
      }
      if (notes.status === "fulfilled" && Object.keys(notes.value || {}).length) {
        setCaseNotes(notes.value)
      }
    } catch (err: unknown) {
      setError((err as Error).message || "Failed to synchronize with AML backend")
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    reload()
  }, [reload])

  async function addCaseNote(id: string, note: string) {
    const value = note.trim()
    if (!value) return
    setCaseNotes((current) => ({ ...current, [id]: [...(current[id] ?? []), value] }))
    try {
      await caseService.addNote(id, value)
    } catch {
      // Keep optimistic local update
    }
  }

  async function updateAlert(id: string, patch: Partial<Alert>) {
    setAlertRows((rows) => rows.map((row) => (row.id === id ? { ...row, ...patch } : row)))
    try {
      await alertService.update(id, patch)
    } catch {
      // Keep optimistic update
    }
  }

  async function updateCase(id: string, patch: Partial<CaseRecord>) {
    setCaseRows((rows) => rows.map((row) => (row.id === id ? { ...row, ...patch } : row)))
    try {
      await caseService.update(id, patch)
    } catch {
      // Keep optimistic update
    }
  }

  async function addCase(record: CaseRecord) {
    setCaseRows((rows) => [record, ...rows])
    try {
      const created = await caseService.create({
        title: record.title,
        customer: record.customer,
        priority: record.priority,
        analyst: record.analyst,
        category: record.category,
      })
      if (created?.id) {
        setCaseRows((rows) => rows.map((row) => (row.id === record.id ? created : row)))
      }
    } catch {
      // Keep optimistic creation
    }
  }

  return {
    transactions: transactionRows,
    alerts: alertRows,
    customers: customerRows,
    cases: caseRows,
    caseNotes,
    loading,
    error,
    reload,
    addCaseNote,
    updateAlert,
    updateCase,
    addCase,
  }
}
