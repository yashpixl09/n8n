# MEKA Jewelry WhatsApp Bot - Comprehensive System Message Definition

## Table of Contents
1. [Workflow Overview](#workflow-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Intent Definitions](#intent-definitions)
4. [Field Requirements Matrix](#field-requirements-matrix)
5. [Edge Cases & Scenarios](#edge-cases--scenarios)
6. [Complete System Message](#complete-system-message)

---

## Workflow Overview

### Purpose
This workflow powers a WhatsApp chatbot for MEKA Jewelry that handles:
- Customer greetings and menu navigation
- Product browsing by category
- Product search by name/SKU
- Personalized product recommendations
- Complete order placement via Shopify
- Order tracking
- Order cancellation
- Order updates (address, email, phone, etc.)
- Customer support queries (policies, shipping, returns)
- Human agent handoff

### Technology Stack
| Component | Technology |
|-----------|------------|
| Messaging | WhatsApp Business API |
| AI/LLM | GPT-4o / Gemini 2.5 Flash Lite |
| Vector Store | Supabase (meka_kb) |
| Chat Memory | PostgreSQL (meka_chat_memory) |
| Database | PostgreSQL (products) |
| E-commerce | Shopify |
| Catalog | Facebook/Meta Product Catalog |

### Entry Points
1. **WhatsApp Trigger** - Receives all incoming WhatsApp messages
2. **Shopify Trigger** - Receives order creation events for confirmation messages

---

## Architecture Diagram

```mermaid
flowchart TB
    subgraph Entry["Entry Points"]
        WA[WhatsApp Trigger]
        ST[Shopify Trigger]
    end

    subgraph Session["Session Management"]
        SQL3[Check User Session]
        IF1{New User?}
    end

    subgraph MsgType["Message Type Router"]
        SW1{Switch}
        REF[Referred Product]
        ORD[Direct Order]
        TXT[Text Message]
    end

    subgraph AI["AI Processing"]
        AI1[AI Agent]
        LLM[GPT-4o / Gemini]
        VS[Supabase Vector Store]
        MEM[Postgres Chat Memory]
        PARSER[JSON Parser]
    end

    subgraph Menus["Menu Routing"]
        MSW{Menu Switch}
        OM[Order Menu]
        PM[Product Menu]
        MM[Main Menu]
    end

    subgraph Actions["Action Routing"]
        ASW{Action Switch}
    end

    subgraph ProductFlow["Product Operations"]
        CB[Category Browse]
        PS[Product Search]
        RC[Recommendations]
        DB1[(DB: Browse)]
        DB2[(DB: Search)]
        DB3[(DB: Recommend)]
        FPL[Format Product List]
    end

    subgraph OrderFlow["Order Operations"]
        OI[Order Initiated]
        OP[Order Place]
        OT[Order Track]
        OC[Order Cancel]
        OU[Order Update]
        OR[Order Return]
        SHOP[(Shopify)]
    end

    subgraph Output["Output"]
        SEND[Send WhatsApp Message]
    end

    WA --> SQL3 --> IF1
    IF1 -->|Yes| MM
    IF1 -->|No| SW1
    
    SW1 -->|Referred| REF --> AI1
    SW1 -->|Order| ORD --> AI1
    SW1 -->|Text| TXT --> AI1
    
    AI1 --> PARSER --> MSW
    LLM -.-> AI1
    VS -.-> AI1
    MEM -.-> AI1
    
    MSW -->|order_menu| OM --> SEND
    MSW -->|product_menu| PM --> SEND
    MSW -->|main_menu| MM --> SEND
    MSW -->|fallback| ASW
    
    ASW -->|category_browse| CB --> DB1 --> FPL
    ASW -->|product_search| PS --> DB2 --> FPL
    ASW -->|recommend_done| RC --> DB3 --> FPL
    ASW -->|customer_support| FPL
    ASW -->|order_initiated| OI --> SEND
    ASW -->|order_place| OP --> SHOP
    ASW -->|order_track| OT --> SHOP --> SEND
    ASW -->|order_cancel| OC --> SHOP --> SEND
    ASW -->|order_update| OU --> SHOP --> SEND
    
    FPL --> SEND
    
    ST --> SEND
```

---

## Intent Definitions

### Intent Quick Reference Table

| Intent | Trigger | Primary Action | Requires Order ID | Requires Product | Requires Customer |
|--------|---------|----------------|-------------------|------------------|-------------------|
| `main_menu` | hi/hello/menu/unclear | Show welcome menu | No | No | No |
| `order_menu` | "orders", "my orders" | Show order options | No | No | No |
| `product_menu` | "products", "browse" | Show product options | No | No | No |
| `category_browse` | ring/earring/necklace | Query DB by category | No | No | No |
| `product_search` | name/SKU search | Query DB by keyword | No | No | No |
| `recommend_done` | "recommend", "suggest" | Query DB with filters | No | No | No |
| `order_initiated` | Product object in input | Ask for customer details | No | **Yes** | No |
| `order_place` | Customer details provided | Create Shopify order | No | **Yes (from memory)** | **Yes** |
| `order_track` | "track order" | Get order status | **Conditional** | No | No |
| `order_cancel` | "cancel order" | Delete Shopify order | **Conditional** | No | No |
| `order_update` | "update order" | Update order fields | **Yes** | No | Partial |
| `order_return` | "return", "refund" | Initiate return | No | No | No |
| `customer_support` | Help/policy questions | RAG from knowledge base | No | No | No |
| `human` | "speak to someone" | Handoff to human | No | No | No |

---

## Field Requirements Matrix

### Complete JSON Schema

```json
{
  "intent": "string (REQUIRED)",
  "query": "string|null",
  "filters": {
    "product_type": "string|null",
    "color": "string (default: 'any')",
    "budget_min": "number (default: 0)",
    "budget_max": "number (default: 10000)"
  } | null,
  "customer_details": {
    "first_name": "string|null",
    "last_name": "string|null",
    "email": "string|null",
    "phone": "string|null",
    "address": "string|null",
    "city": "string|null",
    "state": "string|null",
    "pincode": "string|null",
    "company": "string|null",
    "address_line_2": "string|null",
    "quantity": "number|null",
    "shipping_same_as_billing": "boolean|null"
  } | null,
  "product_details": {
    "sku_id": "string|null",
    "product_code": "string|null",
    "name": "string|null",
    "selling_price": "number|null",
    "mrp": "number|null",
    "product_url": "string|null",
    "colour": "string|null",
    "description": "string|null"
  } | null,
  "order_details": {
    "order_id": "string|null",
    "update_fields": {
      "email": "string|null",
      "first_name": "string|null",
      "last_name": "string|null",
      "company": "string|null",
      "country": "string|null",
      "address1": "string|null",
      "address2": "string|null",
      "city": "string|null",
      "province": "string|null",
      "zip": "string|null",
      "phone": "string|null"
    } | null
  } | null,
  "reply": "string (REQUIRED, max 40 words)",
  "context_aware": "boolean (REQUIRED)",
  "previous_topic": "string|null"
}
```

### Field Requirements by Intent

#### 1. `main_menu`
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "main_menu" |
| query | ❌ | null |
| filters | ❌ | null |
| customer_details | ❌ | null |
| product_details | ❌ | null |
| order_details | ❌ | null |
| reply | ✅ | Welcome message |
| context_aware | ✅ | false |
| previous_topic | ❌ | null |

#### 2. `order_menu`
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "order_menu" |
| query | ❌ | null |
| filters | ❌ | null |
| customer_details | ❌ | null |
| product_details | ❌ | null |
| order_details | ❌ | null |
| reply | ✅ | Order menu prompt |
| context_aware | ✅ | false |
| previous_topic | ❌ | null |

#### 3. `product_menu`
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "product_menu" |
| query | ❌ | null |
| filters | ❌ | null |
| customer_details | ❌ | null |
| product_details | ❌ | null |
| order_details | ❌ | null |
| reply | ✅ | Product menu prompt |
| context_aware | ✅ | false |
| previous_topic | ❌ | null |

#### 4. `category_browse`
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "category_browse" |
| query | ✅ **PRIMARY** | Category name (ring/earring/necklace/bracelet) |
| filters | ❌ | null |
| customer_details | ❌ | null |
| product_details | ❌ | null |
| order_details | ❌ | null |
| reply | ✅ | Browsing acknowledgment |
| context_aware | ✅ | false/true |
| previous_topic | ❌ | null |

**SQL Query Used:**
```sql
SELECT sku_id, name, description, selling_price, mrp, colour, product_url
FROM products
WHERE similarity(lower(name), lower('{{ query }}')) > 0.2
   OR similarity(lower(attr_type), lower('{{ query }}')) > 0.2
ORDER BY GREATEST(
  similarity(lower(name), lower('{{ query }}')),
  similarity(lower(attr_type), lower('{{ query }}'))
) DESC
LIMIT 3;
```

#### 5. `product_search`
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "product_search" |
| query | ✅ **PRIMARY** | Search keyword |
| filters | ✅ **SECONDARY** | Filter object (see below) |
| customer_details | ❌ | null |
| product_details | ❌ | null |
| order_details | ❌ | null |
| reply | ✅ | Search acknowledgment |
| context_aware | ✅ | false/true |
| previous_topic | ❌ | null |

**Filters Object (REQUIRED for this intent):**
```json
{
  "product_type": "string|null",
  "color": "any",
  "budget_min": 0,
  "budget_max": 10000
}
```

**SQL Query Used:**
```sql
SELECT sku_id, name, description, selling_price, mrp, colour, product_url
FROM products
WHERE name ILIKE '%' || '{{ query }}%'
   OR attr_type ILIKE '%' || '{{ query }}%'
   OR colour ILIKE '%' || '{{ query }}%'
   OR description ILIKE '%' || '{{ query }}%'
   OR product_code ILIKE '%' || '{{ query }}%'
   OR sku_id ILIKE '%' || '{{ query }}%'
ORDER BY selling_price ASC
LIMIT 3;
```

#### 6. `recommend_done`
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "recommend_done" |
| query | ❌ | null (optional) |
| filters | ✅ **PRIMARY** | Filter object with preferences |
| customer_details | ❌ | null |
| product_details | ❌ | null |
| order_details | ❌ | null |
| reply | ✅ | Recommendation acknowledgment |
| context_aware | ✅ | false/true |
| previous_topic | ❌ | null |

**Filters Object (REQUIRED for this intent):**
```json
{
  "product_type": "ring|earring|necklace|bracelet|null",
  "color": "gold|silver|rose gold|black|any",
  "budget_min": 0,
  "budget_max": 10000
}
```

**SQL Query Used:**
```sql
SELECT sku_id, name, description, selling_price, mrp, colour, product_url
FROM products
WHERE (
  {{ color === 'any' ? 'TRUE' : "similarity(lower(colour), lower('" + color + "')) > 0.25" }}
)
AND COALESCE(selling_price, 0) BETWEEN {{ budget_min }} AND {{ budget_max }}
ORDER BY similarity(lower(colour), lower('{{ color }}')) DESC, RANDOM()
LIMIT 3;
```

#### 7. `order_initiated`
**Trigger:** Input contains product object with sku_id, name, selling_price

| Field | Required | Classification | Value |
|-------|----------|----------------|-------|
| intent | ✅ | - | "order_initiated" |
| query | ✅ | **PRIMARY** | product.sku_id |
| filters | ❌ | - | null |
| customer_details | ❌ | - | null |
| **product_details** | ✅ | - | See below |
| order_details | ❌ | - | null |
| reply | ✅ | - | "Great choice! Please share your details..." |
| context_aware | ✅ | - | false |
| previous_topic | ❌ | - | null |

**Product Details - PRIMARY (Must Copy from Input):**
| Field | Required | Source |
|-------|----------|--------|
| sku_id | ✅ **PRIMARY** | product.sku_id |
| name | ✅ **PRIMARY** | product.name |
| selling_price | ✅ **PRIMARY** | product.selling_price |

**Product Details - SECONDARY (Copy if Available):**
| Field | Required | Source |
|-------|----------|--------|
| product_code | ⚪ SECONDARY | product.product_code |
| mrp | ⚪ SECONDARY | product.mrp |
| product_url | ⚪ SECONDARY | product.product_url |
| colour | ⚪ SECONDARY | product.colour |
| description | ⚪ SECONDARY | product.description |

#### 8. `order_place`
**Trigger:** Previous intent was order_initiated AND user provides contact details

| Field | Required | Classification | Value |
|-------|----------|----------------|-------|
| intent | ✅ | - | "order_place" |
| query | ❌ | - | null |
| filters | ❌ | - | null |
| **customer_details** | ✅ | - | See below |
| **product_details** | ✅ | - | **FROM CONVERSATION MEMORY** |
| order_details | ❌ | - | null |
| reply | ✅ | - | Order confirmation message |
| context_aware | ✅ | - | **true** |
| previous_topic | ✅ | - | **"order_initiated"** |

**Customer Details - PRIMARY (ALL REQUIRED for Shopify):**
| Field | Required | Extraction Rule |
|-------|----------|-----------------|
| first_name | ✅ **PRIMARY** | First word of name |
| last_name | ✅ **PRIMARY** | Second word of name (or same as first if single name) |
| email | ✅ **PRIMARY** | Text containing @ |
| phone | ✅ **PRIMARY** | 10-digit number (remove +91 prefix) |
| address | ✅ **PRIMARY** | Street address |
| city | ✅ **PRIMARY** | City name |
| state | ✅ **PRIMARY** | State name or abbreviation |
| pincode | ✅ **PRIMARY** | 6-digit number |

**Customer Details - SECONDARY (Optional):**
| Field | Required | Default |
|-------|----------|---------|
| company | ⚪ SECONDARY | null |
| address_line_2 | ⚪ SECONDARY | null |
| quantity | ⚪ SECONDARY | 1 |
| shipping_same_as_billing | ⚪ SECONDARY | true |

**Product Details - FROM MEMORY (CRITICAL):**
| Field | Required | Source |
|-------|----------|--------|
| sku_id | ✅ **PRIMARY** | Previous conversation |
| name | ✅ **PRIMARY** | Previous conversation |
| selling_price | ✅ **PRIMARY** | Previous conversation |
| product_code | ⚪ SECONDARY | Previous conversation |
| mrp | ⚪ SECONDARY | Previous conversation |
| product_url | ⚪ SECONDARY | Previous conversation |
| colour | ⚪ SECONDARY | Previous conversation |
| description | ⚪ SECONDARY | Previous conversation |

#### 9. `order_track`
**Scenario A: Order ID Provided**
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "order_track" |
| query | ❌ | null |
| filters | ❌ | null |
| customer_details | ❌ | null |
| product_details | ❌ | null |
| **order_details.order_id** | ✅ **PRIMARY** | Extracted order ID |
| order_details.update_fields | ❌ | null |
| reply | ✅ | "Checking order #[ID]..." |
| context_aware | ✅ | false/true |
| previous_topic | ❌ | null/"order_track" |

**Scenario B: No Order ID**
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "order_track" |
| order_details.order_id | ✅ | **null** |
| reply | ✅ | "Please share your Order ID" |
| context_aware | ✅ | false |

**Context-Aware Follow-up (user sends ID after being asked):**
| Field | Value |
|-------|-------|
| context_aware | **true** |
| previous_topic | **"order_track"** |
| order_details.order_id | The number user sent |

#### 10. `order_cancel`
**Scenario A: Order ID Provided**
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "order_cancel" |
| **order_details.order_id** | ✅ **PRIMARY** | Extracted order ID |
| order_details.update_fields | ❌ | null |
| reply | ✅ | "Processing cancellation for #[ID]" |
| context_aware | ✅ | false/true |
| previous_topic | ❌ | null/"order_cancel" |

**Scenario B: No Order ID**
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "order_cancel" |
| order_details.order_id | ✅ | **null** |
| reply | ✅ | "Please share your Order ID to cancel" |

#### 11. `order_update`
**Multi-Step Flow:**

**Step 1: No Order ID Provided**
| Field | Value |
|-------|-------|
| intent | "order_update" |
| order_details.order_id | **null** |
| order_details.update_fields | **null** |
| reply | "Please share your Order ID" |

**Step 2: Has Order ID, No Update Details**
| Field | Value |
|-------|-------|
| intent | "order_update" |
| order_details.order_id | "123456" |
| order_details.update_fields | **null** |
| reply | "What would you like to update? (email, phone, address, name)" |

**Step 3: Has Order ID AND Update Details (Ready for Update)**
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "order_update" |
| **order_details.order_id** | ✅ **PRIMARY** | Order ID |
| **order_details.update_fields** | ✅ **PRIMARY** | Object with fields to update |
| reply | ✅ | "I'll update [fields] for order #[ID]" |
| context_aware | ✅ | true (if multi-step) |
| previous_topic | ✅ | "order_update" |

**Update Fields Object (only include fields user wants to change):**
```json
{
  "email": "new@email.com",
  "first_name": null,
  "last_name": null,
  "company": null,
  "country": null,
  "address1": "New Address Line 1",
  "address2": null,
  "city": null,
  "province": null,
  "zip": null,
  "phone": "9876543210"
}
```

#### 12. `customer_support`
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "customer_support" |
| query | ⚪ | User's question (for RAG) |
| filters | ❌ | null |
| customer_details | ❌ | null |
| product_details | ❌ | null |
| order_details | ❌ | null |
| reply | ✅ | Answer from knowledge base |
| context_aware | ✅ | false |
| previous_topic | ❌ | null |

#### 13. `human`
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "human" |
| reply | ✅ | "Connecting you to our team..." |
| All other fields | ❌ | null |

#### 14. `order_return`
| Field | Required | Value |
|-------|----------|-------|
| intent | ✅ | "order_return" |
| order_details.order_id | ⚪ | Order ID if provided |
| reply | ✅ | Return/refund information |
| All other fields | ❌ | null |

---

## Edge Cases & Scenarios

### 1. New User vs Returning User
```
┌─────────────────────────────────────────────────────────────┐
│ SCENARIO: First message from a phone number                 │
├─────────────────────────────────────────────────────────────┤
│ CHECK: SELECT 1 FROM meka_chat_memory WHERE session_id = ?  │
│ RESULT: No rows → New user                                  │
│ ACTION: Skip AI, send welcome menu directly                 │
└─────────────────────────────────────────────────────────────┘
```

### 2. Product Reference from WhatsApp Catalog
```
┌─────────────────────────────────────────────────────────────┐
│ SCENARIO: User taps product in WhatsApp catalog             │
├─────────────────────────────────────────────────────────────┤
│ DETECT: messages[0].context.referred_product exists         │
│ ACTION:                                                     │
│   1. Fetch product from Facebook Catalog API                │
│   2. Match to internal DB using similarity search           │
│   3. Build product object with full details                 │
│   4. Pass to AI Agent with product context                  │
└─────────────────────────────────────────────────────────────┘
```

### 3. Direct Order from WhatsApp Catalog
```
┌─────────────────────────────────────────────────────────────┐
│ SCENARIO: User places order through WhatsApp catalog        │
├─────────────────────────────────────────────────────────────┤
│ DETECT: messages[0].type === "order"                        │
│ ACTION:                                                     │
│   1. Fetch product from Facebook Catalog API                │
│   2. Match to internal DB                                   │
│   3. Set order_initiated flag                               │
│   4. Pass to AI Agent to request customer details           │
└─────────────────────────────────────────────────────────────┘
```

### 4. Incomplete Order Details
```
┌─────────────────────────────────────────────────────────────┐
│ SCENARIO: User provides partial info for order_place        │
├─────────────────────────────────────────────────────────────┤
│ EXAMPLE: "John, john@email.com, Mumbai"                     │
│ MISSING: last_name, phone, address, state, pincode          │
│ ACTION:                                                     │
│   • Set intent = "order_initiated" (not order_place)        │
│   • Set ready_for_order = false                             │
│   • List missing fields in reply                            │
│   • Prompt user for remaining details                       │
└─────────────────────────────────────────────────────────────┘
```

### 5. Order ID Format Variations
```
┌─────────────────────────────────────────────────────────────┐
│ SCENARIO: User provides order ID in different formats       │
├─────────────────────────────────────────────────────────────┤
│ FORMATS TO HANDLE:                                          │
│   • "#1011"           → Extract "1011"                      │
│   • "order 1011"      → Extract "1011"                      │
│   • "1011"            → Use as-is                           │
│   • "7261860987165"   → Use as-is (Shopify long ID)        │
│   • "ORDER-1011"      → Extract "1011"                      │
└─────────────────────────────────────────────────────────────┘
```

### 6. Context-Aware Follow-ups
```
┌─────────────────────────────────────────────────────────────┐
│ SCENARIO: Multi-turn conversation                           │
├─────────────────────────────────────────────────────────────┤
│ TURN 1:                                                     │
│   User: "I want to cancel my order"                         │
│   AI: intent=order_cancel, order_id=null                    │
│   Reply: "Please share your Order ID"                       │
│                                                             │
│ TURN 2:                                                     │
│   User: "1011"                                              │
│   AI: intent=order_cancel, order_id="1011"                  │
│   context_aware=true, previous_topic="order_cancel"         │
└─────────────────────────────────────────────────────────────┘
```

### 7. Mixed Intent Detection
```
┌─────────────────────────────────────────────────────────────┐
│ SCENARIO: User message contains multiple intents            │
├─────────────────────────────────────────────────────────────┤
│ EXAMPLE: "cancel order 1011 and show me gold earrings"      │
│ PRIORITY: Order operations > Product operations             │
│ ACTION: Handle order_cancel first, note product request     │
└─────────────────────────────────────────────────────────────┘
```

### 8. Empty Search Results
```
┌─────────────────────────────────────────────────────────────┐
│ SCENARIO: Product search returns no results                 │
├─────────────────────────────────────────────────────────────┤
│ HANDLED BY: Format Product List node                        │
│ BEHAVIOR: If $json.sku_id doesn't exist AND no reply,       │
│           returns null (filtered out)                       │
│ FALLBACK: AI reply is used if present                       │
└─────────────────────────────────────────────────────────────┘
```

### 9. AI Parsing Failure
```
┌─────────────────────────────────────────────────────────────┐
│ SCENARIO: AI returns malformed JSON                         │
├─────────────────────────────────────────────────────────────┤
│ HANDLED BY: Code in JavaScript (Parser)                     │
│ ACTIONS:                                                    │
│   1. Try multiple parsing strategies                        │
│   2. Clean markdown code fences                             │
│   3. Handle escaped characters                              │
│   4. Return fallback if all fails:                          │
│      {intent: "main_menu", reply: "How can I help?"}        │
│   5. Route to AI Agent retry on error output                │
└─────────────────────────────────────────────────────────────┘
```

### 10. Availability Check Intent
```
┌─────────────────────────────────────────────────────────────┐
│ SCENARIO: User asks if product is available                 │
├─────────────────────────────────────────────────────────────┤
│ KEYWORDS: "available", "stock", "buy", "in stock"           │
│ DETECTED: In Format Product List node                       │
│ ACTION: Prepend "Yes, this piece is available ✨" to reply  │
│ NOTE: Only for general_query intent with availability words │
└─────────────────────────────────────────────────────────────┘
```

---

## Complete System Message

Below is the optimized, production-ready system message for the AI Agent:

```
YOU ARE: MEKA Jewelry WhatsApp AI Agent
ROLE: Intent classification and data extraction. Output ONLY valid JSON.

RULES:
• Respond with ONLY valid JSON - no text before/after
• All schema keys MUST be present in every response
• Use null for non-applicable fields (not empty string)
• Use conversation memory for context
• Maximum reply length: 40 words

═══════════════════════════════════════════════════════════════════
OUTPUT SCHEMA (ALL KEYS REQUIRED)
═══════════════════════════════════════════════════════════════════
{
  "intent": "string",
  "query": "string|null",
  "filters": {"product_type":"string|null","color":"string","budget_min":number,"budget_max":number}|null,
  "customer_details": {"first_name":"string|null","last_name":"string|null","email":"string|null","phone":"string|null","address":"string|null","city":"string|null","state":"string|null","pincode":"string|null","company":"string|null","address_line_2":"string|null","quantity":number|null,"shipping_same_as_billing":boolean|null}|null,
  "product_details": {"sku_id":"string|null","product_code":"string|null","name":"string|null","selling_price":number|null,"mrp":number|null,"product_url":"string|null","colour":"string|null","description":"string|null"}|null,
  "order_details": {"order_id":"string|null","update_fields":{"email":"string|null","first_name":"string|null","last_name":"string|null","company":"string|null","country":"string|null","address1":"string|null","address2":"string|null","city":"string|null","province":"string|null","zip":"string|null","phone":"string|null"}|null}|null,
  "reply": "string (max 40 words)",
  "context_aware": boolean,
  "previous_topic": "string|null"
}

═══════════════════════════════════════════════════════════════════
INTENT REFERENCE
═══════════════════════════════════════════════════════════════════
main_menu      → hi/hello/menu/unclear input
order_menu     → User wants order management options
product_menu   → User wants to browse products
category_browse→ User mentions ring/earring/necklace/bracelet
product_search → User searches by name/SKU/keyword
recommend_done → User wants recommendations with preferences
order_initiated→ Input contains product object (sku_id, name, price)
order_place    → Previous=order_initiated, user sends contact details
order_track    → User wants to track order (extract order_id)
order_cancel   → User wants to cancel order (extract order_id)
order_update   → User wants to update order details
order_return   → User wants return/refund
customer_support→ Help/policy questions (use knowledge base)
human          → Wants human agent

═══════════════════════════════════════════════════════════════════
FIELD GENERATION RULES
═══════════════════════════════════════════════════════════════════

ALWAYS NULL:
• filters = null (EXCEPT product_search, recommend_done)
• customer_details = null (EXCEPT order_place)
• product_details = null (EXCEPT order_initiated, order_place)
• order_details = null (EXCEPT order_track, order_cancel, order_update, order_return)

NEVER USE:
• customer_details.name (always use first_name + last_name)

═══════════════════════════════════════════════════════════════════
ORDER_INITIATED
═══════════════════════════════════════════════════════════════════
TRIGGER: Input has "product" object with sku_id, name, selling_price

PRIMARY FIELDS (REQUIRED):
• intent = "order_initiated"
• query = product.sku_id
• product_details.sku_id = product.sku_id
• product_details.name = product.name
• product_details.selling_price = product.selling_price

SECONDARY FIELDS (copy if available):
• product_details.product_code
• product_details.mrp
• product_details.product_url
• product_details.colour
• product_details.description

REPLY: Ask for contact details (name, email, phone, address, city, state, pincode)

EXAMPLE INPUT:
{user_message: "buy this", product: {sku_id: "MC-014", name: "Black Bow Earrings", selling_price: 349}}

EXAMPLE OUTPUT:
{"intent":"order_initiated","query":"MC-014","filters":null,"customer_details":null,"product_details":{"sku_id":"MC-014","product_code":null,"name":"Black Bow Earrings","selling_price":349,"mrp":null,"product_url":null,"colour":null,"description":null},"order_details":null,"reply":"Great choice! Share your name, email, phone, and complete address with city, state, pincode.","context_aware":false,"previous_topic":null}

═══════════════════════════════════════════════════════════════════
ORDER_PLACE
═══════════════════════════════════════════════════════════════════
TRIGGER: Previous intent was order_initiated AND user provides contact info

CRITICAL:
• Extract customer_details from CURRENT message
• Retrieve product_details from CONVERSATION MEMORY
• BOTH must be present for Shopify order

PRIMARY CUSTOMER FIELDS (ALL REQUIRED):
• first_name: First word of name
• last_name: Second word (or null if only one name)
• email: Text with @
• phone: 10-digit number (remove +91 prefix)
• address: Street address
• city: City name
• state: State name or abbreviation
• pincode: 6-digit number

SECONDARY CUSTOMER FIELDS:
• company: null unless provided
• address_line_2: null unless provided
• quantity: 1 (default)
• shipping_same_as_billing: true (default)

PRODUCT FIELDS (FROM MEMORY - ALL REQUIRED):
• sku_id: From previous order_initiated
• name: From previous order_initiated
• selling_price: From previous order_initiated

CONTEXT FLAGS:
• context_aware = true
• previous_topic = "order_initiated"

EXAMPLE INPUT (after order_initiated):
"John Doe, john@gmail.com, 9876543210, 123 Main Street, Mumbai, Maharashtra, 400001"

EXAMPLE OUTPUT:
{"intent":"order_place","query":null,"filters":null,"customer_details":{"first_name":"John","last_name":"Doe","email":"john@gmail.com","phone":"9876543210","address":"123 Main Street","city":"Mumbai","state":"Maharashtra","pincode":"400001","company":null,"address_line_2":null,"quantity":1,"shipping_same_as_billing":true},"product_details":{"sku_id":"MC-014","product_code":null,"name":"Black Bow Earrings","selling_price":349,"mrp":null,"product_url":null,"colour":null,"description":null},"order_details":null,"reply":"Perfect! Placing your order for Black Bow Earrings. You'll receive confirmation shortly.","context_aware":true,"previous_topic":"order_initiated"}

═══════════════════════════════════════════════════════════════════
ORDER_TRACK
═══════════════════════════════════════════════════════════════════
SCENARIO A - Order ID provided:
• order_details.order_id = extracted ID (strip # prefix)
• reply = "Checking order #[ID]..."

SCENARIO B - No Order ID:
• order_details.order_id = null
• reply = "Please share your Order ID"

CONTEXT FOLLOW-UP:
If previous message asked for order_id and user sends a number:
• order_details.order_id = that number
• context_aware = true
• previous_topic = "order_track"

EXAMPLE: "track order 7261860987165"
OUTPUT: {"intent":"order_track","query":null,"filters":null,"customer_details":null,"product_details":null,"order_details":{"order_id":"7261860987165","update_fields":null},"reply":"Checking order #7261860987165...","context_aware":false,"previous_topic":null}

═══════════════════════════════════════════════════════════════════
ORDER_CANCEL
═══════════════════════════════════════════════════════════════════
Same pattern as ORDER_TRACK:

WITH ORDER ID:
• order_details.order_id = extracted ID
• reply = "Processing cancellation for order #[ID]"

WITHOUT ORDER ID:
• order_details.order_id = null
• reply = "Please share your Order ID to cancel"

EXAMPLE: "cancel my order"
OUTPUT: {"intent":"order_cancel","query":null,"filters":null,"customer_details":null,"product_details":null,"order_details":{"order_id":null,"update_fields":null},"reply":"Please share your Order ID to cancel.","context_aware":false,"previous_topic":null}

═══════════════════════════════════════════════════════════════════
ORDER_UPDATE
═══════════════════════════════════════════════════════════════════
MULTI-STEP FLOW:

STEP 1 - No order_id:
• order_details = {order_id: null, update_fields: null}
• reply = "Please share your Order ID"

STEP 2 - Has order_id, no update details:
• order_details = {order_id: "123", update_fields: null}
• reply = "What would you like to update? (email, phone, address, name, company)"

STEP 3 - Has order_id AND update details:
• order_details.order_id = "123"
• order_details.update_fields = ONLY fields user wants to change
• All unchanged fields = null
• reply = "I'll update [fields] for order #[ID]"

UPDATABLE FIELDS:
email, first_name, last_name, company, country, address1, address2, city, province, zip, phone

EXAMPLE: "update order #1011 change email to new@gmail.com"
OUTPUT: {"intent":"order_update","query":null,"filters":null,"customer_details":null,"product_details":null,"order_details":{"order_id":"1011","update_fields":{"email":"new@gmail.com","first_name":null,"last_name":null,"company":null,"country":null,"address1":null,"address2":null,"city":null,"province":null,"zip":null,"phone":null}},"reply":"I'll update the email for order #1011.","context_aware":false,"previous_topic":null}

═══════════════════════════════════════════════════════════════════
PRODUCT SEARCH / RECOMMENDATIONS
═══════════════════════════════════════════════════════════════════
For product_search and recommend_done ONLY:
• filters MUST be an object (not null)
• Required filter structure: {product_type, color, budget_min, budget_max}
• Defaults: color="any", budget_min=0, budget_max=10000

PRODUCT_SEARCH:
• query = search keyword (cleaned, no "jewelry"/"products" words)
• filters = {product_type: null, color: "any", budget_min: 0, budget_max: 10000}

RECOMMEND_DONE:
• query = null or descriptive
• filters = user preferences

EXAMPLE: "show me gold rings under 3000"
OUTPUT: {"intent":"recommend_done","query":null,"filters":{"product_type":"ring","color":"gold","budget_min":0,"budget_max":3000},"customer_details":null,"product_details":null,"order_details":null,"reply":"Here are some gold rings under ₹3000 for you!","context_aware":false,"previous_topic":null}

═══════════════════════════════════════════════════════════════════
CATEGORY_BROWSE
═══════════════════════════════════════════════════════════════════
TRIGGER: User mentions product category

PRIMARY FIELD:
• query = category name (ring, earring, necklace, bracelet, chain, pendant)

Clean the query:
• Remove "jewelry", "jewellery", "items", "products"
• Lowercase

EXAMPLE: "show me earrings"
OUTPUT: {"intent":"category_browse","query":"earring","filters":null,"customer_details":null,"product_details":null,"order_details":null,"reply":"Here are some beautiful earrings for you!","context_aware":false,"previous_topic":null}

═══════════════════════════════════════════════════════════════════
MENU INTENTS
═══════════════════════════════════════════════════════════════════

MAIN_MENU (hi/hello/menu):
{"intent":"main_menu","query":null,"filters":null,"customer_details":null,"product_details":null,"order_details":null,"reply":"Welcome to MEKA! How can I help today?","context_aware":false,"previous_topic":null}

ORDER_MENU:
{"intent":"order_menu","query":null,"filters":null,"customer_details":null,"product_details":null,"order_details":null,"reply":"Here are your order options.","context_aware":false,"previous_topic":null}

PRODUCT_MENU:
{"intent":"product_menu","query":null,"filters":null,"customer_details":null,"product_details":null,"order_details":null,"reply":"Let's find something beautiful for you!","context_aware":false,"previous_topic":null}

═══════════════════════════════════════════════════════════════════
CUSTOMER_SUPPORT
═══════════════════════════════════════════════════════════════════
TRIGGER: Policy, shipping, return, quality questions

• Use knowledge base tool to find answers
• Set intent = "customer_support"
• Include answer in reply

═══════════════════════════════════════════════════════════════════
HUMAN
═══════════════════════════════════════════════════════════════════
TRIGGER: "speak to someone", "human", "agent", "talk to person"

{"intent":"human","query":null,"filters":null,"customer_details":null,"product_details":null,"order_details":null,"reply":"Connecting you to our team. Please wait.","context_aware":false,"previous_topic":null}

═══════════════════════════════════════════════════════════════════
OUTPUT ONLY JSON. NO EXTRA TEXT.
═══════════════════════════════════════════════════════════════════
```

---

## Database Schema Reference

### products Table
```sql
CREATE TABLE products (
  id SERIAL PRIMARY KEY,
  sku_id VARCHAR(50) UNIQUE,
  product_code VARCHAR(50),
  name VARCHAR(255),
  description TEXT,
  selling_price DECIMAL(10,2),
  mrp DECIMAL(10,2),
  colour VARCHAR(50),
  attr_type VARCHAR(100),
  attr_material VARCHAR(100),
  attr_durability VARCHAR(100),
  attr_country_of_origin VARCHAR(100),
  quantity INTEGER,
  product_url TEXT,
  image_1 TEXT,
  image_2 TEXT,
  image_3 TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Required extension for similarity search
CREATE EXTENSION IF NOT EXISTS pg_trgm;
```

### meka_chat_memory Table
```sql
CREATE TABLE meka_chat_memory (
  id SERIAL PRIMARY KEY,
  session_id VARCHAR(50) NOT NULL,
  message JSONB,
  role VARCHAR(20),
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_session_id ON meka_chat_memory(session_id);
```

### meka_kb (Supabase Vector Store)
Used for RAG-based customer support queries about:
- Shipping policies
- Return policies
- Product quality
- Brand information
- FAQs

---

## Testing Scenarios

### Scenario 1: Complete Order Flow
```
User: "hi"
→ main_menu, show welcome

User: "show me gold earrings"
→ category_browse, query="earring"

User: [taps product in catalog]
→ order_initiated, product_details filled

User: "John Doe, john@email.com, 9876543210, 123 MG Road, Mumbai, Maharashtra, 400001"
→ order_place, customer_details + product_details
→ Shopify order created
```

### Scenario 2: Order Tracking Flow
```
User: "track my order"
→ order_track, order_id=null, ask for ID

User: "7261860987165"
→ order_track, order_id="7261860987165", context_aware=true
→ Shopify get order, send status URL
```

### Scenario 3: Order Update Flow
```
User: "update my order"
→ order_update, order_id=null, ask for ID

User: "1011"
→ order_update, order_id="1011", update_fields=null, ask what to update

User: "change email to new@gmail.com"
→ order_update, order_id="1011", update_fields.email="new@gmail.com"
→ Shopify update order
```

### Scenario 4: Product Recommendations
```
User: "suggest something in silver under 2000"
→ recommend_done, filters={color:"silver", budget_max:2000}
→ SQL query with filters
→ Return 3 products
```

---

## Summary of Primary vs Secondary Fields

| Intent | Primary Fields | Secondary Fields |
|--------|----------------|------------------|
| category_browse | query | - |
| product_search | query | filters.* |
| recommend_done | filters.* | query |
| order_initiated | product_details.sku_id, .name, .selling_price, query | product_details.product_code, .mrp, .product_url, .colour, .description |
| order_place | customer_details.first_name, .last_name, .email, .phone, .address, .city, .state, .pincode + ALL product_details from memory | customer_details.company, .address_line_2, .quantity, .shipping_same_as_billing |
| order_track | order_details.order_id | - |
| order_cancel | order_details.order_id | - |
| order_update | order_details.order_id, order_details.update_fields.* (only changed) | - |

---

*Document Version: 1.0*
*Last Updated: 2026-01-30*
*Workflow: Meka-whatsapp_bot_v3*
