# [Gardner's Vault] PE/VC私募交易文件审阅

[中文](#中文介绍) | [English](#english-introduction)

## 中文介绍

面向未上市公司股权融资的专业交易文件审阅能力：

- 适用于境内人民币架构，以及红筹/VIE 美元架构（尽管当前这类项目比例有所下降）；
- 支持公司/创始人方、投资人、领投/跟投及战略投资人等不同立场；
- 可审阅首轮整套文件初稿，跟踪后续多轮红线版本，并核验跨文件之间的冲突；
- 可输出完整的修改意见与建议、修订后版本、问题清单以及 Major Issue List（重大问题清单）等；
- 相较一般能力的突出优势在于：结合大量同类市场项目的统计数据，对于同一核心条款，不仅可提示市场主流做法与写法，还能提供不同做法的大致市场采用比例，并进一步给出相应的谈判建议。

### 创建者与官方维护

- 创建者及官方维护者：Gardner's Vault
- 版权主体：Jiang Tao
- 官方仓库：[PE_VC_transaction_docs_review](https://github.com/hoangkiann-debug/PE_VC_transaction_docs_review)
- 问题反馈：[GitHub Issues](https://github.com/hoangkiann-debug/PE_VC_transaction_docs_review/issues)
- 公众号：加德纳的宝匣

官方版本以本仓库 GitHub Releases 及 [SkillHub 页面](https://skillhub.cn/skills/pe-vc-transaction-docs-review)发布的版本为准。每个版本均提供内容清单和 SHA-256 校验值，用于识别由 Gardner's Vault 发布和维护的正式版本。其他人可以依照 Apache License 2.0 使用和修改本项目，但修改版不应被表述为由 Gardner's Vault 官方维护或认可。

### 主要能力

- 覆盖人民币境内融资及境外美元直持/VIE架构；
- 支持公司/创始方、投资人、领投/跟投及战略投资人立场；
- 审阅增资协议、认购协议、股东协议、公司章程及相关配套文件；
- 追踪对方红线稿，识别新增、遗留、重开和已解决的问题；
- 检查定义、金额、股权、权利安排和争议解决的跨文件冲突；
- 对核心条款提示历史市场方向、不同方案的大致采用比例和谈判空间；
- 输出问题清单、完整修改条款、Word原生批注、Word原生修订痕迹（用户明确要求时）和 Major Issue List；
- Word批注或修订稿会先确认作者显示名称，不会默认显示为 Codex 或其他工具名称。

### 个性化使用

用户可以复制并填写 `skill/pe-vc-transaction-docs-review/assets/review-preferences-template.md`，把常用立场、条款底线、可接受的 Fallback、风险偏好和输出习惯固定下来。每次审阅时将偏好表与交易文件一并提供，Skill 会在不违背当前项目事实和法律核验要求的前提下优先采用。项目中的特殊让步不会自动变成长期偏好，除非用户明确确认。

### 持续维护

Gardner's Vault 将根据重要法律规则、市场实践及平台兼容性的变化持续更新法律依据、市场数据和审阅框架，并定期进行系统复核。每次正式发布均应更新版本记录、复核日期、内容清单和校验值，并通过公开发布测试、隐私扫描及一致性校验。具体规则见 [MAINTENANCE.md](MAINTENANCE.md) 和 [CHANGELOG.md](CHANGELOG.md)。

### 安装

#### WorkBuddy

可以直接从 [SkillHub](https://skillhub.cn/skills/pe-vc-transaction-docs-review) 安装，也可以从 [GitHub Releases](https://github.com/hoangkiann-debug/PE_VC_transaction_docs_review/releases/latest) 下载最新的 WorkBuddy ZIP 安装包。

#### Codex

将仓库中的 `skill/pe-vc-transaction-docs-review` 目录复制或链接到 Codex 的 Skills 目录，然后调用 `$pe-vc-transaction-docs-review`。

GitHub Release 同时提供 Codex 标准包和 SkillHub/WorkBuddy 扩展元数据包，请按文件名选择对应版本。需要启用Word原生批注与修订痕迹、PDF文本提取等可选能力时，安装 `requirements-optional.txt` 中列明的组件。

### 质量控制

每次代码更新均通过 GitHub Actions 自动检查标准元数据、回归测试和跨文件一致性。具体交易审阅在交付前使用 `scripts/validate_review_completion.py` 汇总源文件指纹、审阅阶段、问题清单、重大问题清单、跨文件检查、批注完整性、交付文件和限制披露；检查被阻断时不得表述为审阅完成。

### 使用示例

```text
请使用 $pe-vc-transaction-docs-review，从投资人立场审阅这套 A 轮融资文件。先识别文件版本和相互冲突，再输出主要问题清单和逐条修改建议。
```

```text
请使用 $pe-vc-transaction-docs-review，比较本轮对方红线稿与上一版，区分新增风险、已解决事项和仍需谈判的重大问题。
```

### 适用边界

- 本 Skill 聚焦未上市公司 PE/VC 股权融资，不以已上市公司交易、私募基金设立备案、破产重整投资或单独的许可/BD 合同为主要场景；
- 本 Skill 提供专业审阅辅助，不构成法律意见，也不能替代承办律师结合具体项目作出的判断；
- 市场数据仅用于提供历史谈判背景，不是法律要求；法律法规、监管口径和市场实践可能变化，使用时应核验最新一手依据；
- 涉及中国法律相关事项，请咨询执业中国律师；涉及非中国法管辖事项，请咨询相应法域的执业律师。

### 许可与责任

本项目采用 Apache License 2.0。使用者应自行判断交易文件是否适合交由具体平台或连接器处理。创建者、版权及引用信息见 [AUTHORS.md](AUTHORS.md)、[NOTICE](NOTICE) 和 [CITATION.cff](CITATION.cff)；详细边界见 [DISCLAIMER.md](DISCLAIMER.md)、[PRIVACY.md](PRIVACY.md)、[SECURITY.md](SECURITY.md)；官方版本识别方式见 [OFFICIAL.md](OFFICIAL.md)，版本内容及文件校验值见 [release-manifest.json](release-manifest.json)。

---

## English Introduction

A professional transaction-document review Skill for private-company equity financings:

- Covers onshore RMB structures and offshore red-chip/VIE USD structures, although the latter are currently used less frequently;
- Supports the perspectives of the company and founders, investors, lead and follow-on investors, and strategic investors;
- Reviews first-round drafts of the full transaction package, tracks subsequent redline rounds, and identifies conflicts across documents;
- Produces complete revision recommendations, revised drafts, issue lists, and a Major Issue List; and
- Uses historical statistics from a substantial set of comparable transactions to explain prevailing drafting approaches, provide approximate adoption ranges for competing positions on key clauses, and suggest corresponding negotiation strategies.

### Creator and Official Maintenance

- Creator and official maintainer: Gardner's Vault
- Copyright holder: Jiang Tao
- Official repository: [PE_VC_transaction_docs_review](https://github.com/hoangkiann-debug/PE_VC_transaction_docs_review)
- Support: [GitHub Issues](https://github.com/hoangkiann-debug/PE_VC_transaction_docs_review/issues)
- WeChat public account: 加德纳的宝匣

Official versions are identified by this repository's GitHub Releases and the [SkillHub listing](https://skillhub.cn/skills/pe-vc-transaction-docs-review). Each release includes a manifest and SHA-256 checksums. The project may be used and modified under the Apache License 2.0, but modified versions must not be described as officially maintained or endorsed by Gardner's Vault.

### Core Capabilities

- Covers onshore RMB financings and offshore USD direct-holding/VIE structures;
- Supports company/founder, investor, lead/follow-on investor, and strategic-investor perspectives;
- Reviews capital increase agreements, subscription agreements, shareholders' agreements, articles of association, and related ancillary documents;
- Tracks counterparty redlines and distinguishes new, outstanding, reopened, and resolved issues;
- Checks cross-document conflicts involving definitions, amounts, capitalization, rights, and dispute-resolution arrangements;
- Provides historical market direction, approximate adoption ranges, and negotiation space for key provisions;
- Produces issue lists, complete revised wording, native Word comments, native Word Track Changes (when expressly requested), and a Major Issue List; and
- Confirms the requested author display name before creating Word comments or tracked revisions, instead of defaulting to Codex or another tool name.

### Customization

Users may copy and complete `skill/pe-vc-transaction-docs-review/assets/review-preferences-template.md` to record recurring positions, clause-level red lines, acceptable fallbacks, risk appetite, and preferred outputs. The Skill will apply those preferences only when they do not conflict with the current transaction facts or legal-verification requirements. Matter-specific concessions are not converted into standing preferences unless the user expressly confirms them.

### Ongoing Maintenance

Gardner's Vault will continue to update the legal-authority framework, market data, and review methodology in response to material changes in law, market practice, and platform compatibility. Each formal release is expected to update the version record, review date, manifest, and checksums, and to pass public-release tests, privacy scans, and consistency checks. See [MAINTENANCE.md](MAINTENANCE.md) and [CHANGELOG.md](CHANGELOG.md).

### Installation

#### WorkBuddy

Install directly from [SkillHub](https://skillhub.cn/skills/pe-vc-transaction-docs-review), or download the latest WorkBuddy ZIP package from [GitHub Releases](https://github.com/hoangkiann-debug/PE_VC_transaction_docs_review/releases/latest).

#### Codex

Copy or link `skill/pe-vc-transaction-docs-review` into the Codex Skills directory, then invoke `$pe-vc-transaction-docs-review`.

GitHub Releases provide both a standard Codex package and a SkillHub/WorkBuddy package with extended metadata. Install the components listed in `requirements-optional.txt` only when optional features such as native Word comments, native Word Track Changes, or local PDF fallback extraction are needed.

### Quality Controls

Every code update is checked by GitHub Actions for metadata validity, regression coverage, and cross-file consistency. Before a transaction review may be described as complete, `scripts/validate_review_completion.py` aggregates source-file fingerprints, review stages, issue lists, the Major Issue List, cross-document checks, comment integrity, deliverables, and disclosed limitations. A blocked check prohibits an unqualified completion statement.

### Usage Examples

```text
Use $pe-vc-transaction-docs-review to review this Series A financing package from the investor's perspective. Identify document versions and cross-document conflicts first, then provide a prioritized issue list and clause-by-clause revision recommendations.
```

```text
Use $pe-vc-transaction-docs-review to compare the counterparty's current redline against the prior draft. Distinguish new risks, resolved items, and material issues that remain open for negotiation.
```

### Scope and Limitations

- The Skill focuses on PE/VC equity financings of private companies. Transactions involving listed companies, private-fund formation or registration, bankruptcy/restructuring investments, and standalone licensing or business-development agreements are outside its primary scope;
- The Skill provides professional review assistance, not legal advice, and does not replace matter-specific judgment by the responsible practicing lawyer;
- Market data provides historical negotiation context only and is not a legal requirement. Laws, regulatory positions, and market practice may change and should be verified against current primary sources; and
- For matters involving PRC law, consult a practicing PRC lawyer. For matters governed by non-PRC law, consult a practicing lawyer qualified in the relevant jurisdiction.

### License and Responsibility

This project is licensed under the Apache License 2.0. Users are responsible for deciding whether transaction documents are suitable for processing by a particular platform or connector. Creator, copyright, and citation information appears in [AUTHORS.md](AUTHORS.md), [NOTICE](NOTICE), and [CITATION.cff](CITATION.cff). See [DISCLAIMER.md](DISCLAIMER.md), [PRIVACY.md](PRIVACY.md), and [SECURITY.md](SECURITY.md) for detailed boundaries; [OFFICIAL.md](OFFICIAL.md) explains how to identify official versions, and [release-manifest.json](release-manifest.json) records release contents and checksums.
