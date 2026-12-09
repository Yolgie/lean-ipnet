# RFC errata

Run the normal corpus hydration command before going offline. It fetches the RFC Editor's errata feed and creates a checksummed text file in `text/` for every RFC in this index. Each file contains the original passage, the proposed correction, and registry notes where supplied. For example, [RFC 4632 errata](text/rfc4632.txt) includes Erratum 2955 with its corrected prefix.

[status.json](status.json) records the dated registry metadata. `checked_rfcs` includes every RFC checked, including documents with zero reports. The errata reading copies use those recorded statuses and include all 76 indexed reports, with a clear message for RFCs without reports. The four registry statuses are **Verified**, **Held for Document Update**, **Rejected**, and **Reported**. Held and reported entries retain their distinct review status. The RFC files retain the official plain text byte for byte.

The feed can grow over time. Hydration uses the known record IDs and verifies the local reading copy against [text-files.json](text-files.json). New entries outside the dated index are ignored. A changed correction or note for an indexed report triggers a checksum failure and calls for a corpus update. The fetched report text stays in ignored workspace files. [Official feed](https://www.rfc-editor.org/api/v1/errata.json)

```sh
rg -n -A 24 '^Erratum 2955 ' references/standards/errata/text/rfc4632.txt
```

| ID | Status at retrieval | Reading impact |
| --- | --- | --- |
| RFC 4632 [1577](text/rfc4632.txt) | Held | §3.1 clarification about prefix display. Compare independently with ipnet construction and truncation. |
| RFC 4632 [2955](text/rfc4632.txt) | Verified | §6.1 example has an incorrect address block. The corrected example uses `10.24.12.0/22`. |
| RFC 4632 [3485](text/rfc4632.txt) | Verified | §2 correction to the historical classful Class A discussion. |
| RFC 4632 [4194](text/rfc4632.txt) | Verified | §5.3 prefix filter example contains an extra octet. |
| RFC 1878 [3147](text/rfc1878.txt) | Held | The report challenges consistency in table 1-1 around the all-zero and all-one subnets. Derive boundary cases independently and use the table as a cross-check. |
| RFC 1812 [8894](text/rfc1812.txt) | Verified | Editorial correction in §5.2.2. ICMP-related §4.3 records appear in the full index. |
| RFC 4291 [6596](text/rfc4291.txt) and [5716](text/rfc4291.txt) | Held and Reported | Deferred questions about compressed syntax and link-local text. |
| RFC 5952 [6272](text/rfc5952.txt) and [8554](text/rfc5952.txt) | Held | Deferred :: presentation and the relationship between text recommendations and zone identifiers. |
| RFC 4007 [8553](text/rfc4007.txt) | Held | Deferred syntax ambiguity for zone identifiers. Also see RFC 9844 for UI guidance. |

The official feed contained no entries for RFC 3021, RFC 950, RFC 2644 or RFC 5737 at retrieval. RFC 791 entries cover the base IP protocol. Hydration fetches the original text directly from the RFC Editor. The local index keeps rejected records for traceability. The table contains original factual summaries. The linked local text files carry the registry wording and notes.
