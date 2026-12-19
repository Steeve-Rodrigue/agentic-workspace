---
name: bill-categories
description: The suggested category taxonomy the categorizer agent uses as a starting vocabulary. Reference this when writing or tuning the categorizer's prompt, or when deciding what a "sensible default category set" looks like for a new user with no categories yet.
metadata:
  type: reference
---

# Bill categories

Categories are per-user rows (`categories` table - `name` + `slug`, unique per user), not a
fixed global enum. This taxonomy is the categorizer's *suggested* starting vocabulary, used
when a user has no categories yet or none of their existing ones fit - not a hard constraint.
Same get-or-create pattern as vendors (`bill_parser_service._get_or_create_vendor_id`): the
categorizer prefers an existing category if one genuinely matches, and only creates a new one
(from this list, or a reasonable one-off if truly nothing fits) when it doesn't.

Names are in French (matching the rest of the agents' generated/interpretive output - see
`bill_parser_service.PARSER_PROMPT`'s "common_name"/"reasoning"/"payment_method"); slugs stay
ASCII/accent-free per the normalization rule already given to the model.

| slug | name | Typical vendors/line items |
|---|---|---|
| `courses` | Courses | Supermarkets, grocery delivery - "épicerie" was considered and rejected: in French that leans toward a small corner store, not general supermarket shopping |
| `restauration` | Restauration | Restaurants, cafes, takeout, food delivery apps |
| `charges` | Charges & Factures | Electricity, water, gas, internet, phone |
| `abonnements` | Abonnements & Logiciels | SaaS, streaming, app store charges |
| `transport` | Transport | Fuel, public transit, rideshare, parking |
| `logement` | Logement | Rent, mortgage, home insurance, repairs |
| `sante` | Santé | Pharmacy, doctor visits, insurance co-pays |
| `achats` | Achats | General retail, clothing, electronics |
| `loisirs` | Loisirs | Events, hobbies, games |
| `autre` | Autre | Genuinely doesn't fit anywhere above - not a dumping ground for laziness, only for real misfits |

Kept flat (no sub-categories) and short (~10) deliberately - enough to make a real
"auto-categorized X%" portfolio number meaningful without turning taxonomy maintenance into
its own project. `autre` should be rare in practice; a categorizer that reaches for it often
is a sign the confidence/retry logic isn't working, not that the taxonomy is too small.
