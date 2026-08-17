export type RiskLevel = 'low' | 'medium' | 'high' | 'critical'

export interface Metric { label: string; value: number; detail: string }
export interface Product { id: string; name: string; category: string; sku: string; supplier_count: number; risk_count: number; risk_level: RiskLevel }
export interface Risk { id: string; name: string; severity: RiskLevel; region: string; affected_products: number; description: string }
export interface Dashboard { metrics: Metric[]; products: Product[]; risks: Risk[] }
export interface GraphNode { id: string; label: string; type: 'product' | 'supplier' | 'facility' | 'material' | 'risk'; meta: string; risk_level?: RiskLevel }
export interface GraphEdge { source: string; target: string; relationship: string }
export interface Graph { nodes: GraphNode[]; edges: GraphEdge[] }
export interface Supplier { id: string; name: string; country: string; tier: number; exposure_path: string[]; risk_level: RiskLevel }
export interface Impact { product: Product; suppliers: Supplier[]; materials: string[]; risks: Risk[]; graph: Graph }
export interface Alternative { id: string; name: string; country: string; material: string; reliability_score: number; lead_time_days: number; current_products: number }
export interface NetworkOverview { graph: Graph; node_counts: Record<string, number> }
export interface ScenarioSupplier { id: string; name: string; country: string; tier: number }
export interface ScenarioProduct { id: string; name: string; sku: string; dependency: string; alternative_count: number }
export interface ScenarioResult { supplier: ScenarioSupplier; affected_products: ScenarioProduct[]; total_affected: number; coverage_percent: number; severity: RiskLevel }
