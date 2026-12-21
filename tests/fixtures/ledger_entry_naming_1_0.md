| Series | Example Ledger Standards Group Reports |
| --- | --- |
| Number | 0101 |

# Ledger Entry Naming Specification Version 1.0

**Example Ledger Standards Group Report 0101**

Ledger Naming Working Group

Example Ledger Standards Group
Standards Office, Unit 4
Riverside Commons, Example Town

![Logo of the Example Ledger Standards Group](elsg-logo.png)

June 2025

This document is a made-up specification. It was written as test data for software that reads specifications and makes rules from them. The group, the office, the people and the products named in it do not exist. Any match with a real organization or a real standard is not intended.

## Reports on Ledger Practice

The Example Ledger Standards Group (ELSG) writes reports on the names, codes and records that accounting systems use. ELSG Reports describe practice that the group expects member organizations to follow, and they give the reasons for that practice. A report has no force of law. A member organization chooses whether it claims conformance to a report.

## Abstract

This report defines version 1.0 of the Ledger Entry Naming specification. A ledger entry name identifies a class of ledger accounts by the type of account, the legal entity that keeps it, the ledger that holds it, the fiscal period, and other properties. The report defines a logical model for these names, called the ledger name record (LNR), and two ways to write an LNR as text: the path binding and the label string binding. The report also gives the procedures that convert an LNR to each binding and back, and the procedures that convert one binding to the other. Other reports in the Ledger Naming 1.0 set use the model in this report to match names, to keep a dictionary of names, and to state which names apply to a given report or audit.

## Keywords

account classification; chart of accounts; general ledger; ledger entry naming; path binding; label string binding; ledger name record.

## Notice

This report names some products, firms and services only to show how a name is built. Naming them is not an endorsement by the group.

## Acknowledgments

The working group thanks the members who sent comments on the two public drafts of this report, and the treasury and audit teams who tested the bindings against their own ledgers. The group also thanks the reviewers of the earlier chart code work, on which parts of this report build.

## Table of Contents

1 INTRODUCTION ........................................................................................................ 1
1.1 PURPOSE AND SCOPE ............................................................................................ 1
1.2 DOCUMENT STRUCTURE ........................................................................................ 2
1.3 DOCUMENT CONVENTIONS ...................................................................................... 2
2 TERMS AND ABBREVIATIONS ..................................................................................... 3
2.1 DEFINITIONS ......................................................................................................... 3
2.2 ABBREVIATIONS ..................................................................................................... 4
3 RELATIONSHIP TO OTHER SPECIFICATIONS ................................................................... 4
3.1 OTHER LEDGER NAMING 1.0 SPECIFICATIONS ............................................................ 4
3.2 CHART CODE 0.9 ................................................................................................... 5
3.3 LEDGER EXCHANGE FORMATS ................................................................................... 5
4 CONFORMANCE ......................................................................................................... 6
4.1 PRODUCT CONFORMANCE ......................................................................................... 6
4.2 ORGANIZATION CONFORMANCE .................................................................................. 6
4.3 DUTIES BY ROLE ..................................................................................................... 7
5 LEDGER NAME RECORD DATA MODEL ................................................................... 8
5.1 DEFINITIONS AND NOTATION .................................................................................... 8
5.2 LNR ATTRIBUTES .................................................................................................. 9
5.3 LNR ATTRIBUTE VALUES ......................................................................................... 9
5.3.1 Logical values ................................................................................................... 10
5.3.2 Restrictions on attribute-value strings .................................................................... 10
5.3.3 Per-attribute value restrictions .............................................................................. 11
5.4 OPERATIONS ON LNRS .......................................................................................... 15
5.5 LNR EXAMPLES .................................................................................................... 16
5.6 CHOOSING ATTRIBUTE VALUES ...................................................................................... 16
6 NAME BINDINGS ...................................................................................................... 17
6.1 PATH BINDING ...................................................................................................... 17
6.2 LABEL STRING BINDING .......................................................................................... 27
7 CONVERSIONS BETWEEN BINDINGS .......................................................................... 34
7.1 CONVERTING A PATH TO A LABEL STRING ................................................................... 34
7.2 CONVERTING A LABEL STRING TO A PATH ................................................................... 34

List of Appendices

APPENDIX A: REFERENCES .......................................................................................... 35
APPENDIX B: CHANGE LOG ......................................................................................... 36
APPENDIX C: IMPLEMENTATION NOTES ............................................................................... 37
APPENDIX D: NAMES FOR A SAMPLE CHART OF ACCOUNTS ............................................................ 40
APPENDIX E: TEST VECTORS ......................................................................................... 42

List of Tables

Table 4-1: Duties by role ................................................................................................ 7
Table 6-1: Path binding of quoted characters ..................................................................... 20
Table 6-2: Path binding of special characters ..................................................................... 21
Table D-1: Sample chart of accounts with names ................................................................... 40

List of Figures

Figure 6-1: Path binding grammar ...................................................................................... 18
Figure 6-2: Label string grammar ...................................................................................... 27

## 1 Introduction

Accounting systems name their accounts in many ways. One system uses a numeric chart of accounts. Another uses short text codes. A third uses the full account title. When two systems exchange balances, or when an auditor compares the ledgers of several entities, these names do not match, and a person must map them by hand. The mapping is slow, and errors in it are hard to find.

The Ledger Entry Naming specification gives a common way to name a class of ledger accounts. A name states what kind of account it is, which legal entity keeps it, which ledger holds it, which fiscal period it covers, and a small set of other properties. Two systems that use the same name for the same class of accounts can exchange balances without a manual map. An auditor can compare entities by name, and a tool can check that a report uses the accounts it claims to use.

### 1.1 Purpose and Scope

This report defines the Ledger Entry Naming 1.0 name model and its two bindings. The model is a set of attribute-value pairs, called a ledger name record. The bindings are the two text forms in which an LNR is stored and exchanged. The report also defines the procedures that convert between the model and each binding.

This report does not define how names are matched to one another. That is the subject of the Ledger Naming 1.0 matching report. This report also does not define how a dictionary of names is kept, or how a report states which names apply to it. Other reports in the set cover those subjects, and Section 3.1 lists them.

The scope of this report is the ledger account class. A name in this report does not identify a single posting, a single journal line or a single balance. A name identifies the class of accounts that share the stated properties. A product that records postings uses the name of the account class to label them, but the posting itself is out of scope.

### 1.2 Document Structure

The rest of this report has the following sections and appendices:

- Section 2 defines the terms and abbreviations that the report uses.
- Section 3 describes how this report relates to the other Ledger Naming 1.0 reports and to older work.
- Section 4 states the requirements for conformance, and the duties of each role that works with names.
- Section 5 defines the ledger name record data model.
- Section 6 defines the path binding and the label string binding, and the procedures that bind an LNR to each one and unbind it again.
- Section 7 defines the procedures that convert one binding to the other.
- Appendix A lists the references.
- Appendix B lists the changes since the second public draft.
- Appendix C gives informative notes for the authors of products.
- Appendix D shows the names of a sample chart of accounts.
- Appendix E gives test vectors.

### 1.3 Document Conventions

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT", "SHOULD", "SHOULD NOT", "RECOMMENDED", "MAY", and "OPTIONAL" in this report are to be interpreted as described in RFC 2119. The key words are written in capital letters when they carry this meaning.

Text in a `fixed-width font` is a literal value, a name of a function, or a piece of pseudocode. Text in *italics* is a term at the point where the report defines it.

The report writes an LNR in the form `lnr[name_1="value_1", name_2="value_2"]`. Section 5.1 gives the full notation.

## 2 Terms and Abbreviations

This section defines the terms and abbreviations that the report uses.

### 2.1 Definitions

*Account class*: The set of ledger accounts that share the properties a name states. One name identifies one account class.

*Attribute*: A property of an account class, such as the type of account or the fiscal period. Section 5.2 lists the attributes of an LNR.

*Attribute-value pair*: An attribute together with one value for it.

*Binding*: A text form in which an LNR is stored or exchanged. This report defines two bindings: the path binding and the label string binding.

*Bind*: To convert an LNR to one of its bindings.

*Fiscal period*: The span of time for which an entity closes its books. A fiscal period can be a year, a quarter or a month.

*Legal entity*: A company, a partnership, a public body or another body that keeps its own books and files its own accounts.

*Ledger*: A named collection of accounts. A legal entity has one general ledger and can have one or more sub-ledgers.

*Logical value*: One of the two values ANY and NA, which Section 5.3.1 defines.

*Packing*: The procedure that puts the values of the packed attributes into one component of a path binding. Section 6.1.2.1.3 defines it.

*Quoted character*: A character that is written with a backslash in front of it in an LNR value string, so that it is read as itself and not as a special character.

*Special character*: An unquoted question mark or asterisk in an LNR value string. Section 5.3.2 defines the meaning of each.

*Unbind*: To convert a binding back to an LNR.

*Ledger name record (LNR)*: A set of attribute-value pairs that meets the rules of Section 5.

### 2.2 Abbreviations

ELSG: Example Ledger Standards Group

LN: Ledger Naming

LNR: Ledger Name Record

GL: General Ledger

SL: Sub-Ledger

FY: Fiscal Year

## 3 Relationship to Other Specifications

This section describes how this report relates to the other reports in the Ledger Naming 1.0 set, to the older chart code work, and to formats that exchange ledger data.

### 3.1 Other Ledger Naming 1.0 Specifications

The Ledger Naming 1.0 set has four reports. This report is the base of the set, because it defines the names that the other three reports use.

- The matching report defines how one LNR is compared with another, and how a set of names is compared with a set of accounts. A product that compares names SHALL use the procedures of the matching report and SHALL NOT define its own comparison of LNRs.
- The dictionary report defines how an organization keeps a list of the names it uses, with a title and notes for each name.
- The applicability report defines how a financial report or an audit file states the account classes to which it applies.

Each of these reports refers to this report for the definition of an LNR and of its bindings. A change to this report can change the meaning of the other three, so the working group reviews the four reports together.

### 3.2 Chart Code 0.9

Before this set, the working group published the Chart Code 0.9 draft. Chart Code 0.9 named accounts with a single colon-separated text code, such as `lnm:/a:tallow_ridge:gl:fy2019`. Many organizations still keep their account codes in that form.

The path binding of Section 6.1 is designed to be compatible with Chart Code 0.9 codes. A Chart Code 0.9 code is also a valid path binding, and a product can unbind it with the procedure of Section 6.1.3. The reverse is not always true: a path binding that uses the packed component of Section 6.1.2.1.3 is not a valid Chart Code 0.9 code.

A product that reads Chart Code 0.9 codes SHOULD unbind them to LNRs with the procedure of Section 6.1.3. A separate parser for them is not needed. New records SHOULD use the label string binding of Section 6.2, because it can hold every attribute without packing.

### 3.3 Ledger Exchange Formats

Several formats exchange ledger balances between systems. Most of them carry an account identifier as a free text field. A product MAY put an LNR binding in that field. When it does, it SHOULD use the label string binding, and it SHOULD state in the exchange file which binding it used, if the format has a place for that statement.

This report does not change any exchange format. A format that wants to carry names in a structured way can define its own fields for the attributes of Section 5.2, and it can refer to this report for their values.

## 4 Conformance

Products and organizations can claim conformance to this report. This section states what each claim requires.

### 4.1 Product Conformance

A product that claims conformance to this report meets the following requirements:

1. The product MUST be able to unbind every valid path binding and every valid label string binding to an LNR, with the procedures of Sections 6.1.3 and 6.2.3.
2. The product MUST NOT accept a binding that the procedures of Section 6 reject. It MUST report the error to the user, and it SHOULD state which component of the binding caused the error.
3. When the product writes a name, it MUST write it in one of the two bindings of Section 6, and it MUST produce the binding with the procedures of Sections 6.1.2 and 6.2.2.
4. The product SHOULD write new names in the label string binding.
5. The product MAY show a name to a user in another form, such as a table of attributes, if it stores and exchanges the name in one of the two bindings.

A product SHALL state in its documentation which of the two bindings it writes, and whether it can convert one binding to the other with the procedures of Section 7.

### 4.2 Organization Conformance

An organization that claims conformance to this report meets the following requirements:

1. The organization MUST name each account class that it exchanges with another organization with an LNR, in one of the two bindings.
2. The organization SHALL keep a record of the names it uses, and SHOULD keep that record in the form that the dictionary report defines.
3. The organization SHOULD use one binding for all the names it exchanges with a given partner, and it SHOULD agree that binding with the partner before the first exchange.
4. The organization MAY use other names inside its own systems, if it converts them to LNRs before an exchange.

### 4.3 Duties by Role

Several roles work with names in an organization. Table 4-1 states the duties of each role. Each row stands alone: a person in a role uses only that row to know what to do.

Table 4-1: Duties by role

| Role | Duty |
| --- | --- |
| Name owner | The name owner MUST approve each new name before it is used in an exchange. |
| Preparer | The preparer SHALL use only names that the name owner approved. |
| Reviewer | The reviewer SHOULD compare each name in a report with the record of names before the report is released. |
| Approver | The approver MUST NOT approve a report that uses a name that is not in the record of names. |
| Auditor | The auditor MAY ask for the record of names and for the approval of each name used in the audited period. |
| System administrator | The system administrator SHALL keep the record of names in a system that logs each change. |

A person MAY hold more than one role. A person SHOULD NOT hold both the preparer role and the approver role for the same report.
## 5 Ledger Name Record Data Model

This section defines the logical model of a ledger entry name. A product works with names in this model, and it uses the bindings of Section 6 only to store and exchange them.

### 5.1 Definitions and Notation

A *ledger name record* (LNR) is a collection of attribute-value pairs in which order has no meaning. Each attribute appears at most once in an LNR. An attribute that does not appear in an LNR has the value ANY, as Section 5.3.1 defines.

This report writes an LNR as follows:

`lnr[name_1=value_1, name_2=value_2, ...]`

Each `name_i` is one of the attribute names of Section 5.2, and each `value_i` is a value that meets the rules of Section 5.3. A value that is a string is written in double quotes. A logical value is written without quotes. For example:

`lnr[part="r", entity="tallow_ridge", ledger="gl", period="fy2025", currency=ANY]`

The order of the pairs has no meaning. The two LNRs `lnr[part="r", ledger="gl"]` and `lnr[ledger="gl", part="r"]` are the same LNR.

An LNR with no attribute-value pairs is written `lnr[]`. Every attribute of the empty LNR has the value ANY.

### 5.2 LNR Attributes

An LNR uses the following eleven attributes. No other attribute name is defined.

- `part`: the type of account.
- `entity`: the legal entity that keeps the account.
- `ledger`: the ledger that holds the account.
- `period`: the fiscal period that the account covers.
- `adjustment`: the adjustment cycle of the period.
- `legacy_code`: an attribute kept for compatibility with Chart Code 0.9.
- `basis`: the accounting basis of the ledger.
- `framework`: the reporting framework for which the account is kept.
- `segment`: the business segment to which the account belongs.
- `currency`: the currency in which the account is kept.
- `other`: any other property that the attributes above do not cover.

The attributes `basis`, `framework`, `segment`, `currency` and `other` are the *packed attributes*. The path binding has no components for them, so it puts them into the `legacy_code` component, as Section 6.1.2.1.3 describes.

### 5.3 LNR Attribute Values

Each attribute in an LNR has exactly one value. The value is either a logical value or a character string. This section states the rules for each kind of value, and then the rules for each attribute.

#### 5.3.1 Logical values

An LNR uses two logical values:

- ANY: the attribute can have any value. ANY is also the value of an attribute that does not appear in the LNR.
- NA: the attribute has no meaning for this account class. For example, the `adjustment` attribute has no meaning for an account that is never adjusted.

A logical value is never written as a string. The string `"ANY"` is a string of three letters and not the logical value ANY. A product that reads a value MUST keep the two apart.

A product SHOULD use NA only when the attribute truly has no meaning for the account class. When the value is not known, the product SHOULD use ANY.

#### 5.3.2 Restrictions on attribute-value strings

The following rules apply to every value string:

1. The string MUST NOT be empty.
2. The string MUST contain only printable characters from the ASCII range. A space is not allowed.
3. Each character that is not a letter, a digit or an underscore MUST be quoted with a backslash, unless it is a special character. For example, a hyphen is written `\-` and a full stop is written `\.`.
4. Letters SHOULD be written in lower case. A product that compares two value strings SHALL compare them without regard to case.
5. An unquoted question mark `?` is a special character that stands for exactly one character. A string MAY begin or end with one or more unquoted question marks. A question mark in any other place is an error.
6. An unquoted asterisk `*` is a special character that stands for zero or more characters. A string MAY begin or end with one unquoted asterisk. An asterisk in any other place is an error.
7. A string that consists only of special characters is not valid.

A product that finds a string that breaks one of these rules MUST reject the LNR, and it MUST NOT correct the string without telling the user.

The special characters are for names that state a pattern, such as all fiscal periods of one year. A product that writes the name of a single account class SHOULD NOT use special characters.

#### 5.3.3 Per-attribute value restrictions

This section states the additional rules for the value of each attribute. Each value is subject to the rules of Section 5.3.2 and to the rules for its attribute in this section.

##### 5.3.3.1 Part

The value of `part` MUST be one of the following single-letter strings, or a logical value:

- `"a"`: asset accounts.
- `"l"`: liability accounts.
- `"q"`: equity accounts.
- `"r"`: revenue accounts.
- `"x"`: expense accounts.

The value of `part` SHALL NOT be NA. Every account class has a type, even when the type is not known, and a product SHALL use ANY in that case.

##### 5.3.3.2 Entity

The value of `entity` names the legal entity that keeps the account. It SHOULD be the registered name of the entity, in lower case, with each space replaced by an underscore. For example, the entity "Tallow Ridge Trading Ltd" is written `"tallow_ridge_trading_ltd"`.

When an entity has changed its registered name, a product SHOULD use the name that was in force at the end of the period that the name covers. A product MAY keep the earlier name as an alias in the record of names.

The value of `entity` MAY be ANY, for example in a name that covers the same account class in every entity of a group. NA has no use for this attribute, because every account is kept by some entity.

##### 5.3.3.3 Ledger

The value of `ledger` names the ledger that holds the account. The general ledger is written `"gl"`. A sub-ledger is written with its usual short name, such as `"ap"` for payables or `"ar"` for receivables.

A product SHOULD use the short names that the dictionary report lists. When a ledger has no listed short name, the organization MAY choose one, and it SHALL record the choice in the record of names.

##### 5.3.3.4 Period

The value of `period` names the fiscal period. It MUST have one of the following forms:

- `fyYYYY` for a fiscal year, such as `"fy2025"`.
- `YYYY\-qN` for a quarter, such as `"2025\-q3"`.
- `YYYY\-MM` for a month, such as `"2025\-07"`.

`YYYY` is the year in which the fiscal year ends. A product SHALL NOT write the calendar year when it differs from that year.

The value of `period` MAY use the special characters of Section 5.3.2 to name a pattern of periods. A pattern that cannot match any value of the three forms is not valid. For example, `"2025\-q?"` names every quarter of fiscal year 2025, and `"fy*"` names every fiscal year.

##### 5.3.3.5 Adjustment

The value of `adjustment` names the adjustment cycle of the period. The first close of a period is written `"close"`. Each later adjustment is written `"adjN"`, where `N` is a number that starts at 1, such as `"adj1"` and `"adj2"`. The final figures that an auditor signs are written `"final"`. No other value string is defined for this attribute, except a pattern that uses special characters.

A product SHALL NOT reuse an adjustment number within a period. A product SHOULD use NA for an account class that is not adjusted.

##### 5.3.3.6 Legacy_code

The `legacy_code` attribute exists so that Chart Code 0.9 codes can be unbound without loss. A new name normally leaves `legacy_code` as ANY. When a product unbinds a Chart Code 0.9 code that has a sixth component, it SHALL put that component in `legacy_code`. In Chart Code 0.9, the sixth component holds the old account number.

The path binding also uses the `legacy_code` component to carry the packed attributes, as Section 6.1.2.1.3 describes. A packed component always begins with a tilde, and a legacy code value never does.

##### 5.3.3.7 Basis

The value of `basis` names the accounting basis of the ledger. It SHOULD be one of `"accrual"`, `"cash"`, `"modified_cash"` or `"tax"`. An organization MAY use another value if it records the meaning of that value in the record of names.

##### 5.3.3.8 Framework

The value of `framework` names the reporting framework for which the account is kept, such as a national framework or a group reporting framework. An organization SHOULD use one value for each framework and record that value in the record of names.

##### 5.3.3.9 Segment

The value of `segment` names the business segment to which the account belongs. Segments are defined by each organization, so the value has no fixed list. An organization that does not report by segment SHOULD use NA.

##### 5.3.3.10 Currency

The value of `currency` names the currency in which the account is kept. It MUST be a three-letter currency code in lower case, such as `"eur"` or `"usd"`. An account that is kept in more than one currency MUST have one name for each currency.

##### 5.3.3.11 Other

The value of `other` holds any other property that the attributes above do not cover. A product MAY use it, but it SHOULD first check whether one of the other attributes fits. A value of `other` SHOULD be short, and it MAY hold several parts separated by quoted full stops.

### 5.4 Operations on LNRs

This section defines three functions that a product uses to build and read LNRs. The bindings of Section 6 use these functions in their pseudocode.

#### 5.4.1 Function empty_lnr()

`empty_lnr()` returns the empty LNR, `lnr[]`. Every attribute of the empty LNR has the value ANY.

#### 5.4.2 Function value_of(w,a)

`value_of(w,a)` returns the value of attribute `a` in LNR `w`. When `a` does not appear in `w`, the function returns ANY. When `a` is not one of the attribute names of Section 5.2, the function raises an error.

#### 5.4.3 Function with_value(w,a,v)

`with_value(w,a,v)` returns a copy of LNR `w` in which attribute `a` has the value `v`. When `v` is ANY, the function returns a copy of `w` without attribute `a`, because an attribute that does not appear has the value ANY. Two LNRs are the same when every attribute has the same value in both. When `a` is not one of the attribute names of Section 5.2, or `v` breaks the rules of Section 5.3, the function raises an error. When `a` already appears in `w`, the function replaces its value.

### 5.5 LNR Examples

The following examples show LNRs for typical account classes.

Revenue accounts of Tallow Ridge Trading in its general ledger for fiscal year 2025, first close:

`lnr[part="r", entity="tallow_ridge", ledger="gl", period="fy2025", adjustment="close"]`

Payables of Kestrel Freight for July 2025, in euro, on the accrual basis:

`lnr[part="l", entity="kestrel_freight", ledger="ap", period="2025\-07", basis="accrual", currency="eur"]`

Expense accounts of every entity in a group, for every quarter of fiscal year 2025, with any adjustment:

`lnr[part="x", entity=ANY, ledger="gl", period="2025\-q?", adjustment=ANY]`

Equity accounts of Marlow Holdings in its group reporting framework, segment "retail", final figures:

`lnr[part="q", entity="marlow_holdings", ledger="gl", period="fy2024", adjustment="final", framework="group", segment="retail"]`

An asset account class for which the adjustment cycle has no meaning:

`lnr[part="a", entity="tallow_ridge", ledger="fa", period="fy2025", adjustment=NA]`

### 5.6 Choosing Attribute Values

This section is informative. It explains how the working group expects organizations to choose values, based on the tests that members ran on their own ledgers.

The `part` attribute follows the five classes of the accounting equation. Contra accounts, such as accumulated depreciation or an allowance for doubtful receivables, take the part of the account that they reduce. An allowance for doubtful receivables is therefore an asset account class, even though its balance is a credit. Members found that this choice keeps related accounts together when a report lists names by part.

The `entity` attribute names the legal entity, and not a branch or a department. A branch that keeps its own books but is not a separate legal entity is named with the entity of the company and, where it matters, a value of `segment` or `other`. Members that named branches as entities found that their group reports counted the same company twice.

The `ledger` attribute separates the general ledger from sub-ledgers. In most organizations the sub-ledgers hold the detail of receivables, payables, inventory and fixed assets, and the general ledger holds a control account for each. A name with `ledger="ar"` identifies the detail, and a name with `ledger="gl"` identifies the control account. The two names are different, because the two account classes are different, even though their balances agree at the end of each period.

The `period` attribute counts in fiscal years: `YYYY` is the year in which the fiscal year ends. For an organization whose fiscal year runs from July to June, July 2024 is in fiscal year 2025. In the month form, `MM` is the calendar month and `YYYY` is still the year in which the fiscal year ends, so July 2024 is written `"2025\-07"`. The quarter form counts quarters from the start of the fiscal year, so July to September 2024 is `"2025\-q1"` for that organization. Members found that most errors in their tests came from this rule, and they asked for the examples in this section.

The `adjustment` attribute separates the figures of the first close from the figures after each adjustment. An organization that reports to a regulator after the first close, and to its owners after the audit, can name both sets of figures and compare them. The value `"final"` marks the figures that the auditor signed. Later corrections to signed figures are made in the next period and are not named as adjustments of the signed period.

The `basis` and `framework` attributes matter for organizations that keep more than one set of books, for example one on the cash basis for tax and one on the accrual basis for the owners, or one in a national framework and one in a group framework. An organization that keeps only one set of books can leave both attributes as ANY.

The `currency` attribute names the currency in which the account is kept, which is not always the currency of the entity. A euro company that keeps a bank account in dollars keeps that account in dollars, and its name has `currency="usd"`. The balance in euro that appears in the group report is a translation of that account, and it is named as a separate account class only if the organization keeps it as one.
## 6 Name Bindings

An LNR is a logical model. To store a name in a file or to send it to another system, a product writes it as text in one of two bindings. This section defines both bindings, and the procedures that bind an LNR to each one and unbind it again.

The two bindings differ in what they can hold:

- The *path binding* has six components. It is compatible with Chart Code 0.9, and it packs five attributes into one component.
- The *label string binding* has one component for each of the eleven attributes, so it holds every attribute without packing.

A product that binds an LNR and then unbinds the result MUST get back the same LNR, with the exceptions that Sections 6.1.3 and 6.2.3 state.

### 6.1 Path Binding

The path binding writes an LNR as a short path of components separated by colons. It is the form that older systems and Chart Code 0.9 use.

#### 6.1.1 Path Binding Syntax

A path binding has the following form:

`lnm:/` *part* `:` *entity* `:` *ledger* `:` *period* `:` *adjustment* `:` *legacy_code*

Figure 6-1 gives the grammar of the path binding.

Figure 6-1: Path binding grammar

```
path        = "lnm:/" part [":" entity [":" ledger [":" period
              [":" adjustment [":" sixth]]]]]
sixth       = component / packed
packed      = 6("~" component)
component   = "" / "-" / 1*( unreserved / pct-code )
unreserved  = ALPHA / DIGIT / "_" / "-" / "."
pct-code    = "%" 2HEXDIG
part = entity = ledger = period = adjustment = component
```

The grammar shows only which characters each component can hold. A path that the grammar accepts can still break the rules of Section 5.3 or use a percent code that Table 6-1 and Table 6-2 do not list.

The prefix `lnm:/` is REQUIRED. Each component after the prefix holds the value of one attribute, in the order shown. The components contain only letters, digits, the underscore, the hyphen, the full stop, the tilde and percent-encoded characters. A component that holds the logical value ANY is empty. The procedure of Section 6.1.2 writes letters in lower case.

A path binding MAY omit trailing empty components. For example, the path `lnm:/r:tallow_ridge:gl` is the same as `lnm:/r:tallow_ridge:gl:::`. The procedure of Section 6.1.2 omits trailing empty components, and a product that reads a path MUST accept both forms.

The following are valid path bindings:

```
lnm:/r:tallow_ridge:gl:fy2025:close
lnm:/l:kestrel_freight:ap:2025-07
lnm:/x::gl:2025-q%f1
lnm:/q:marlow_holdings:gl:fy2024:final:~~~group~retail~~
```

The following are not valid path bindings, and a product MUST reject them:

```
lnm:/r:tallow ridge:gl          (a space is not allowed)
lnm:/z:tallow_ridge:gl          (z is not a value of part)
lnm:r:tallow_ridge:gl           (the prefix lacks the slash)
lnm:/r:tallow_ridge:gl:fy2025:close:legacy:extra   (seven components)
```

#### 6.1.2 Binding an LNR to a Path

This section defines the procedure that binds an LNR to a path. The procedure reads the six attributes that have components of their own, packs the packed attributes into the sixth component when they have values, and joins the components with colons.

##### 6.1.2.1 Notes on the path binding procedure

The notes in this section explain three parts of the procedure that need more detail: logical values, characters that are not letters or digits, and packing.

###### 6.1.2.1.1 Handling logical values

The path binding has no place for the name of a logical value. The procedure writes ANY as an empty component, and it writes NA as a single hyphen. A component or packed field that consists of a single hyphen therefore means NA. A value string that consists only of a quoted hyphen SHALL be written `%2d`, so that it is not read as NA. A hyphen inside a longer value string is written as a hyphen, as the next section describes.

###### 6.1.2.1.2 Letters, digits and other characters

Letters, digits and the underscore are written as themselves. Each quoted character of the value string is written as a percent sign and two hexadecimal digits, as Table 6-1 shows. A quoted hyphen is written `-` and a quoted full stop is written `.`, except for the value of Section 6.1.2.1.1 that is only a quoted hyphen, which is written `%2d`. The code `%2d` is not in Table 6-1, because it is used only for that whole value. A quoted tilde follows the normal rule and is written `%7e`, so that it is never read as a packing separator.

Table 6-1: Path binding of quoted characters

| IN |  | OUT |  | IN |  | OUT |  | IN |  | OUT |  | IN |  | OUT |  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| \! |  | %21 |  | \" |  | %22 |  | \# |  | %23 |  | \$ |  | %24 |  |
| \% |  | %25 |  | \& |  | %26 |  | \' |  | %27 |  | \( |  | %28 |  |
| \) |  | %29 |  | \* |  | %2a |  | \+ |  | %2b |  | \, |  | %2c |  |
| \- |  | - |  | \. |  | . |  | \/ |  | %2f |  | \: |  | %3a |  |
| \; |  | %3b |  | \< |  | %3c |  | \= |  | %3d |  | \> |  | %3e |  |
| \? |  | %3f |  | \@ |  | %40 |  | \[ |  | %5b |  | \\ |  | %5c |  |
| \] |  | %5d |  | \^ |  | %5e |  | \` |  | %60 |  | \{ |  | %7b |  |
| \| |  | %7c |  | \} |  | %7d |  | \~ |  | %7e |  |  |  |  |  |

The special characters of Section 5.3.2 are not quoted, so Table 6-1 does not cover them. The procedure writes them as Table 6-2 shows. The codes `%f1` and `%f2` are outside the range of printable ASCII, so they cannot be confused with a quoted character.

Table 6-2: Path binding of special characters

| IN |  | OUT |  |
| --- | --- | --- | --- |
| ? |  | %f1 |  |
| * |  | %f2 |  |

A product that binds an LNR to a path MUST use the codes of Table 6-1 and Table 6-2, and it SHALL write the hexadecimal digits in lower case.

###### 6.1.2.1.3 The packed component

The path binding has no components for the packed attributes of Section 5.2. When at least one of them has a value other than ANY, the procedure packs them, together with `legacy_code`, into the sixth component. The packed component begins with a tilde, and it holds six fields separated by tildes, in this order:

`~` *legacy_code* `~` *basis* `~` *framework* `~` *segment* `~` *currency* `~` *other*

Each field is written with the same rules as a component: ANY is empty, NA is a hyphen, and characters are encoded with Table 6-1 and Table 6-2.

When all the packed attributes have the value ANY, the procedure does not pack, and it writes the value of `legacy_code` alone in the sixth component. This keeps the path binding of a name without packed attributes the same as its Chart Code 0.9 code.

A product SHALL use the packed component whenever one of the packed attributes has a value other than ANY. A product MUST NOT drop a packed attribute to avoid packing.

##### 6.1.2.2 Summary of algorithm

The procedure that binds an LNR `w` to a path has the following steps:

1. Start with the prefix `lnm:/`.
2. For each of the attributes `part`, `entity`, `ledger`, `period` and `adjustment`, in that order, get the value from `w`, transform it with the rules of Sections 6.1.2.1.1 and 6.1.2.1.2, and add it to the result, followed by a colon.
3. If any of the five packed attributes has a value other than ANY, pack them as Section 6.1.2.1.3 describes and add the packed component. Otherwise, transform the value of `legacy_code` and add it.
4. Remove the trailing colons from the result.
5. Return the result.

##### 6.1.2.3 Pseudocode for algorithm

```
function bind_to_path(w)
;; Binds an LNR w to the path binding.
  path := "lnm:/"
  for each a in ("part", "entity", "ledger", "period", "adjustment") do
    v := bind_value_for_path(value_of(w, a))
    path := strcat(path, v, ":")
  end
  if any_packed(w) then
    v := pack(w)
  else
    v := bind_value_for_path(value_of(w, "legacy_code"))
  endif
  path := strcat(path, v)
  return trim_colons(path)
end

function any_packed(w)
;; True if one of the packed attributes has a value other than ANY.
  for each a in ("basis", "framework", "segment", "currency", "other") do
    if value_of(w, a) != ANY then return true endif
  end
  return false
end

function pack(w)
;; Packs legacy_code and the five packed attributes into one component.
  result := ""
  for each a in ("legacy_code", "basis", "framework", "segment", "currency", "other") do
    result := strcat(result, "~", bind_value_for_path(value_of(w, a)))
  end
  return result
end

function bind_value_for_path(v)
;; Converts one value to its path form.
  if v = ANY then return "" endif
  if v = NA then return "-" endif
  return encode_for_path(v)
end

function encode_for_path(s)
;; Encodes the characters of a value string for the path binding.
  if s = "\-" then return "%2d" endif
  result := ""
  idx := 0
  while idx < strlen(s) do
    c := substr(s, idx, idx+1)
    if is_alphanum(c) or c = "_" then
      result := strcat(result, to_lower(c))
      idx := idx + 1
    elsif c = "\" then
      d := substr(s, idx+1, idx+2)
      result := strcat(result, table_6_1(d))
      idx := idx + 2
    elsif c = "?" then
      result := strcat(result, "%f1")
      idx := idx + 1
    elsif c = "*" then
      result := strcat(result, "%f2")
      idx := idx + 1
    else
      error("unquoted character in value string")
    endif
  end
  return result
end

function trim_colons(s)
;; Removes the colons at the end of s.
  while strlen(s) > 0 and substr(s, strlen(s)-1, strlen(s)) = ":" do
    s := substr(s, 0, strlen(s)-1)
  end
  return s
end
```

The function `table_6_1(d)` returns the output of Table 6-1 for the quoted character `d`. The function `strcat` joins its arguments, `substr(s, b, e)` returns the characters of `s` from position `b` up to but not including position `e`, and `is_alphanum(c)` is true for a letter or a digit.

The pseudocode in this report shows one way to carry out each procedure. A product MAY implement a procedure in another way, if it gives the same result for every input that this report requires it to accept or to reject.

##### 6.1.2.4 Examples of binding an LNR to a path

The examples in this section show the input LNR and the path that the procedure returns.

###### 6.1.2.4.1 Example 1

Input:

`lnr[part="r", entity="tallow_ridge", ledger="gl", period="fy2025", adjustment="close"]`

Output:

`lnm:/r:tallow_ridge:gl:fy2025:close`

No attribute is packed, and the sixth component is empty, so the procedure removes the colon before it.

###### 6.1.2.4.2 Example 2

Input:

`lnr[part="l", entity="kestrel_freight", ledger="ap", period="2025\-07", currency="eur"]`

Output:

`lnm:/l:kestrel_freight:ap:2025-07::~~~~~eur~`

The quoted hyphen in the period is written as a hyphen. The `currency` attribute has a value, so the procedure packs. The packed component has empty fields for `legacy_code`, `basis`, `framework`, `segment` and `other`, which are ANY.

###### 6.1.2.4.3 Example 3

Input:

`lnr[part="x", ledger="gl", period="2025\-q?", adjustment=NA]`

Output:

`lnm:/x::gl:2025-q%f1:-`

The entity is ANY, so its component is empty. The unquoted question mark is a special character, and Table 6-2 gives `%f1`. The adjustment is NA, so it is written as a hyphen.

###### 6.1.2.4.4 Example 4

Input:

`lnr[part="q", entity="marlow_holdings", ledger="gl", period="fy2024", adjustment="final", framework="group", segment="retail"]`

Output:

`lnm:/q:marlow_holdings:gl:fy2024:final:~~~group~retail~~`

###### 6.1.2.4.5 Example 5

Input:

`lnr[part="a", entity="osric_\&_vale", ledger="fa", period="fy2025", other="leased\.vehicles"]`

Output:

`lnm:/a:osric_%26_vale:fa:fy2025::~~~~~~leased.vehicles`

The quoted ampersand is written `%26`, from Table 6-1. The quoted full stop in `other` is written as a full stop.

#### 6.1.3 Unbinding a Path to an LNR

This section defines the procedure that unbinds a path to an LNR. The procedure is the reverse of the binding procedure, with one exception: a path cannot show whether a value string was written in upper or lower case, so the unbound LNR has lower-case values.

A product that unbinds a path MUST reject the path if a component holds a character that Section 6.1.1 does not allow, or a percent code that Table 6-1 and Table 6-2 do not list. The one exception is `%2d` as a whole component or packed field, which Section 6.1.2.1.1 defines.

##### 6.1.3.1 Summary of algorithm

The procedure that unbinds a path `p` has the following steps:

1. Make sure that `p` begins with `lnm:/`, and remove the prefix.
2. Split the rest at each colon. If there are more than six components, reject the path.
3. For each of the first five components, decode it as the reverse of Sections 6.1.2.1.1 and 6.1.2.1.2, and set the attribute of that position in a new LNR.
4. If the sixth component begins with a tilde, unpack it into `legacy_code` and the five packed attributes. Otherwise, decode it into `legacy_code`.
5. Return the LNR.

##### 6.1.3.2 Pseudocode for algorithm

```
function unbind_path(p)
;; Unbinds a path p to an LNR.
  if substr(p, 0, 5) != "lnm:/" then error("prefix") endif
  parts := split(substr(p, 5, strlen(p)), ":")
  if count(parts) > 6 then error("too many components") endif
  names := ("part", "entity", "ledger", "period", "adjustment")
  w := empty_lnr()
  for i from 0 to min(count(parts), 5) - 1 do
    w := with_value(w, names[i], decode_path_value(parts[i]))
  end
  if count(parts) = 6 then
    if substr(parts[5], 0, 1) = "~" then
      w := unpack(parts[5], w)
    else
      w := with_value(w, "legacy_code", decode_path_value(parts[5]))
    endif
  endif
  return w
end

function unpack(s, w)
;; Unpacks a packed sixth component into w.
  fields := split(substr(s, 1, strlen(s)), "~")
  if count(fields) != 6 then error("packed component") endif
  names := ("legacy_code", "basis", "framework", "segment", "currency", "other")
  for i from 0 to 5 do
    w := with_value(w, names[i], decode_path_value(fields[i]))
  end
  return w
end

function decode_path_value(s)
;; Converts a path component or field back to an LNR value.
  if s = "" then return ANY endif
  if s = "-" then return NA endif
  if s = "%2d" then return "\-" endif
  result := ""
  idx := 0
  while idx < strlen(s) do
    c := substr(s, idx, idx+1)
    if is_alphanum(c) or c = "_" then
      result := strcat(result, to_lower(c))
      idx := idx + 1
    elsif c = "-" or c = "." then
      result := strcat(result, "\", c)
      idx := idx + 1
    elsif c = "%" then
      code := substr(s, idx, idx+3)
      if code = "%f1" then
        result := strcat(result, "?")
      elsif code = "%f2" then
        result := strcat(result, "*")
      else
        result := strcat(result, "\", reverse_table_6_1(code))
      endif
      idx := idx + 3
    else
      error("character not allowed in path")
    endif
  end
  return result
end
```

The function `reverse_table_6_1(code)` returns the character that Table 6-1 maps to `code`, and raises an error for any other code. The code `%2d` is handled before the loop, because it is valid only as a whole component or field. The procedure does not check here that special characters are only at the start or end of a value: the call to `with_value` checks the rules of Section 5.3 and rejects the value if they are broken.

##### 6.1.3.3 Examples of unbinding a path to an LNR

###### 6.1.3.3.1 Example 1

Input: `lnm:/r:tallow_ridge:gl:fy2025:close`

Output: `lnr[part="r", entity="tallow_ridge", ledger="gl", period="fy2025", adjustment="close"]`

###### 6.1.3.3.2 Example 2

Input: `lnm:/l:kestrel_freight:ap:2025-07::~~~~~eur~`

Output: `lnr[part="l", entity="kestrel_freight", ledger="ap", period="2025\-07", currency="eur"]`

The empty fields of the packed component are ANY, so the LNR does not list them.

###### 6.1.3.3.3 Example 3

Input: `lnm:/x::gl:2025-q%f1:-`

Output: `lnr[part="x", ledger="gl", period="2025\-q?", adjustment=NA]`

###### 6.1.3.3.4 Example 4

Input: `lnm:/A:Tallow_Ridge:GL`

Output: `lnr[part="a", entity="tallow_ridge", ledger="gl"]`

The procedure converts the letters to lower case.

###### 6.1.3.3.5 Example 5

Input: `lnm:/a:osric_%26_vale:fa:fy2025::~~~~~~leased.vehicles`

Output: `lnr[part="a", entity="osric_\&_vale", ledger="fa", period="fy2025", other="leased\.vehicles"]`

###### 6.1.3.3.6 Example 6

Input: `lnm:/r:tallow_ridge:gl:fy2025:close:4017`

Output: `lnr[part="r", entity="tallow_ridge", ledger="gl", period="fy2025", adjustment="close", legacy_code="4017"]`

The sixth component does not begin with a tilde, so it is a legacy code: here, the old account number 4017.

###### 6.1.3.3.7 Example 7

Input: `lnm:/r:tallow_ridge:gl:20%f125`

Output: error. The special character `%f1` decodes to an unquoted question mark in the middle of the value `"20?25"`, which Section 5.3.2 does not allow.

###### 6.1.3.3.8 Example 8

Input: `lnm:/r:tallow_ridge:gl:fy2025:close:~~accrual~~`

Output: error. The packed component holds four fields, and the procedure requires six.
### 6.2 Label String Binding

The label string binding writes an LNR as a string with one component for each attribute. It holds every attribute without packing, and it keeps the case of letters. New records SHOULD use this binding.

#### 6.2.1 Syntax for Label String Binding

A label string has the following form:

`lnm:1.0:` *part* `:` *entity* `:` *ledger* `:` *period* `:` *adjustment* `:` *legacy_code* `:` *basis* `:` *framework* `:` *segment* `:` *currency* `:` *other*

Figure 6-2 gives the grammar of the label string binding.

Figure 6-2: Label string grammar

```
label       = "lnm:1.0:" field 10(":" field)
field       = "*" / "-" / 1*( ALPHA / DIGIT / "_" / "-" / "." / "?" / "*" / pair )
pair        = "\" VCHAR
```

The grammar shows only which characters each field can hold. A label string that the grammar accepts can still break the rules of Section 5.3.

Every label string begins with the prefix `lnm:1.0:`, which states the version of this report. A label string MUST have all eleven components, including the trailing ones. A component that holds the logical value ANY is written as a single asterisk, and a component that holds the logical value NA is written as a single hyphen.

Within a component, letters, digits and the underscore are written as themselves. Any other character of the value string is written with its quoting backslash, with two exceptions: a quoted hyphen and a quoted full stop are written without the backslash, unless the hyphen or the full stop is the only character of the component. Special characters are written as themselves, without a backslash.

The following are valid label strings:

```
lnm:1.0:r:tallow_ridge:gl:fy2025:close:*:*:*:*:*:*
lnm:1.0:l:kestrel_freight:ap:2025-07:*:*:*:*:*:eur:*
lnm:1.0:x:*:gl:2025-q?:-:*:*:*:*:*:*
lnm:1.0:a:osric_\&_vale:fa:fy2025:*:*:*:*:*:*:leased.vehicles
```

The following are not valid label strings:

```
lnm:1.0:r:tallow_ridge:gl          (too few components)
lnm:2.0:r:tallow_ridge:gl:fy2025:close:*:*:*:*:*:*   (wrong version)
lnm:1.0:r:tallow ridge:gl:fy2025:close:*:*:*:*:*:*   (a space is not allowed)
```

#### 6.2.2 Binding an LNR to a Label String

This section defines the procedure that binds an LNR to a label string.

##### 6.2.2.1 Summary of algorithm

The procedure that binds an LNR `w` to a label string has the following steps:

1. Start with the prefix `lnm:1.0:`.
2. For each of the eleven attributes, in the order of Section 6.2.1, get the value from `w`. Write ANY as `*`, write NA as `-`, and write a value string with the rules of Section 6.2.1.
3. Join the components with colons and add them to the prefix.
4. Return the result.

The procedure keeps the case of letters.

##### 6.2.2.2 Pseudocode for algorithm

```
function bind_to_label(w)
;; Binds an LNR w to the label string binding.
  names := ("part", "entity", "ledger", "period", "adjustment", "legacy_code",
            "basis", "framework", "segment", "currency", "other")
  result := "lnm:1.0"
  for each a in names do
    v := value_of(w, a)
    if v = ANY then
      s := "*"
    elsif v = NA then
      s := "-"
    else
      s := drop_safe_backslashes(v)
    endif
    result := strcat(result, ":", s)
  end
  return result
end

function drop_safe_backslashes(s)
;; Removes the backslash before a quoted hyphen or full stop,
;; and keeps every other character as it is.
  result := ""
  idx := 0
  while idx < strlen(s) do
    c := substr(s, idx, idx+1)
    if c = "\" then
      d := substr(s, idx+1, idx+2)
      if (d = "-" or d = ".") and strlen(s) > 2 then
        result := strcat(result, d)
      else
        result := strcat(result, c, d)
      endif
      idx := idx + 2
    else
      result := strcat(result, c)
      idx := idx + 1
    endif
  end
  return result
end
```

##### 6.2.2.3 Examples of binding an LNR to a label string

###### 6.2.2.3.1 Example 1

Input: `lnr[part="r", entity="tallow_ridge", ledger="gl", period="fy2025", adjustment="close"]`

Output: `lnm:1.0:r:tallow_ridge:gl:fy2025:close:*:*:*:*:*:*`

###### 6.2.2.3.2 Example 2

Input: `lnr[part="l", entity="kestrel_freight", ledger="ap", period="2025\-07", currency="eur"]`

Output: `lnm:1.0:l:kestrel_freight:ap:2025-07:*:*:*:*:*:eur:*`

The quoted hyphen in the period is written without its backslash.

###### 6.2.2.3.3 Example 3

Input: `lnr[part="x", ledger="gl", period="2025\-q?", adjustment=NA]`

Output: `lnm:1.0:x:*:gl:2025-q?:-:*:*:*:*:*:*`

###### 6.2.2.3.4 Example 4

Input: `lnr[part="a", entity="osric_\&_vale", ledger="fa", period="fy2025", other="leased\.vehicles"]`

Output: `lnm:1.0:a:osric_\&_vale:fa:fy2025:*:*:*:*:*:*:leased.vehicles`

The quoted ampersand keeps its backslash. The quoted full stop does not.

###### 6.2.2.3.5 Example 5

Input: `lnr[part="r", entity="Tallow_Ridge", ledger="gl"]`

Output: `lnm:1.0:r:Tallow_Ridge:gl:*:*:*:*:*:*:*:*`

The case of the entity is kept.

#### 6.2.3 Unbinding a Label String to an LNR

This section defines the procedure that unbinds a label string to an LNR. A label string holds every attribute, so the procedure returns the same LNR that was bound, with no exceptions.

A product that unbinds a label string MUST reject it if it does not have exactly eleven components after the prefix, or if a component breaks the rules of Section 6.1.1.

##### 6.2.3.1 Summary of algorithm

The procedure that unbinds a label string `s` has the following steps:

1. Make sure that `s` begins with `lnm:1.0:`, and remove the prefix.
2. Split the rest at each colon that is not quoted. To find them, read the string from the start, and treat a backslash and the character after it as one pair. A colon inside a pair is quoted. If there are not exactly eleven components, reject the string.
3. For each component, in order: if it is a single asterisk, the value is ANY; if it is a single hyphen, the value is NA; otherwise, add a backslash before each unquoted hyphen and each unquoted full stop, and use the result as the value string.
4. Set each value in a new LNR, and return the LNR.

A colon that is part of a value string is quoted, so the procedure does not split the string at it. A product MAY also accept a quoted hyphen or a quoted full stop inside a longer value, or an unquoted full stop as a whole value, and it reads them the same way as the canonical form.

##### 6.2.3.2 Pseudocode for algorithm

```
function unbind_label(s)
;; Unbinds a label string s to an LNR.
  if substr(s, 0, 8) != "lnm:1.0:" then error("prefix") endif
  parts := split_unquoted(substr(s, 8, strlen(s)), ":")
  if count(parts) != 11 then error("component count") endif
  names := ("part", "entity", "ledger", "period", "adjustment", "legacy_code",
            "basis", "framework", "segment", "currency", "other")
  w := empty_lnr()
  for i from 0 to 10 do
    w := with_value(w, names[i], decode_label_value(parts[i]))
  end
  return w
end

function decode_label_value(s)
;; Converts one label string component back to an LNR value.
  if s = "*" then return ANY endif
  if s = "-" then return NA endif
  result := ""
  idx := 0
  while idx < strlen(s) do
    c := substr(s, idx, idx+1)
    if c = "\" then
      result := strcat(result, substr(s, idx, idx+2))
      idx := idx + 2
    elsif c = "-" or c = "." then
      result := strcat(result, "\", c)
      idx := idx + 1
    else
      result := strcat(result, c)
      idx := idx + 1
    endif
  end
  return result
end
```

The function `split_unquoted(s, ":")` reads `s` from the start, treats a backslash and the character after it as one pair, and splits `s` at each colon that is not inside a pair.

##### 6.2.3.3 Examples of unbinding a label string to an LNR

###### 6.2.3.3.1 Example 1

Input: `lnm:1.0:r:tallow_ridge:gl:fy2025:close:*:*:*:*:*:*`

Output: `lnr[part="r", entity="tallow_ridge", ledger="gl", period="fy2025", adjustment="close"]`

###### 6.2.3.3.2 Example 2

Input: `lnm:1.0:x:*:gl:2025-q?:-:*:*:*:*:*:*`

Output: `lnr[part="x", ledger="gl", period="2025\-q?", adjustment=NA]`

###### 6.2.3.3.3 Example 3

Input: `lnm:1.0:a:osric_\&_vale:fa:fy2025:*:*:*:*:*:*:leased.vehicles`

Output: `lnr[part="a", entity="osric_\&_vale", ledger="fa", period="fy2025", other="leased\.vehicles"]`

###### 6.2.3.3.4 Example 4

Input: `lnm:1.0:r:tallow_ridge:gl:fy2025:close:*:*:*:*:*`

Output: error. The string has ten components after the prefix, and the procedure requires eleven.

## 7 Conversions Between Bindings

A product sometimes needs to convert a name from one binding to the other, for example when it reads a Chart Code 0.9 code and writes a new record. This section defines the two conversions. Each conversion goes through the LNR, so that the rules of Section 5 are checked on the way.

### 7.1 Converting a Path to a Label String

To convert a path `p` to a label string, a product SHALL unbind `p` with the procedure of Section 6.1.3 and bind the result with the procedure of Section 6.2.2:

```
function path_to_label(p)
  return bind_to_label(unbind_path(p))
end
```

The label string that results has lower-case letters, because the path binding does not keep case.

### 7.2 Converting a Label String to a Path

To convert a label string `s` to a path, a product SHALL unbind `s` with the procedure of Section 6.2.3 and bind the result with the procedure of Section 6.1.2:

```
function label_to_path(s)
  return bind_to_path(unbind_label(s))
end
```

This conversion loses the case of letters. A product that converts a label string to a path SHOULD warn the user when the label string holds upper-case letters. A product MAY refuse the conversion in that case, if its documentation says so.

A product SHOULD NOT convert a name from one binding to the other and back again as a way to make the name lower case. The better way is to set the values in lower case when the product builds the LNR.

## Appendix A: References

### A.1 Normative references

[RFC2119] Bradner, S., *Key words for use in RFCs to Indicate Requirement Levels*, RFC 2119, March 1997.

[ELSG-0102] Example Ledger Standards Group, *Ledger Naming 1.0: Name Matching*, ELSG Report 0102 (draft). Normative for products that compare names.

### A.2 Informative references

[ELSG-0103] Example Ledger Standards Group, *Ledger Naming 1.0: Dictionary*, ELSG Report 0103 (draft).

[ELSG-0104] Example Ledger Standards Group, *Ledger Naming 1.0: Applicability*, ELSG Report 0104 (draft).

[CC09] Example Ledger Standards Group, *Chart Code 0.9*, working draft.

## Appendix B: Change Log

Second public draft to final, June 2025:

- Section 4.3 and Table 4-1 were added, to state the duties of each role.
- The `framework` attribute was added, and the order of the packed fields was changed to put `framework` after `basis`.
- The path codes for special characters were changed to `%f1` and `%f2`, because several ledger systems refused the earlier codes in account fields.
- Example 8 of Section 6.1.3.3 was added.

First public draft to second public draft:

- The label string binding was added.
- The `segment` attribute was split from `other`.
- Many changes to wording.

## Appendix C: Implementation Notes

This appendix is informative. It gives advice to the authors of products that read and write names. The statements in it do not add to the requirements of Sections 4 to 7, except where a key word of Section 1.3 is used.

### C.1 Storing names

A product MAY store names in either binding. A product that stores many names in a database MAY also store each attribute in a column of its own, next to the binding, so that a query can select names by attribute without unbinding each one. When it does, it is wise to write the columns and the binding in the same transaction, so that they cannot differ.

The label string is usually longer than the path, because it always has eleven components. A product that has a short field for account identifiers MAY use the path binding for that field. Such a product SHOULD check that packing does not make the path longer than the field, and report an error when it does. Truncating a path changes its meaning.

Writing the path binding is OPTIONAL for a product that only exchanges names with partners that use the label string binding. Such a product still has to unbind paths that it receives, as Section 4.1 requires, but it MAY decline to write them.

### C.2 Showing names to people

A name in either binding is hard for a person to read. A product MAY show a name as a list of attributes and values, as a sentence built from the values, or as the title that the record of names gives it. A product MAY hide the attributes that have the value ANY. It is better to show an attribute that has the value NA, because NA tells the reader that the attribute has no meaning, which is not the same as any value.

A product MAY let a person edit a name as a list of attributes. When it does, it helps to check each value against Section 5.3 while the person types, and to show the binding that will be stored before the person saves the name.

Translations of attribute names into other languages are OPTIONAL. A product that shows translated attribute names MUST still store and exchange the attribute names of Section 5.2.

### C.3 Patterns and single names

A name that uses special characters, or the value ANY, states a pattern that covers many account classes. A name that uses neither identifies one account class. Some tasks need a single name, such as labelling a posting. Other tasks need a pattern, such as stating that a control applies to all revenue accounts of a group.

A product MAY accept a pattern wherever it accepts a name. A product that labels postings SHOULD accept only single names for that task. It helps the user when the product explains why a pattern was refused.

The matching report defines how a pattern is compared with a single name. This appendix does not repeat it. As a short guide: the value ANY matches every value, NA matches only NA, and a value string with special characters matches the strings that the pattern describes.

### C.4 Legacy codes

Many organizations hold thousands of Chart Code 0.9 codes. A product MAY convert them in one batch, or it MAY convert each code when it is next used. A batch conversion is faster to check, because a person can review the whole list at once. A conversion on use spreads the work, but the list of names grows over months and is harder to review.

A product that converts Chart Code 0.9 codes SHOULD keep the old account number in the `legacy_code` attribute for at least one full fiscal year after the conversion. After that, it MAY set `legacy_code` back to ANY.

Keeping the old account numbers in the record of names is OPTIONAL, but it helps auditors who compare the records of the year before the conversion with the records after it.

### C.5 Case of letters

The path binding does not keep the case of letters, and the label string binding does. Section 5.3.2 asks for value strings in lower case, so in most records this difference has no effect. It matters when an organization uses upper-case letters in entity names, for example to match the registered form of the name.

An organization MAY use upper-case letters in value strings if all its partners use the label string binding. An organization that exchanges paths SHOULD use lower case only, because a path cannot carry upper-case letters back to the label string form.

### C.6 Versions of this report

The prefix of the label string states the version of this report. A later version MAY add attributes, and it MAY add values to the lists of Section 5.3.3. A product that reads a label string with a later version than it knows SHOULD report that it cannot read it, and it does not guess the meaning of the extra components.

Support for earlier drafts of this report is OPTIONAL. The second public draft used the codes `%e1` and `%e2` for special characters in paths. A product MAY offer a separate legacy import mode that accepts those codes in paths written before June 2025, and records each one it accepts. Outside that mode, Section 6.1.3 applies and the codes are rejected.

### C.7 Testing a product

An organization that tests a product against this report MAY use the test vectors of Appendix E. The vectors cover the rules of Section 5.3.2, each row of Table 6-1 and Table 6-2, the value that is only a quoted hyphen, packing, and the error cases of Sections 6.1.3 and 6.2.3.

A test MAY also bind an LNR, unbind the result, and compare the two LNRs. For the label string binding the two are the same. For the path binding they are the same when the LNR has only lower-case letters.

Testing with real ledger data is OPTIONAL, but it often finds values that the test vectors do not cover, such as entity names with unusual characters.

## Appendix D: Names for a Sample Chart of Accounts

This appendix is informative. It shows the names that a small trading company, Tallow Ridge Trading, gives to the accounts of its chart for fiscal year 2025, on the accrual basis, in euro. The account numbers and titles are the company's own. The names in the last two columns are built with the procedures of Section 6, and the table is meant to be read as a whole: it is one worked example of a conversion, and its rows do not state separate duties.

Table D-1: Sample chart of accounts with names

| Number | Title | Label string | Path |
| --- | --- | --- | --- |
| 1000 | Cash at bank | `lnm:1.0:a:tallow_ridge:gl:fy2025:close:1000:accrual:*:*:eur:*` | `lnm:/a:tallow_ridge:gl:fy2025:close:~1000~accrual~~~eur~` |
| 1010 | Petty cash | `lnm:1.0:a:tallow_ridge:gl:fy2025:close:1010:accrual:*:*:eur:*` | `lnm:/a:tallow_ridge:gl:fy2025:close:~1010~accrual~~~eur~` |
| 1100 | Trade receivables | `lnm:1.0:a:tallow_ridge:ar:fy2025:close:1100:accrual:*:*:eur:*` | `lnm:/a:tallow_ridge:ar:fy2025:close:~1100~accrual~~~eur~` |
| 1110 | Allowance for doubtful receivables | `lnm:1.0:a:tallow_ridge:ar:fy2025:close:1110:accrual:*:*:eur:*` | `lnm:/a:tallow_ridge:ar:fy2025:close:~1110~accrual~~~eur~` |
| 1200 | Inventory, raw materials | `lnm:1.0:a:tallow_ridge:inv:fy2025:close:1200:accrual:*:*:eur:raw.materials` | `lnm:/a:tallow_ridge:inv:fy2025:close:~1200~accrual~~~eur~raw.materials` |
| 1210 | Inventory, finished goods | `lnm:1.0:a:tallow_ridge:inv:fy2025:close:1210:accrual:*:*:eur:finished.goods` | `lnm:/a:tallow_ridge:inv:fy2025:close:~1210~accrual~~~eur~finished.goods` |
| 1300 | Prepaid rent | `lnm:1.0:a:tallow_ridge:gl:fy2025:close:1300:accrual:*:*:eur:prepaid.rent` | `lnm:/a:tallow_ridge:gl:fy2025:close:~1300~accrual~~~eur~prepaid.rent` |
| 1500 | Land | `lnm:1.0:a:tallow_ridge:fa:fy2025:close:1500:accrual:*:*:eur:land` | `lnm:/a:tallow_ridge:fa:fy2025:close:~1500~accrual~~~eur~land` |
| 1510 | Buildings | `lnm:1.0:a:tallow_ridge:fa:fy2025:close:1510:accrual:*:*:eur:buildings` | `lnm:/a:tallow_ridge:fa:fy2025:close:~1510~accrual~~~eur~buildings` |
| 1520 | Vehicles | `lnm:1.0:a:tallow_ridge:fa:fy2025:close:1520:accrual:*:*:eur:vehicles` | `lnm:/a:tallow_ridge:fa:fy2025:close:~1520~accrual~~~eur~vehicles` |
| 1530 | Office equipment | `lnm:1.0:a:tallow_ridge:fa:fy2025:close:1530:accrual:*:*:eur:office.equipment` | `lnm:/a:tallow_ridge:fa:fy2025:close:~1530~accrual~~~eur~office.equipment` |
| 1590 | Accumulated depreciation | `lnm:1.0:a:tallow_ridge:fa:fy2025:close:1590:accrual:*:*:eur:accumulated.depreciation` | `lnm:/a:tallow_ridge:fa:fy2025:close:~1590~accrual~~~eur~accumulated.depreciation` |
| 2000 | Trade payables | `lnm:1.0:l:tallow_ridge:ap:fy2025:close:2000:accrual:*:*:eur:*` | `lnm:/l:tallow_ridge:ap:fy2025:close:~2000~accrual~~~eur~` |
| 2100 | Accrued wages | `lnm:1.0:l:tallow_ridge:gl:fy2025:close:2100:accrual:*:*:eur:accrued.wages` | `lnm:/l:tallow_ridge:gl:fy2025:close:~2100~accrual~~~eur~accrued.wages` |
| 2110 | Payroll taxes payable | `lnm:1.0:l:tallow_ridge:gl:fy2025:close:2110:accrual:*:*:eur:payroll.taxes` | `lnm:/l:tallow_ridge:gl:fy2025:close:~2110~accrual~~~eur~payroll.taxes` |
| 2200 | Sales tax payable | `lnm:1.0:l:tallow_ridge:gl:fy2025:close:2200:accrual:*:*:eur:sales.tax` | `lnm:/l:tallow_ridge:gl:fy2025:close:~2200~accrual~~~eur~sales.tax` |
| 2300 | Customer deposits | `lnm:1.0:l:tallow_ridge:ar:fy2025:close:2300:accrual:*:*:eur:deposits` | `lnm:/l:tallow_ridge:ar:fy2025:close:~2300~accrual~~~eur~deposits` |
| 2500 | Bank loan, long term | `lnm:1.0:l:tallow_ridge:gl:fy2025:close:2500:accrual:*:*:eur:bank.loan` | `lnm:/l:tallow_ridge:gl:fy2025:close:~2500~accrual~~~eur~bank.loan` |
| 2510 | Lease liabilities | `lnm:1.0:l:tallow_ridge:gl:fy2025:close:2510:accrual:*:*:eur:leases` | `lnm:/l:tallow_ridge:gl:fy2025:close:~2510~accrual~~~eur~leases` |
| 3000 | Share capital | `lnm:1.0:q:tallow_ridge:gl:fy2025:close:3000:accrual:*:*:eur:share.capital` | `lnm:/q:tallow_ridge:gl:fy2025:close:~3000~accrual~~~eur~share.capital` |
| 3100 | Retained earnings | `lnm:1.0:q:tallow_ridge:gl:fy2025:close:3100:accrual:*:*:eur:retained.earnings` | `lnm:/q:tallow_ridge:gl:fy2025:close:~3100~accrual~~~eur~retained.earnings` |
| 3200 | Translation reserve | `lnm:1.0:q:tallow_ridge:gl:fy2025:close:3200:accrual:*:*:eur:translation.reserve` | `lnm:/q:tallow_ridge:gl:fy2025:close:~3200~accrual~~~eur~translation.reserve` |
| 4000 | Sales of goods | `lnm:1.0:r:tallow_ridge:gl:fy2025:close:4000:accrual:*:*:eur:goods` | `lnm:/r:tallow_ridge:gl:fy2025:close:~4000~accrual~~~eur~goods` |
| 4100 | Sales of services | `lnm:1.0:r:tallow_ridge:gl:fy2025:close:4100:accrual:*:*:eur:services` | `lnm:/r:tallow_ridge:gl:fy2025:close:~4100~accrual~~~eur~services` |
| 4200 | Rental income | `lnm:1.0:r:tallow_ridge:gl:fy2025:close:4200:accrual:*:*:eur:rental` | `lnm:/r:tallow_ridge:gl:fy2025:close:~4200~accrual~~~eur~rental` |
| 4300 | Interest income | `lnm:1.0:r:tallow_ridge:gl:fy2025:close:4300:accrual:*:*:eur:interest` | `lnm:/r:tallow_ridge:gl:fy2025:close:~4300~accrual~~~eur~interest` |
| 4900 | Gain on disposal of assets | `lnm:1.0:r:tallow_ridge:fa:fy2025:close:4900:accrual:*:*:eur:disposal.gain` | `lnm:/r:tallow_ridge:fa:fy2025:close:~4900~accrual~~~eur~disposal.gain` |
| 5000 | Cost of goods sold | `lnm:1.0:x:tallow_ridge:gl:fy2025:close:5000:accrual:*:*:eur:cost.of.sales` | `lnm:/x:tallow_ridge:gl:fy2025:close:~5000~accrual~~~eur~cost.of.sales` |
| 6000 | Wages and salaries | `lnm:1.0:x:tallow_ridge:gl:fy2025:close:6000:accrual:*:*:eur:wages` | `lnm:/x:tallow_ridge:gl:fy2025:close:~6000~accrual~~~eur~wages` |
| 6100 | Rent | `lnm:1.0:x:tallow_ridge:gl:fy2025:close:6100:accrual:*:*:eur:rent` | `lnm:/x:tallow_ridge:gl:fy2025:close:~6100~accrual~~~eur~rent` |
| 6200 | Utilities | `lnm:1.0:x:tallow_ridge:gl:fy2025:close:6200:accrual:*:*:eur:utilities` | `lnm:/x:tallow_ridge:gl:fy2025:close:~6200~accrual~~~eur~utilities` |
| 6300 | Travel | `lnm:1.0:x:tallow_ridge:gl:fy2025:close:6300:accrual:*:*:eur:travel` | `lnm:/x:tallow_ridge:gl:fy2025:close:~6300~accrual~~~eur~travel` |
| 6400 | Depreciation | `lnm:1.0:x:tallow_ridge:fa:fy2025:close:6400:accrual:*:*:eur:depreciation` | `lnm:/x:tallow_ridge:fa:fy2025:close:~6400~accrual~~~eur~depreciation` |
| 6500 | Bank charges | `lnm:1.0:x:tallow_ridge:gl:fy2025:close:6500:accrual:*:*:eur:bank.charges` | `lnm:/x:tallow_ridge:gl:fy2025:close:~6500~accrual~~~eur~bank.charges` |
| 6600 | Audit fees | `lnm:1.0:x:tallow_ridge:gl:fy2025:close:6600:accrual:*:*:eur:audit.fees` | `lnm:/x:tallow_ridge:gl:fy2025:close:~6600~accrual~~~eur~audit.fees` |
| 6700 | Insurance | `lnm:1.0:x:tallow_ridge:gl:fy2025:close:6700:accrual:*:*:eur:insurance` | `lnm:/x:tallow_ridge:gl:fy2025:close:~6700~accrual~~~eur~insurance` |
| 7000 | Interest expense | `lnm:1.0:x:tallow_ridge:gl:fy2025:close:7000:accrual:*:*:eur:interest` | `lnm:/x:tallow_ridge:gl:fy2025:close:~7000~accrual~~~eur~interest` |
| 7100 | Foreign exchange losses | `lnm:1.0:x:tallow_ridge:gl:fy2025:close:7100:accrual:*:*:eur:fx.losses` | `lnm:/x:tallow_ridge:gl:fy2025:close:~7100~accrual~~~eur~fx.losses` |

Each name keeps the old account number in `legacy_code`, as Appendix C.4 suggests for the first year after a conversion. The `other` attribute separates accounts that share a type and a ledger. Accounts that the ledger already separates, such as trade receivables and trade payables, need no `other` value.

## Appendix E: Test Vectors

This appendix is informative. Each vector gives an LNR and the two bindings that the procedures of Section 6 produce for it, or a binding and the error that unbinding it gives. Section C.7 describes how to use them.

### E.1 Quoted characters

The vectors in this section cover each row of Table 6-1. Each LNR has one quoted character in the `entity` value.

```
lnr[part="a", entity="a\!b"]           lnm:/a:a%21b             lnm:1.0:a:a\!b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\"b"]           lnm:/a:a%22b             lnm:1.0:a:a\"b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\#b"]           lnm:/a:a%23b             lnm:1.0:a:a\#b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\$b"]           lnm:/a:a%24b             lnm:1.0:a:a\$b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\%b"]           lnm:/a:a%25b             lnm:1.0:a:a\%b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\&b"]           lnm:/a:a%26b             lnm:1.0:a:a\&b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\'b"]           lnm:/a:a%27b             lnm:1.0:a:a\'b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\(b"]           lnm:/a:a%28b             lnm:1.0:a:a\(b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\)b"]           lnm:/a:a%29b             lnm:1.0:a:a\)b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\*b"]           lnm:/a:a%2ab             lnm:1.0:a:a\*b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\+b"]           lnm:/a:a%2bb             lnm:1.0:a:a\+b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\,b"]           lnm:/a:a%2cb             lnm:1.0:a:a\,b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\-b"]           lnm:/a:a-b               lnm:1.0:a:a-b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\.b"]           lnm:/a:a.b               lnm:1.0:a:a.b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\/b"]           lnm:/a:a%2fb             lnm:1.0:a:a\/b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\:b"]           lnm:/a:a%3ab             lnm:1.0:a:a\:b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\;b"]           lnm:/a:a%3bb             lnm:1.0:a:a\;b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\<b"]           lnm:/a:a%3cb             lnm:1.0:a:a\<b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\=b"]           lnm:/a:a%3db             lnm:1.0:a:a\=b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\>b"]           lnm:/a:a%3eb             lnm:1.0:a:a\>b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\?b"]           lnm:/a:a%3fb             lnm:1.0:a:a\?b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\@b"]           lnm:/a:a%40b             lnm:1.0:a:a\@b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\[b"]           lnm:/a:a%5bb             lnm:1.0:a:a\[b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\\b"]           lnm:/a:a%5cb             lnm:1.0:a:a\\b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\]b"]           lnm:/a:a%5db             lnm:1.0:a:a\]b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\^b"]           lnm:/a:a%5eb             lnm:1.0:a:a\^b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\`b"]           lnm:/a:a%60b             lnm:1.0:a:a\`b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\{b"]           lnm:/a:a%7bb             lnm:1.0:a:a\{b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\|b"]           lnm:/a:a%7cb             lnm:1.0:a:a\|b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\}b"]           lnm:/a:a%7db             lnm:1.0:a:a\}b:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\~b"]           lnm:/a:a%7eb             lnm:1.0:a:a\~b:*:*:*:*:*:*:*:*:*
```

### E.2 Special characters, logical values and edge cases

```
lnr[part="r", period="2025\-q?"]                     lnm:/r:::2025-q%f1                 lnm:1.0:r:*:*:2025-q?:*:*:*:*:*:*:*
lnr[part="r", period="fy*"]                          lnm:/r:::fy%f2                     lnm:1.0:r:*:*:fy*:*:*:*:*:*:*:*
lnr[part="r", period="fy20??"]                       lnm:/r:::fy20%f1%f1                lnm:1.0:r:*:*:fy20??:*:*:*:*:*:*:*
lnr[part="r", period="fy1999"]                       lnm:/r:::fy1999                    lnm:1.0:r:*:*:fy1999:*:*:*:*:*:*:*
lnr[part="r", period="fy2100"]                       lnm:/r:::fy2100                    lnm:1.0:r:*:*:fy2100:*:*:*:*:*:*:*
lnr[part="r", entity="*trading"]                     lnm:/r:%f2trading                  lnm:1.0:r:*trading:*:*:*:*:*:*:*:*:*
lnr[part="x", adjustment=NA]                         lnm:/x::::-                        lnm:1.0:x:*:*:*:-:*:*:*:*:*:*
lnr[part="x", adjustment="adj12"]                    lnm:/x::::adj12                    lnm:1.0:x:*:*:*:adj12:*:*:*:*:*:*
lnr[ledger="gl"]                                     lnm:/::gl                          lnm:1.0:*:*:gl:*:*:*:*:*:*:*:*
lnr[part="a", segment=NA]                            lnm:/a:::::~~~~-~~                 lnm:1.0:a:*:*:*:*:*:*:*:-:*:*
lnr[part="l", basis="cash", currency="usd"]          lnm:/l:::::~~cash~~~usd~           lnm:1.0:l:*:*:*:*:*:cash:*:*:usd:*
lnr[part="q", legacy_code="4017", framework="group"] lnm:/q:::::~4017~~group~~~         lnm:1.0:q:*:*:*:*:4017:*:group:*:*:*
lnr[part="r", other="a\.b\.c"]                       lnm:/r:::::~~~~~~a.b.c             lnm:1.0:r:*:*:*:*:*:*:*:*:*:a.b.c
lnr[part="a", entity="\-"]                           lnm:/a:%2d                         lnm:1.0:a:\-:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="\."]                           lnm:/a:.                           lnm:1.0:a:\.:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="ab\\"]                         lnm:/a:ab%5c                       lnm:1.0:a:ab\\:*:*:*:*:*:*:*:*:*
lnr[part="a", entity="a\:b"]                         lnm:/a:a%3ab                       lnm:1.0:a:a\:b:*:*:*:*:*:*:*:*:*
```

### E.3 Error cases

```
lnm:/r:tallow_ridge:gl:20%f125                 error: special character not at the start or end of a value (Section 5.3.2)
lnm:/r::gl:%f1%f1                              error: value holds only special characters (Section 5.3.2)
lnm:/r:a%zzb:gl                                error: percent code not in Table 6-1 or Table 6-2
lnm:/a:a%2db                                   error: %2d is valid only as a whole component (Section 6.1.3)
lnm:/n:tallow_ridge:gl                         error: n is not a value of part (Section 5.3.3.1)
lnm:/al:tallow_ridge:gl                        error: al is not a value of part (Section 5.3.3.1)
lnm:/-:tallow_ridge:gl                         error: part is NA (Section 5.3.3.1)
lnm:/r:tallow_ridge:gl:%f1%f125                error: pattern matches no period form (Section 5.3.3.4)
lnm:/a:::fy%2a                                 error: quoted asterisk: fy* as text matches no period form (Section 5.3.3.4)
lnm:/a:::fy20%3f%3f                            error: quoted question marks match no period form (Section 5.3.3.4)
lnm:/a::::adj0                                 error: adj0 is not a value of adjustment (Section 5.3.3.5)
lnm:/r:tallow_ridge:gl:fy2025:close:~1~2~3     error: packed component does not have six fields
lnm:/r:x:gl:fy2025:close:old:more              error: more than six components
lnm:1.0:r:tallow_ridge:gl                      error: not eleven components after the prefix
lnm:1.1:r:*:*:*:*:*:*:*:*:*:*                  error: wrong prefix
lnm:1.0:r:a*b:*:*:*:*:*:*:*:*:*                error: special character not at the start or end of a value (Section 5.3.2)
lnm:1.0:r:*:*:*:*:*:*:*:*:*:*:*                error: not eleven components after the prefix
lnm:1.0:r:café:*:*:*:*:*:*:*:*:*               error: character outside printable ASCII (Section 5.3.2)
lnm:1.0:r:*:*:*:*:*:*:*:*:US1:*                error: currency is not three lower-case letters (Section 5.3.3.10)
```
