# Optional storage offer example

The existing shipped patterns explain how to bind a reusable type. An engineer still needs a complete example that a second system can consume without changing the definition. Use one example under the packaged documentation. Preserve the existing installer, validation policy and model directory for every project. Keep this application out of the generic evaluator.

The example defines a single AC boundary with separate power ratings, deliverable energy, active and idle losses, a discharge knee and independent price flags. Demonstrate an entirely synthetic purchase and a second one with an unknown price. Verify native values, generated values, substitution into an existing catalog, document discovery from an installed wheel and the distinction between missing and zero costs. The model describes one block. The study decides order, quantity, rates of utilization and replacement.

## Evidence

The [example tests](../../tests/test_ac_storage_example.py) evaluate six inherited attributes on each usage. Changing only the short store’s energy doubles its charge time and capital. Removing the maintenance quote preserves its capital and leaves the second store unchanged. All six validation levels pass on the generated target. The generator builds twelve calculation modules for two usages.

[Wheel tests](../../tests/test_packaged_guidance_contract.py) exercise direct builds and builds from the source archive, compare packaged files byte for byte and initialize a new target. The installed guide points to the example and the initializer leaves the storage catalog out of the model tree. Of 117 tests, 115 passed in the isolated checkout and the two sibling citation tests passed separately with the sibling repository present. Independent review accepted the price-year documentation, missing-price tests and retained tool checks.

A downstream project read the definition from an extracted wheel. Both the native compiler and generated evaluator matched the two synthetic purchases and eleven project offers on all six derived values. The project checked asymmetric power ratings, one day of retention and the difference between unknown and zero costs. The examples establish the calculation boundary. A consumer still needs to check input domains and supply sourced data.
