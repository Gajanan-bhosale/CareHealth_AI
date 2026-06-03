"""Hospital ranking tests."""

from app.services.ranking import HospitalCandidate, RankingContext, rank_hospitals


def test_emergency_hospital_ranks_higher_for_level_1():
    emergency = HospitalCandidate(
        id="e1",
        name="Emergency Center",
        distance_km=5,
        rating=4.0,
        bed_availability=10,
        insurance_accepted=[],
        has_emergency_services=True,
        departments=["Emergency Medicine", "Cardiology"],
    )
    routine_only = HospitalCandidate(
        id="r1",
        name="Clinic",
        distance_km=2,
        rating=4.8,
        bed_availability=20,
        insurance_accepted=[],
        has_emergency_services=False,
        departments=["Dermatology"],
    )
    context = RankingContext(specialty="Cardiology", urgency_level=1)
    ranked = rank_hospitals([routine_only, emergency], context)
    assert ranked[0][0].id == "e1"
