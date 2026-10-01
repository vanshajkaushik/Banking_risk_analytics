const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000/api';

export async function fetchKPIs() {
  const res = await fetch(`${API_BASE}/analytics/kpis`, { cache: 'no-store' });
  if (!res.ok) throw new Error('Failed to fetch executive KPIs');
  return res.json();
}

export async function fetchInsights() {
  const res = await fetch(`${API_BASE}/analytics/insights`, { cache: 'no-store' });
  if (!res.ok) throw new Error('Failed to fetch automated insights');
  return res.json();
}

export async function fetchRiskAlerts() {
  const res = await fetch(`${API_BASE}/analytics/alerts`, { cache: 'no-store' });
  if (!res.ok) throw new Error('Failed to fetch risk alerts');
  return res.json();
}

export async function fetchCustomers(params: {
  page?: number;
  limit?: number;
  search?: string;
  risk_category?: string;
  occupation?: string;
  min_income?: number;
  max_income?: number;
  sort_by?: string;
  sort_desc?: boolean;
}) {
  const searchParams = new URLSearchParams();
  if (params.page) searchParams.append('page', params.page.toString());
  if (params.limit) searchParams.append('limit', params.limit.toString());
  if (params.search) searchParams.append('search', params.search);
  if (params.risk_category) searchParams.append('risk_category', params.risk_category);
  if (params.occupation) searchParams.append('occupation', params.occupation);
  if (params.min_income !== undefined) searchParams.append('min_income', params.min_income.toString());
  if (params.max_income !== undefined) searchParams.append('max_income', params.max_income.toString());
  if (params.sort_by) searchParams.append('sort_by', params.sort_by);
  if (params.sort_desc !== undefined) searchParams.append('sort_desc', params.sort_desc.toString());

  const res = await fetch(`${API_BASE}/customers?${searchParams.toString()}`, { cache: 'no-store' });
  if (!res.ok) throw new Error('Failed to fetch customers');
  return res.json();
}

export async function fetchCustomerDetail(customerId: string) {
  const res = await fetch(`${API_BASE}/customers/${customerId}`, { cache: 'no-store' });
  if (!res.ok) throw new Error(`Failed to fetch customer ${customerId}`);
  return res.json();
}

export async function fetchLoans(page = 1, limit = 25, loanType?: string) {
  const sp = new URLSearchParams({ page: page.toString(), limit: limit.toString() });
  if (loanType) sp.append('loan_type', loanType);
  const res = await fetch(`${API_BASE}/loans?${sp.toString()}`, { cache: 'no-store' });
  if (!res.ok) throw new Error('Failed to fetch loans');
  return res.json();
}

export async function fetchDeposits(page = 1, limit = 25, accountType?: string) {
  const sp = new URLSearchParams({ page: page.toString(), limit: limit.toString() });
  if (accountType) sp.append('account_type', accountType);
  const res = await fetch(`${API_BASE}/deposits?${sp.toString()}`, { cache: 'no-store' });
  if (!res.ok) throw new Error('Failed to fetch deposits');
  return res.json();
}

export async function fetchCreditCards(page = 1, limit = 25, highUtilOnly = false) {
  const sp = new URLSearchParams({ page: page.toString(), limit: limit.toString() });
  if (highUtilOnly) sp.append('high_utilization_only', 'true');
  const res = await fetch(`${API_BASE}/credit-cards?${sp.toString()}`, { cache: 'no-store' });
  if (!res.ok) throw new Error('Failed to fetch credit cards');
  return res.json();
}

export async function validateImportFile(file: File) {
  const formData = new FormData();
  formData.append('file', file);
  const res = await fetch(`${API_BASE}/import/validate`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Validation failed');
  }
  return res.json();
}

export async function confirmImport(fileName: string, entityType: string, validRecords: any[]) {
  const res = await fetch(`${API_BASE}/import/confirm`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      file_name: fileName,
      entity_type: entityType,
      valid_records: validRecords,
    }),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Import commit failed');
  }
  return res.json();
}

export async function createManualRecord(entityType: string, recordData: any) {
  const res = await fetch(`${API_BASE}/records/${entityType}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(recordData),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Manual record creation failed');
  }
  return res.json();
}

export async function fetchDataQuality() {
  const res = await fetch(`${API_BASE}/data-quality`, { cache: 'no-store' });
  if (!res.ok) throw new Error('Failed to fetch data quality report');
  return res.json();
}

export async function triggerPipelineRun(cleanRun = false) {
  const res = await fetch(`${API_BASE}/pipeline/run?clean_run=${cleanRun}`, {
    method: 'POST',
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Pipeline execution failed');
  }
  return res.json();
}

export async function fetchTimeReductionAnalysis() {
  const res = await fetch(`${API_BASE}/analytics/time-reduction`, { cache: 'no-store' });
  if (!res.ok) throw new Error('Failed to fetch time reduction analysis');
  return res.json();
}
