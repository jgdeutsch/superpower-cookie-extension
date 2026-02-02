# Superpower Health Data Toolkit

Chrome extension + API client + marketplace database for accessing and querying Superpower Health data.

## Contents

| File | Description |
|------|-------------|
| `manifest.json`, `popup.html`, `popup.js` | Chrome extension for exporting cookies |
| `superpower_api.sh` | Shell script for API access |
| `superpower_marketplace.db` | SQLite database with all marketplace data |
| `marketplace_query.sh` | Query tool for marketplace database |
| `marketplace_data.json` | Raw JSON (supplements, prescriptions, services) |
| `services_data.json` | Raw JSON (all test services) |

## Quick Start

### 1. Install Chrome Extension
1. Go to `chrome://extensions/`
2. Enable **Developer mode**
3. Click **Load unpacked** and select this folder
4. Log into https://app.superpower.com
5. Click the extension icon to copy your session cookie

### 2. Query Marketplace Data
```bash
# See all available commands
./marketplace_query.sh help

# Show statistics
./marketplace_query.sh stats

# List all tests
./marketplace_query.sh tests

# List supplements by category
./marketplace_query.sh supplements "Heart Health"

# Search across all products
./marketplace_query.sh search vitamin

# See all products in a category
./marketplace_query.sh by-category "Cellular Repair & Healthy Aging"

# Run custom SQL
./marketplace_query.sh sql "SELECT name, price_dollars FROM supplements ORDER BY price_dollars DESC LIMIT 10"
```

### 3. Use API Client
```bash
export SUPERPOWER_SESSION="your-session-cookie"
./superpower_api.sh me          # Get profile
./superpower_api.sh files       # List lab results
./superpower_api.sh chats       # List AI conversations
./superpower_api.sh chat <id>   # Get conversation messages
```

## Marketplace Database Schema

### supplements
| Column | Type | Description |
|--------|------|-------------|
| id | TEXT | Product ID |
| name | TEXT | Product name |
| description | TEXT | Product description |
| price_dollars | REAL | Price in USD |
| discount_percent | INTEGER | Discount % if any |
| vendor | TEXT | Brand/vendor name |
| categories | TEXT | Comma-separated categories |

### tests
| Column | Type | Description |
|--------|------|-------------|
| id | TEXT | Service ID |
| name | TEXT | Test name |
| description | TEXT | Test description |
| price_dollars | REAL | Price in USD |
| blood_tube_count | INTEGER | Number of blood tubes required |
| group_type | TEXT | phlebotomy, test-kit, etc. |
| categories | TEXT | Comma-separated health categories |

### prescriptions
| Column | Type | Description |
|--------|------|-------------|
| id | TEXT | Prescription ID |
| name | TEXT | Medication name |
| description | TEXT | Medication description |
| questionnaire_url | TEXT | URL to intake questionnaire |
| categories | TEXT | Comma-separated categories |

### prescription_prices
| Column | Type | Description |
|--------|------|-------------|
| prescription_id | TEXT | Foreign key to prescriptions |
| price_dollars | REAL | Price for this tier |
| interval_days | INTEGER | 30, 90, or 180 day supply |

## Marketplace Statistics

- **233 supplements** ($13.25 - $199.00, avg $59.70)
- **15 diagnostic tests** ($99 - $999)
- **13 prescriptions** with 30/90/180 day pricing

### Health Categories
- Immune & Inflammatory Health (89 products)
- Cellular Repair & Healthy Aging (77 products)
- Nutrition & Energy (77 products)
- Gut Health (74 products)
- Liver Health (68 products)
- Metabolic Health (62 products)
- Heart Health (61 products)
- Brain & Cognitive Health (50 products)
- Stress Sleep & Mood (44 products)
- Hormone & Reproductive Health (25 products)

## SEO Content Creation Examples

### Get all longevity supplements
```bash
./marketplace_query.sh by-category "Cellular Repair & Healthy Aging"
```

### List heart health tests
```bash
./marketplace_query.sh tests "Heart"
```

### Find all NAD+ products
```bash
./marketplace_query.sh search NAD
```

### Export for content
```bash
./marketplace_query.sh sql "SELECT name, vendor, price_dollars, description, categories FROM supplements WHERE active=1" > supplements_export.txt
```

## API Endpoints (for Claude)

| Endpoint | Description |
|----------|-------------|
| `GET /auth/me` | User profile |
| `GET /files` | Lab orders & results |
| `GET /chat/history` | AI chat list |
| `GET /chat/{id}/messages` | Chat messages (contains biomarker data) |
| `GET /products` | All marketplace items |
| `GET /services` | All diagnostic tests |

## Notes

- Session cookies expire on logout or after ~24h
- Presigned PDF URLs in `/files` expire in ~1 hour
- The AI chat history contains actual biomarker values from your labs
