# Changelog

## 1.2.1

- Keep measurement statistics for the projected excess mileage fee while removing the incompatible monetary device class. The currency, entity IDs and fee calculation remain unchanged.

## 1.2.0

- Separate contracted total distance and configurable free excess mileage allowance. Up to and including the allowance, no fee; once exceeded, charge all excess above the contracted distance.
- Show remaining fee-free distance and expose the allowance, fee-free limit, projected chargeable excess and remaining contractual distance as attributes.
- Preserve existing configurations and entity IDs: old entries default to zero allowance. Users whose old distance included tolerance must split both values in the options.
- Add German and English configuration text, updated documentation, and regression tests at/below/above the threshold.

## 1.1.4

- Check the odometer on setup, retry when missing and keep vehicle names separate from sensor labels. Registry keys are unchanged.

## 1.1.3

- Bound elapsed and remaining days to the lease period. Reject non-finite distances and prices. Test localized setup, options and contract boundaries.
