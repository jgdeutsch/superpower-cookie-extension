#!/bin/bash
#
# Superpower Marketplace Query Tool
# Use this to query the marketplace database for SEO content creation
#
# Usage:
#   ./marketplace_query.sh <command> [args]
#
# Commands:
#   supplements [category]     - List supplements, optionally filter by category
#   tests [category]           - List marketplace test panels/kits
#   prescriptions              - List all prescriptions with pricing
#   categories                 - List all product categories
#   search <term>              - Search products by name/description
#   by-category <category>     - Get all products in a category
#   stats                      - Show database statistics
#   sql <query>                - Run custom SQL query
#
# NEW - Comprehensive Test Database:
#   biomarkers [category]      - List blood biomarkers by category
#   gut [category]             - List gut microbiome biomarkers
#   diseases [category]        - List disease blood tests
#   cancer [type]              - List cancer biomarker tests by cancer type
#   toxins [type]              - List toxin tests (heavy_metal or environmental)
#   guides [category]          - List biomarker educational guides
#   all-tests                  - Show counts of all test types
#

DB="/Users/jeffy/superpower-cookie-extension/superpower_marketplace.db"

query() {
    sqlite3 -header -column "$DB" "$1"
}

case "${1:-help}" in
    supplements)
        if [ -n "$2" ]; then
            query "SELECT name, vendor, printf('\$%.2f', price_dollars) as price, discount_percent as discount, categories
                   FROM supplements
                   WHERE categories LIKE '%$2%' AND active=1
                   ORDER BY name"
        else
            query "SELECT name, vendor, printf('\$%.2f', price_dollars) as price, discount_percent as discount
                   FROM supplements WHERE active=1 ORDER BY name"
        fi
        ;;
    tests)
        if [ -n "$2" ]; then
            query "SELECT name, printf('\$%.2f', price_dollars) as price, group_type, categories
                   FROM tests
                   WHERE categories LIKE '%$2%' AND active=1
                   ORDER BY price_dollars"
        else
            query "SELECT name, printf('\$%.2f', price_dollars) as price, group_type, blood_tube_count
                   FROM tests WHERE active=1 ORDER BY price_dollars"
        fi
        ;;
    prescriptions)
        query "SELECT p.name, p.description,
               GROUP_CONCAT(pp.interval_days || 'd: \$' || printf('%.2f', pp.price_dollars), ' | ') as pricing,
               p.categories
               FROM prescriptions p
               JOIN prescription_prices pp ON p.id = pp.prescription_id
               WHERE p.active=1
               GROUP BY p.id
               ORDER BY p.name"
        ;;
    categories)
        query "SELECT name, item_type, item_count FROM categories ORDER BY item_type, item_count DESC"
        ;;
    search)
        if [ -z "$2" ]; then
            echo "Usage: $0 search <term>"
            exit 1
        fi
        echo "=== Supplements ==="
        query "SELECT 'supplement' as type, name, vendor, printf('\$%.2f', price_dollars) as price
               FROM supplements
               WHERE (name LIKE '%$2%' OR description LIKE '%$2%' OR categories LIKE '%$2%') AND active=1"
        echo ""
        echo "=== Tests ==="
        query "SELECT 'test' as type, name, printf('\$%.2f', price_dollars) as price
               FROM tests
               WHERE (name LIKE '%$2%' OR description LIKE '%$2%' OR categories LIKE '%$2%') AND active=1"
        echo ""
        echo "=== Prescriptions ==="
        query "SELECT 'prescription' as type, name
               FROM prescriptions
               WHERE (name LIKE '%$2%' OR description LIKE '%$2%' OR categories LIKE '%$2%') AND active=1"
        ;;
    by-category)
        if [ -z "$2" ]; then
            echo "Available categories:"
            query "SELECT DISTINCT name FROM categories ORDER BY name"
            exit 0
        fi
        echo "=== Products in category: $2 ==="
        echo ""
        echo "SUPPLEMENTS:"
        query "SELECT name, vendor, printf('\$%.2f', price_dollars) as price FROM supplements WHERE categories LIKE '%$2%' AND active=1"
        echo ""
        echo "TESTS:"
        query "SELECT name, printf('\$%.2f', price_dollars) as price FROM tests WHERE categories LIKE '%$2%' AND active=1"
        echo ""
        echo "PRESCRIPTIONS:"
        query "SELECT name FROM prescriptions WHERE categories LIKE '%$2%' AND active=1"
        ;;
    stats)
        echo "=== Superpower Marketplace Statistics ==="
        echo ""
        query "SELECT 'Supplements' as type, COUNT(*) as count,
               printf('\$%.2f', MIN(price_dollars)) as min_price,
               printf('\$%.2f', MAX(price_dollars)) as max_price,
               printf('\$%.2f', AVG(price_dollars)) as avg_price
               FROM supplements WHERE active=1"
        echo ""
        query "SELECT 'Tests' as type, COUNT(*) as count,
               printf('\$%.2f', MIN(price_dollars)) as min_price,
               printf('\$%.2f', MAX(price_dollars)) as max_price,
               printf('\$%.2f', AVG(price_dollars)) as avg_price
               FROM tests WHERE active=1"
        echo ""
        query "SELECT 'Prescriptions' as type, COUNT(*) as count FROM prescriptions WHERE active=1"
        echo ""
        echo "=== Top Categories ==="
        query "SELECT name, SUM(item_count) as total_products FROM categories GROUP BY name ORDER BY total_products DESC LIMIT 10"
        ;;
    sql)
        if [ -z "$2" ]; then
            echo "Usage: $0 sql 'SELECT * FROM supplements LIMIT 5'"
            exit 1
        fi
        query "$2"
        ;;
    biomarkers)
        if [ -n "$2" ]; then
            query "SELECT name, category, url FROM biomarkers WHERE test_type='blood' AND category LIKE '%$2%' ORDER BY category, name"
        else
            query "SELECT category, COUNT(*) as count FROM biomarkers WHERE test_type='blood' GROUP BY category ORDER BY count DESC"
        fi
        ;;
    gut)
        if [ -n "$2" ]; then
            query "SELECT name, category, url FROM biomarkers WHERE test_type='gut' AND category LIKE '%$2%' ORDER BY category, name"
        else
            query "SELECT category, COUNT(*) as count FROM biomarkers WHERE test_type='gut' GROUP BY category ORDER BY count DESC"
        fi
        ;;
    diseases)
        if [ -n "$2" ]; then
            query "SELECT disease_name, category, url FROM disease_tests WHERE category LIKE '%$2%' ORDER BY category, disease_name"
        else
            query "SELECT category, COUNT(*) as count FROM disease_tests GROUP BY category ORDER BY count DESC"
        fi
        ;;
    cancer)
        if [ -n "$2" ]; then
            query "SELECT test_name, cancer_type, url FROM cancer_tests WHERE cancer_type LIKE '%$2%' ORDER BY cancer_type, test_name"
        else
            query "SELECT cancer_type, COUNT(*) as count FROM cancer_tests GROUP BY cancer_type ORDER BY count DESC"
        fi
        ;;
    toxins)
        if [ -n "$2" ]; then
            query "SELECT name, toxin_type, category, url FROM toxin_tests WHERE toxin_type LIKE '%$2%' ORDER BY category, name"
        else
            query "SELECT toxin_type, category, COUNT(*) as count FROM toxin_tests GROUP BY toxin_type, category ORDER BY toxin_type, count DESC"
        fi
        ;;
    guides)
        if [ -n "$2" ]; then
            query "SELECT name, category, url FROM biomarkers WHERE test_type='guide' AND category LIKE '%$2%' ORDER BY category, name"
        else
            query "SELECT category, COUNT(*) as count FROM biomarkers WHERE test_type='guide' GROUP BY category ORDER BY count DESC"
        fi
        ;;
    all-tests)
        echo "=== Superpower Test Database Summary ==="
        echo ""
        query "SELECT 'Marketplace Panels' as type, COUNT(*) as count FROM tests WHERE active=1"
        query "SELECT 'Blood Biomarkers' as type, COUNT(*) as count FROM biomarkers WHERE test_type='blood'"
        query "SELECT 'Gut Biomarkers' as type, COUNT(*) as count FROM biomarkers WHERE test_type='gut'"
        query "SELECT 'Biomarker Guides' as type, COUNT(*) as count FROM biomarkers WHERE test_type='guide'"
        query "SELECT 'Disease Tests' as type, COUNT(*) as count FROM disease_tests"
        query "SELECT 'Cancer Tests' as type, COUNT(*) as count FROM cancer_tests"
        query "SELECT 'Heavy Metal Tests' as type, COUNT(*) as count FROM toxin_tests WHERE toxin_type='heavy_metal'"
        query "SELECT 'Environmental Toxin Tests' as type, COUNT(*) as count FROM toxin_tests WHERE toxin_type='environmental'"
        echo ""
        query "SELECT 'TOTAL' as type,
               (SELECT COUNT(*) FROM tests WHERE active=1) +
               (SELECT COUNT(*) FROM biomarkers) +
               (SELECT COUNT(*) FROM disease_tests) +
               (SELECT COUNT(*) FROM cancer_tests) +
               (SELECT COUNT(*) FROM toxin_tests) as count"
        ;;
    help|*)
        cat << 'HELP'
Superpower Marketplace Query Tool

MARKETPLACE Commands:
  supplements [category]     - List supplements, optionally filter by category
  tests [category]           - List marketplace test panels/kits
  prescriptions              - List all prescriptions with pricing
  categories                 - List all product categories
  search <term>              - Search products by name/description
  by-category <category>     - Get all products in a category
  stats                      - Show marketplace statistics

TEST DATABASE Commands:
  biomarkers [category]      - List blood biomarkers (125 tests)
  gut [category]             - List gut microbiome biomarkers (34 tests)
  diseases [category]        - List disease blood tests (93 tests)
  cancer [type]              - List cancer biomarker tests (76 tests)
  toxins [type]              - List toxin tests (56 tests)
  guides [category]          - List biomarker guides (56 guides)
  all-tests                  - Show summary of all test types

  sql <query>                - Run custom SQL query

Examples:
  ./marketplace_query.sh all-tests
  ./marketplace_query.sh biomarkers "Heart"
  ./marketplace_query.sh gut "Beneficial"
  ./marketplace_query.sh diseases "Metabolic"
  ./marketplace_query.sh cancer "Prostate"
  ./marketplace_query.sh toxins "heavy_metal"
  ./marketplace_query.sh sql "SELECT * FROM biomarkers WHERE name LIKE '%Cortisol%'"
HELP
        ;;
esac
