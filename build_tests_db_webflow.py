#!/usr/bin/env python3
"""
Build comprehensive Superpower tests database from Webflow CMS collections.
Uses the actual CMS data fetched via Webflow API.
"""

import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).parent / "superpower_marketplace.db"
WEBFLOW_DATA = Path(__file__).parent / "webflow_data"

def load_collection(name):
    """Load a Webflow collection JSON file"""
    filepath = WEBFLOW_DATA / f"{name}.json"
    if filepath.exists():
        with open(filepath) as f:
            return json.load(f)
    return []

def create_tables(conn):
    """Create/recreate tables for comprehensive test data"""
    cursor = conn.cursor()

    # Drop and recreate biomarkers table
    cursor.execute("DROP TABLE IF EXISTS biomarkers")
    cursor.execute("""
        CREATE TABLE biomarkers (
            id TEXT PRIMARY KEY,
            webflow_id TEXT,
            name TEXT NOT NULL,
            slug TEXT,
            description TEXT,
            overview TEXT,
            test_type TEXT NOT NULL,
            included_in_baseline INTEGER DEFAULT 0,
            included_in_advanced INTEGER DEFAULT 0,
            created_on TEXT,
            last_updated TEXT
        )
    """)

    # Disease tests
    cursor.execute("DROP TABLE IF EXISTS disease_tests")
    cursor.execute("""
        CREATE TABLE disease_tests (
            id TEXT PRIMARY KEY,
            webflow_id TEXT,
            name TEXT NOT NULL,
            slug TEXT,
            description TEXT,
            source TEXT,
            created_on TEXT,
            last_updated TEXT
        )
    """)

    # Cancer biomarker tests
    cursor.execute("DROP TABLE IF EXISTS cancer_tests")
    cursor.execute("""
        CREATE TABLE cancer_tests (
            id TEXT PRIMARY KEY,
            webflow_id TEXT,
            test_name TEXT NOT NULL,
            slug TEXT,
            description TEXT,
            created_on TEXT,
            last_updated TEXT
        )
    """)

    # Toxin tests
    cursor.execute("DROP TABLE IF EXISTS toxin_tests")
    cursor.execute("""
        CREATE TABLE toxin_tests (
            id TEXT PRIMARY KEY,
            webflow_id TEXT,
            name TEXT NOT NULL,
            slug TEXT,
            toxin_type TEXT NOT NULL,
            description TEXT,
            created_on TEXT,
            last_updated TEXT
        )
    """)

    # Gut biomarkers
    cursor.execute("DROP TABLE IF EXISTS gut_biomarkers")
    cursor.execute("""
        CREATE TABLE gut_biomarkers (
            id TEXT PRIMARY KEY,
            webflow_id TEXT,
            name TEXT NOT NULL,
            slug TEXT,
            description TEXT,
            created_on TEXT,
            last_updated TEXT
        )
    """)

    # Lab tests (new comprehensive collection)
    cursor.execute("DROP TABLE IF EXISTS lab_tests")
    cursor.execute("""
        CREATE TABLE lab_tests (
            id TEXT PRIMARY KEY,
            webflow_id TEXT,
            name TEXT NOT NULL,
            slug TEXT,
            description TEXT,
            created_on TEXT,
            last_updated TEXT
        )
    """)

    # Best biomarkers
    cursor.execute("DROP TABLE IF EXISTS best_biomarkers")
    cursor.execute("""
        CREATE TABLE best_biomarkers (
            id TEXT PRIMARY KEY,
            webflow_id TEXT,
            name TEXT NOT NULL,
            slug TEXT,
            description TEXT,
            created_on TEXT,
            last_updated TEXT
        )
    """)

    conn.commit()

def normalize_id(name, prefix=""):
    """Create a normalized ID from name"""
    if not name:
        return prefix + "-unknown"
    id_str = name.lower()
    id_str = id_str.replace(" ", "-").replace("(", "").replace(")", "")
    id_str = id_str.replace(",", "").replace("'", "").replace("/", "-")
    id_str = ''.join(c for c in id_str if c.isalnum() or c == '-')
    id_str = id_str[:80]  # Truncate long names
    if prefix:
        return f"{prefix}-{id_str}"
    return id_str

def insert_biomarkers(conn):
    """Insert biomarkers from Webflow CMS"""
    items = load_collection("biomarkers")
    cursor = conn.cursor()
    count = 0

    for item in items:
        if item.get("isDraft") or item.get("isArchived"):
            continue

        fd = item.get("fieldData", {})
        name = fd.get("name", "")
        if not name:
            continue

        bio_id = normalize_id(name, "biomarker")
        cursor.execute("""
            INSERT OR REPLACE INTO biomarkers
            (id, webflow_id, name, slug, description, overview, test_type,
             included_in_baseline, included_in_advanced, created_on, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            bio_id,
            item.get("id"),
            name,
            fd.get("slug", ""),
            fd.get("description", ""),
            fd.get("overview", ""),
            "blood",
            1 if fd.get("included-in-baseline") else 0,
            1 if fd.get("included-in-advanced") else 0,
            item.get("createdOn"),
            item.get("lastUpdated")
        ))
        count += 1

    conn.commit()
    print(f"Inserted {count} biomarkers")
    return count

def insert_biomarker_guides(conn):
    """Insert biomarker guides from Webflow CMS"""
    items = load_collection("biomarker-guides")
    cursor = conn.cursor()
    count = 0

    for item in items:
        if item.get("isDraft") or item.get("isArchived"):
            continue

        fd = item.get("fieldData", {})
        name = fd.get("name", "")
        if not name:
            continue

        bio_id = normalize_id(name, "guide")
        cursor.execute("""
            INSERT OR REPLACE INTO biomarkers
            (id, webflow_id, name, slug, description, overview, test_type, created_on, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            bio_id,
            item.get("id"),
            name,
            fd.get("slug", ""),
            fd.get("description", ""),
            fd.get("overview", ""),
            "guide",
            item.get("createdOn"),
            item.get("lastUpdated")
        ))
        count += 1

    conn.commit()
    print(f"Inserted {count} biomarker guides")
    return count

def insert_diseases(conn):
    """Insert disease tests from Webflow CMS"""
    cursor = conn.cursor()
    count = 0

    # Both diseases and disease-blood-test collections
    for collection in ["diseases", "disease-blood-test"]:
        items = load_collection(collection)
        for item in items:
            if item.get("isDraft") or item.get("isArchived"):
                continue

            fd = item.get("fieldData", {})
            name = fd.get("name", "")
            if not name:
                continue

            disease_id = normalize_id(name, f"disease-{collection}")
            cursor.execute("""
                INSERT OR REPLACE INTO disease_tests
                (id, webflow_id, name, slug, description, source, created_on, last_updated)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                disease_id,
                item.get("id"),
                name,
                fd.get("slug", ""),
                fd.get("description", ""),
                collection,
                item.get("createdOn"),
                item.get("lastUpdated")
            ))
            count += 1

    conn.commit()
    print(f"Inserted {count} disease tests")
    return count

def insert_cancer_tests(conn):
    """Insert cancer biomarker tests from Webflow CMS"""
    items = load_collection("cancer-biomarker-testing")
    cursor = conn.cursor()
    count = 0

    for item in items:
        if item.get("isDraft") or item.get("isArchived"):
            continue

        fd = item.get("fieldData", {})
        name = fd.get("name", "")
        if not name:
            continue

        test_id = normalize_id(name, "cancer")
        cursor.execute("""
            INSERT OR REPLACE INTO cancer_tests
            (id, webflow_id, test_name, slug, description, created_on, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            test_id,
            item.get("id"),
            name,
            fd.get("slug", ""),
            fd.get("description", ""),
            item.get("createdOn"),
            item.get("lastUpdated")
        ))
        count += 1

    conn.commit()
    print(f"Inserted {count} cancer biomarker tests")
    return count

def insert_toxin_tests(conn):
    """Insert toxin tests from Webflow CMS"""
    cursor = conn.cursor()
    count = 0

    # Heavy metals
    items = load_collection("heavy-metals")
    for item in items:
        if item.get("isDraft") or item.get("isArchived"):
            continue

        fd = item.get("fieldData", {})
        name = fd.get("name", "")
        if not name:
            continue

        test_id = normalize_id(name, "metal")
        cursor.execute("""
            INSERT OR REPLACE INTO toxin_tests
            (id, webflow_id, name, slug, toxin_type, description, created_on, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            test_id,
            item.get("id"),
            name,
            fd.get("slug", ""),
            "heavy_metal",
            fd.get("description", ""),
            item.get("createdOn"),
            item.get("lastUpdated")
        ))
        count += 1

    # Environmental toxins
    items = load_collection("environmental-toxins")
    for item in items:
        if item.get("isDraft") or item.get("isArchived"):
            continue

        fd = item.get("fieldData", {})
        name = fd.get("name", "")
        if not name:
            continue

        test_id = normalize_id(name, "envtox")
        cursor.execute("""
            INSERT OR REPLACE INTO toxin_tests
            (id, webflow_id, name, slug, toxin_type, description, created_on, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            test_id,
            item.get("id"),
            name,
            fd.get("slug", ""),
            "environmental",
            fd.get("description", ""),
            item.get("createdOn"),
            item.get("lastUpdated")
        ))
        count += 1

    conn.commit()
    print(f"Inserted {count} toxin tests")
    return count

def insert_gut_biomarkers(conn):
    """Insert gut biomarkers from Webflow CMS"""
    items = load_collection("gut-biomarkers")
    cursor = conn.cursor()
    count = 0

    for item in items:
        if item.get("isDraft") or item.get("isArchived"):
            continue

        fd = item.get("fieldData", {})
        name = fd.get("name", "")
        if not name:
            continue

        gut_id = normalize_id(name, "gut")
        cursor.execute("""
            INSERT OR REPLACE INTO gut_biomarkers
            (id, webflow_id, name, slug, description, created_on, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            gut_id,
            item.get("id"),
            name,
            fd.get("slug", ""),
            fd.get("description", ""),
            item.get("createdOn"),
            item.get("lastUpdated")
        ))
        count += 1

    conn.commit()
    print(f"Inserted {count} gut biomarkers")
    return count

def insert_lab_tests(conn):
    """Insert lab tests from Webflow CMS"""
    items = load_collection("lab-test")
    cursor = conn.cursor()
    count = 0

    for item in items:
        if item.get("isDraft") or item.get("isArchived"):
            continue

        fd = item.get("fieldData", {})
        name = fd.get("name", "")
        if not name:
            continue

        lab_id = normalize_id(name, "lab")
        cursor.execute("""
            INSERT OR REPLACE INTO lab_tests
            (id, webflow_id, name, slug, description, created_on, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            lab_id,
            item.get("id"),
            name,
            fd.get("slug", ""),
            fd.get("description", ""),
            item.get("createdOn"),
            item.get("lastUpdated")
        ))
        count += 1

    conn.commit()
    print(f"Inserted {count} lab tests")
    return count

def insert_best_biomarkers(conn):
    """Insert best biomarkers from Webflow CMS"""
    items = load_collection("best-biomarkers")
    cursor = conn.cursor()
    count = 0

    for item in items:
        if item.get("isDraft") or item.get("isArchived"):
            continue

        fd = item.get("fieldData", {})
        name = fd.get("name", "")
        if not name:
            continue

        best_id = normalize_id(name, "best")
        cursor.execute("""
            INSERT OR REPLACE INTO best_biomarkers
            (id, webflow_id, name, slug, description, created_on, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            best_id,
            item.get("id"),
            name,
            fd.get("slug", ""),
            fd.get("description", ""),
            item.get("createdOn"),
            item.get("lastUpdated")
        ))
        count += 1

    conn.commit()
    print(f"Inserted {count} best biomarkers")
    return count

def insert_blood_tests(conn):
    """Insert blood tests from Webflow CMS (disease-focused)"""
    items = load_collection("blood-test")
    cursor = conn.cursor()
    count = 0

    for item in items:
        if item.get("isDraft") or item.get("isArchived"):
            continue

        fd = item.get("fieldData", {})
        name = fd.get("name", "")
        if not name:
            continue

        # Add to biomarkers with type "blood-test"
        bio_id = normalize_id(name, "bloodtest")
        cursor.execute("""
            INSERT OR REPLACE INTO biomarkers
            (id, webflow_id, name, slug, description, overview, test_type, created_on, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            bio_id,
            item.get("id"),
            name,
            fd.get("slug", ""),
            fd.get("description", ""),
            fd.get("overview", ""),
            "blood-test",
            item.get("createdOn"),
            item.get("lastUpdated")
        ))
        count += 1

    conn.commit()
    print(f"Inserted {count} blood tests")
    return count

def print_summary(conn):
    """Print database summary"""
    cursor = conn.cursor()

    print("\n" + "=" * 70)
    print("SUPERPOWER TESTS DATABASE - WEBFLOW CMS DATA")
    print("=" * 70)

    # Existing marketplace tests (unchanged)
    cursor.execute("SELECT COUNT(*) FROM tests WHERE active=1")
    print(f"\nMarketplace Panels (API):        {cursor.fetchone()[0]:>6}")

    # Biomarkers by type
    cursor.execute("SELECT test_type, COUNT(*) FROM biomarkers GROUP BY test_type ORDER BY COUNT(*) DESC")
    print("\nBiomarkers (Webflow CMS):")
    for row in cursor.fetchall():
        print(f"  - {row[0]:<20}          {row[1]:>6}")

    # Other tables
    cursor.execute("SELECT COUNT(*) FROM disease_tests")
    print(f"\nDisease Tests:                   {cursor.fetchone()[0]:>6}")

    cursor.execute("SELECT COUNT(*) FROM cancer_tests")
    print(f"Cancer Biomarker Tests:          {cursor.fetchone()[0]:>6}")

    cursor.execute("SELECT COUNT(*) FROM gut_biomarkers")
    print(f"Gut Biomarkers:                  {cursor.fetchone()[0]:>6}")

    cursor.execute("SELECT COUNT(*) FROM toxin_tests WHERE toxin_type='heavy_metal'")
    print(f"Heavy Metal Tests:               {cursor.fetchone()[0]:>6}")

    cursor.execute("SELECT COUNT(*) FROM toxin_tests WHERE toxin_type='environmental'")
    print(f"Environmental Toxin Tests:       {cursor.fetchone()[0]:>6}")

    cursor.execute("SELECT COUNT(*) FROM lab_tests")
    print(f"Lab Tests:                       {cursor.fetchone()[0]:>6}")

    cursor.execute("SELECT COUNT(*) FROM best_biomarkers")
    print(f"Best Biomarkers:                 {cursor.fetchone()[0]:>6}")

    # Total
    cursor.execute("""
        SELECT
            (SELECT COUNT(*) FROM tests WHERE active=1) +
            (SELECT COUNT(*) FROM biomarkers) +
            (SELECT COUNT(*) FROM disease_tests) +
            (SELECT COUNT(*) FROM cancer_tests) +
            (SELECT COUNT(*) FROM gut_biomarkers) +
            (SELECT COUNT(*) FROM toxin_tests) +
            (SELECT COUNT(*) FROM lab_tests) +
            (SELECT COUNT(*) FROM best_biomarkers)
    """)
    print("\n" + "-" * 70)
    print(f"TOTAL ENTRIES:                   {cursor.fetchone()[0]:>6}")
    print("=" * 70)

def main():
    print(f"Building tests database from Webflow CMS data...")
    print(f"Database: {DB_PATH}")
    print(f"Source: {WEBFLOW_DATA}")

    conn = sqlite3.connect(DB_PATH)
    create_tables(conn)

    # Insert all data from Webflow CMS
    insert_biomarkers(conn)
    insert_biomarker_guides(conn)
    insert_diseases(conn)
    insert_cancer_tests(conn)
    insert_toxin_tests(conn)
    insert_gut_biomarkers(conn)
    insert_lab_tests(conn)
    insert_best_biomarkers(conn)
    insert_blood_tests(conn)

    print_summary(conn)
    conn.close()

if __name__ == "__main__":
    main()
