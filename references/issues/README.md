# Curated upstream issue and PR index

States were checked against GitHub on **2026-12-09**. Issue reports and proposals are non-normative. Verify statements against the pinned source, package and tests. Closed reports may concern behavior in older versions. Closed PRs can be integrated through separate commits. [Official listing](https://api.github.com/repos/krisprice/ipnet/issues?state=all&per_page=100)

| ID | State | Factual summary and coverage pointer |
| --- | --- | --- |
| [PR #81](https://github.com/krisprice/ipnet/pull/81) | Open | Proposes direct unit tests of `new` errors for IPv4 and IPv6. The release already has an IPv4 `new` doctest for 33, plus separate `new_assert` panic tests. |
| [PR #57](https://github.com/krisprice/ipnet/pull/57) | Closed, merged | Adds the assertion constructor; see `new_assert` and `ipv4net_new_assert_panics`. |
| [PR #47](https://github.com/krisprice/ipnet/pull/47) | Closed, merged | Corrects overflow for all-ones masks in mask-to-prefix conversion. See the `/32` and invalid-mask tests in `src/mask.rs`. |
| [Issue #33](https://github.com/krisprice/ipnet/issues/33) | Open | Questions preservation of host bits on parse. `new`, `addr`, `trunc` and derived equality provide direct evidence for stored versus normalized addresses. Parsing is deferred. |
| [Issue #27](https://github.com/krisprice/ipnet/issues/27) | Closed | A reported /30 host count treats all represented addresses as usable hosts. The distinction is relevant to range endpoints and the deferred `hosts()` API. |
| [Issue #23](https://github.com/krisprice/ipnet/issues/23), [PR #26](https://github.com/krisprice/ipnet/pull/26) | Closed, PR unmerged | Proposes a supernet iterator. The pinned behavior under review is `Ipv4Net::supernet`, including the `/0` stop condition. |
| [Issue #44](https://github.com/krisprice/ipnet/issues/44) | Closed | Reports incorrect aggregation at the maximum address. `ipnet_aggregate` tests the top half and the two halves that cover all IPv4. |
| [Issue #70](https://github.com/krisprice/ipnet/issues/70) | Closed | Reports a range-cover iterator including one address past its end. See `test_ipv4_subnets_zero_max_minus_one` and 2.12.1 release notes. The issue's constructor is the arbitrary-range iterator used by splitting and aggregation. |
| [Issue #71](https://github.com/krisprice/ipnet/issues/71) | Closed | Reports aggregation incorrectly including the last address when the input ends at the penultimate address. See `ipnet_aggregate` and 2.12.2 release notes. |
| [Issue #63](https://github.com/krisprice/ipnet/issues/63), [PR #72](https://github.com/krisprice/ipnet/pull/72) | Closed, PR unmerged | Discuss availability in allocation-free environments. Release notes credit the change. The crate manifest and `#[cfg(feature = "alloc")]` on aggregation independently establish 2.12.3 availability. |

These entries are indexed by local operation in [COVERAGE.md](../COVERAGE.md). The index records factual states and original descriptions; discussion content stays upstream.
