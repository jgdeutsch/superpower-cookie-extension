#!/usr/bin/env python3
"""
Build comprehensive Superpower tests database from:
1. Existing marketplace tests (from API)
2. Blood biomarkers from Webflow (/biomarkers/)
3. Gut biomarkers (/gut-biomarkers/)
4. Disease blood tests (/disease-blood-test/)
5. Cancer biomarker tests (/cancer-biomarker-testing/)
6. Heavy metal tests (/heavy-metals/)
7. Environmental toxin tests (/environmental-toxins/)
8. Biomarker guides (/biomarker-guides/)
"""

import sqlite3
import json
from pathlib import Path

# Database path
DB_PATH = Path(__file__).parent / "superpower_marketplace.db"
SCRATCHPAD = Path("/private/tmp/claude-501/-Users-jeffy/319f6863-63f1-4c74-9e06-5d52811bf14b/scratchpad")

def load_json(filename):
    with open(SCRATCHPAD / filename) as f:
        return json.load(f)

def create_tables(conn):
    """Create new tables for comprehensive test data"""
    cursor = conn.cursor()

    # Drop and recreate biomarkers table
    cursor.execute("DROP TABLE IF EXISTS biomarkers")
    cursor.execute("""
        CREATE TABLE biomarkers (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            url TEXT,
            test_type TEXT NOT NULL,
            category TEXT,
            subcategory TEXT,
            description TEXT,
            source TEXT
        )
    """)

    # Create disease tests table
    cursor.execute("DROP TABLE IF EXISTS disease_tests")
    cursor.execute("""
        CREATE TABLE disease_tests (
            id TEXT PRIMARY KEY,
            disease_name TEXT NOT NULL,
            url TEXT,
            category TEXT,
            source TEXT
        )
    """)

    # Create cancer biomarker tests table
    cursor.execute("DROP TABLE IF EXISTS cancer_tests")
    cursor.execute("""
        CREATE TABLE cancer_tests (
            id TEXT PRIMARY KEY,
            test_name TEXT NOT NULL,
            cancer_type TEXT NOT NULL,
            url TEXT,
            source TEXT
        )
    """)

    # Create toxin tests table
    cursor.execute("DROP TABLE IF EXISTS toxin_tests")
    cursor.execute("""
        CREATE TABLE toxin_tests (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            toxin_type TEXT NOT NULL,
            category TEXT,
            url TEXT,
            source TEXT
        )
    """)

    # Create test categories lookup
    cursor.execute("DROP TABLE IF EXISTS test_categories")
    cursor.execute("""
        CREATE TABLE test_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            test_type TEXT NOT NULL,
            count INTEGER DEFAULT 0,
            UNIQUE(category, test_type)
        )
    """)

    conn.commit()

def normalize_id(name, prefix=""):
    """Create a normalized ID from name"""
    id_str = name.lower()
    id_str = id_str.replace(" ", "-").replace("(", "").replace(")", "")
    id_str = id_str.replace(",", "").replace("'", "").replace("/", "-")
    id_str = ''.join(c for c in id_str if c.isalnum() or c == '-')
    if prefix:
        return f"{prefix}-{id_str}"
    return id_str

def insert_blood_biomarkers(conn):
    """Insert blood biomarkers from biomarkers_blood_tests.json"""
    data = load_json("biomarkers_blood_tests.json")
    cursor = conn.cursor()

    count = 0
    for category, info in data.get("categories", {}).items():
        biomarkers = info.get("biomarkers", []) if isinstance(info, dict) else info
        for bio in biomarkers:
            bio_id = normalize_id(bio["name"], "blood")
            cursor.execute("""
                INSERT OR REPLACE INTO biomarkers (id, name, url, test_type, category, source)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (bio_id, bio["name"], bio["url"], "blood", category.replace("_", " ").title(), "biomarkers_blood_tests"))
            count += 1

    conn.commit()
    print(f"Inserted {count} blood biomarkers")
    return count

def insert_gut_biomarkers(conn):
    """Insert gut biomarkers from gut_biomarkers.json"""
    data = load_json("gut_biomarkers.json")
    cursor = conn.cursor()

    count = 0
    for category, biomarkers in data.get("categories", {}).items():
        for bio in biomarkers:
            bio_id = normalize_id(bio["name"], "gut")
            cursor.execute("""
                INSERT OR REPLACE INTO biomarkers (id, name, url, test_type, category, source)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (bio_id, bio["name"], bio["url"], "gut", category.replace("_", " ").title(), "gut_biomarkers"))
            count += 1

    conn.commit()
    print(f"Inserted {count} gut biomarkers")
    return count

def insert_disease_tests(conn):
    """Insert disease blood tests from disease_blood_tests.json"""
    data = load_json("disease_blood_tests.json")
    cursor = conn.cursor()

    count = 0
    for category, diseases in data.get("categories", {}).items():
        for disease in diseases:
            disease_id = normalize_id(disease["name"], "disease")
            cursor.execute("""
                INSERT OR REPLACE INTO disease_tests (id, disease_name, url, category, source)
                VALUES (?, ?, ?, ?, ?)
            """, (disease_id, disease["name"], disease["url"], category.replace("_", " ").title(), "disease_blood_tests"))
            count += 1

    conn.commit()
    print(f"Inserted {count} disease tests")
    return count

def insert_cancer_tests(conn):
    """Insert cancer biomarker tests from cancer_biomarker_testing.json"""
    data = load_json("cancer_biomarker_testing.json")
    cursor = conn.cursor()

    count = 0
    for cancer_type, tests in data.get("cancer_types", {}).items():
        for test in tests:
            test_id = normalize_id(f"{test['name']}-{cancer_type}", "cancer")
            cursor.execute("""
                INSERT OR REPLACE INTO cancer_tests (id, test_name, cancer_type, url, source)
                VALUES (?, ?, ?, ?, ?)
            """, (test_id, test["name"], cancer_type.replace("_", " ").title(), test["url"], "cancer_biomarker_testing"))
            count += 1

    conn.commit()
    print(f"Inserted {count} cancer biomarker tests")
    return count

def insert_toxin_tests(conn):
    """Insert heavy metal and environmental toxin tests"""
    cursor = conn.cursor()
    count = 0

    # Heavy metals
    data = load_json("heavy_metals.json")
    for category, tests in data.get("categories", {}).items():
        for test in tests:
            test_id = normalize_id(test["name"], "metal")
            cursor.execute("""
                INSERT OR REPLACE INTO toxin_tests (id, name, toxin_type, category, url, source)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (test_id, test["name"], "heavy_metal", category.replace("_", " ").title(), test["url"], "heavy_metals"))
            count += 1

    # Environmental toxins
    data = load_json("environmental_toxins.json")
    for category, tests in data.get("categories", {}).items():
        for test in tests:
            test_id = normalize_id(test["name"], "envtox")
            cursor.execute("""
                INSERT OR REPLACE INTO toxin_tests (id, name, toxin_type, category, url, source)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (test_id, test["name"], "environmental", category.replace("_", " ").title(), test["url"], "environmental_toxins"))
            count += 1

    conn.commit()
    print(f"Inserted {count} toxin tests")
    return count

def insert_biomarker_guides(conn):
    """Insert biomarker guides as reference content"""
    data = load_json("biomarker_guides.json")
    cursor = conn.cursor()

    count = 0
    for category, guides in data.get("categories", {}).items():
        for guide in guides:
            guide_id = normalize_id(guide["name"], "guide")
            cursor.execute("""
                INSERT OR REPLACE INTO biomarkers (id, name, url, test_type, category, source)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (guide_id, guide["name"], guide["url"], "guide", category.replace("_", " ").title(), "biomarker_guides"))
            count += 1

    conn.commit()
    print(f"Inserted {count} biomarker guides")
    return count

def update_category_counts(conn):
    """Update category counts"""
    cursor = conn.cursor()

    # Clear existing
    cursor.execute("DELETE FROM test_categories")

    # Blood biomarkers
    cursor.execute("""
        INSERT INTO test_categories (category, test_type, count)
        SELECT category, 'blood', COUNT(*) FROM biomarkers WHERE test_type = 'blood' GROUP BY category
    """)

    # Gut biomarkers
    cursor.execute("""
        INSERT INTO test_categories (category, test_type, count)
        SELECT category, 'gut', COUNT(*) FROM biomarkers WHERE test_type = 'gut' GROUP BY category
    """)

    # Disease tests
    cursor.execute("""
        INSERT INTO test_categories (category, test_type, count)
        SELECT category, 'disease', COUNT(*) FROM disease_tests GROUP BY category
    """)

    # Cancer tests
    cursor.execute("""
        INSERT INTO test_categories (category, test_type, count)
        SELECT cancer_type, 'cancer', COUNT(*) FROM cancer_tests GROUP BY cancer_type
    """)

    # Toxin tests
    cursor.execute("""
        INSERT INTO test_categories (category, test_type, count)
        SELECT category, toxin_type, COUNT(*) FROM toxin_tests GROUP BY category, toxin_type
    """)

    conn.commit()

def print_summary(conn):
    """Print database summary"""
    cursor = conn.cursor()

    print("\n" + "=" * 60)
    print("SUPERPOWER TESTS DATABASE SUMMARY")
    print("=" * 60)

    # Existing marketplace tests
    cursor.execute("SELECT COUNT(*) FROM tests")
    print(f"\nMarketplace Tests (panels/kits): {cursor.fetchone()[0]}")

    # Blood biomarkers
    cursor.execute("SELECT COUNT(*) FROM biomarkers WHERE test_type = 'blood'")
    print(f"Blood Biomarkers: {cursor.fetchone()[0]}")

    # Gut biomarkers
    cursor.execute("SELECT COUNT(*) FROM biomarkers WHERE test_type = 'gut'")
    print(f"Gut Biomarkers: {cursor.fetchone()[0]}")

    # Biomarker guides
    cursor.execute("SELECT COUNT(*) FROM biomarkers WHERE test_type = 'guide'")
    print(f"Biomarker Guides: {cursor.fetchone()[0]}")

    # Disease tests
    cursor.execute("SELECT COUNT(*) FROM disease_tests")
    print(f"Disease Blood Tests: {cursor.fetchone()[0]}")

    # Cancer tests
    cursor.execute("SELECT COUNT(*) FROM cancer_tests")
    print(f"Cancer Biomarker Tests: {cursor.fetchone()[0]}")

    # Toxin tests
    cursor.execute("SELECT COUNT(*) FROM toxin_tests WHERE toxin_type = 'heavy_metal'")
    heavy = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM toxin_tests WHERE toxin_type = 'environmental'")
    env = cursor.fetchone()[0]
    print(f"Heavy Metal Tests: {heavy}")
    print(f"Environmental Toxin Tests: {env}")

    # Total
    cursor.execute("""
        SELECT
            (SELECT COUNT(*) FROM tests) +
            (SELECT COUNT(*) FROM biomarkers) +
            (SELECT COUNT(*) FROM disease_tests) +
            (SELECT COUNT(*) FROM cancer_tests) +
            (SELECT COUNT(*) FROM toxin_tests)
    """)
    print(f"\n{'=' * 40}")
    print(f"TOTAL TEST ENTRIES: {cursor.fetchone()[0]}")
    print("=" * 60)

    # Categories breakdown
    print("\nBLOOD BIOMARKER CATEGORIES:")
    cursor.execute("SELECT category, count FROM test_categories WHERE test_type = 'blood' ORDER BY count DESC")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]}")

    print("\nGUT BIOMARKER CATEGORIES:")
    cursor.execute("SELECT category, count FROM test_categories WHERE test_type = 'gut' ORDER BY count DESC")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]}")

    print("\nDISEASE TEST CATEGORIES:")
    cursor.execute("SELECT category, count FROM test_categories WHERE test_type = 'disease' ORDER BY count DESC")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]}")

    print("\nCANCER TYPES WITH BIOMARKER TESTS:")
    cursor.execute("SELECT category, count FROM test_categories WHERE test_type = 'cancer' ORDER BY count DESC LIMIT 10")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]}")

def main():
    print(f"Building tests database at: {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)

    # Create new tables
    create_tables(conn)

    # Insert all data
    blood_count = insert_blood_biomarkers(conn)
    gut_count = insert_gut_biomarkers(conn)
    disease_count = insert_disease_tests(conn)
    cancer_count = insert_cancer_tests(conn)
    toxin_count = insert_toxin_tests(conn)
    guide_count = insert_biomarker_guides(conn)

    # Update category counts
    update_category_counts(conn)

    # Print summary
    print_summary(conn)

    conn.close()
    print(f"\nDatabase saved to: {DB_PATH}")

if __name__ == "__main__":
    main()
