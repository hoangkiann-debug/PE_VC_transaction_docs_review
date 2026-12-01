# PRC Law and Enforcement Risk Notes

Use this file for legal/enforcement issues. Legal basis is not mandatory for purely commercial comments, but is mandatory for issues under this file.

Before relying on a proposition below, apply `references/legal-authority-protocol.md`
and retrieve the current authority card with `scripts/legal_authority_lookup.py`.
Record the article/section, authority status, and verification date in the issue
log. The bullets below are issue-spotting prompts, not self-proving legal advice.

## Company Law Issues

Capital increase and preemptive rights:

- For PRC limited liability companies, statutory preemptive subscription and transfer rules may apply unless all shareholders agree otherwise.
- Check whether agreement provisions conflict with articles, shareholder resolutions, capital contribution records, or registration mechanics.

Capital reduction / redemption:

- Company redemption in RMB deals often requires capital reduction, share transfer, or other implementable route.
- Check shareholder approval, creditor notice, registration, solvency/capital maintenance, and whether performance is practically possible.
- Under Company Law Article 224(3), selective (non-pro-rata) capital reduction in a limited liability company requires agreement of **all shareholders** unless otherwise provided by law, whereas a joint stock company may implement selective reduction if expressly authorized in its articles of association.
- Under Company Law Article 214(2), capital reserve (`资本公积金`) may be used to offset company losses after discretionary and statutory reserves are exhausted; assess how capital-reserve depletion affects valuation-adjustment or capital-reduction capacity.
- If company redemption may fail, flag founder liability, second-ranking obligation, or alternative compensation path.

LLC vs Joint Stock Company (JSC) and class shares:

- Distinguish PRC limited liability companies (`有限责任公司`) from joint stock companies (`股份有限公司`):
  - Under Company Law Article 98, JSC promoters must pay in full for subscribed shares before incorporation (the five-year subscribed-capital regime does not apply), and pre-2024 JSCs face the 2027-06-30 full paid-in deadline under State Council Order No. 784 Article 2.
  - Under Company Law Articles 144-146, JSCs have an express statutory class-share regime (profit/liquidation preference, special voting rights, restricted transfer, and 2/3 class-meeting veto protection), whereas Company Law Article 236(2) requires LLC liquidation residue to be distributed in proportion to capital contributions, so LLC liquidation preference must be reinforced by inter-shareholder proceeds-redistribution / turnover covenants rather than assuming self-executing statutory waterfall priority.

Articles vs shareholders agreement and governance:

- Contractual rights may bind parties but not always work as corporate governance mechanics unless mirrored in articles/resolutions.
- Reserved matters, transfer restrictions, information rights, board rights, and liquidation mechanics should be checked against articles.
- Check Company Law Articles 68-69 and 121: companies with 300 or more employees generally require an employee representative director unless a supervisory board with employee representation is maintained; an Audit Committee (`审计委员会`) of the board may replace the supervisory board/supervisor if reflected in the articles (JSC Audit Committees require at least three directors, a majority non-executive/independent).
- Check Company Law Articles 10, 35(3), and 71: a director or manager serving as legal representative who resigns is deemed to resign simultaneously as legal representative, and the company must appoint a successor within 30 days; shareholder resolutions removing a director take effect upon adoption, but removal without justifiable cause before term expiry entitles the director to claim compensation.
- Check Company Law Article 23(2) horizontal veil-piercing (`横向法人人格否认`) where founders or controlling shareholders operate parallel sister entities, spin-offs, or shared cash/IP pools.

Information and distribution rights:

- Company Law Article 57 supplies a statutory information-right baseline for LLC
  shareholders, including specified corporate records, financial reports and, on
  stated purpose, accounting books and vouchers. Contractual rights may expand the
  process or scope but should not obscure the statutory route, refusal grounds,
  adviser assistance, subsidiary look-through, confidentiality or data safeguards.
- If the registered shareholder is a fund, do not assume its limited partners have
  a direct statutory right against the portfolio company. Check standing, GP or
  registered-holder inaction, purpose, contractual access and controlled disclosure.
- Dividend or preferred-return clauses must be checked against distributable-profit
  and reserve rules, corporate approval, payment timing, class rights and unlawful-
  distribution consequences. A contractual priority does not itself create funds
  legally available for distribution.

Contribution defects:

- Review founder and predecessor shareholder contribution obligations, acceleration, unpaid contribution transfer liability, and director/officer responsibility where relevant.
- Under the amended PRC Company Law, LLC shareholders generally must fully pay subscribed registered capital within the statutory period. Review whether the company must issue a written contribution demand, whether a grace period is specified, and whether shareholder forfeiture is available after default.
- For current-law pinpoints, check Company Law Articles 47, 51, 52 and 54 and,
  for pre-2024 companies, the State Council registered-capital transition
  regulation. Article 52's statutory grace period may not be shorter than sixty
  days; do not draft a shorter contractual process as if it were the statutory
  forfeiture process.
- If forfeited equity is not transferred or cancelled within six months under Company Law Article 52(3), the remaining shareholders must pay in the corresponding contribution pro rata; investor-side review must flag this statutory co-shareholder contribution exposure whenever founder capital remains unpaid, and also note personal compensation liability for responsible directors who fail to verify and demand contributions under Article 51(2).
- For transfers of unpaid subscribed equity, check whether the transferee assumes the unpaid contribution obligation and whether the transferor bears supplementary or joint liability depending on whether the contribution deadline has arrived and whether the transferee knew or should have known about the defect.
- Check Company Law Article 88 together with the temporal-effect interpretation
  and the Supreme People's Court reply on non-retroactivity of Article 88(1).
  Record the equity-transfer date before selecting the liability rule.
- For founder secondary sales in RMB LLCs, require proof that the transferred registered capital has been fully paid or allocate statutory contribution liability expressly.

## Civil Code / Contract Issues

- Conditions precedent and termination rights should be objective and administrable.
- Penalty/liquidated damages, default interest, indemnity, and liability caps should be reviewed for proportionality and enforceability.
- Material breach triggers need definition and cure periods where company/founder side.

## Redemption / Valuation Adjustment

Review:

- Trigger certainty.
- Obligor identity and legal capacity.
- Whether performance requires corporate action or third-party approval.
- Whether the remedy resembles debt or creates "fixed return" concerns in context.
- Whether taxes and payment mechanics are addressed.
- Whether an exercise window is stated, when it opens, how notice must be served,
  and what happens after expiry. The Supreme People's Court's 2024 Fada reference
  answer supports heightened drafting attention but is expressly nonbinding;
  do not state that six months is a statutory limitation period.
- Whether the price formula separately defines principal, contractual return,
  compounding, post-due interest/liquidated damages, tax and payment allocation.
  Check Civil Code Article 585 and Contract General Interpretation Article 65 on
  judicial reduction risk when composite redemption return plus default interest
  approaches or exceeds common judicial scrutiny benchmarks (such as 24% per annum
  or 4x LPR analogies in judicial practice) before claiming cumulative recovery is enforceable.
- Whether a transfer, resignation or founder exit purports to shift or release
  the obligation. Check assignment/assumption, obligee consent, novation, release,
  security and continuing-liability language.
- Whether a side agreement with only some investors conflicts with corporate
  authority, amendment/waiver thresholds, MFN, equal treatment or other investors' rights.
- For multiple rounds, distinguish exercise conditions, contractual payment order,
  claim maturity, enforcement and insolvency ranking. A private priority agreement
  may not control preservation, execution distribution or a fragmented litigation/
  arbitration process; draft pro rata sharing, shortfall, turnover/clawback, notice
  and inter-investor coordination expressly.
- For a soft exit or “qualified buyer/investor” undertaking, identify whether the
  obligation is reasonable efforts or a promised result, the qualification and
  minimum-price tests, evidence and deadline, transfer-against-payment and damages.
- If founder control, management position or operational authority changes, test
  express release, causation, actual ability to perform, investor interference and
  allocation of performance risk. Do not infer release from departure alone.

## Founder Personal Liability

Founder-side concerns:

- Avoid unlimited joint/several liability for company breaches not caused by founders.
- Use misconduct-based liability, second-ranking obligation, net-after-tax equity/realizable-proceeds caps (deducting individual income tax, transaction expenses, and prohibited company-reimbursement items), and cure periods.

Investor-side concerns:

- Company-only obligation may be weak if company cannot reduce capital or lacks funds.
- Preserve founder liability for fraud, misrepresentation, contribution defects, misconduct, or obstruction, and include a Cap Fall-Away clause if founders fail to cooperate in good faith with equity disposal/liquidation within an agreed period (e.g., 60-90 days) after a redemption demand.
- Where spouse consent, guarantee or marital-property recourse is requested,
  identify the exact undertaking and signatory capacity; do not infer liability
  from marriage alone.

## Dispute Resolution

Check:

- Arbitration clause validity and consistency across documents.
- Interim measures and preservation.
- Service addresses and deemed service.
- Consolidation or related proceedings where SPA/SHA/articles/side letters are all involved.
- For offshore documents, identify the governing-law and enforcement issues, then state: `涉及中国法律相关事项，请咨询执业中国律师；涉及非中国法管辖事项，请咨询相应法域的执业律师。`
- For PRC-law arbitration, use the 2025 revised Arbitration Law effective from
  2026-03-01. Check Articles 27 and 29 for the institution/scope elements,
  Articles 39 and 58 for interim measures, Article 72 for the current setting-
  aside period, and Article 81 for the seat of foreign-related arbitration.
- Do not treat the 2025 general Company Law judicial-interpretation consultation
  draft as binding. Re-check the official Supreme People's Court source before
  using any draft proposition.

## Regulated Investor and Cross-Border Issues

State-owned asset transactions and government investment funds:

- Distinguish (a) SOE/state-controlled enterprises governed by SASAC/MOF Order No. 32 (public property-exchange listing and filed/approved asset appraisal as the baseline; non-public agreement transfer or capital increase strictly limited to Articles 31-32 and 45-46 statutory exceptions) and the 2025 operation rules (prohibitions on buyback, benefit compensation, nominee holding, disguised debt and post-selection price adjustment in public exchange deals), from (b) government-guided funds governed by `国办发〔2025〕1号` (encouraging removal/reduction of domicile and local reinvestment `返投` ratios, prohibiting disguised local-government debt, and requiring charter/LPA exit terms to avoid unagreed exit appraisal deadlocks).
- Do not generalize public-exchange prohibitions to every investment by a state-backed LP or minority state-invested fund without verifying ownership chain, entity classification, and approval route.

Domestic and overseas IPO / VAM cleanup, offshore ESOP FX, and indirect transfer tax:

- For A-share IPO trajectories, check CSRC Issuance Guideline No. 4 (`4-3 对赌协议`): issuer participation, possible control changes, market-cap links and serious harm to operations or investors are inquiry factors. Where present, intermediaries must substantiate equity stability and accounting compliance; clean up before filing in principle if substantive requirements are not met. Check the date of any retrospective release against the financial-report date, and whether revival would undermine the analysis.
- For Hong Kong or overseas IPO trajectories, check CSRC Overseas Listing Trial Measures (`证监会公告〔2023〕43号`) and Guideline No. 1 on special shareholder rights, VIE verification, and three-working-day post-submission CSRC filing, alongside relevant exchange guidance (e.g., HKEX pre-IPO investment rules on divestment/redemption survival prior to submission vs termination upon submission/listing).
- For offshore ESOPs granted to PRC domestic individuals, distinguish pre-IPO SAFE Circular 37 / unexercised-option mechanics from post-IPO collective SAFE Circular 7 (`汇发〔2012〕7号`) registration.
- For offshore share transfers, redemptions, or drag-along exits involving underlying PRC taxable assets, check SAT Bulletin 7 (`国家税务总局公告2015年第7号`) Article 9 voluntary reporting separately from requested disclosures and statutory withholding/self-filing, safe harbors, withholding/escrow mechanics, and tax-indemnity allocation.

Insurance capital:

- Determine whether the investor and affiliates obtain control or joint control
  directly or on a look-through/aggregated basis. If the 2025 major-equity rule
  applies, check regulatory approval, own-funds and industry requirements,
  lending/guarantee and cross-holding prohibitions, control layers and anti-avoidance.
- If the investment uses non-public preferred or class equity, separately verify
  articles and corporate-law implementation of distribution priority, class vote,
  conversion, cumulative/non-cumulative returns and redemption/payment mechanics.

Private-fund VAM policy monitoring:

- The June 2026 State Council General Office guidance is effective policy guidance
  and identifies future detailed arrangements for private-fund VAM agreements. It
  is not itself the detailed operative validity or drafting rule.
- Before stating that a VAM term is prohibited, required or enforceable under that
  policy direction, verify whether the CSRC or another competent authority has
  issued effective implementing rules after the registry's verification date.

Outbound investment and foreign exchange:

- For PRC outbound investment after 2026-07-01, use the State Council regulation
  as the framework and separately map NDRC/MOFCOM/SAFE, security review, export
  control, data, tax, merger-control, state-asset and sector procedures.
- Use the 2025 SAFE reform notice for current direct-investment and reinvestment
  mechanics, but keep authenticity, account, use-of-proceeds and bank-practice
  checks. It does not eliminate Circular 37 analysis for relevant resident/SPV facts.
