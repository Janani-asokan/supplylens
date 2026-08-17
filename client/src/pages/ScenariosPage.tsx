import { AlertTriangle, CheckCircle2, FlaskConical, ShieldAlert } from 'lucide-react'
import { useState } from 'react'
import { api } from '../api/client'
import { RiskBadge } from '../components/RiskBadge'
import { ErrorState, LoadingState } from '../components/Status'
import { useApi } from '../hooks/useApi'
import type { ScenarioResult } from '../types'

export function ScenariosPage() {
  const suppliers = useApi(api.scenarioSuppliers, [])
  const [supplierId, setSupplierId] = useState('')
  const [threshold, setThreshold] = useState(80)
  const [result, setResult] = useState<ScenarioResult | null>(null)
  const [running, setRunning] = useState(false)
  const [error, setError] = useState('')
  if (suppliers.loading) return <LoadingState label="Preparing scenario controls" />
  if (suppliers.error) return <ErrorState message={suppliers.error} onRetry={suppliers.retry} />
  const run = async () => { if (!supplierId) return; setRunning(true); setError(''); try { setResult(await api.supplierDisruption(supplierId, threshold)) } catch (e) { setError(e instanceof Error ? e.message : 'Scenario failed') } finally { setRunning(false) } }
  return <><section className="page-intro"><div><div className="eyebrow"><FlaskConical size={14} /> Resilience laboratory</div><h1>Test disruption before it happens.</h1><p>Remove a supplier from the network and measure product exposure and alternative-source coverage.</p></div></section>
    <div className="scenario-layout"><section className="panel scenario-controls"><div className="panel-heading"><div><span className="section-kicker">Assumptions</span><h2>Supplier outage</h2></div><ShieldAlert size={21} /></div><div className="form-stack"><label>Supplier<select value={supplierId} onChange={(event) => setSupplierId(event.target.value)}><option value="">Choose a supplier</option>{suppliers.data?.map((supplier) => <option key={supplier.id} value={supplier.id}>{supplier.name} - {supplier.country}</option>)}</select></label><label>Minimum alternative reliability <strong>{threshold}%</strong><input type="range" min="60" max="100" value={threshold} onChange={(event) => setThreshold(Number(event.target.value))} /></label><button className="primary-button" disabled={!supplierId || running} onClick={run}>{running ? 'Tracing graph…' : 'Run scenario'}</button>{error && <p className="inline-error">{error}</p>}</div></section>
      <section className="panel scenario-results"><div className="panel-heading"><div><span className="section-kicker">Impact report</span><h2>{result ? result.supplier.name : 'Awaiting scenario'}</h2></div>{result && <RiskBadge level={result.severity} />}</div>{!result ? <div className="scenario-placeholder"><FlaskConical size={28} /><strong>Choose a supplier to begin</strong><p>SupplyLens will traverse downstream dependencies and qualified alternatives.</p></div> : <><div className="scenario-metrics"><div><strong>{result.total_affected}</strong><span>products affected</span></div><div><strong>{result.coverage_percent}%</strong><span>mitigation coverage</span></div></div><div className="impact-list">{result.affected_products.length ? result.affected_products.map((product) => <article key={`${product.id}-${product.dependency}`}><div>{product.alternative_count ? <CheckCircle2 size={18} /> : <AlertTriangle size={18} />}<div><strong>{product.name}</strong><span>{product.sku} · via {product.dependency}</span></div></div><b>{product.alternative_count} alternative{product.alternative_count === 1 ? '' : 's'}</b></article>) : <div className="scenario-placeholder"><CheckCircle2 size={28} /><strong>No downstream products exposed</strong></div>}</div></>}</section></div></>
}
