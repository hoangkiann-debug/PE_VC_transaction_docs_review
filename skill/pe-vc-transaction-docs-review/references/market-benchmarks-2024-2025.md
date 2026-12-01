# Market Benchmarks 2024-2025

The filename matches the two principal annual datasets used for this benchmark.
Verification date: 2026-12-01. All user-facing percentages are rounded to whole-number approximations; independently verify historical figures before high-stakes reliance or updates.

Use this as negotiation context, not legal authority. User-facing outputs must refer to the source only as "historical statistics for comparable VC/PE projects" or similar. Do not name the underlying report source.

Default rule: use the latest annual dataset (2025) as the primary anchor, retaining 2024/2025 two-year averages for the transaction-structure baseline (and where comparable two-year clause figures are expressly stated). Note sample scope and conditional denominators: the dataset reflects closed counsel-advised institutional VC/PE financings with a high share of early-stage rounds (about 41%-about 44%), and sub-clause percentages (such as obligor splits, founder caps, or veto thresholds) are conditional on deals that include the parent clause rather than percentages of all deals.

## Data Completeness Gate

The structured companion contains exactly 23 unique benchmark topics. It is a
complete JSON object, not a clipped preview: every topic must have a non-empty
`id`, `aliases`, `benchmark`, and `review_use`. Before release or delivery,
`scripts/validate_skill_consistency.py` parses the entire file, rejects missing
or duplicate topics, and confirms all 23 expected IDs. A visible preview being
shortened by a platform must not be treated as source-data truncation.

## Structure Baseline

| Metric | 2024 | 2025 | Benchmark |
|---|---:|---:|---:|
| RMB/onshore structure | about 74% | about 67% | about 70% |
| Offshore/USD structure | about 26% | about 33% | about 30% |
| RMB currency | about 68% | about 65% | about 66% |
| USD currency | about 30% | about 34% | about 32% |
| Offshore VIE | about 33% | about 41% | about 37% |
| Offshore direct holding/non-VIE | about 67% | about 59% | about 63% |
| Onshore pure domestic structure | about 65% | about 73% | about 69% |
| Onshore foreign-invested structure | about 35% | about 27% | about 31% |
| Early stage rounds (seed/angel/Pre-A) | about 44% | about 41% | about 42% |

2025-only structure notes:

- In onshore structures, about 87% of financing subjects were limited liability companies and about 10% were joint stock companies.
- In about 25% of 2025 projects, the current-round investors held less than 5% post-closing.
- Nearly 40% of all 2025 projects involved state-owned or government-backed investors; in onshore projects, the proportion exceeded about 50%.
- about 12% of 2025 projects involved listed-company investors or their SPVs; among them, Hong Kong-listed companies were about 46% and PRC A-share listed companies were about 38%.
- 2025 project operating locations remained concentrated in Beijing/Shanghai/Shenzhen, but Suzhou and Hangzhou continued rising.

## Clause Benchmarks

| Clause | Benchmark | Review use |
|---|---|---|
| Preemptive right | 2025: overall about 93%, RMB about 94%, offshore about 92%; absolute-ratio allocation about 73%; over-allotment about 56%. 2024/2025 average: overall about 93%, absolute allocation about 74%, over-allotment about 57%. | Missing preemptive rights are still unusual. Company side may accept absolute-ratio allocation and narrow over-allotment; investor side should preserve pro rata protection and over-allotment. |
| ROFR | 2025: overall about 89%, RMB about 91%, offshore about 85%; ordinary-share transfer/investor ROFR about 90%; any-shareholder transfer ROFR about 10%; relative-ratio allocation about 81%; over-purchase about 54%. | Founder/common share transfer restrictions remain market-standard but 2025 frequency declined. Company side should add permitted transfers and competitor/investor-transfer carve-outs. |
| Co-sale | 2025: overall about 88%, RMB about 90%, offshore about 85%; change-of-control special co-sale about 22%. | Check sequencing with ROFR and formulas. Company/founder side should resist overbroad co-sale on small permitted transfers; investor side may still ask for change-of-control full tag. |
| Redemption right | 2025: overall about 80%, RMB about 87%, offshore about 66%, a nine-year low; material breach trigger about 94%; cure period for material breach about 60%; QIPO trigger about 83%; cross-trigger about 34%. | Redemption remains a key exit clause, especially in RMB deals, but should not be described as near-universal. RMB deals need enforceability, capital-reduction, share-transfer, and founder-liability analysis. |
| Redemption obligors | 2025 (among deals with redemption): company-only obligor about 17% overall (RMB about 10%, offshore about 34%); unconditional company + founder joint/several about 52% in RMB and about 26% in offshore; conditional company + founder joint/several about 17% in RMB and about 6% in offshore; company first then founders second-ranking about 17% in RMB and about 28% in offshore. Among deals imposing founder redemption obligations, founder liability was capped by equity/equity value in about 80% of RMB deals (about 20% uncapped) and about 87% of offshore deals (about 13% uncapped). | Investor side should seek founder support (with Cap Fall-Away on non-cooperation) where company redemption is uncertain. Founder side has strong market support for second-ranking or trigger-limited liability plus net-after-tax equity/equity-value caps. |
| Redemption price | 2025: investment amount plus simple/compound interest about 87%; fixed-multiple-only average about 100%; simple interest avg about 8%; compound interest avg about 8%. | Prices materially above these figures need negotiation and enforceability comments. Align redemption price with liquidation preference and avoid double high-return economics. |
| Anti-dilution | 2025: overall about 86%, RMB about 86%, offshore about 86%; weighted-average formula about 79% overall, RMB about 74%, offshore about 89%; full ratchet about 21%. | Full ratchet is a strong investor position. Company side should request broad-based weighted average and carve-outs; RMB implementation must specify nominal issuance, founder transfer, or cash compensation. |
| Drag-along | 2025: overall about 61%, RMB about 58%, offshore about 66%; investor-only drag approval about 31%; founder/founder-director approval included about 53%; trigger by time/valuation plus shareholder approval about 42%, shareholder approval only about 23%, time plus valuation about 19%. | Offshore deals still use drag more often. Company side should request valuation/time/shareholder approval and founder consent; investor side should preserve a workable sale path. |
| Preferred dividends | 2025: no preferred dividend about 62%; if a preferred dividend exists, about 76% use priority ranking, about 20% use a dividend rate, and about 4% use both; rate bands: 5%-10% at about 79%, 10%-15% at about 16%. | Do not treat preferred dividend as required. High dividend rates need commercial-burden comments, especially if paired with redemption and liquidation return. |
| Protective provisions | 2025: overall about 83%, RMB about 82%, offshore about 87%, a nine-year low; investor veto appears in about 95% of protective-provision clauses; investor veto threshold about 7%; founder veto about 6% overall, RMB about 3%, offshore about 11%. | Protective provisions are common but threshold use fell in 2025. Company side should control reserved-matter list and deadlock risk; investor side should protect core matters without overreaching. |
| Investor board seat | 2024: investor director right about 72%. 2025: report states a clear decline but does not give an extractable exact overall adoption percentage; among deals granting investor board seats, threshold use was about 43%, with RMB about 56% and offshore about 25%; over 90% of entitled investors appointed directors at closing; director indemnity agreements appeared in about 26%. | Do not assume every investor receives a seat. Thresholds are important, especially in multi-investor RMB deals. Check director indemnity, D&O insurance, observer rights, and Articles/SHA consistency. |
| ESOP | 2025: adopted plan about 31%, reserved/planned plan about 53%, no plan/reserve about 16%; RMB adopted/reserved about 85%, offshore adopted/reserved about 83%; RMB plans used options about 50% and restricted equity about 48%; offshore plans used options about 88%; about 98% of RMB plans used holding platforms and all such platforms were limited partnerships. | Check pool size, pre/post-money treatment, approvals, leaver rules, grant form, holding-platform mechanics, and PRC tax/registration issues. RMB companies increasingly use restricted equity. |
| Liquidation preference | 2025: overall about 89%, RMB about 87%, offshore about 92%; participating about 81%, capped participating about 3%; RMB participating about 89%, offshore participating about 65%; preference amount formula: investment plus interest about 55%, multiple-only about 24%, higher-of formula about 19%; multiple avg about 105%, simple interest avg about 8%, compound interest avg about 8%. | Participating preference is common but 2025 shows lower investor-friendly intensity, especially offshore. Company side may request non-participating or capped participating; investor side should align waterfall with Articles. |
| Founder transfer restrictions | 2025: transfer restriction about 89%, RMB about 93%, offshore about 80%; about 99% prohibit founder transfer during the specified period without investor consent; exceptions: limited percentage transfer about 24% (avg about 4%), internal/family/trust transfer about 49%, both exceptions about 3%, no exception about 25%. | Investor side should protect founder stability. Founder side should request permitted transfers, estate/planning carve-outs, and reasonable percentage caps. |
| Founder restricted equity | 2025: restricted founder equity about 47%; about 53% of restricted-equity cases appeared in seed/angel/Pre-A rounds and about 23% in A rounds; vesting/release period 3-5 years in about 91%. | Check good/bad leaver definitions, vested/unvested equity, purchase price, buyer, trigger events, and registration path. |
| Founder secondary sale | 2025: about 11% of projects involved founder secondary sale, mostly in RMB structures; tax allocation in those deals: seller about 67%, buyer/seller shared about 8%, company about 13%, unclear about 13%; for onshore LLC founder secondary sales, 100% of transferred registered capital was fully paid. | Not mainstream but common enough to review. Check disclosure, tax allocation, old-share price, primary/secondary split, control implications, and unpaid capital transfer liability. |
| Information and inspection rights | 2025: information rights still around the long-term c.90% market level; information-right thresholds: offshore about 28%, RMB about 5%, average threshold about 5%. Inspection right about 67%; inspection thresholds: offshore about 37%, RMB about 10%, average threshold about 4%. | Investor side should review reporting package and frequency. Company side should add confidentiality, thresholds, information firewall for strategic investors, and non-disruption limits. |
| R&W survival | 2025: about 95% did not set express survival periods; RMB no-survival about 96%, offshore no-survival about 92%; where a survival period was set, about 64% were 1-3 years. | Survival limits are company-friendly. Investor side should resist broad limitation, or accept only for non-fundamental warranties with fraud/fundamental carve-outs. |
| Indemnity | 2025: express indemnity about 78%; indemnity cap about 18%; basket/deductible about 18%; neither cap nor basket about 64%; company + founders joint/several arrangements about 97%; founder personal cap by equity/equity value about 73%, RMB about 66%, offshore about 88%. | Founder side should seek caps and carve-outs; investor side should protect fraud/fundamental warranties and collection path. Distinguish general company breaches from founder-caused breaches. |
| Investor transfer restrictions | 2025: about 59% restrict investor transfers, RMB about 61%, offshore about 55%; absolute prohibition on transfer to company competitors rose to about 25% in affected deals; investor investment/cooperation restrictions appeared in about 5%. | Company side should review competitor and strategic-investor risks carefully. Financial investors need liquidity and affiliate/fund transfer carve-outs; strategic investors may need information firewalls. |
| MFN | 2025: existing/same-round MFN about 26%; future-financing MFN about 17%, both materially down from 2024. | Separate same-round/side-letter MFN from future-financing MFN. Future MFN should usually exclude senior economic rights from later rounds and can be tied to valuation/down-round triggers. |
| Registered capital contribution | 2025 onshore LLCs: founders fully paid registered capital pre-closing in about 38%; not fully paid in about 62%, of which about 99% were not yet due. For unpaid founders, more than half of deals required payment within the Company Law transition/statutory period, about 15% required a shorter period, about 25% were silent, and most documents/articles did not expressly address shareholder forfeiture. | RMB reviews must check subscription status, contribution deadlines, acceleration, transfer liability for unpaid capital, forfeiture mechanism, articles consistency, and closing/post-closing covenants. |
| Governing law and dispute resolution | 2025: RMB deal documents used PRC law in about 99%; offshore deal documents used Hong Kong law in over 70% and Delaware law in about 17%; arbitration was selected in about 94%. | For PRC disputes, review arbitration body, seat, interim measures/preservation, service, consolidation, and enforceability. 涉及中国法律相关事项，请咨询执业中国律师；涉及非中国法管辖事项，请咨询相应法域的执业律师。 |

## Clause Weighting

High-priority clauses for most reviews:

- Redemption, liquidation preference, anti-dilution, protective provisions, board seat, founder restrictions, ROFR/co-sale, preemptive right, registered capital contribution, information/inspection, indemnity, governing law/dispute resolution.

Medium-priority clauses:

- Preferred dividends, ESOP pool mechanics, investor transfer restrictions, MFN, founder secondary sales, valuation adjustment, strategic cooperation restrictions.

Always adjust priority by client side, round, structure, investor type, and whether the clause was newly changed.
