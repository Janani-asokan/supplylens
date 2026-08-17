import type { Graph } from '../types'

const positions = [
  [50, 50], [18, 22], [82, 20], [14, 72], [84, 76], [50, 10], [50, 90], [28, 50], [72, 50],
]
const colors = { product: '#173f35', supplier: '#d6754b', facility: '#6c7d68', material: '#d4a93d', risk: '#b85045' }

export function NetworkGraph({ graph }: { graph: Graph }) {
  const located = graph.nodes.slice(0, positions.length).map((node, index) => ({ ...node, x: positions[index][0], y: positions[index][1] }))
  const nodeMap = new Map(located.map((node) => [node.id, node]))
  return <div className="network-graph" role="img" aria-label={`Supply network with ${graph.nodes.length} nodes and ${graph.edges.length} relationships`}>
    <svg viewBox="0 0 100 100" preserveAspectRatio="xMidYMid meet">
      {graph.edges.map((edge, index) => {
        const source = nodeMap.get(edge.source); const target = nodeMap.get(edge.target)
        if (!source || !target) return null
        return <line key={`${edge.source}-${edge.target}-${index}`} x1={source.x} y1={source.y} x2={target.x} y2={target.y} />
      })}
    </svg>
    {located.map((node) => <div key={node.id} className={`graph-node node-${node.type}`} style={{ left: `${node.x}%`, top: `${node.y}%` }} title={`${node.label}: ${node.meta}`}>
      <span style={{ background: colors[node.type] }} />
      <div><strong>{node.label}</strong><small>{node.meta}</small></div>
    </div>)}
  </div>
}

