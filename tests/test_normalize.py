from pa_docbench.normalize import normalize


def test_curly_apostrophe_becomes_straight():
    assert normalize("dell’appalto") == "dell'appalto"


def test_newline_becomes_single_space():
    assert normalize("CIG\nB876C95CE3") == "cig b876c95ce3"


def test_uppercase_becomes_lowercase():
    assert normalize("AFFIDAMENTO Diretto") == "affidamento diretto"


def test_en_and_em_dashes_become_plain_hyphens():
    assert normalize("EDIFICI MONUMENTALI – ARENA — LOTTO") == "edifici monumentali - arena - lotto"
