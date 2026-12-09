# RFC errata

[status.json](status.json) is a dated factual projection of the RFC Editor's official errata feed. It includes all records in that feed for the documents in `checked_rfcs`. Absence of a record is an observation at the retrieval date. The RFC snapshots remain byte-for-byte copies of their official plain text. The four registry statuses are **Verified**, **Held for Document Update**, **Rejected**, and **Reported**. Held and reported entries have a different review status from verified entries. [Official feed](https://www.rfc-editor.org/api/v1/errata.json)

| ID | Status at retrieval | Reading impact |
| --- | --- | --- |
| RFC 4632 [1577](https://www.rfc-editor.org/errata/eid1577) | Held | §3.1 clarification about prefix display. Compare independently with ipnet construction and truncation. |
| RFC 4632 [2955](https://www.rfc-editor.org/errata/eid2955) | Verified | §6.1 example has an incorrect address block. The corrected example uses `10.24.12.0/22`. |
| RFC 4632 [3485](https://www.rfc-editor.org/errata/eid3485) | Verified | §2 correction to the historical classful Class A discussion. |
| RFC 4632 [4194](https://www.rfc-editor.org/errata/eid4194) | Verified | §5.3 prefix filter example contains an extra octet. |
| RFC 1878 [3147](https://www.rfc-editor.org/errata/eid3147) | Held | The report challenges consistency in table 1-1 around the all-zero and all-one subnets. Derive boundary cases independently and use the table as a cross-check. |
| RFC 1812 [8894](https://www.rfc-editor.org/errata/eid8894) | Verified | Editorial correction in §5.2.2. ICMP-related §4.3 records appear in the full index. |
| RFC 4291 [6596](https://www.rfc-editor.org/errata/eid6596) and [5716](https://www.rfc-editor.org/errata/eid5716) | Held and Reported | Deferred questions about compressed syntax and link-local text. |
| RFC 5952 [6272](https://www.rfc-editor.org/errata/eid6272) and [8554](https://www.rfc-editor.org/errata/eid8554) | Held | Deferred :: presentation and the relationship between text recommendations and zone identifiers. |
| RFC 4007 [8553](https://www.rfc-editor.org/errata/eid8553) | Held | Deferred syntax ambiguity for zone identifiers. Also see RFC 9844 for UI guidance. |

The official feed contained no entries for RFC 3021, RFC 950, RFC 2644 or RFC 5737 at retrieval. RFC 791 entries cover the base IP protocol. Hydration fetches the original text directly from the RFC Editor. The local index keeps rejected records for traceability. The table contains original factual summaries and leaves the submitted text and verifier notes at the official links.
