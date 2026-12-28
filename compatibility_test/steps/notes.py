def steps(c):
    c("notes_ping")
    p = c("person_save", data={"name": "Ann"})
    a = c("note_set", data={"title": "first", "body": "one", "person_sids": [p]})
    b = c("note_set", data={"title": "second", "body": "two", "pinned": True, "person_sids": [p]})
    c("note_set", data={"title": "other", "body": "three"})
    c("item_notes", item={"kind": "person", "sid": p})
    c("item_notes", item={"kind": "note", "sid": a})
    c("item_notes", item={"kind": "segment", "sid": a})
    c("note_get", sid=b)
    c("note_delete", sid=b)
    c("note_get", sid=b)


def demo(c):
    for n in c("note_list_full"):
        for kind in ("person", "company", "deal", "instrument", "contract", "interaction", "transaction"):
            for sid in n.get(kind + "_sids", []):
                c("item_notes", item={"kind": kind, "sid": sid})
