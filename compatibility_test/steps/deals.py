def steps(c):
    c("deals_ping")
    old = 1700000000
    eur = c("currency_set", data={"code": "EUR", "base": True})
    usd = c("currency_set", data={"code": "USD"})
    c("exchange_rate_set", data={"currency_sid": usd, "rate_micro": 1100000, "date": old})
    a = c("deal_set", data={"name": "A", "kind": "sale", "value": ["eur", 1000000000], "stage": "lead"})
    b = c("deal_set", data={"name": "B", "kind": "sale", "value": ["usd", 333333333], "stage": "proposal", "probability": 33})
    d = c("deal_set", data={"name": "C", "kind": "sale", "value": ["xyz", 5000000], "stage": "closing"})
    c("interaction_set", data={"channel": "call", "direction": "outbound", "subject": "Hi", "at": old, "deal_sids": [a]})
    c("deal_pipeline", req={})
    c("deal_pipeline", req={"kind": "sale", "owner_sid": "0001"})
    c("deal_stale", req={"days": 30})
    c("deal_move", req={"deal_sid": a, "stage": "negotiation", "note": "they said yes"})
    c("deal_move", req={"deal_sid": a, "stage": "won"})
    c("note_list_full")
    c("deal_close", req={"deal_sid": b, "won": False})
    c("deal_close", req={"deal_sid": b, "won": False, "reason": " too dear "})
    c("deal_close", req={"deal_sid": d, "won": True})
    c("deal_move", req={"deal_sid": b, "stage": "lead"})
    c("deal_move", req={"deal_sid": "zzzz", "stage": "lead"})
    c("deal_pipeline", req={})


def demo(c):
    c("deal_pipeline", req={})
    c("deal_stale", req={"days": 1})
    c("deal_stale", req={"days": 400})
