import { Filter, Network } from 'lucide-react'
import { useMemo, useState } from 'react'
import { api } from '../api/client'
import { NetworkGraph } from '../components/NetworkGraph'
import { ErrorState, LoadingState } from '../components/Status'
import { useApi } from '../hooks/useApi'
import type { GraphNode } from '../types'

const labels: Record<GraphNode['type'], string> = { product: 'Products', supplier: 'Suppliers', facility: 'Facilities', material: 'Materials', risk: 'Risks' }

export function NetworkPage() {
  const { data, error, loading, retry } = useApi(api.network, [])
  const [visible, setVisible] = useState<Set<GraphNode['type']>>(new Set(Object.keys(labels) as GraphNode['type'][]))
  const graph = useMemo(() => {
    if (!data) return null
    const nodes = data.graph.nodes.filter((node) => visible.has(node.type)); const ids = new Set(nodes.map((node) => node.id))
    return { nodes, edges: data.graph.edges.filter((edge) => ids.has(edge.source) && ids.has(edge.target)) }
  }, [data, visible])
  if (loading) return <LoadingState label="Mapping the complete supply network" />
  if (error) return <ErrorState message={error} onRetry={retry} />
  if (!data || !graph) return null
  const toggle = (type: GraphNode['type']) => setVisible((current) => {
    const next = new Set(current)
    if (next.has(type)) next.delete(type)
    else next.add(type)
    return next
  })
  return <><section className="page-intro"><div><div className="eyebrow"><Network size={14} /> Network intelligence</div><h1>Explore every dependency.</h1><p>See how products, suppliers, facilities, materials, and risks connect across the portfolio.</p></div><div className="network-summary"><strong>{data.graph.nodes.length}</strong><span>mapped entities</span><strong>{data.graph.edges.length}</strong><span>relationships</span></div></section>
    <section className="panel explorer-panel"><div className="panel-heading"><div><span className="section-kicker">Live topology</span><h2>Supply network map</h2></div><Filter size={20} /></div><div className="filter-bar">{(Object.keys(labels) as GraphNode['type'][]).map((type) => <button key={type} className={visible.has(type) ? 'filter-active' : ''} onClick={() => toggle(type)}><i className={`legend-${type}`} />{labels[type]} <span>{data.node_counts[type] ?? 0}</span></button>)}</div><NetworkGraph graph={graph} /></section></>
}
