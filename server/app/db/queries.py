"""Centralized, parameterized openCypher queries.

All user-controlled values are passed through driver parameters. Keeping query text
in one module makes the graph access layer straightforward to review and test.
"""

DASHBOARD_PRODUCTS = """
MATCH (p:Product)
OPTIONAL MATCH (p)-[:ASSEMBLED_AT]->(:Facility)<-[:OPERATES]-(direct:Supplier)
OPTIONAL MATCH (p)-[:REQUIRES]->(:Material)<-[:SUPPLIES]-(materialSupplier:Supplier)
WITH p, collect(DISTINCT direct) + collect(DISTINCT materialSupplier) AS suppliers
OPTIONAL MATCH (p)-[:REQUIRES|ASSEMBLED_AT*1..2]->(dependency)-[:EXPOSED_TO]->(risk:Risk)
WITH p, [s IN suppliers WHERE s IS NOT NULL] AS suppliers, collect(DISTINCT risk) AS risks
RETURN p.id AS id, p.name AS name, p.category AS category, p.sku AS sku,
       size(suppliers) AS supplier_count, size(risks) AS risk_count,
       CASE WHEN any(r IN risks WHERE r.severity = 'critical') THEN 'critical'
            WHEN any(r IN risks WHERE r.severity = 'high') THEN 'high'
            WHEN any(r IN risks WHERE r.severity = 'medium') THEN 'medium'
            ELSE 'low' END AS risk_level
ORDER BY risk_count DESC, name
SKIP $product_offset LIMIT $product_limit
"""

DASHBOARD_RISKS = """
MATCH (r:Risk)
OPTIONAL MATCH (p:Product)-[:REQUIRES|ASSEMBLED_AT*1..2]->(dependency)-[:EXPOSED_TO]->(r)
RETURN r.id AS id, r.name AS name, r.severity AS severity, r.region AS region,
       r.description AS description, count(DISTINCT p) AS affected_products
ORDER BY CASE r.severity WHEN 'critical' THEN 4 WHEN 'high' THEN 3 WHEN 'medium' THEN 2 ELSE 1 END DESC
LIMIT $risk_limit
"""

DASHBOARD_COUNTS = """
MATCH (p:Product) WITH count(p) AS products
MATCH (s:Supplier) WITH products, count(s) AS suppliers
MATCH (f:Facility) WITH products, suppliers, count(f) AS facilities
MATCH (r:Risk) WHERE r.severity IN ['high', 'critical']
RETURN products, suppliers, facilities, count(r) AS active_risks
"""

PRODUCT_IMPACT = """
MATCH (p:Product {id: $product_id})
OPTIONAL MATCH directPath=(p)-[:ASSEMBLED_AT]->(f:Facility)<-[:OPERATES]-(direct:Supplier)
OPTIONAL MATCH materialPath=(p)-[:REQUIRES]->(m:Material)<-[:SUPPLIES]-(materialSupplier:Supplier)
OPTIONAL MATCH (p)-[:REQUIRES]->(material:Material)
OPTIONAL MATCH riskPath=(p)-[:REQUIRES|ASSEMBLED_AT*1..2]->(dependency)-[:EXPOSED_TO]->(risk:Risk)
RETURN p,
       collect(DISTINCT {supplier: direct, path: [n IN nodes(directPath) | coalesce(n.name, n.id)]}) +
       collect(DISTINCT {supplier: materialSupplier, path: [n IN nodes(materialPath) | coalesce(n.name, n.id)]}) AS supplier_paths,
       collect(DISTINCT material.name) AS materials,
       collect(DISTINCT risk) AS risks,
       collect(DISTINCT directPath) + collect(DISTINCT materialPath) + collect(DISTINCT riskPath) AS paths
"""

ALTERNATIVE_SUPPLIERS = """
MATCH (p:Product {id: $product_id})-[:REQUIRES]->(m:Material)<-[:SUPPLIES]-(s:Supplier)
WHERE NOT (s)-[:OPERATES]->(:Facility)<-[:ASSEMBLED_AT]-(p)
  AND coalesce(s.reliability_score, 0) >= $min_reliability
OPTIONAL MATCH (s)-[:SUPPLIES]->(:Material)<-[:REQUIRES]-(other:Product)
RETURN s.id AS id, s.name AS name, s.country AS country, m.name AS material,
       s.reliability_score AS reliability_score, s.lead_time_days AS lead_time_days,
       count(DISTINCT other) AS current_products
ORDER BY reliability_score DESC, lead_time_days ASC
LIMIT $limit
"""

NETWORK_OVERVIEW = """
MATCH (a)-[r]->(b)
WHERE any(label IN labels(a) WHERE label IN ['Product','Supplier','Facility','Material','Risk'])
  AND any(label IN labels(b) WHERE label IN ['Product','Supplier','Facility','Material','Risk'])
RETURN a, labels(a)[0] AS a_type, type(r) AS relationship, b, labels(b)[0] AS b_type
ORDER BY a_type, a.id, b_type, b.id
LIMIT $limit
"""

SCENARIO_SUPPLIERS = """
MATCH (s:Supplier)
RETURN s.id AS id, s.name AS name, s.country AS country, coalesce(s.tier, 1) AS tier
ORDER BY s.name
"""

SUPPLIER_DISRUPTION = """
MATCH (s:Supplier {id: $supplier_id})
OPTIONAL MATCH (s)-[:SUPPLIES]->(m:Material)<-[:REQUIRES]-(materialProduct:Product)
OPTIONAL MATCH (s)-[:OPERATES]->(f:Facility)<-[:ASSEMBLED_AT]-(facilityProduct:Product)
WITH s, collect(DISTINCT {p: materialProduct, dependency: m.name}) +
        collect(DISTINCT {p: facilityProduct, dependency: f.name}) AS raw
UNWIND CASE WHEN raw = [] THEN [{p: null, dependency: null}] ELSE raw END AS impact
WITH s, impact.p AS product, impact.dependency AS dependency
OPTIONAL MATCH (alternative:Supplier)-[:SUPPLIES]->(shared:Material)<-[:REQUIRES]-(product)
WHERE alternative <> s AND coalesce(alternative.reliability_score, 0) >= $min_reliability
RETURN s, product, dependency,
       count(DISTINCT alternative) AS alternative_count
ORDER BY product.name
"""
