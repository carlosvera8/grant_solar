"""
scrapers/static_programs.py

Hardcoded list of major, well-known solar grant programs for businesses.
These are included as a safety net — they always appear in the output even
if the grants.gov or DSIRE APIs are unavailable.

Update this list manually when programs change or new ones are announced.
"""

from datetime import date


def get_static_programs() -> list[dict]:
    """
    Return a list of known solar PV grant programs for businesses.
    Each dict matches the standard data schema used across all scrapers.
    """
    today = date.today().isoformat()

    programs = [
        {
            "source": "Static",
            "grant_name": "USDA Rural Energy for America Program (REAP)",
            "agency_or_org": "U.S. Department of Agriculture (USDA Rural Development)",
            "grant_type": "Grant / Loan Guarantee",
            "state": "Federal",
            "funding_min": 2500.0,
            "funding_max": 1_000_000.0,
            "deadline": "Ongoing (multiple annual deadlines)",
            "url": (
                "https://www.rd.usda.gov/programs-services/energy-programs/"
                "rural-energy-america-program-renewable-energy-systems-"
                "energy-efficiency-improvement-grants"
            ),
            "eligibility": (
                "Agricultural producers and rural small businesses in eligible rural areas. "
                "Solar PV systems qualify as renewable energy systems."
            ),
            "description": (
                "REAP provides grants (up to 50% of project cost) and loan guarantees "
                "to agricultural producers and rural small businesses to purchase, install, "
                "and construct renewable energy systems including solar photovoltaic. "
                "Grants are capped at $1M; combined grants + loans up to $25M."
            ),
            "aln_number": "10.868",
            "status": "Open",
            "scraped_date": today,
        },
        {
            "source": "Static",
            "grant_name": "EPA Solar for All (Greenhouse Gas Reduction Fund)",
            "agency_or_org": "U.S. Environmental Protection Agency (EPA)",
            "grant_type": "Grant",
            "state": "Federal",
            "funding_min": None,
            "funding_max": None,
            "deadline": "See program page",
            "url": "https://www.epa.gov/greenhouse-gas-reduction-fund/solar-all",
            "eligibility": (
                "Nonprofit organizations, states, municipalities, and tribal governments. "
                "Funds flow to low-income and disadvantaged communities for solar deployment."
            ),
            "description": (
                "Solar for All is a $7 billion EPA program under the Greenhouse Gas Reduction Fund "
                "that awards grants to expand solar energy access in low-income and disadvantaged "
                "communities. Recipients partner with installers and solar businesses."
            ),
            "aln_number": "66.309",
            "status": "Open",
            "scraped_date": today,
        },
        {
            "source": "Static",
            "grant_name": "DOE Solar Energy Technologies Office — Funding Opportunities",
            "agency_or_org": "U.S. Department of Energy (DOE) — Office of Energy Efficiency & Renewable Energy",
            "grant_type": "Grant",
            "state": "Federal",
            "funding_min": None,
            "funding_max": None,
            "deadline": "Varies by FOA (Funding Opportunity Announcement)",
            "url": "https://www.energy.gov/eere/solar/funding-opportunities",
            "eligibility": (
                "Businesses, universities, national laboratories, and nonprofits. "
                "Typically requires cost-share from applicant."
            ),
            "description": (
                "The DOE Solar Energy Technologies Office (SETO) issues Funding Opportunity "
                "Announcements (FOAs) for solar R&D, manufacturing, and deployment projects. "
                "Topics include utility-scale PV, distributed solar, grid integration, and more. "
                "Check the page regularly for new FOAs."
            ),
            "aln_number": "81.087",
            "status": "Ongoing",
            "scraped_date": today,
        },
        {
            "source": "Static",
            "grant_name": "DOE Loan Programs Office — Energy Infrastructure Reinvestment",
            "agency_or_org": "U.S. Department of Energy (DOE) — Loan Programs Office",
            "grant_type": "Loan Guarantee",
            "state": "Federal",
            "funding_min": 1_000_000.0,
            "funding_max": None,
            "deadline": "Ongoing",
            "url": "https://www.energy.gov/lpo/loan-programs-office",
            "eligibility": (
                "Commercial entities developing or deploying energy projects including utility-scale solar. "
                "Projects must be innovative or involve retooling existing energy infrastructure."
            ),
            "description": (
                "The DOE Loan Programs Office provides loan guarantees and direct loans for large-scale "
                "energy projects including solar PV. Programs include Title 17 (innovative clean energy), "
                "ATVM (advanced vehicle manufacturing), and Energy Infrastructure Reinvestment (EIR). "
                "Not a grant, but often the only financing available for large solar projects."
            ),
            "aln_number": "81.007",
            "status": "Open",
            "scraped_date": today,
        },
        {
            "source": "Static",
            "grant_name": "IRS Investment Tax Credit (ITC) for Solar — 30% Federal Tax Credit",
            "agency_or_org": "U.S. Internal Revenue Service (IRS) / U.S. Treasury",
            "grant_type": "Tax Credit",
            "state": "Federal",
            "funding_min": None,
            "funding_max": None,
            "deadline": "Ongoing (through 2032 at 30%, then phases down)",
            "url": "https://www.energy.gov/eere/solar/homeowners-guide-federal-tax-credit-solar-photovoltaics",
            "eligibility": (
                "Businesses and individuals that own solar PV systems placed in service. "
                "Businesses can monetize via direct pay or transfer under IRA provisions."
            ),
            "description": (
                "The federal Investment Tax Credit (ITC) allows businesses to deduct 30% of the cost "
                "of a solar PV system from federal taxes. Under the Inflation Reduction Act (IRA), "
                "bonus credits are available for domestic content, energy communities, and low-income projects. "
                "Businesses can now receive direct cash payment instead of a tax credit under IRA Section 6417."
            ),
            "aln_number": None,
            "status": "Open",
            "scraped_date": today,
        },
        {
            "source": "Static",
            "grant_name": "USDA Community Facilities Direct Loan & Grant Program",
            "agency_or_org": "U.S. Department of Agriculture (USDA Rural Development)",
            "grant_type": "Grant",
            "state": "Federal",
            "funding_min": None,
            "funding_max": 5_000_000.0,
            "deadline": "Ongoing",
            "url": "https://www.rd.usda.gov/programs-services/community-facilities/community-facilities-direct-loan-grant-program",
            "eligibility": (
                "Public bodies, nonprofits, and federally recognized tribes in rural areas. "
                "Can fund solar installations as part of essential community facilities."
            ),
            "description": (
                "The Community Facilities program funds essential community infrastructure in rural areas. "
                "Solar PV systems that power eligible facilities (hospitals, schools, emergency services) "
                "may qualify. Grants typically require matching funds."
            ),
            "aln_number": "10.766",
            "status": "Open",
            "scraped_date": today,
        },
    ]

    print(f"  [Static] Loaded {len(programs)} hardcoded programs.")
    return programs
