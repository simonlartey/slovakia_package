import os
from anthropic import Anthropic

from WorldExplorer.config import COUNTRY_NAME


ANTHROPIC_API_KEY_ENV = "ANTHROPIC_API_KEY"
CLAUDE_MODEL = "claude-haiku-4-5-20251001"


def generate_with_claude(prompt):
    """Generate text using Claude. Return None if the API is not available."""
    api_key = os.getenv(ANTHROPIC_API_KEY_ENV)

    if not api_key:
        return None

    try:
        client = Anthropic(api_key=api_key.strip())

        message = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=180,
            temperature=0.4,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )

        text = message.content[0].text.strip()
        text = text.replace("#", "").strip()
        return text

    except Exception as error:
        print(f"Claude API error: {error}")
        return None


def destination_motivation(destination, profile, score_parts):
    """Create a short motivation explaining why a destination matches the profile."""
    prompt = f"""
Write a short travel recommendation motivation in 2 sentences.

Country: {COUNTRY_NAME}
Destination: {destination["name"]}
Region: {destination["region"]}
Traveller budget: {profile["budget"]}
Traveller interests: {", ".join(profile["interests"])}
Traveller company: {profile["travel_company"]}
Mobility: {profile["mobility"]}
Score breakdown: {score_parts}

Keep the tone practical, specific, and not exaggerated.
Do not use markdown, headings, bullet points, or hashtags.
"""

    llm_text = generate_with_claude(prompt)

    if llm_text:
        return llm_text

    matched_interests = set(profile["interests"]).intersection(
        set(destination["categories"])
    )

    if matched_interests:
        interest_text = ", ".join(matched_interests)
    else:
        interest_text = "the traveller's general preferences"

    return (
        f"{destination['name']} is a strong match because it fits {interest_text}, "
        f"works for a {profile['budget']} budget, and suits "
        f"{profile['travel_company']} travel."
    )


def seasonal_tips(region, best_months, profile=None):
    """Create short seasonal travel tips for a region."""
    interests = "general travel"

    if profile is not None:
        interests = ", ".join(profile.get("interests", []))

    prompt = f"""
Write practical seasonal travel tips for {region}, {COUNTRY_NAME}.

Best months: {", ".join(best_months)}
Traveller interests: {interests}

Write 3 concise sentences. Mention what makes these months suitable.
Do not use markdown, headings, bullet points, or hashtags.
"""

    llm_text = generate_with_claude(prompt)

    if llm_text:
        return llm_text

    return (
        f"For a traveller interested in {interests}, {region} is strongest during "
        f"{', '.join(best_months)}. These months balance comfort, activities, "
        "and seasonal appeal."
    )