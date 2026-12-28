def steps(c):
    c("system_health")
    c("system_whoami")
    c("system_mcp_info")
    c("system_counts")
    c("person_save", data={"name": "Ann"})
    c("note_set", data={"title": "x", "body": "y"})
    c("system_reindex")
    c("system_reset")
    c("system_counts")
    c("person_save", data={"name": "Bob"})


def demo(c):
    c("system_counts")
    c("system_reindex")
    c("company_find", params={"name": {"op": "contains", "value": "acme robotics"}})
    c("system_demo_load")
    c("system_reset")
    c("system_counts")
