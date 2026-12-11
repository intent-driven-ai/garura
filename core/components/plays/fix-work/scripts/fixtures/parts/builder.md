# The fix: a repeated discount code counts once

Feature: Apply a discount code (ft-apply-discount).

Cause: in src/discount.py, apply_code adds the code to the order's list of codes without looking for
it there first, and the total takes off one discount for every entry of that list.

What the fix changes: apply_code leaves the order as it is when the order already holds the code,
so the total takes each code off once.

Files to change: src/discount.py
