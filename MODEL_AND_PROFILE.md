# Objective 1: Data model and profile

## The model

```mermaid
erDiagram
    candy_sales }o--o| uszips : "postal_code = zip (left join)"
    candy_products ||--o{ candy_sales : "product_id"
    candy_factories ||--o{ candy_products : "factory"
    candy_targets ||--o{ candy_products : "division"
```

`candy_sales` (one row per order line) and `candy_targets` (one row per division) are the two fact tables. They never join directly; they meet through `candy_products`.

`build_model.py` builds this in `candy_model.db` (SQLite) and checks row counts, totals and foreign keys. Views to query:

| View | Contents |
|---|---|
| `sales_with_zips` | Sales joined to zip coordinates |
| `sales_model` | Sales with product, factory and zip fields |
| `actual_vs_target_2024` | 2024 sales against target by division |

## The same model in Tableau

I haven't tested these steps in Tableau. Multi-fact models need version 2024.2 or later.

1. Connect to `Candy_Sales.csv` and drag it to the canvas. Double-click it to open the physical layer, drag in `uszips.csv`, and choose a **left** join on `Postal Code = zip`. Both fields must be **strings**.
2. Close the physical layer. Relate `Candy_Products.csv` to sales on `Product ID`, then `Candy_Factories.csv` to products on `Factory`.
3. Drag `Candy_Targets.csv` to the **New Base Table** area. Relate it to `Candy_Products` on `Division`.
4. In worksheets, use `Division` from **Candy_Products**, and filter order date to 2024 when comparing with targets.

To check the result: 10,194 sales rows, $141,783.63 total sales, $45,000 total target.

## Which products does each factory make?

| Factory | Chocolate | Sugar | Other | Sales, 2021-2024 | Share | Gross margin |
|---|---|---|---|---:|---:|---:|
| Lot's O' Nuts | Nutty Crunch Surprise, Fudge Mallows, Scrumdiddlyumptious | | | $76,340 | 53.8% | 69.1% |
| Wicked Choccy's | Milk Chocolate, Triple Dazzle Caramel | | | $55,353 | 39.0% | 65.1% |
| Secret Factory | | Everlasting Gobstopper | Lickable Wallpaper, Wonka Gum | $8,588 | 6.1% | 50.6% |
| The Other Factory | | Hair Toffee | Kazookles | $1,282 | 0.9% | 11.9% |
| Sugar Shack | | Laffy Taffy, SweeTARTS, Nerds, Fun Dip | Fizzy Lifting Drinks | $221 | 0.2% | 54.9% |

Two factories make only chocolate, and they bring in 92.9% of sales. The other three split Sugar and Other.

## How do prices compare?

| Product | Division | Price | Cost | Unit margin | Margin % | Units sold |
|---|---|---:|---:|---:|---:|---:|
| Lickable Wallpaper | Other | $20.00 | $10.00 | $10.00 | 50.0% | 393 |
| Everlasting Gobstopper | Sugar | $10.00 | $2.00 | $8.00 | 80.0% | 13 |
| Hair Toffee | Sugar | $4.50 | $1.00 | $3.50 | 77.8% | 17 |
| Fizzy Lifting Drinks | Other | $3.75 | $1.50 | $2.25 | 60.0% | 21 |
| Triple Dazzle Caramel | Chocolate | $3.75 | $1.30 | $2.45 | 65.3% | 7,596 |
| Scrumdiddlyumptious | Chocolate | $3.60 | $1.10 | $2.50 | 69.4% | 7,743 |
| Fudge Mallows | Chocolate | $3.60 | $1.20 | $2.40 | 66.7% | 6,914 |
| Nutty Crunch Surprise | Chocolate | $3.49 | $1.00 | $2.49 | 71.3% | 6,755 |
| Kazookles | Other | $3.25 | $3.00 | $0.25 | 7.7% | 371 |
| Milk Chocolate | Chocolate | $3.25 | $1.14 | $2.11 | 64.9% | 8,267 |
| Laffy Taffy | Sugar | $1.99 | $0.75 | $1.24 | 62.3% | 27 |
| SweeTARTS | Sugar | $1.50 | $0.80 | $0.70 | 46.7% | 41 |
| Nerds | Sugar | $1.50 | $0.80 | $0.70 | 46.7% | 10 |
| Fun Dip | Sugar | $1.50 | $0.90 | $0.60 | 40.0% | 8 |
| Wonka Gum | Other | $1.25 | $0.60 | $0.65 | 52.0% | 478 |

- Chocolate prices sit in a narrow $3.25 to $3.75 band. Sugar runs from $1.50 to $10 and Other from $1.25 to $20.
- Kazookles costs $3.00 to make and sells for $3.25, by far the thinnest margin.
- List prices and costs match every sales row, so there was no discounting or price change.

## 2024 sales against target

| Division | Sales | Target | % of target |
|---|---:|---:|---:|
| Chocolate | $43,379.96 | $27,000 | 160.7% |
| Other | $3,470.75 | $3,000 | 115.7% |
| Sugar | $117.40 | $15,000 | 0.8% |

## Data issues to know about

| Issue | Handling |
|---|---|
| **Ship dates are unusable as true dates.** Orders run 2021 to 2024 but ship dates run 2026 to 2030, a lag of 2,000 to 2,011 days on every row. Subtracting 2,000 days gives a plausible 0 to 11 days, but that offset is a guess. | Left unchanged |
| **200 Canadian rows ($2,953.29) have no match in uszips.** Every US row matches. | Left join keeps them, with blank coordinates |
| **Fizzy Lifting Drinks is Sugar in sales but Other in products** (6 rows, $78.75). | The products table's division is used |
| **313 rows repeat another row in everything but Row ID** ($3,499.51, 2.5% of sales). They may be real repeat lines or duplicates. | Kept |
| **449 rows have zips starting with 0.** Reading zips as numbers can break these matches. | Zips stored as text |
