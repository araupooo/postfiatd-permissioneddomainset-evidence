# Claim index — PermissionedDomainSet

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:819-822`; `format_required_present_optional_absent` | format ok (create shape) | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:821; src/libxrpl/protocol/STTx.cpp:90-94`; `format_required_absent_rejected` | format_rejected (modelling label, no TER) | verified |
| C3 | `include/xrpl/protocol/detail/transactions.macro:820-821`; `format_optional_present_ok` | format ok (modify shape) | verified |
| C4 | `include/xrpl/protocol/detail/transactions.macro:817; src/xrpld/app/tx/detail/Transactor.h:416-420`; `gate_permissioneddomains_off_tem_disabled` | temDISABLED | verified |
| C5 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:31-35; src/xrpld/app/tx/detail/Transactor.h:422-423`; `gate_credentials_off_tem_disabled` | temDISABLED | verified |
| C6 | `src/xrpld/app/tx/detail/Transactor.h:419-423`; `gate_both_off_macro_feature_first` | temDISABLED (macro branch) | verified |
| C7 | `include/xrpl/protocol/detail/transactions.macro:817; src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:34`; `gate_both_on_passes` | gate passes | verified |
| C8 | `src/xrpld/app/tx/detail/Transactor.h:419-428`; `gate_off_precedes_flag_and_array` | temDISABLED, later stages not reached | verified |
| C9 | `src/xrpld/app/tx/detail/Transactor.h:298-299; include/xrpl/protocol/TxFlags.h:62-63`; `flags_zero_pass` | tesSUCCESS | verified |
| C10 | `include/xrpl/protocol/TxFlags.h:62-63`; `flags_fully_canonical_sig_pass` | tesSUCCESS | verified |
| C11 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_with_batch_feature_pass` | tesSUCCESS | verified |
| C12 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C13 | `src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_low_bit_invalid` | temINVALID_FLAG | verified |
| C14 | `src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_all_bits_invalid` | temINVALID_FLAG | verified |
| C15 | `src/libxrpl/ledger/CredentialHelpers.cpp:279-284`; `preflight_empty_array` | temARRAY_EMPTY | verified |
| C16 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:40-45; src/libxrpl/ledger/CredentialHelpers.cpp:317`; `preflight_one_credential_ok` | tesSUCCESS | verified |
| C17 | `include/xrpl/protocol/Protocol.h:251; src/libxrpl/ledger/CredentialHelpers.cpp:279`; `preflight_ten_credentials_ok` | tesSUCCESS | verified |
| C18 | `src/libxrpl/ledger/CredentialHelpers.cpp:279-284`; `preflight_eleven_too_large` | temARRAY_TOO_LARGE | verified |
| C19 | `src/libxrpl/ledger/CredentialHelpers.cpp:279-296`; `preflight_size_precedes_invalid_issuer` | temARRAY_TOO_LARGE (size branch) | verified |
| C20 | `src/libxrpl/ledger/CredentialHelpers.cpp:290-296`; `preflight_zero_issuer_invalid_account` | temINVALID_ACCOUNT_ID | verified |
| C21 | `src/libxrpl/ledger/CredentialHelpers.cpp:299-305`; `preflight_credential_type_empty_malformed` | temMALFORMED | verified |
| C22 | `include/xrpl/protocol/Protocol.h:244; src/libxrpl/ledger/CredentialHelpers.cpp:300`; `preflight_credential_type_64_ok` | tesSUCCESS | verified |
| C23 | `src/libxrpl/ledger/CredentialHelpers.cpp:300-305`; `preflight_credential_type_65_malformed` | temMALFORMED | verified |
| C24 | `src/libxrpl/ledger/CredentialHelpers.cpp:308-314`; `preflight_duplicate_pair_malformed` | temMALFORMED (duplicate branch) | verified |
| C25 | `src/libxrpl/ledger/CredentialHelpers.cpp:308`; `preflight_same_issuer_different_type_ok` | tesSUCCESS | verified |
| C26 | `src/libxrpl/ledger/CredentialHelpers.cpp:308`; `preflight_same_type_different_issuer_ok` | tesSUCCESS | verified |
| C27 | `src/libxrpl/ledger/CredentialHelpers.cpp:299-314`; `preflight_early_invalid_masks_later_duplicate` | temMALFORMED (type-size branch) | verified |
| C28 | `src/libxrpl/ledger/CredentialHelpers.cpp:288-314`; `preflight_duplicate_masks_later_invalid` | temMALFORMED (duplicate branch) | verified |
| C29 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:47-49`; `preflight_zero_domain_id_malformed` | temMALFORMED | verified |
| C30 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:47-51`; `preflight_nonzero_domain_id_ok` | tesSUCCESS | verified |
| C31 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:40-49`; `preflight_array_error_precedes_zero_domain` | temARRAY_EMPTY (array branch) | verified |
| C32 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:57-60`; `preclaim_account_missing_tef_internal` | tefINTERNAL | verified |
| C33 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:59-67`; `preclaim_account_missing_precedes_no_issuer` | tefINTERNAL (account branch) | verified |
| C34 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:62-67`; `preclaim_first_issuer_missing_no_issuer` | tecNO_ISSUER | verified |
| C35 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:63-67`; `preclaim_second_issuer_missing_no_issuer` | tecNO_ISSUER | verified |
| C36 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:62-80`; `preclaim_all_issuers_exist_create_ok` | tesSUCCESS | verified |
| C37 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:70-75`; `preclaim_domain_missing_no_entry` | tecNO_ENTRY | verified |
| C38 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:76-77`; `preclaim_domain_owner_mismatch_no_permission` | tecNO_PERMISSION | verified |
| C39 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:62-75`; `preclaim_no_issuer_precedes_domain_missing` | tecNO_ISSUER | verified |
| C40 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:74-77`; `preclaim_domain_missing_precedes_owner_check` | tecNO_ENTRY (domain branch) | verified |
| C41 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:70-80`; `preclaim_modify_owner_match_ok` | tesSUCCESS | verified |
| C42 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:87-89`; `apply_owner_missing_tef_internal` | tefINTERNAL, no effects | verified |
| C43 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:112-142`; `apply_create_success_effects` | tesSUCCESS, insert effect last | verified |
| C44 | `src/libxrpl/ledger/CredentialHelpers.cpp:263-274; src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:91-100`; `apply_create_sorted_order` | sorted stored array | verified |
| C45 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:116-120`; `apply_create_reserve_exact_ok` | tesSUCCESS | verified |
| C46 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:119-120`; `apply_create_reserve_one_below_insufficient` | tecINSUFFICIENT_RESERVE | verified |
| C47 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:131-134`; `apply_create_dir_full` | tecDIR_FULL, no insert | verified |
| C48 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:136-139`; `apply_create_owner_count_increment_one` | owner count +1 | verified |
| C49 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:102-111`; `apply_modify_success_no_reserve_check` | tesSUCCESS, no reserve branch | verified |
| C50 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:105-108`; `apply_modify_domain_missing_tef_internal` | tefINTERNAL | verified |
| C51 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:91-110`; `apply_modify_sorted_no_owner_count_change` | sorted replace + update only | verified |
| C52 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:62-67`; `flow_preclaim_failure_no_apply_effects` | tecNO_ISSUER, no effects | verified |
| C53 | `src/libxrpl/ledger/CredentialHelpers.cpp:267-272`; `make_sorted_duplicate_returns_empty` | empty set | verified |
| C54 | `src/xrpld/app/tx/detail/InvariantCheck.cpp:1724-1754`; `invariant_shape_sorted_unique_bounded` | sorted, unique, 1..10 | verified |
| C55 | `src/xrpld/app/tx/detail/PermissionedDomainSet.cpp:31-142`; `flow_create_end_to_end` | tesSUCCESS with insert effect | verified |
