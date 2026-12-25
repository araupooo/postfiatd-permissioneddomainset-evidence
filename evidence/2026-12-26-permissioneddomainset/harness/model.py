#!/usr/bin/env python3
"""Synthetic branch model of PermissionedDomainSet at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
dual feature gates and the base flag mask in generic preflight, the
transactor's own preflight (credential-array check, then zero DomainID),
its preclaim, and doApply create/modify effects. Result strings are the
TER names used by that source; "format_rejected" is a modelling label for
construction rejection where the source produces no TER.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
UNIVERSAL_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF  # base getFlagsMask
MAX_CREDS = 10
MAX_CT = 64
ZERO = "0" * 64
TX_FIELDS = (("sfDomainID", "soeOPTIONAL"),
             ("sfAcceptedCredentials", "soeREQUIRED"))


def format_check(present):
    for name, style in TX_FIELDS:
        if style == "soeREQUIRED" and name not in present:
            return "format_rejected"
    return "format_ok"


def gates(pd_on, cred_on):
    """Macro feature first, then checkExtraFeatures; both temDISABLED."""
    if not pd_on:
        return ("temDISABLED", "featurePermissionedDomains")
    if not cred_on:
        return ("temDISABLED", "featureCredentials_extra")
    return ("tesSUCCESS", "ok")


def flag_check(flags, feature_batch=True):
    if flags & UNIVERSAL_MASK:
        return "temINVALID_FLAG"
    if flags & TF_INNER_BATCH_TXN and not feature_batch:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def check_array(creds):
    """creds: list of (issuer, credential_type_bytes). Returns (result, branch)."""
    if not creds:
        return ("temARRAY_EMPTY", "empty")
    if len(creds) > MAX_CREDS:
        return ("temARRAY_TOO_LARGE", "too_large")
    seen = set()
    for issuer, ct in creds:
        if not issuer or issuer == ZERO:
            return ("temINVALID_ACCOUNT_ID", "zero_issuer")
        if len(ct) == 0 or len(ct) > MAX_CT:
            return ("temMALFORMED", "credential_type_size")
        if (issuer, ct) in seen:
            return ("temMALFORMED", "duplicate")
        seen.add((issuer, ct))
    return ("tesSUCCESS", "ok")


def own_preflight(creds, domain_id=None):
    result, branch = check_array(creds)
    if result != "tesSUCCESS":
        return (result, branch)
    if domain_id is not None and domain_id == ZERO:
        return ("temMALFORMED", "zero_domain_id")
    return ("tesSUCCESS", "ok")


def preclaim(account_exists, creds, existing_issuers, domain_id=None,
             domain_exists=False, domain_owner_matches=False):
    if not account_exists:
        return ("tefINTERNAL", "account_missing")
    for issuer, _ct in creds:
        if issuer not in existing_issuers:
            return ("tecNO_ISSUER", "issuer_missing:" + issuer)
    if domain_id is not None:
        if not domain_exists:
            return ("tecNO_ENTRY", "domain_missing")
        if not domain_owner_matches:
            return ("tecNO_PERMISSION", "domain_owner_mismatch")
    return ("tesSUCCESS", "ok")


def make_sorted(creds):
    out = set()
    for pair in creds:
        if pair in out:
            return ()
        out.add(pair)
    return tuple(sorted(out))


def do_apply(owner_exists=True, creds=(("A", b"x"),), domain_id=None,
             domain_exists=True, balance=100, reserve_for_next=100,
             dir_insert_ok=True, owner_count=2, sequence=7):
    if not owner_exists:
        return ("tefINTERNAL", ())
    sorted_creds = make_sorted(creds)
    label = ",".join("%s:%s" % (i, c.decode()) for i, c in sorted_creds)
    if domain_id is not None:
        if not domain_exists:
            return ("tefINTERNAL", ())
        return ("tesSUCCESS",
                ("replace_accepted_credentials[" + label + "]", "update_domain"))
    if balance < reserve_for_next:
        return ("tecINSUFFICIENT_RESERVE", ())
    effects = ["create_domain(owner,seq=%d)" % sequence,
               "set_accepted_credentials[" + label + "]"]
    if not dir_insert_ok:
        return ("tecDIR_FULL", tuple(effects))
    effects += ["dir_insert_owner_dir", "set_owner_node",
                "owner_count_%d_to_%d" % (owner_count, owner_count + 1),
                "insert_domain"]
    return ("tesSUCCESS", tuple(effects))


def flow(pd_on=True, cred_on=True, flags=0, feature_batch=True,
         creds=(("A", b"x"),), domain_id=None, **kw):
    result, _ = gates(pd_on, cred_on)
    if result != "tesSUCCESS":
        return (result, ())
    result = flag_check(flags, feature_batch)
    if result != "tesSUCCESS":
        return (result, ())
    result, _ = own_preflight(list(creds), domain_id)
    if result != "tesSUCCESS":
        return (result, ())
    result, _ = preclaim(kw.pop("account_exists", True), list(creds),
                         kw.pop("existing_issuers", {"A", "B", "C"}),
                         domain_id, kw.pop("domain_exists", True),
                         kw.pop("domain_owner_matches", True))
    if result != "tesSUCCESS":
        return (result, ())
    return do_apply(creds=tuple(creds), domain_id=domain_id, **kw)


def check(case, detail, condition):
    return {"case": case, "detail": detail, "pass": bool(condition)}


def run_cases():
    cases = []
    add = cases.append
    ten = [("I%d" % i, b"t") for i in range(10)]
    eleven = ten + [("I10", b"t")]

    add(check("format_required_present_optional_absent",
              "sfAcceptedCredentials present, sfDomainID absent: create shape",
              format_check({"sfAcceptedCredentials"}) == "format_ok"))
    add(check("format_required_absent_rejected",
              "sfAcceptedCredentials absent: construction rejects, no TER",
              format_check({"sfDomainID"}) == "format_rejected"))
    add(check("format_optional_present_ok",
              "both fields present: modify shape",
              format_check({"sfDomainID", "sfAcceptedCredentials"}) == "format_ok"))
    add(check("gate_permissioneddomains_off_tem_disabled",
              "featurePermissionedDomains off -> temDISABLED",
              gates(False, True) == ("temDISABLED", "featurePermissionedDomains")))
    add(check("gate_credentials_off_tem_disabled",
              "featureCredentials off in checkExtraFeatures -> temDISABLED",
              gates(True, False) == ("temDISABLED", "featureCredentials_extra")))
    add(check("gate_both_off_macro_feature_first",
              "both off: macro feature branch reported first",
              gates(False, False)[1] == "featurePermissionedDomains"))
    add(check("gate_both_on_passes", "both features on -> gate passes",
              gates(True, True)[0] == "tesSUCCESS"))
    add(check("gate_off_precedes_flag_and_array",
              "gate off masks invalid flag and empty array",
              flow(pd_on=False, flags=1, creds=())[0] == "temDISABLED"))
    add(check("flags_zero_pass", "flags=0 passes base universal mask",
              flag_check(0) == "tesSUCCESS"))
    add(check("flags_fully_canonical_sig_pass",
              "tfFullyCanonicalSig alone passes",
              flag_check(TF_FULLY_CANONICAL_SIG) == "tesSUCCESS"))
    add(check("flags_inner_batch_with_batch_feature_pass",
              "tfInnerBatchTxn with featureBatch on passes",
              flag_check(TF_INNER_BATCH_TXN, True) == "tesSUCCESS"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn with featureBatch off -> temINVALID_FLAG",
              flag_check(TF_INNER_BATCH_TXN, False) == "temINVALID_FLAG"))
    add(check("flags_low_bit_invalid", "flags=1 -> temINVALID_FLAG",
              flag_check(1) == "temINVALID_FLAG"))
    add(check("flags_all_bits_invalid", "flags=0xFFFFFFFF -> temINVALID_FLAG",
              flag_check(0xFFFFFFFF) == "temINVALID_FLAG"))

    add(check("preflight_empty_array", "0 credentials -> temARRAY_EMPTY",
              own_preflight([]) == ("temARRAY_EMPTY", "empty")))
    add(check("preflight_one_credential_ok", "1 credential passes",
              own_preflight([("A", b"x")])[0] == "tesSUCCESS"))
    add(check("preflight_ten_credentials_ok", "10 credentials (max) passes",
              own_preflight(ten)[0] == "tesSUCCESS"))
    add(check("preflight_eleven_too_large", "11 credentials -> temARRAY_TOO_LARGE",
              own_preflight(eleven) == ("temARRAY_TOO_LARGE", "too_large")))
    add(check("preflight_size_precedes_invalid_issuer",
              "11 entries including zero issuer: size branch first",
              own_preflight(eleven[:-1] + [(ZERO, b"t")])[1] == "too_large"))
    add(check("preflight_zero_issuer_invalid_account",
              "zero issuer -> temINVALID_ACCOUNT_ID",
              own_preflight([(ZERO, b"x")])
              == ("temINVALID_ACCOUNT_ID", "zero_issuer")))
    add(check("preflight_credential_type_empty_malformed",
              "empty credential type -> temMALFORMED",
              own_preflight([("A", b"")])[1] == "credential_type_size"))
    add(check("preflight_credential_type_64_ok",
              "64-byte credential type (max) passes",
              own_preflight([("A", b"x" * 64)])[0] == "tesSUCCESS"))
    add(check("preflight_credential_type_65_malformed",
              "65-byte credential type -> temMALFORMED",
              own_preflight([("A", b"x" * 65)])[0] == "temMALFORMED"))
    add(check("preflight_duplicate_pair_malformed",
              "exact duplicate (issuer,type) -> temMALFORMED duplicate",
              own_preflight([("A", b"x"), ("A", b"x")])
              == ("temMALFORMED", "duplicate")))
    add(check("preflight_same_issuer_different_type_ok",
              "same issuer, different types passes",
              own_preflight([("A", b"x"), ("A", b"y")])[0] == "tesSUCCESS"))
    add(check("preflight_same_type_different_issuer_ok",
              "same type, different issuers passes",
              own_preflight([("A", b"x"), ("B", b"x")])[0] == "tesSUCCESS"))
    add(check("preflight_early_invalid_masks_later_duplicate",
              "empty type at entry 1 reported before later duplicate",
              own_preflight([("A", b""), ("B", b"x"), ("B", b"x")])[1]
              == "credential_type_size"))
    add(check("preflight_duplicate_masks_later_invalid",
              "duplicate at entry 2 reported before zero issuer at entry 3",
              own_preflight([("A", b"x"), ("A", b"x"), (ZERO, b"y")])[1]
              == "duplicate"))
    add(check("preflight_zero_domain_id_malformed",
              "present zero sfDomainID -> temMALFORMED",
              own_preflight([("A", b"x")], ZERO)
              == ("temMALFORMED", "zero_domain_id")))
    add(check("preflight_nonzero_domain_id_ok",
              "present nonzero sfDomainID passes preflight",
              own_preflight([("A", b"x")], "ab" * 32)[0] == "tesSUCCESS"))
    add(check("preflight_array_error_precedes_zero_domain",
              "empty array reported before zero DomainID check",
              own_preflight([], ZERO)[1] == "empty"))

    add(check("preclaim_account_missing_tef_internal",
              "submitter account absent -> tefINTERNAL",
              preclaim(False, [("A", b"x")], {"A"})[0] == "tefINTERNAL"))
    add(check("preclaim_account_missing_precedes_no_issuer",
              "account check before issuer-existence loop",
              preclaim(False, [("Z", b"x")], set())[1] == "account_missing"))
    add(check("preclaim_first_issuer_missing_no_issuer",
              "first issuer account absent -> tecNO_ISSUER",
              preclaim(True, [("Z", b"x"), ("A", b"y")], {"A"})
              == ("tecNO_ISSUER", "issuer_missing:Z")))
    add(check("preclaim_second_issuer_missing_no_issuer",
              "second issuer absent -> tecNO_ISSUER naming that entry",
              preclaim(True, [("A", b"x"), ("Z", b"y")], {"A"})[1]
              == "issuer_missing:Z"))
    add(check("preclaim_all_issuers_exist_create_ok",
              "create shape, all issuers exist -> tesSUCCESS, no domain read",
              preclaim(True, [("A", b"x"), ("B", b"y")], {"A", "B"})
              == ("tesSUCCESS", "ok")))
    add(check("preclaim_domain_missing_no_entry",
              "modify shape, domain absent -> tecNO_ENTRY",
              preclaim(True, [("A", b"x")], {"A"}, "ab" * 32, False, False)
              == ("tecNO_ENTRY", "domain_missing")))
    add(check("preclaim_domain_owner_mismatch_no_permission",
              "domain owner != submitter -> tecNO_PERMISSION",
              preclaim(True, [("A", b"x")], {"A"}, "ab" * 32, True, False)[0]
              == "tecNO_PERMISSION"))
    add(check("preclaim_no_issuer_precedes_domain_missing",
              "issuer loop runs before domain existence check",
              preclaim(True, [("Z", b"x")], set(), "ab" * 32, False, False)[0]
              == "tecNO_ISSUER"))
    add(check("preclaim_domain_missing_precedes_owner_check",
              "missing domain branch before owner comparison",
              preclaim(True, [("A", b"x")], {"A"}, "ab" * 32, False, False)[1]
              == "domain_missing"))
    add(check("preclaim_modify_owner_match_ok",
              "modify shape, owner matches -> tesSUCCESS",
              preclaim(True, [("A", b"x")], {"A"}, "ab" * 32, True, True)[0]
              == "tesSUCCESS"))

    add(check("apply_owner_missing_tef_internal",
              "owner entry absent at apply -> tefINTERNAL, no effects",
              do_apply(owner_exists=False) == ("tefINTERNAL", ())))
    add(check("apply_create_success_effects",
              "create success effect sequence",
              do_apply()[1][-1] == "insert_domain" and do_apply()[0] == "tesSUCCESS"))
    add(check("apply_create_sorted_order",
              "credentials stored sorted by (issuer,type), not input order",
              "set_accepted_credentials[A:x,B:y]"
              in do_apply(creds=(("B", b"y"), ("A", b"x")))[1]))
    add(check("apply_create_reserve_exact_ok",
              "balance == reserve(ownerCount+1) passes (strict < check)",
              do_apply(balance=100, reserve_for_next=100)[0] == "tesSUCCESS"))
    add(check("apply_create_reserve_one_below_insufficient",
              "balance one below reserve -> tecINSUFFICIENT_RESERVE",
              do_apply(balance=99, reserve_for_next=100)
              == ("tecINSUFFICIENT_RESERVE", ())))
    add(check("apply_create_dir_full",
              "dirInsert failure -> tecDIR_FULL, no insert/owner-count effect",
              do_apply(dir_insert_ok=False)[0] == "tecDIR_FULL"
              and "insert_domain" not in do_apply(dir_insert_ok=False)[1]))
    add(check("apply_create_owner_count_increment_one",
              "owner count increments by exactly 1 on create",
              "owner_count_2_to_3" in do_apply(owner_count=2)[1]))
    add(check("apply_modify_success_no_reserve_check",
              "modify succeeds with balance below create reserve; no reserve branch",
              do_apply(domain_id="ab" * 32, balance=0, reserve_for_next=10**9)[0]
              == "tesSUCCESS"))
    add(check("apply_modify_domain_missing_tef_internal",
              "domain absent at apply modify -> tefINTERNAL",
              do_apply(domain_id="ab" * 32, domain_exists=False)
              == ("tefINTERNAL", ())))
    add(check("apply_modify_sorted_no_owner_count_change",
              "modify replaces with sorted array, update only, no owner-count",
              do_apply(domain_id="ab" * 32,
                       creds=(("B", b"y"), ("A", b"x")))[1]
              == ("replace_accepted_credentials[A:x,B:y]", "update_domain")))
    add(check("flow_preclaim_failure_no_apply_effects",
              "tecNO_ISSUER propagates, doApply never runs",
              flow(creds=(("Z", b"x"),), existing_issuers={"A"})
              == ("tecNO_ISSUER", ())))
    add(check("make_sorted_duplicate_returns_empty",
              "makeSorted duplicate pair returns empty set (preflight bars it in flow)",
              make_sorted([("A", b"x"), ("A", b"x")]) == ()))
    add(check("invariant_shape_sorted_unique_bounded",
              "stored shape: sorted, unique, 1..10 entries",
              len(make_sorted(ten)) == 10
              and list(make_sorted(ten)) == sorted(ten)))
    add(check("flow_create_end_to_end",
              "full modelled create flow -> tesSUCCESS with insert effect",
              flow()[0] == "tesSUCCESS" and flow()[1][-1] == "insert_domain"))
    return cases


def main():
    results = run_cases()
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    compact = json.dumps(results, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(compact.encode("utf-8")).hexdigest()
    payload = {"pin": PIN, "passed": passed, "total": total,
               "overall_pass": passed == total, "digest": digest,
               "cases": results,
               "note": "synthetic model; does not execute postfiatd"}
    sys.stdout.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    sys.stderr.write("synthetic model; does not execute postfiatd\n")
    sys.stderr.write("HARNESS %s: %d/%d cases passed\n"
                     % ("PASS" if passed == total else "FAIL", passed, total))
    sys.stderr.write("digest: %s\n" % digest)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
