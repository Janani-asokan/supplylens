"""Idempotently seed a compact, realistic supply-chain graph."""

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from neo4j import AsyncGraphDatabase

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

PRODUCTS = [
    {"id": "aurora-phone", "name": "Aurora Phone X", "category": "Consumer electronics", "sku": "APX-240"},
    {"id": "pulse-watch", "name": "Pulse Watch Pro", "category": "Wearables", "sku": "PWP-110"},
    {"id": "home-hub", "name": "Home Hub Mini", "category": "Smart home", "sku": "HHM-320"},
    {"id": "sonic-buds", "name": "Sonic Buds", "category": "Audio", "sku": "SBD-210"},
]

SUPPLIERS = [
    {"id": "novachip", "name": "NovaChip Systems", "country": "Taiwan", "tier": 2, "risk_level": "high", "reliability_score": 88.0, "lead_time_days": 42},
    {"id": "pacific-cells", "name": "Pacific Cellworks", "country": "China", "tier": 2, "risk_level": "medium", "reliability_score": 84.0, "lead_time_days": 31},
    {"id": "rhine-optics", "name": "Rhine Optics", "country": "Germany", "tier": 1, "risk_level": "low", "reliability_score": 96.0, "lead_time_days": 18},
    {"id": "andes-metals", "name": "Andes Rare Metals", "country": "Chile", "tier": 3, "risk_level": "medium", "reliability_score": 80.0, "lead_time_days": 38},
    {"id": "atlas-assembly", "name": "Atlas Assembly", "country": "Vietnam", "tier": 1, "risk_level": "low", "reliability_score": 93.0, "lead_time_days": 16},
    {"id": "nordic-semi", "name": "Nordic SemiWorks", "country": "Sweden", "tier": 2, "risk_level": "low", "reliability_score": 91.0, "lead_time_days": 35},
    {"id": "sahara-elements", "name": "Sahara Elements", "country": "Morocco", "tier": 3, "risk_level": "low", "reliability_score": 86.0, "lead_time_days": 34},
]

FACILITIES = [
    {"id": "hanoi-01", "name": "Hanoi Final Assembly", "city": "Hanoi", "country": "Vietnam"},
    {"id": "shenzhen-02", "name": "Shenzhen Components", "city": "Shenzhen", "country": "China"},
    {"id": "munich-01", "name": "Munich Optics Lab", "city": "Munich", "country": "Germany"},
]

MATERIALS = [
    {"id": "lithium-cell", "name": "Lithium-ion cell", "category": "Battery"},
    {"id": "seven-nm-chip", "name": "7 nm application processor", "category": "Semiconductor"},
    {"id": "camera-module", "name": "Optical camera module", "category": "Optics"},
    {"id": "neodymium", "name": "Neodymium magnet", "category": "Rare earth"},
]

RISKS = [
    {"id": "taiwan-drought", "name": "Water supply constraint", "severity": "high", "region": "Taiwan", "description": "Semiconductor production is exposed to industrial water restrictions."},
    {"id": "south-china-port", "name": "Port congestion", "severity": "medium", "region": "South China", "description": "Container dwell times are elevated across major export terminals."},
    {"id": "lithium-volatility", "name": "Lithium price volatility", "severity": "high", "region": "Global", "description": "Spot prices and refining capacity create cost and availability uncertainty."},
    {"id": "red-sea-routing", "name": "Extended shipping routes", "severity": "critical", "region": "Red Sea", "description": "Vessel rerouting adds lead time to Europe-Asia lanes."},
]

RELATIONSHIPS = [
    ("Product", "aurora-phone", "REQUIRES", "Material", "lithium-cell"),
    ("Product", "aurora-phone", "REQUIRES", "Material", "seven-nm-chip"),
    ("Product", "aurora-phone", "REQUIRES", "Material", "camera-module"),
    ("Product", "pulse-watch", "REQUIRES", "Material", "lithium-cell"),
    ("Product", "pulse-watch", "REQUIRES", "Material", "seven-nm-chip"),
    ("Product", "sonic-buds", "REQUIRES", "Material", "neodymium"),
    ("Product", "home-hub", "REQUIRES", "Material", "seven-nm-chip"),
    ("Product", "aurora-phone", "ASSEMBLED_AT", "Facility", "hanoi-01"),
    ("Product", "pulse-watch", "ASSEMBLED_AT", "Facility", "shenzhen-02"),
    ("Product", "sonic-buds", "ASSEMBLED_AT", "Facility", "hanoi-01"),
    ("Supplier", "atlas-assembly", "OPERATES", "Facility", "hanoi-01"),
    ("Supplier", "pacific-cells", "OPERATES", "Facility", "shenzhen-02"),
    ("Supplier", "rhine-optics", "OPERATES", "Facility", "munich-01"),
    ("Supplier", "pacific-cells", "SUPPLIES", "Material", "lithium-cell"),
    ("Supplier", "novachip", "SUPPLIES", "Material", "seven-nm-chip"),
    ("Supplier", "nordic-semi", "SUPPLIES", "Material", "seven-nm-chip"),
    ("Supplier", "rhine-optics", "SUPPLIES", "Material", "camera-module"),
    ("Supplier", "andes-metals", "SUPPLIES", "Material", "neodymium"),
    ("Supplier", "sahara-elements", "SUPPLIES", "Material", "neodymium"),
    ("Material", "seven-nm-chip", "EXPOSED_TO", "Risk", "taiwan-drought"),
    ("Material", "lithium-cell", "EXPOSED_TO", "Risk", "lithium-volatility"),
    ("Facility", "shenzhen-02", "EXPOSED_TO", "Risk", "south-china-port"),
    ("Facility", "hanoi-01", "EXPOSED_TO", "Risk", "red-sea-routing"),
]


async def seed() -> None:
    uri = os.environ.get("NEO4J_URI")
    password = os.environ.get("NEO4J_PASSWORD")
    username = os.environ.get("NEO4J_USERNAME", "cognodb")
    if not uri or not password:
        raise SystemExit("Set NEO4J_URI and NEO4J_PASSWORD in .env before seeding.")

    driver = AsyncGraphDatabase.driver(uri, auth=(username, password))
    try:
        await driver.verify_connectivity()
        async with driver.session(database=os.environ.get("NEO4J_DATABASE") or None) as session:
            for label in ("Product", "Supplier", "Facility", "Material", "Risk"):
                await session.run(f"CREATE CONSTRAINT {label.lower()}_id IF NOT EXISTS FOR (n:{label}) REQUIRE n.id IS UNIQUE")
            for label, rows in (("Product", PRODUCTS), ("Supplier", SUPPLIERS), ("Facility", FACILITIES), ("Material", MATERIALS), ("Risk", RISKS)):
                await session.run(f"UNWIND $rows AS row MERGE (n:{label} {{id: row.id}}) SET n += row", rows=rows)
            for from_label, from_id, rel_type, to_label, to_id in RELATIONSHIPS:
                await session.run(
                    f"MATCH (a:{from_label} {{id: $from_id}}), (b:{to_label} {{id: $to_id}}) MERGE (a)-[:{rel_type}]->(b)",
                    from_id=from_id, to_id=to_id,
                )
        print(f"Seed complete: {sum(map(len, (PRODUCTS, SUPPLIERS, FACILITIES, MATERIALS, RISKS)))} nodes and {len(RELATIONSHIPS)} relationships.")
    finally:
        await driver.close()


if __name__ == "__main__":
    try:
        asyncio.run(seed())
    except KeyboardInterrupt:
        sys.exit(130)

