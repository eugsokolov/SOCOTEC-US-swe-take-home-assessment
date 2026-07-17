"""Load the three sample inspection documents into the database.

Usage:
  python seed.py              # seed only if documents table is empty
  python seed.py --reset-db   # drop all tables, recreate, and reseed
"""

import argparse

from database import SessionLocal, engine, Base
import models  # noqa: F401 — register all tables on Base.metadata
from models import Document

DOCUMENTS = [
    {
        "name": "Structural Assessment — Riverside Commerce Center Bldg 7",
        "content": """STRUCTURAL ASSESSMENT REPORT
Project: Riverside Commerce Center — Building 7
Date: March 15, 2024 | Inspector: J. Martinez, PE

EXECUTIVE SUMMARY
Routine inspection reveals three deficiencies requiring attention.
Primary concern is moisture infiltration at the northwest corner
of the foundation wall (Grid A1–A3).

FINDINGS
1. CRITICAL — Foundation moisture infiltration at A1–A3
   Active water seepage observed during inspection. Recommend
   immediate waterproofing intervention before next precipitation.
   Estimated remediation: $45,000–$65,000.

2. MODERATE — Third-floor slab cracking at columns C4 and D4
   Crack widths measured at 0.2 mm, consistent with shrinkage
   cracking. No structural concern at current width.
   Monitor quarterly; re-inspect June 2024.

3. LOW — Roof penetration sealant degradation
   Multiple HVAC penetrations showing sealant cracking.
   Schedule re-sealing within 90 days.

ACTION ITEMS
— Engage waterproofing contractor within 14 days
— Install monitoring points at C4 and D4
— Schedule roof maintenance in 60-day window""",
    },
    {
        "name": "Fire Safety Audit — Harborview Medical Office Complex",
        "content": """FIRE SAFETY COMPLIANCE AUDIT
Facility: Harborview Medical Office Complex, Suite 300–450
Date: March 22, 2024 | Auditor: K. Chen, Fire Protection Engineer

COMPLIANCE STATUS: CONDITIONAL PASS — 2 corrections required

CORRECTIONS REQUIRED
1. Emergency exit signage non-functional in 3 locations (Rooms 412,
   437, and the east stairwell landing). Per NFPA 101 §7.10,
   luminescent signage must be maintained at all times.
   Estimated correction: 5 business days.

2. Fire extinguisher at Station 7 (Reception, Level 3) is 14 months
   past annual inspection. Replace or re-inspect immediately.

PASSED
— Sprinkler system pressures within tolerance (±5% of design spec)
— Fire alarm panel: all zones responding
— Emergency lighting battery backup: functional in all tested locations

Re-inspection scheduled: April 12, 2024""",
    },
    {
        "name": "Phase I ESA — 2240 Industrial Parkway",
        "content": """PHASE I ENVIRONMENTAL SITE ASSESSMENT
Property: 2240 Industrial Parkway (Former Machining Operations)
Date: April 1, 2024 | Principal Investigator: Dr. S. Okonkwo

SUMMARY
Historical review and site reconnaissance identify recognized
environmental conditions (RECs) requiring Phase II investigation
prior to property transfer.

RECS IDENTIFIED
1. Former underground storage tank (UST): Decommissioning records
   (1998) show removal of a 5,000-gallon diesel UST. Soil confirmatory
   sampling at removal was inconclusive. Recommend soil borings at
   former UST location.

2. Hydraulic lift areas: Two in-ground hydraulic lifts in the former
   shop floor. Visual petroleum staining in concrete around both lifts.
   Hydraulic fluid impacts are common in this configuration.

3. Adjacent dry cleaner (eastern parcel, ~200 ft): Active operation.
   Perchloroethylene (PCE) vapor intrusion cannot be ruled out without
   indoor air sampling.

RECOMMENDED NEXT STEPS
— Phase II investigation targeting former UST and hydraulic lifts
— Indoor air quality sampling for PCE assessment
— Estimated Phase II scope: $28,000–$40,000""",
    },
]


def reset_db() -> None:
    """Drop all tables and recreate an empty schema."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("Dropped and recreated all tables.")


def seed(*, reset: bool = False) -> None:
    if reset:
        reset_db()
    else:
        Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        if not reset:
            existing = db.query(Document).count()
            if existing > 0:
                print(f"Database already has {existing} document(s). Skipping seed.")
                print("Re-run with --reset-db to wipe data and reseed.")
                return

        for data in DOCUMENTS:
            db.add(Document(**data))
        db.commit()
        print(f"Seeded {len(DOCUMENTS)} documents.")
    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed sample inspection documents.")
    parser.add_argument(
        "--reset-db",
        action="store_true",
        help="Drop all tables, recreate the schema, and reseed from scratch.",
    )
    args = parser.parse_args()
    seed(reset=args.reset_db)


if __name__ == "__main__":
    main()
