import type { Graph } from '../types'

const colors = { product: '#173f35', supplier: '#d6754b', facility: '#6c7d68', material: '#d4a93d', risk: '#b85045' }

export function NetworkGraph({ graph }: { graph: Graph }) {
  const located = graph.nodes.map((node, index) => {
    const angle = (index / Math.max(graph.nodes.length, 1)) * Math.PI * 2 - Math.PI / 2
    const radius = index % 3 === 0 ? 29 : index % 3 === 1 ? 39 : 20
    return { ...node, x: 50 + Math.cos(angle) * radius, y: 50 + Math.sin(angle) * radius }
  })
  const nodeMap = new Map(located.map((node) => [node.id, node]))
  return <div className="network-graph" role="img" aria-label={`Supply network with ${graph.nodes.length} nodes and ${graph.edges.length} relationships`}>
    <svg viewBox="0 0 100 100" preserveAspectRatio="xMidYMid meet">
      {graph.edges.map((edge, index) => {
        const source = nodeMap.get(edge.source); const target = nodeMap.get(edge.target)
        if (!source || !target) return null
        return <g key={`${edge.source}-${edge.target}-${index}`}><line x1={source.x} y1={source.y} x2={target.x} y2={target.y} /><title>{edge.relationship}</title></g>
      })}
    </svg>
    {located.map((node) => <div key={node.id} className={`graph-node node-${node.type}`} style={{ left: `${node.x}%`, top: `${node.y}%` }} title={`${node.label}: ${node.meta}`}>
      <span style={{ background: colors[node.type] }} />
      <div><strong>{node.label}</strong><small>{node.meta}</small></div>
    </div>)}
  </div>
}
