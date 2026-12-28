def steps(c):
    c("system_health")
    c("system_whoami")
    c("system_mcp_info")
    c("system_counts")
    c("person_set", data={"name": "Ann"})
    c("note_set", data={"title": "x"})
    c("system_reindex")
    c("system_reset")
    c("system_counts")
    c("person_set", data={"name": "Bob"})


def demo(c):
    c("system_counts")
    c("system_reindex")
    c("company_find", name="Acme Robotics")
    c("system_demo_load")
    c("system_reset")
    c("system_counts")
