# ds-data-rules: debugging without seeing data

## Debugging without seeing data

Add a temporary checkpoint cell that describes the problem in aggregates, run, read the
checkpoint readout, and remove the cell once fixed. Example: the number and share of values that fail to parse, their
minimum and maximum length, how many contain a comma. Never print the failing values.
