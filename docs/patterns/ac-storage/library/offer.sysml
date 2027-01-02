package ac_storage_contract {
    private import ScalarValues::*;

    part def 'AC Storage Offer' {
        doc /*
        Describe one storage block as seen at a single AC connection.
        State is deliverable energy. Nameplate rates are positive magnitudes.
        For a missing price, require a zero availability flag and zero rate.
        The corresponding cost is then -1. The study must handle it as missing.
        **Source**: Synthetic interface example
        **Reference**: docs/patterns/ac-storage.md
        **Last Updated**: 2027-01-02
        */
        attribute input_mw : Real;
        attribute output_mw : Real;
        attribute output_mwh : Real;
        attribute ac_round_trip : Real;
        attribute daily_retention : Real;
        attribute taper_below : Real;

        attribute cost_basis_year : Integer;
        attribute capital_available : Integer;
        attribute fixed_om_available : Integer;
        attribute capital_usd_kwh : Real;
        attribute fixed_om_usd_kw_year : Real;

        attribute full_charge_h : Real = output_mwh / (ac_round_trip * input_mw);
        attribute priced_year : Real = 1.0 * cost_basis_year;
        attribute hourly_retention : Real = daily_retention ^ (1.0 / 24.0);
        attribute taper_mwh : Real = output_mwh * taper_below;
        attribute capital_cost : Real =
            capital_available * (1000.0 * output_mwh * capital_usd_kwh)
            - (1.0 - capital_available);
        attribute fixed_om_cost : Real =
            fixed_om_available * (1000.0 * output_mw * fixed_om_usd_kw_year)
            - (1.0 - fixed_om_available);
    }
}
