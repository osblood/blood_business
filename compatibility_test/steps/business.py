import base64


def steps(c):
    c("business_ping")
    p = c("person_save", data={"name": "Ann"})
    c("change_request_file", req={"subject": "person", "subject_sid": p, "summary": "new name"})
    c("change_request_list_mine")
    c("change_request_set", data={"summary": "x", "status": "pending"})
    c("change_request_decide", req={"sid": "zzzz", "approve": True})
    c("change_request_withdraw", sid="zzzz")
    for data, sid in ((b"hello", p), (b"", p), (b"hello", " ")):
        c("attachment_upload", req={"kind": "person", "record_sid": sid, "name": "a.txt", "mime": "text/plain", "content_base64": base64.b64encode(data).decode()})
    c("attachment_list_full")
