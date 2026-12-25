# PermissionedDomainSet — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation
below was taken from a local checkout of that commit with `grep -n` / direct reading; no other source was used for
line numbers.

Labels: [FAKTA] is a fact read directly from the pinned source, with its citation (source-proven). [ANALISIS] is
modelled inference about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a
measured value. The accompanying harness (`harness/model.py`) is synthetic: it does not execute postfiatd, builds and
links no upstream code, and observes no ledger. It mirrors branch order only (modelled, not executed upstream).

## A1. Format, feature gates, and flags

- [FAKTA] The transaction type is `ttPERMISSIONED_DOMAIN_SET`, numeric type 62, handled by class
  `PermissionedDomainSet` (`include/xrpl/protocol/detail/transactions.macro:815`); the macro comment states it
  "creates or modifies a Permissioned Domain" (`include/xrpl/protocol/detail/transactions.macro:811`).
- [FAKTA] The macro entry marks the type `Delegation::delegatable`
  (`include/xrpl/protocol/detail/transactions.macro:816`), gates it on `featurePermissionedDomains`
  (`include/xrpl/protocol/detail/transactions.macro:817`), and assigns `noPriv`
  (`include/xrpl/protocol/detail/transactions.macro:818`).
- [FAKTA] The format lists exactly two transaction-specific fields: `{sfDomainID, soeOPTIONAL}` and
  `{sfAcceptedCredentials, soeREQUIRED}` (`include/xrpl/protocol/detail/transactions.macro:819-822`).
- [ANALISIS] Presence of `sfDomainID` is therefore the create/modify discriminator throughout preclaim and doApply;
  absence means create, presence means modify. The harness labels a missing required field `format_rejected`; that is
  a modelling label, not a TER from the source.
- [FAKTA] `sfDomainID` is UINT256 code 34 (`include/xrpl/protocol/detail/sfields.macro:220`),
  `sfAcceptedCredentials` is ARRAY code 28 (`include/xrpl/protocol/detail/sfields.macro:445`), `sfCredentialType` is
  VL code 31 (`include/xrpl/protocol/detail/sfields.macro:320`), `sfIssuer` is ACCOUNT code 4
  (`include/xrpl/protocol/detail/sfields.macro:327`), and `sfOwner` is ACCOUNT code 2
  (`include/xrpl/protocol/detail/sfields.macro:325`).
- [FAKTA] Transaction construction applies the type template and may throw (`src/libxrpl/protocol/STTx.cpp:90-94`); a
  missing required field is therefore rejected before any result code exists.
- [FAKTA] This type has a second, extra feature gate: `checkExtraFeatures` returns
  `ctx.rules.enabled(featureCredentials)` (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:31-35`).
- [FAKTA] Generic preflight first looks up the transaction's macro feature and returns `temDISABLED` when it is not
  enabled (`src/xrpld/app/tx/detail/Transactor.h:416-420`), then returns `temDISABLED` when `checkExtraFeatures`
  fails (`src/xrpld/app/tx/detail/Transactor.h:422-423`).
- [ANALISIS] Both gates must be on: `featurePermissionedDomains` alone is insufficient without `featureCredentials`,
  and vice versa. The macro gate is evaluated first, so with both off the macro branch fires; the observable code is
  `temDISABLED` either way.
- [FAKTA] `PermissionedDomains` is declared `Supported::yes` with `VoteBehavior::DefaultNo`
  (`include/xrpl/protocol/detail/features.macro:59`); `Credentials` is `Supported::yes` with
  `VoteBehavior::DefaultYes` (`include/xrpl/protocol/detail/features.macro:61`).
- [FAKTA] The transactor defines no `getFlagsMask` override (its header declares only `checkExtraFeatures`,
  `preflight`, `preclaim`, and `doApply`, `src/xrpld/app/tx/detail/PermissionedDomainSet.h:36-47`), so the base
  implementation applies; the base comment states it "always returns tfUniversalMask"
  (`src/xrpld/app/tx/detail/Transactor.h:298-299`).
- [FAKTA] `tfUniversal` is `tfFullyCanonicalSig | tfInnerBatchTxn` and `tfUniversalMask` is `~tfUniversal`
  (`include/xrpl/protocol/TxFlags.h:62-63`).
- [ANALISIS] No transaction-specific flag bit is therefore permitted: only the two universal bits can pass the mask.
- [ESTIMASI] `tfUniversal` evaluates to `0xC0000000`, so the mask evaluates to `0x3FFFFFFF`; flags `0x00000001` and
  `0xFFFFFFFF` intersect it, while `0x00000000` and `0x80000000` do not.
- [FAKTA] Generic `preflight0` returns `temINVALID_FLAG` when `ctx.tx.getFlags() & flagMask` is nonzero
  (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`), and `preflight1` separately returns `temINVALID_FLAG` when
  `tfInnerBatchTxn` is set but `featureBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`).
- [FAKTA] The class uses the `Normal` consequences factory (`src/xrpld/app/tx/detail/PermissionedDomainSet.h:30`).
- [FAKTA] The ledger entry is `ltPERMISSIONED_DOMAIN`, code `0x0082`
  (`include/xrpl/protocol/detail/ledger_entries.macro:470`), with required `sfOwner`, `sfSequence`,
  `sfAcceptedCredentials`, `sfOwnerNode`, `sfPreviousTxnID`, and `sfPreviousTxnLgrSeq`
  (`include/xrpl/protocol/detail/ledger_entries.macro:470-477`).
- [FAKTA] Ordering in generic dispatch is fixed: macro feature gate, extra-features check, `preflight1` (including
  the flag-mask check), then the transactor's `preflight`, then `preflight2`
  (`src/xrpld/app/tx/detail/Transactor.h:419-434`).

## A2. Preflight (own)

- [FAKTA] Own `preflight` first calls `credentials::checkArray` on `sfAcceptedCredentials` with
  `maxPermissionedDomainCredentialsArraySize` and returns any non-success result unchanged
  (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:40-45`).
- [FAKTA] `maxPermissionedDomainCredentialsArraySize` is 10 (`include/xrpl/protocol/Protocol.h:251`) and
  `maxCredentialTypeLength` is 64 (`include/xrpl/protocol/Protocol.h:244`).
- [FAKTA] Inside `checkArray`, an empty array returns `temARRAY_EMPTY` and size above the maximum returns
  `temARRAY_TOO_LARGE`, before any per-entry check (`src/libxrpl/ledger/CredentialHelpers.cpp:279-285`).
- [FAKTA] The per-entry loop then checks, in array order: a zero/invalid issuer returns `temINVALID_ACCOUNT_ID`
  (`src/libxrpl/ledger/CredentialHelpers.cpp:289-297`); an empty or over-64-byte credential type returns
  `temMALFORMED` (`src/libxrpl/ledger/CredentialHelpers.cpp:299-306`); a duplicate (issuer, credential type) pair,
  detected via a hash set, returns `temMALFORMED` (`src/libxrpl/ledger/CredentialHelpers.cpp:308-315`).
- [ANALISIS] Ordering consequences: size masks every per-entry defect; an early invalid entry masks a later
  duplicate; a duplicate masks a later invalid entry. Same issuer with different types, and same type with different
  issuers, are both accepted because the duplicate key is the pair.
- [ESTIMASI] Boundaries: 1 and 10 entries pass the size check, 0 and 11 fail; credential-type lengths 1 and 64 pass,
  0 and 65 fail.
- [FAKTA] Only after the array check does preflight read the optional domain: a present `sfDomainID` equal to zero
  returns `temMALFORMED` (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:47-49`); otherwise it returns
  `tesSUCCESS` (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:51`).
- [ANALISIS] An array defect therefore masks a zero DomainID, and a nonzero DomainID is not checked for existence or
  ownership here; those are preclaim matters. Issuer account existence is likewise not checked in preflight.

## A3. Preclaim

- [FAKTA] Step 1: if the submitter account entry does not exist, preclaim returns `tefINTERNAL`, a line the source
  marks `LCOV_EXCL_LINE` (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:57-60`).
- [FAKTA] Step 2: for each accepted credential in array order, if the issuer account entry does not exist, preclaim
  returns `tecNO_ISSUER` (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:62-68`).
- [ANALISIS] The first missing issuer in array order is the one that fires; later issuers are not examined.
- [FAKTA] Step 3 (modify shape only): when `sfDomainID` is present, the domain entry is read by
  `keylet::permissionedDomain(sfDomainID)`; a missing entry returns `tecNO_ENTRY`, and an entry whose `sfOwner`
  differs from the submitter returns `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:70-78`).
- [FAKTA] That keylet is `{ltPERMISSIONED_DOMAIN, domainID}` directly, with no hashing
  (`src/libxrpl/protocol/Indexes.cpp:598-601`).
- [FAKTA] Otherwise preclaim returns `tesSUCCESS` (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:80`). In the
  create shape no domain entry is read at all.
- [ANALISIS] Precedence: account-missing masks issuer-missing; issuer-missing masks both domain checks;
  domain-missing masks owner mismatch. No credential object itself is required to exist — only each issuer account.

## A4. Apply: common preparation and modify path

- [FAKTA] `doApply` peeks the owner account entry and returns `tefINTERNAL` (marked `LCOV_EXCL_LINE`) if absent
  (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:87-89`).
- [FAKTA] It then builds a sorted credential array: `credentials::makeSorted` collects (issuer, credential type)
  pairs into a `std::set` and returns an empty set on a duplicate pair
  (`src/libxrpl/ledger/CredentialHelpers.cpp:263-274`); each pair becomes an inner `sfCredential` object with
  `sfIssuer` and `sfCredentialType` set (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:91-100`).
- [ANALISIS] Stored order is therefore set order by (issuer, type), not transaction input order. The duplicate-empty
  return is unreachable through the modelled flow because preflight already rejects duplicates; the harness models it
  as a unit branch only.
- [FAKTA] Modify path: with `sfDomainID` present, the domain entry is peeked; absence returns `tefINTERNAL` (marked
  `LCOV_EXCL_LINE`), otherwise `sfAcceptedCredentials` is replaced wholesale with the sorted array and the entry is
  updated (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:102-111`).
- [ANALISIS] Modify performs no reserve check, no owner-count change, and no owner/sequence rewrite; the previous
  credential array is discarded entirely rather than merged.

## A5. Apply: create path and effects

- [FAKTA] Create path first checks reserve: balance from `sfBalance` must not be below
  `accountReserve(sfOwnerCount + 1)`, otherwise `tecINSUFFICIENT_RESERVE`
  (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:116-120`).
- [FAKTA] `accountReserve(ownerCount)` is `reserve + ownerCount * increment` (`include/xrpl/protocol/Fees.h:49-52`),
  so the check prices the account as if it already owned one more object.
- [ESTIMASI] The comparison is strict (`balance < reserve` fails): balance exactly equal to the computed reserve
  passes, one drop below fails. The harness uses abstract units for this boundary; no live fee values were measured.
- [FAKTA] The new entry key is `keylet::permissionedDomain(account_, sfSequence)`
  (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:122-123`), which hashes namespace, account, and sequence into an
  `ltPERMISSIONED_DOMAIN` key (`src/libxrpl/protocol/Indexes.cpp:590-595`).
- [ANALISIS] The domain ID of a created entry is thus determined by owner account and transaction sequence.
- [FAKTA] The entry is populated with `sfOwner`, `sfSequence`, and the sorted `sfAcceptedCredentials`
  (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:128-130`); a failed allocation returns `tefINTERNAL` (marked
  `LCOV_EXCL_LINE`, `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:124-126`).
- [FAKTA] It is inserted into the owner directory; a failed `dirInsert` returns `tecDIR_FULL` (marked
  `LCOV_EXCL_LINE`, `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:131-134`).
- [ANALISIS] On the `tecDIR_FULL` path neither the owner-count adjustment nor the entry insert below has run.
- [FAKTA] On success the entry records `sfOwnerNode` from the directory page, the owner count is adjusted by exactly
  +1, the entry is inserted, and `tesSUCCESS` is returned
  (`src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:136-142`).
- [ANALISIS] Negative space: this transactor never deletes a domain, never transfers value, never creates or checks
  a credential object, and never modifies any field other than `sfAcceptedCredentials` on the modify path.

## A6. Result codes, negative cases, invariant

- [FAKTA] `tesSUCCESS` is code 0 (`include/xrpl/protocol/TER.h:244`); `tecDIR_FULL` is 121
  (`include/xrpl/protocol/TER.h:287`), `tecNO_ISSUER` is 133 (`include/xrpl/protocol/TER.h:299`),
  `tecNO_PERMISSION` is 139 (`include/xrpl/protocol/TER.h:305`), `tecNO_ENTRY` is 140
  (`include/xrpl/protocol/TER.h:306`), and `tecINSUFFICIENT_RESERVE` is 141 (`include/xrpl/protocol/TER.h:307`).
- [FAKTA] `temMALFORMED` is -299 (`include/xrpl/protocol/TER.h:87`); `temDISABLED`, `temINVALID_ACCOUNT_ID`,
  `temARRAY_EMPTY`, and `temARRAY_TOO_LARGE` are tem-range codes (`include/xrpl/protocol/TER.h:114`,
  `include/xrpl/protocol/TER.h:119`, `include/xrpl/protocol/TER.h:140-141`); `tefINTERNAL` is a tef-range code
  (`include/xrpl/protocol/TER.h:173`).
- [ANALISIS] Complete negative-case map, in the order checks can first fire: missing required field (construction
  rejection, no TER); either feature off (`temDISABLED`); non-universal flag bit, or inner-batch bit without
  `featureBatch` (`temINVALID_FLAG`); empty array (`temARRAY_EMPTY`); over 10 entries (`temARRAY_TOO_LARGE`); zero
  issuer (`temINVALID_ACCOUNT_ID`); empty/overlong credential type or duplicate pair or zero DomainID
  (`temMALFORMED`); submitter account absent (`tefINTERNAL`); issuer account absent (`tecNO_ISSUER`); modify domain
  absent (`tecNO_ENTRY`); modify non-owner (`tecNO_PERMISSION`); owner absent at apply or modify domain absent at
  apply (`tefINTERNAL`); create reserve short (`tecINSUFFICIENT_RESERVE`); owner directory full (`tecDIR_FULL`).
- [ANALISIS] Three distinct conditions share `temMALFORMED` (type size, duplicate, zero DomainID) and three share
  `tefINTERNAL` (account absent in preclaim, owner absent at apply, domain absent at apply modify); the code alone
  does not identify which fired, but stage ordering does.
- [FAKTA] The `ValidPermissionedDomain` invariant finalize step applies to successful
  `ttPERMISSIONED_DOMAIN_SET` results and checks stored credential count nonzero, at most
  `maxPermissionedDomainCredentialsArraySize`, unique, and sorted
  (`src/xrpld/app/tx/detail/InvariantCheck.cpp:1713-1755`).
- [ANALISIS] Those invariant properties match exactly what preflight bounds plus `makeSorted` storage produce; the
  harness models the stored-shape property, not invariant enforcement itself.

## A7. Limitations (unproven / not executed)

- [ANALISIS] This report covers one transactor, its credential-array helper, and generic dispatch immediately around
  it. Fee claiming, sequence handling, signature validation, delegate permission contents, and invariant enforcement
  beyond the cited finalize checks are modelled only as ordering context, not analysed.
- [ANALISIS] The harness is a synthetic branch model: it does not execute postfiatd, does not serialize transactions,
  and observes no ledger, so it cannot evidence consensus, fee, or reserve behaviour. Reserve arithmetic is modelled
  in abstract units against the strict-inequality boundary only.
- [ANALISIS] Paths the source marks `LCOV_EXCL_LINE` (account absent in preclaim, owner/domain absent at apply,
  allocation failure, `tecDIR_FULL`) are modelled from the code text; no claim is made that upstream tests reach
  them, and allocation failure is not modelled as a harness case.
- [ANALISIS] The missing-required-field path produces no TER in the source; its harness label is a modelling label,
  flagged wherever it appears. Duplicate handling inside `makeSorted` is modelled as a unit branch and is
  unreachable after a passing preflight in the modelled flow.
- [FAKTA] All citations are to the single pinned commit named at the top; behaviour at any other commit is out of
  scope.
