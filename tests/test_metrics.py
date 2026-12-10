from pa_docbench.metrics import field_found, field_found_ignoring_spaces


def test_short_number_is_not_found_inside_a_longer_number():
    assert not field_found("importo di euro 12520", "252")


def test_short_number_is_found_as_a_whole_word():
    assert field_found("DETERMINA 252 DEL 21/01/2025", "252")


def test_code_is_not_found_inside_a_longer_code():
    assert not field_found("ATTO N. DD 66501", "DD 6650")


def test_value_ending_in_punctuation_is_found():
    assert field_found("AFFIDAMENTO DIRETTO M.E.P.A. AI SENSI", "AFFIDAMENTO DIRETTO M.E.P.A.")


def test_match_ignores_case_line_breaks_and_apostrophes():
    assert field_found("Fascicolo 6.4\nN.70/2022 dell’ente", "fascicolo 6.4 n.70/2022 dell'ente")


def test_value_with_accented_letter_is_found():
    assert field_found("PARCO POLISPORTIVO DELLA SPIANÀ FINANZIATI", "DELLA SPIANÀ")


def test_ignoring_spaces_accepts_a_value_glued_to_its_label_by_ocr():
    assert field_found_ignoring_spaces("CUPI35B22000160006- CIG", "I35B22000160006")
    assert not field_found("CUPI35B22000160006- CIG", "I35B22000160006")


def test_ignoring_spaces_accepts_spaces_lost_inside_the_value():
    assert field_found_ignoring_spaces("DETERMINA 252DEL21/01/2025", "252 del 21/01/2025")


def test_ignoring_spaces_still_rejects_wrong_characters():
    assert not field_found_ignoring_spaces("CUP I35B22000160O06", "I35B22000160006")
