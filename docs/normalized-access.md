# Normalized compute access restrictions

The reader selects literal actor/action/asset spans. For an access binding with an
explicit `relationship_id`, the engine now interprets those roles through the shared
normalized catalog, instead of searching the source sentence again for an unrelated
access assertion. Company applicability still belongs to the reviewed database.

An accepted event needs:

1. An active source version and valid literal facts with reported/planned, non-negated
   status. Unknown actors cannot be filled from a company profile.
2. A directly connected actor/action/object or object/passive-action/by-actor structure.
   The actor is the source-reported restricting participant, not automatically a
   verified regulator, customer, supplier or the company being affected.
3. An action in the generic restriction family. Permission, licensing applications,
   approvals, shipment stoppages and discussion of restrictions are separate events.
4. A complete source object such as fictional `access to Cedar GPUs` or `Cedar compute
   access`. The company name and compute resource must be in that same selected object.
   A product name elsewhere in the passage, commentator or another clause cannot supply it.
5. An exact reviewed access/demand edge in the company discovery path, with current
   membership, source evidence, binding/rule review clocks and demand/deployment intent.

The policy contains role syntax and resource classes, not real company names, tickers
or source headlines. Company terms come from the existing sourced access contract.
Additional products/companies require reviewed database scope rather than code branches.

The resulting mechanism is `ACCESS_RESTRICTION` on the playbook's market-access channel.
Planned events remain `FORWARD_LOOKING`; reported restrictions remain
`SOURCE_REPORTED_REQUIREMENT`. Legal status, actor identity, orders, financial magnitude
and horizon are not verified by this match. Missing playbook parameters stay UNKNOWN.
Attention is editorial relevance of a scoped event, not a legal finding or profit estimate.

Trace and writer packet preserve the source actor separately from the affected company,
the exact graph edge, source roles and catalog hash. Finalization reruns the engine
against current source/profile/policy and checks exact fact citations. No model call,
feed promotion or notification is authorized by matching.

This initial contract deliberately holds indirect `buyers told to ...` constructions,
cross-sentence references, bare resource mentions and alternative product formulations.
Such holds may reduce coverage versus a broad sentence matcher; review decision changes
on the same benchmark before promotion. Profiles without the exact edge opt-in retain
their legacy path. The production text-only path is unchanged.

Synthetic renamed-company, active/passive, ambiguous-role, alternate-resource,
source-revision, phase and graph-lifecycle tests establish these constraints. They do
not establish real-market usefulness, legal truth or new benchmark coverage. Keep the
fixed exposed reference and any future unseen-source evaluation clearly separated.
