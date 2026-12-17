from klib.speech import voiced


def test_domains_are_spelled_for_voice_only():
    s = "Các nguồn gồm wxf.ca, xqipu.com và các bản sách trên xiangqiqipu.com."
    v = voiced(s)
    assert "wxf.ca" not in v and ".com" not in v and "chấm xê a" in v
    assert "xiêng chi chi pu" in v and "ích qui pu chấm com" in v
    assert voiced("Không có tên miền, chỉ 3 số 1.5.") == "Không có tên miền, chỉ 3 số 1.5."
