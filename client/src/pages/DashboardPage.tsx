import { ArrowRight, Box, Building2, CircleAlert, Network, PackageSearch, Sparkles } from 'lucide-react'
import { api } from '../api/client'
import { EmptyState, ErrorState, LoadingState } from '../components/Status'
import { RiskBadge } from '../components/RiskBadge'
import { useApi } from '../hooks/useApi'

const metricIcons = [Box, Network, Building2, CircleAlert]

export function DashboardPage({ onSelectProduct }: { onSelectProduct: (id: string) => void }) {
  const { data, error, loading, retry } = useApi(api.dashboard, [])
  if (loading) return <LoadingState />
  if (error) return <ErrorState message={error} onRetry={retry} />
  if (!data) return null

  return <>
    <section className="hero">
      <div><div className="eyebrow"><Sparkles size={14} /> Graph-powered resilience</div><h1>See the risk behind<br /><em>every product.</em></h1><p>Trace hidden dependencies, understand disruption exposure, and find your next best move before the network breaks.</p></div>
      <div className="hero-aside"><span>Network pulse</span><strong>{data.risks.filter((risk) => ['high', 'critical'].includes(risk.severity)).length} priority risks</strong><p>Live across your mapped supply network</p><div className="pulse-line"><i /><i /><i /><i /><i /></div></div>
    </section>
    <section className="metric-grid" aria-label="Network summary">
      {data.metrics.map((metric, index) => { const Icon = metricIcons[index]; return <article className="metric-card" key={metric.label}><div className="metric-icon"><Icon size={19} /></div><div><span>{metric.label}</span><strong>{metric.value.toLocaleString()}</strong><small>{metric.detail}</small></div></article> })}
    </section>
    <div className="content-grid">
      <section className="panel products-panel"><div className="panel-heading"><div><span className="section-kicker">Portfolio</span><h2>Products at a glance</h2></div><PackageSearch size={21} /></div>
        {data.products.length === 0 ? <EmptyState title="No products yet" message="Run the seed script to map your first product." /> : <div className="product-list">{data.products.map((product) => <button key={product.id} className="product-row" onClick={() => onSelectProduct(product.id)}><div className="product-monogram">{product.name.split(' ').map((word) => word[0]).slice(0, 2).join('')}</div><div className="product-info"><strong>{product.name}</strong><span>{product.category} · {product.sku}</span></div><div className="product-stat"><strong>{product.supplier_count}</strong><span>suppliers</span></div><div className="product-stat"><strong>{product.risk_count}</strong><span>risks</span></div><RiskBadge level={product.risk_level} /><ArrowRight className="row-arrow" size={18} /></button>)}</div>}
      </section>
      <section className="panel risks-panel"><div className="panel-heading"><div><span className="section-kicker">Watchlist</span><h2>Active disruptions</h2></div><CircleAlert size={21} /></div>
        <div className="risk-list">{data.risks.map((risk) => <article className="risk-item" key={risk.id}><div className={`risk-marker risk-${risk.severity}`} /><div><div className="risk-title"><strong>{risk.name}</strong><RiskBadge level={risk.severity} /></div><p>{risk.description}</p><span>{risk.region} · {risk.affected_products} product{risk.affected_products === 1 ? '' : 's'} exposed</span></div></article>)}</div>
      </section>
    </div>
  </>
}

