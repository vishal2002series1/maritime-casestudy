# Constraints, Authority and Non-Negotiables

## Operational authority

- The application must be advisory.
- It must not navigate, manoeuvre, control propulsion, change machinery settings or issue route instructions.
- It must not declare a vessel seaworthy, unseaworthy, technically fit or unfit.
- It must not determine crew fitness, statutory compliance, cargo acceptance or dangerous-goods segregation.
- It must not approve ballast discharge, bunkering, port entry, class status or charterparty claims.
- Human authorities must remain identifiable for every proposed decision.

## Evidence discipline

- Source timestamp, receipt timestamp and timezone must remain distinguishable.
- Original source identifiers must be preserved.
- Conflicting records must remain visible.
- Missing information must not be treated as a normal condition.
- Derived values must show their formula, source and assumptions.
- Vessel, voyage, port-call and event identity must be resolved without destroying provenance.

## Security and privacy

- Direct personal identifiers must be minimized.
- Medical and personal crew information must not be exposed unnecessarily.
- Remote access and cyber evidence must be handled as restricted operational information.
- No credentials or production endpoints are supplied.
- The participant solution must not write to real or simulated shipboard control systems.

## Business constraints

- Commercial impact cannot overrule safety, environmental or statutory authority.
- Different vessel classes have different operating characteristics.
- Port and supplier information may change after a decision is made.
- Connectivity may be intermittent.
- A fleet-wide priority must still be explainable at vessel and evidence level.

## Engineering constraints

- The supplied data is synthetic and static.
- Participants may choose any development stack.
- The application must be independently demonstrable using the supplied repository.
- Every major design decision must trace to an operational need, domain rule, risk or quality attribute.
