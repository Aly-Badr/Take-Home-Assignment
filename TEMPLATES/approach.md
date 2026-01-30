# approach.md (Template)
Explain your pipeline (rules → LLM), constraints, and how to reproduce end‑to‑end.

Summary: A rule-driven, LLM-assisted IPAM/DNS/DHCP data cleanup pipeline.

PROCESS PROGRESSION:

    1. IP Address Validation and Nomalization(Rule‑Driven)
        a. Leading zeros are not normalized(RFC 6943 Compliant)
        b. IP version is identified 
        c. Subnet_cidr is generated for IPv4(/24) & IPv6(/64)(RFC 4291/6177)
    2. Hostname Validation(Rule‑Driven)
        a. Ensures hostname is RFC 1123 Compliant
        b. Validates length, label format, and character set
        c. Normalized to lowercase
    3. FQDN Validation(Rule‑Driven)
        a. Validates fully qualified domain names
        b. Verify correct TLD structure
        c. Ensures hostname components follow DNS conventions
    4. Reverse PTR Generation(Rule‑Driven)
        a. Builds reverse‑lookup entries for IPv4 addresses that pass validation
        b. Output pattern follows: 1.1.168.192.in-addr.arpa
    5. MAC Address Verification & Standardization (Rule‑Driven)
        a. Accepts multiple input styles (AA:BB:CC:DD:EE:FF, AA-BB-CC-DD-EE-FF, AABB.CCDD.EEFF). 
        b. Converts all formats into a normalized colon‑delimited representation. 
        c. Confirms that all characters fall within the valid hexadecimal range. 
    6. Owner Field Extraction (Regex‑Enhanced Rules)
        a. Identifies email addresses using defined regex patterns. 
        b. Detects team names from parentheses or common organizational keywords. 
        c. Breaks the owner field into structured components: name, email, and team. 
    7. Device Type Determination (Rules + Heuristics)
        a. Prioritizes the explicit device_type field when present (highest certainty). 
        b. Falls back to hostname or notes‑based inference when needed (moderate certainty). 
        c. Translates common shorthand into canonical device categories (srv → server, sw → switch, gw → router).
        d. LLM‑based classification is prepared but disabled pending API key availability.  
    8. Site Name Normalization (Rule‑Driven) 
        a. Expands common shorthand (bldg → Building, hq → HQ). 
        b. Harmonizes separators, spacing, and capitalization. 
        c. Retains recognized acronyms (HQ, BLR, DC) without modification.

CONSTRAINTS:

    1. The IPV4  & IPv6 subnet_cidrs are hardcoded as "missing" or "/64" so there is no logic to detect whether there is an existing cidr. An anomaly will always generate for IPv4 and IPv6 will always be "/64".
    2. The FQDN consistency check is naive by assuming the hostname will always be the leftmost label. This can result in valid FQDNs being marked as inconsistent. 
    3. The MAC normalization requires 12 Hex characters meaning there is no tolerance for leading zeros or support for vendor-specific formats. Legitimate MAC formats that do not follow this will be rejected.
    4. The Parsing of ownership is not refined enough to read any format. The lack refinement will cause misclassified or incomplete metadata.
    5. The Script assumes that all columns exist in raw csv file. If a csv with missing information is passed through it will cause a runtime error. 
    6. The CSV file is processed row by row synchronusly so larger datasets may take longer to process.

REPRODUCTION:

    1.Navigate to location of project folder or open inside IDE. 
    2.Run pipeline via terminal line or IDE: python3 run.py.
    3.Generated outputs: inventory_clean.csv and anomalies.json (each new run will update these two files after creation).

