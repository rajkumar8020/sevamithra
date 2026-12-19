from app.services.permissions import find_applicable_permissions
from app.services.scheme_loader import load_permissions, load_scheme_map


def test_load_four_sample_permissions() -> None:
    """All 4 SAMPLE permissions in data/permissions/ must validate."""
    perms = load_permissions()
    assert len(perms) == 4
    for perm in perms:
        assert perm.is_sample is True
        assert perm.name.startswith("SAMPLE ")
        assert str(perm.source_url).startswith("https://example.gov.in/")


def test_find_applicable_permissions_for_farmer_with_crop_damage() -> None:
    """Farmer with crop damage matches both crop damage note and land record extract."""
    scheme_map = load_scheme_map()
    schemes = [scheme_map["pradhan-mantri-fasal-bima-yojana"]]
    profile = {
        "occupation": "farmer",
        "state": "Telangana",
        "crop_damaged": True,
    }
    matched = find_applicable_permissions(schemes, profile=profile)
    ids = {item.id for item in matched}
    assert "sample-crop-damage-panchanama" in ids
    assert "sample-farmer-land-record-extract" in ids
    assert "sample-shg-enterprise-registration" not in ids
    assert all(item.status == "Likely required" for item in matched)


def test_find_applicable_permissions_excludes_unmet_rules() -> None:
    """If crop_damaged is False, crop damage inspection note is excluded."""
    scheme_map = load_scheme_map()
    schemes = [scheme_map["pradhan-mantri-fasal-bima-yojana"]]
    matched = find_applicable_permissions(
        schemes,
        profile={"occupation": "farmer", "state": "Telangana", "crop_damaged": False},
    )
    ids = {item.id for item in matched}
    assert "sample-crop-damage-panchanama" not in ids
    assert "sample-farmer-land-record-extract" in ids
