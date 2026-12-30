"""Parser tests on a tiny hand-made page with the same structure as AFL Tables."""

from afl.scrape import parse_season

PAGE = """
<table><tr><td><b>Round 1</td><td><b>Rnd Att: </b>85,016</td></tr></table>
<table>
<tr><td>Carlton</td><td><tt>9.10</tt></td><td> 64</td>
<td>Thu 21-Mar-2019 7:25 PM <b>Att: </b>85,016 <b>Venue:</b> <a>M.C.G.</a></td></tr>
<tr><td>Richmond</td><td><tt>17.13</tt></td><td> 115</td><td>Richmond won by 51 pts</td></tr>
</table>
<table><tr><td><b>Finals</td></tr></table>
<table><tr><td><b>Grand Final</td></tr></table>
<table>
<tr><td>Richmond</td><td><tt>17.12</tt></td><td> 114</td>
<td>Sat 28-Sep-2019 2:30 PM <b>Att: </b>100,014 <b>Venue:</b> <a>M.C.G.</a></td></tr>
<tr><td>Greater Western Sydney</td><td><tt>3.7</tt></td><td> 25</td><td>Richmond won by 89 pts</td></tr>
</table>
"""


def test_parses_home_and_away_match():
    first = parse_season(PAGE, 2019)[0]
    assert first["round"] == "Round 1"
    assert (first["home_team"], first["away_team"]) == ("Carlton", "Richmond")
    assert (first["home_score"], first["away_score"]) == (64, 115)
    assert first["attendance"] == 85016
    assert first["venue"] == "M.C.G."


def test_finals_get_their_own_round_label():
    rows = parse_season(PAGE, 2019)
    assert len(rows) == 2
    assert rows[1]["round"] == "Grand Final"
