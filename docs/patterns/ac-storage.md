# Compare two storage offers at one AC meter

The [library](ac-storage/library/offer.sysml) describes one storage block. The [two usages](ac-storage/designs/offers.sysml) supply invented inputs that exercise the interface. These figures have no supplier or market basis.

Keep the definition independent of the equipment you buy. Import its package, type each part by `'AC Storage Offer'` and bind its inputs with `attribute :>>`. Add another usage to compare a third block. Quantity, dispatch order, reserves, replacements and prices for a mix belong to the study.

## Try the example

Read the example from the installed toolkit and copy it into a new scratch directory. The project initializer leaves it out of the project's model tree.

```sh
sample=$(uv run python -c 'from agentic_mbse.cli import get_docs_dir; print(get_docs_dir() / "patterns/ac-storage")')
trial=$(mktemp -d)
cp -R "$sample" "$trial/models"
uv run --env-file .env agentic-mbse validate "$trial/models" --complete
```

Use the license settings for your own environment. For a real design, copy the definition once, then replace the sample purchases and document the source, measurement boundary and date of each one.

## Check the results

| Derived value | short_store | long_store |
|---|---:|---:|
| Time to charge from empty, hours, ignoring idle loss | 2.5 | 10 |
| Fraction retained each hour | 1 | 0.96 raised to 1/24 |
| Inventory where power begins to fall, MWh | 0 | 3 |
| Price basis year (`priced_year`) | 2025 | 2025 |
| Capital, 2025 USD | 1,200,000 | Unknown |
| Fixed operation and maintenance, 2025 USD per year | 0 | 15,000 |

The short store delivers 8 MWh. Charging at 4 MW with 80% round trip efficiency adds 3.2 deliverable MWh in one hour. The full charge takes 2.5 hours even though the rated discharge lasts only two. Both power ratings refer to the same AC connection. Counting the active loss again on discharge would understate output.

## Check the inputs before dispatch

The example defines scalar terms. A consumer has to check their domains before evaluation and enforce operating limits during dispatch.

* Require finite, positive input MW, output MW and deliverable MWh. Represent no storage with no block. A zero input rating makes the charging time undefined.
* Require round trip efficiency and daily retention in (0, 1]. Apply the hourly retention to opening inventory separately from active losses. Use a dimensionless taper fraction from 0 through 1. A zero threshold disables taper. For a linear taper below a positive threshold, multiply rated output by the ratio of remaining inventory to the threshold. Limit actual delivery to the available energy.
* Convert rates to a common USD year before comparing offers. Multiply the installed rate by deliverable kWh. Multiply annual maintenance by rated output kW. Using charging power here would give the long store a maintenance cost of $25,000.
* Each price has its own integer flag. For a known price set the flag to 1 and supply a nonnegative rate. For an absent price set both fields to 0. The model emits −1 for that cost. Treat it as unknown before summing costs. A known zero has flag 1. Keep the other price when one is missing.

The native checks evaluate all six derived attributes in each part’s own scope. Doubling only the short store’s energy should double its charge time and capital cost while leaving the other offer unchanged.
