package seir.mcp

import rego.v1

default decision := {"allow": false, "reason": "DEFAULT_DENY"}

allowed_tools := {"get_account_summary", "get_transaction_history"}

# Source of truth for roles and accounts is the verified access token, never a tool argument.
valid_principal if {
    input.principal.subject != ""
    input.principal.issuer != ""
    input.principal.client_id != ""
}

valid_scope if {
    "banking:read" in input.principal.scopes
}

valid_role if {
    "ledger_observer" in input.principal.roles
}

valid_role if {
    "fraud_investigator" in input.principal.roles
}

account_access if {
    input.request.account_id in input.principal.account_ids
}

allowed if {
    valid_principal
    valid_scope
    valid_role
    account_access
    input.request.tool in allowed_tools
    input.request.purpose in {"investigation", "audit", "operations"}
}

decision := {"allow": true, "reason": "PERMITTED"} if {
    allowed
}
