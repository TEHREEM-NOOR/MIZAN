from app.schemas.profile import ProfileDefinition, ProfileResource

MSA_PROFILE = ProfileDefinition(
    id="msa",
    name="Modern Standard Arabic",
    arabic_name="العربية الفصحى الحديثة",
    description=(
        "The first development and testing profile for MIZAN. "
        "Intended for general modern written Arabic."
    ),
    version="0.1.0",
    status="in_development",
    resources=[
        ProfileResource(name="Root lexicon", status="not_started"),
        ProfileResource(name="Pattern inventory", status="not_started"),
        ProfileResource(name="Morphological rules", status="not_started"),
        ProfileResource(name="Gold annotation dataset", status="not_started"),
        ProfileResource(
            name="Normalization policies",
            status="planned",
            note="Only the 'none' policy (input kept unchanged) exists so far.",
        ),
    ],
    limitations=[
        "Profile definition only: no linguistic rules or data are implemented.",
        "No analyzer or generator uses this profile yet.",
    ],
)