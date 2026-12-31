# Capital, Instruments & Cap Table

The **Capital** workspace (`capital` and `finance` domains) gives founders, boards, and investors a single source of truth for ownership, fundraising instruments, signed investment contracts, capital transactions, funding rounds, valuations, and multi-currency exchange rates.

## Live Cap Table & Ownership Breakdown

Open **Capital** → **Cap table** and select an issuing company from the picker. Blood Business computes live ownership percentages (`cap_table`) directly from confirmed instruments, contracts, and unit allocations, displaying visual ownership bars above the detailed holders table.

<!-- mdbooklet:image width="100%" align="center" caption="Capital workspace in hbiz_ui (light theme) showing the live Cap table for Acme Robotics, with ownership bars and a Holders table tracking Equity and Loan instruments, committed vs. paid-in amounts, units, and ownership percentages." -->
![Capital and Cap Table](../img/07_capital_captable.png)

## Instruments, Contracts & Transactions

Every investment or debt facility follows a clean, auditable hierarchy:

1. **Instrument (`instrument`):** Defines the security or facility itself — Equity, Convertible, SAFE, or Loan — with issuer company, total size, state, and maturity date. Convertible notes and loans can be converted into equity via **Convert to shares** (`instrument_convert`).
2. **Contract (`contract`) & Versions (`contract_version`):** Links an instrument to a specific investor (company or person), tracking committed capital, terms, and end date. Add amendments cleanly via **New version** (`contract_version_add`) and record execution with **Sign** (`contract_version_sign`).
3. **Transactions (`transaction`):** Records each wire, drawdown, interest payment, or conversion event against a contract (`flow`, `amount`, `date`). Click **Confirm** (`transaction_confirm`) once funds settle, and inspect remaining unfunded commitments via **Balance** (`contract_balance`).
4. **Portfolio view (`portfolio_positions`):** For holding companies or funds, open any investor company and run **What it invested in** to list all active positions across portfolio companies.

## Shareholders, Rounds & Valuations

| Tab | What It Manages |
|---|---|
| **Shareholders (`shareholder`)** | Registry of equity holders (individuals or entities), share class, total shares, invested capital, and effective date. |
| **Share issues (`share_issuance`)** | Formal issuance or transfer events (`share_issue`) with share counts, price per share, and date. |
| **Rounds (`round`)** | Priced financing rounds (Seed, Series A, Series B) tracking status, pre-money valuation, price per share, share class, and close date. |
| **Valuations (`valuation`)** | Historical valuation snapshots capturing pre-money, capital raised, and post-money figures over time. |

## Multi-Currency & ECB Exchange Rates

Companies operating across borders manage active currencies and daily conversion rates in the final two tabs of **Capital**:

- **Currencies (`currency`):** Configure currency codes, symbols, decimal places, and designate the organization's base currency.
- **Exchange rates (`exchange_rate`):** Store dated conversion rates in integer micro-units (`rate_micro`), or fetch official daily reference rates directly from the European Central Bank via the `rate_fetch` command under **Every command**.

<!-- mdbooklet:page-break -->
