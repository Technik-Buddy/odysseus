"""German exact-read regression tests; never call an email or other tool."""
import json
from src.turn_contract import (
    _german_read_operation, requested_capabilities,
    selected_tools_for_request, required_read_operation_for_request,
)

READ_CASES = [
    ("Zeige mir meine fünf neuesten E-Mails.", "email", "list_emails", {"folder": "INBOX", "max_results": 5}, 5),
    ("Bitte zeig mir die 3 letzten Mails!", "email", "list_emails", {"folder": "INBOX", "max_results": 3}, 3),
    ("Zeige mir meine fuenf neuesten E-Mails", "email", "list_emails", {"folder": "INBOX", "max_results": 5}, 5),
    ("Zeige meinen Posteingang", "email", "list_emails", {"folder": "INBOX", "max_results": 10}, 10),
    ("Zeige meine ungelesenen E-Mails", "email", "list_emails", {"folder": "INBOX", "unread_only": True}, None),
    ("Letzte E-Mail von ExampleVendor", "email", "search_emails", {"folder": "INBOX", "query": "ExampleVendor", "max_results": 10}, None),
    ("Zeige meine E-Mail-Konten", "email", "list_email_accounts", {}, None),
    ("Zeige meine Notizen", "notes", "manage_notes", {"action": "list"}, None),
    ("Zeige meinen Kalender", "calendar", "manage_calendar", {"action": "list_events"}, None),
    ("Zeige meine Aufgaben", "tasks", "manage_tasks", {"action": "list"}, None),
    ("Zeige meine Dokumente", "documents", "manage_documents", {"action": "list"}, None),
    ("Zeige meine gespeicherten Erinnerungen", "memory", "manage_memory", {"action": "list"}, None),
    ("Zeige meine Kontakte", "contacts", "manage_contact", {"action": "list"}, None),
    ("Zeige meine Skills", "skills", "manage_skills", {"action": "list"}, None),
]
PROHIBITIONS = ["Sende keine E-Mails", "Lösche keine E-Mails", "Versende nichts", "Archiviere keine Mails"]
UNMATCHED = [
    'Erkläre mir, was E-Mails sind.',
    'Was bedeutet "Zeige meine Notizen"?',
    'Übersetze: Zeige mir meine fünf neuesten E-Mails.',
    'Zeige mir meine fünf neuesten E-Mails. Sende eine Antwort.',
    'Zeige meine E-Mails nicht.',
    'Zeige mir meine 0 neuesten E-Mails.',
    'Zeige mir meine 999 neuesten E-Mails.',
    'Letzte E-Mail von ExampleVendor und sende sie weiter',
    'Check my email',
]


def test_exact_german_reads():
    for message, family, tool, args, limit in READ_CASES:
        operation = required_read_operation_for_request(message)
        assert operation is not None, message
        assert (operation.tool, dict(operation.args), operation.max_items) == (tool, args, limit), message
        assert requested_capabilities(message) == {family}, message
        assert selected_tools_for_request(message) == {tool}, message


def test_german_pure_prohibitions():
    for message in PROHIBITIONS:
        assert requested_capabilities(message) == set(), message
        assert selected_tools_for_request(message) == set(), message
        assert required_read_operation_for_request(message) is None, message


def test_new_parser_does_not_consume_ambiguous_requests():
    for message in UNMATCHED:
        assert _german_read_operation(message) is None, message


def test_request_authority_in_full_installation():
    from src.agent_runtime.authority import create_request_authority, ExactOperation
    from src.tool_policy import ToolPolicy
    for message, family, tool, args, limit in READ_CASES:
        grant = create_request_authority(message)
        names = {g.tool for g in grant.grants}
        assert names == {tool, "ask_user", "update_plan"}, (message, names)
        assert grant.permits(ExactOperation.normalize(tool, json.dumps(args))), message
        for denied in ("send_email", "delete_email", "archive_email", "bash", "web_search"):
            assert not grant.permits(ExactOperation.normalize(denied, "{}")), (message, denied)
        if "action" in args:
            assert not grant.permits(ExactOperation.normalize(tool, '{"action":"delete"}')), message
        if tool == "list_emails" and "max_results" in args:
            changed = dict(args, max_results=args["max_results"] + 1)
            assert not grant.permits(ExactOperation.normalize(tool, json.dumps(changed))), message
        blocked = create_request_authority(message, policy=ToolPolicy(disabled_tools=frozenset({tool})))
        assert not blocked.permits(ExactOperation.normalize(tool, json.dumps(args))), message
    for message in PROHIBITIONS:
        grant = create_request_authority(message)
        assert {g.tool for g in grant.grants} == {"ask_user", "update_plan"}, message
    assert requested_capabilities("Check my email") == {"email"}
    assert required_read_operation_for_request("List my latest three inbox emails with sender and subject.").max_items == 3


def test_german_list_default_variants():
    from src.agent_runtime.authority import create_request_authority, ExactOperation
    from src.tool_policy import ToolPolicy
    message = "Zeige mir meine 5 neuesten E-Mails."
    authority = create_request_authority(message, owner="test_user")
    def permits(args, tool="mcp__email__list_emails", auth=authority):
        return auth.permits(ExactOperation.normalize(tool, json.dumps(args)))
    for mask in range(8):
        args = {"max_results": 5}
        if mask & 1:
            args["folder"] = "INBOX"
        if mask & 2:
            args["unread_only"] = False
        if mask & 4:
            args["unresponded_only"] = False
        assert permits(args), args
    for args in (
        {}, {"max_results": 100}, {"max_results": 6}, {"max_results": 4},
        {"max_results": "5"}, {"max_results": 5.0},
        {"max_results": 5, "folder": "Sent"},
        {"max_results": 5, "account": "other"},
        {"max_results": 5, "unread_only": True},
        {"max_results": 5, "unresponded_only": True},
        {"max_results": 5, "unread_only": 0},
        {"max_results": 5, "date_from": "2026-01-01"},
        {"max_results": 5, "extra": False},
    ):
        assert not permits(args), args
    for tool in ("send_email", "delete_email", "read_email", "search_emails"):
        assert not permits({"max_results": 5}, tool), tool
    assert not permits({"max_results": 5}, auth=authority.restrict(ToolPolicy(disable_mcp=True)))
    assert not permits({"max_results": 5}, auth=authority.restrict(ToolPolicy(disabled_tools=frozenset({"list_emails"}))))
    unread = create_request_authority("Zeige meine ungelesenen E-Mails", owner="test_user")
    assert not permits({"max_results": 5}, auth=unread)
    print("OK: V1.1 equivalent inbox defaults and denied variants")


def test_v12_unread_and_search():
    from src.agent_runtime.authority import create_request_authority, ExactOperation
    from src.tool_policy import ToolPolicy
    from src.turn_contract import _german_search_schema, resolve_turn_contract
    unread = create_request_authority("Zeige meine ungelesenen E-Mails.", owner="test_user")
    def permits(auth, tool, args):
        return auth.permits(ExactOperation.normalize(tool, json.dumps(args)))
    for mask in range(8):
        args = {"unread_only": True}
        if mask & 1:
            args["folder"] = "INBOX"
        if mask & 2:
            args["max_results"] = 20
        if mask & 4:
            args["unresponded_only"] = False
        assert permits(unread, "mcp__email__list_emails", args), args
    for args in ({}, {"unread_only": False}, {"unread_only": 1},
                 {"unread_only": True, "max_results": 100},
                 {"unread_only": True, "max_results": 5},
                 {"unread_only": True, "max_results": "20"},
                 {"unread_only": True, "folder": "Sent"},
                 {"unread_only": True, "account": "other"},
                 {"unread_only": True, "unresponded_only": True},
                 {"unread_only": True, "date_from": "2026-01-01"}):
        assert not permits(unread, "mcp__email__list_emails", args), args
    request = "Letzte E-Mail von ExampleVendor."
    op = required_read_operation_for_request(request)
    search = create_request_authority(request, owner="test_user")
    tool = "mcp__email__search_emails"
    exact = {"folder": "INBOX", "query": "ExampleVendor", "max_results": 10}
    assert permits(search, tool, exact)
    for args in ({"query": "ExampleVendor", "max_results": 10},
                 {"query": "examplevendor", "max_results": 10},
                 dict(exact, folder="Sent"), dict(exact, query="other"),
                 dict(exact, max_results=100), dict(exact, account="other"),
                 dict(exact, folders=["INBOX", "Sent"])):
        assert not permits(search, tool, args), args
    for auth in (unread, search):
        for name in ("send_email", "delete_email", "archive_email", "mark_email_read"):
            assert not permits(auth, name, {})
    for folder_key in ("folder", "folders"):
        schema = {"type": "function", "function": {"name": tool, "description": "Search emails",
            "parameters": {"type": "object", "properties": {
                "query": {"type": "string"}, "max_results": {"type": "integer"},
                folder_key: {"type": "string" if folder_key == "folder" else "array"},
                "account": {"type": "string"}}, "required": ["query"]}}}
        before = json.dumps(schema)
        changed = _german_search_schema(schema, op, request)
        params = changed["function"]["parameters"]
        assert set(params["required"]) == set(exact)
        assert params["additionalProperties"] is False
        assert {k: v["enum"][0] for k, v in params["properties"].items()} == exact
        assert json.dumps(schema) == before
        assert _german_search_schema(schema, op, "Search emails for ExampleVendor") == schema
        contract = resolve_turn_contract(capabilities={"email"}, schemas=[schema],
            policy=ToolPolicy(), selected_tools={"search_emails"}, message=request)
        assert contract.schemas() == [changed], contract.audit()
    print("OK: V1.2 unread defaults and exact inbox search schema")


if __name__ == "__main__":
    test_exact_german_reads()
    test_german_pure_prohibitions()
    test_new_parser_does_not_consume_ambiguous_requests()
    test_request_authority_in_full_installation()
    test_german_list_default_variants()
    test_v12_unread_and_search()
    print("OK: German read contracts, negative cases, exact authority and existing English cases")
