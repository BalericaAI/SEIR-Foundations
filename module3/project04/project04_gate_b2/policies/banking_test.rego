package seir.mcp

import rego.v1

base := {"principal": {"subject":"student1","issuer":"https://id.example.test","client_id":"student-client","scopes":["banking:read"],"roles":["ledger_observer"],"account_ids":[1001]},"request":{"tool":"get_account_summary","account_id":1001,"purpose":"investigation"}}

test_valid if {
    decision.allow with input as base
}

test_missing_scope if {
    deny_input := object.union(base, {"principal": object.union(base.principal,{"scopes":[]})})
    not decision.allow with input as deny_input
}

test_different_account if {
    deny_input := object.union(base, {"request":object.union(base.request,{"account_id":9999})})
    not decision.allow with input as deny_input
}

test_unknown_tool if {
    deny_input := object.union(base, {"request":object.union(base.request,{"tool":"transfer_funds"})})
    not decision.allow with input as deny_input
}
