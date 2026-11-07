from app.schemas.profile import ProfileDefinition, ProfileResource

QURANIC_PROFILE = ProfileDefinition(
    id="quranic",
    name="Quranic Arabic",
    arabic_name="العربية القرآنية",
    description=(
        "A separate linguistic track for Quranic Arabic. MSA rules, resources "
        "and model performance are not assumed to transfer to it."
    ),
    version="0.1.0",
    status="planned",
    resources=[
        ProfileResource(
            name="Verse text source",
            status="not_started",
            note="No source has been chosen; licensing is unchecked.",
        ),
        ProfileResource(name="Token-level annotations", status="not_started"),
        ProfileResource(
            name="Annotation provenance model",
            status="planned",
            note="Every annotation must be traceable to its source.",
        ),
        ProfileResource(name="Gold annotation dataset", status="not_started"),
    ],
    limitations=[
        "Profile definition only: no Quranic data or rules are implemented.",
        "No analyzer uses this profile yet.",
    ],
)