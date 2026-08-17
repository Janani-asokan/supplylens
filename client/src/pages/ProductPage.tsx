import { ArrowLeft, CheckCircle2, Clock3, GitBranch, MapPin, ShieldCheck } from 'lucide-react'
import { api } from '../api/client'
import { NetworkGraph } from '../components/NetworkGraph'
import { RiskBadge } from '../components/RiskBadge'
import { EmptyState, ErrorState, LoadingState } from '../components/Status'
import { useApi } from '../hooks/useApi'

export function ProductPage({ productId, onBack }: { productId: string; onBack: () => void }) {
  const impact = useApi((signal) => api.impact(productId, signal), [productId])
  const alternatives = useApi((signal) => api.alternatives(productId, signal), [productId])
  if (impact.loading) return <LoadingState label="Tracing product dependencies" />
  if (impact.error) return <ErrorState message={impact.error} onRetry={impact.retry} />
  if (!impact.data) return null
  const data = impact.data

  return <>
    <button className="back-button" onClick={onBack}><ArrowLeft size={16} /> Back to overview</button>
    <section className="product-hero"><div><div className="eyebrow"><GitBranch size={14} /> Impact analysis</div><h1>{data.product.name}</h1><p>{data.product.category} · {data.product.sku}</p></div><div className="product-health"><span>Overall exposure</span><RiskBadge level={data.product.risk_level} /><small>{data.suppliers.length} suppliers · {data.materials.length} materials · {data.risks.length} risks</small></div></section>
    <div className="analysis-grid">
      <section className="panel graph-panel"><div className="panel-heading"><div><span className="section-kicker">Dependency map</span><h2>How everything connects</h2></div><div className="legend"><span><i className="legend-product" />Product</span><span><i className="legend-supplier" />Supplier</span><span><i className="legend-material" />Material</span><span><i className="legend-risk" />Risk</span></div></div><NetworkGraph graph={data.graph} /></section>
      <section className="panel exposure-panel"><div className="panel-heading"><div><span className="section-kicker">Exposure paths</span><h2>Suppliers in the chain</h2></div></div>{data.suppliers.map((supplier) => <article className="supplier-card" key={supplier.id}><div className="supplier-top"><div><strong>{supplier.name}</strong><span><MapPin size={13} /> {supplier.country} · Tier {supplier.tier}</span></div><RiskBadge level={supplier.risk_level} /></div><div className="path"><span>{supplier.exposure_path.join(' → ')}</span></div></article>)}</section>
    </div>
    <section className="panel alternatives-panel"><div className="panel-heading"><div><span className="section-kicker">Resilience options</span><h2>Qualified alternatives</h2><p>Suppliers matched through shared material capabilities, ranked by reliability.</p></div><ShieldCheck size={22} /></div>
      {alternatives.loading ? <LoadingState label="Finding alternatives" /> : alternatives.error ? <ErrorState message={alternatives.error} onRetry={alternatives.retry} /> : alternatives.data?.length ? <div className="alternative-grid">{alternatives.data.map((supplier) => <article className="alternative-card" key={`${supplier.id}-${supplier.material}`}><div className="alt-score"><span>{Math.round(supplier.reliability_score)}</span><small>reliability</small></div><div><strong>{supplier.name}</strong><p>{supplier.material}</p><div className="alt-meta"><span><MapPin size={13} />{supplier.country}</span><span><Clock3 size={13} />{supplier.lead_time_days} days</span><span><CheckCircle2 size={13} />{supplier.current_products} active products</span></div></div></article>)}</div> : <EmptyState title="No alternatives meet the threshold" message="Broaden sourcing criteria or add more qualified suppliers to the graph." />}
    </section>
  </>
}

