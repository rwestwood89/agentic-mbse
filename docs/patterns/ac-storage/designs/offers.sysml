package ac_offers {
    private import ScalarValues::*;
    private import ac_storage_contract::*;

    part short_store : 'AC Storage Offer' {
        doc /*
        A two-hour store with an assumed zero maintenance charge.
        **Source**: Invented test inputs
        **Reference**: docs/patterns/ac-storage.md
        **Last Updated**: 2027-01-02
        */
        attribute :>> input_mw = 4.0;
        attribute :>> output_mw = 4.0;
        attribute :>> output_mwh = 8.0;
        attribute :>> ac_round_trip = 0.8;
        attribute :>> daily_retention = 1.0;
        attribute :>> taper_below = 0.0;
        attribute :>> cost_basis_year = 2025;
        attribute :>> capital_available = 1;
        attribute :>> fixed_om_available = 1;
        attribute :>> capital_usd_kwh = 150.0;
        attribute :>> fixed_om_usd_kw_year = 0.0;
    }

    part long_store : 'AC Storage Offer' {
        doc /*
        A block with unequal power ratings and no capital quote.
        **Source**: Invented test inputs
        **Reference**: docs/patterns/ac-storage.md
        **Last Updated**: 2027-01-02
        */
        attribute :>> input_mw = 5.0;
        attribute :>> output_mw = 3.0;
        attribute :>> output_mwh = 30.0;
        attribute :>> ac_round_trip = 0.6;
        attribute :>> daily_retention = 0.96;
        attribute :>> taper_below = 0.1;
        attribute :>> cost_basis_year = 2025;
        attribute :>> capital_available = 0;
        attribute :>> fixed_om_available = 1;
        attribute :>> capital_usd_kwh = 0.0;
        attribute :>> fixed_om_usd_kw_year = 5.0;
    }
}
