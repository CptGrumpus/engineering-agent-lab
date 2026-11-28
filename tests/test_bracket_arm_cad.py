"""Study 4 part 2: the bolted bracket arm (models/cad/bracket_arm.py) against hand volumes, clearances and the
analysed model's dimensions."""
import pytest

pytest.importorskip("cadquery")

from models.cad import bracket_arm as BA  # noqa: E402


def volume(w) -> float:
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps

    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(w.val().wrapped, g, 1e-9)
    return g.Mass()


@pytest.fixture(scope="module", params=list(BA.DESIGNS))
def design(request):
    return request.param, BA.build(request.param)


def test_every_part_matches_its_hand_volume(design):
    name, parts = design
    hv = BA.hand_volumes(name)
    assert set(parts) == set(hv)
    for k, w in parts.items():
        assert volume(w) == pytest.approx(hv[k], rel=1e-9), (name, k)


def test_no_part_overlaps_another(design):
    _, parts = design
    names = list(parts)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            common = parts[a].intersect(parts[b]).vals()
            assert (common[0].Volume() if common else 0.0) < 1e-6, (a, b)


@pytest.mark.parametrize("name", list(BA.DESIGNS))
def test_free_length_engagement_and_spacing(name):
    j = BA.JOINT
    bb = BA.build(name)["bar"].val().BoundingBox()
    assert bb.xmax == pytest.approx(BA.FREE_LENGTH, abs=1e-9)           # part 1's 150 mm from the clamp line x = 0
    assert bb.xmin == pytest.approx(-BA.clamped_length(), abs=1e-9)
    assert BA.engagement(name) >= j["d"]                                 # at least 1 d of thread in the steel pad
    assert BA.engagement(name) <= j["tap_depth"]                         # the screw does not bottom in its hole
    assert j["pitch"] >= 3 * j["d"] and j["edge"] >= 1.5 * j["d"]
    assert DESIGNS_SECTION[name] == pytest.approx((BA.DESIGNS[name]["t"], BA.DESIGNS[name]["w"]))


DESIGNS_SECTION = {"mm7x25": (7.0, 25.0), "in516x78": (7.9375, 22.225)}


def test_masses_against_the_budget():
    # part 1's 206 g arm (7 x 25 x 150 mm); the stock bar's overhang about 208 g; both under the 220 g budget
    assert BA.mass_g("mm7x25")["overhang"] == pytest.approx(206.06, abs=0.01)
    assert BA.mass_g("in516x78")["overhang"] == pytest.approx(207.72, abs=0.01)
    assert all(BA.mass_g(d)["overhang"] < 220.0 < BA.mass_g(d)["bar"] for d in BA.DESIGNS)
