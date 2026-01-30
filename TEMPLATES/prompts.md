# prompts.md (Template)

Document each LLM interaction: prompt, constraint, expected output format, and 1–2 lines of rationale.

USE OF LLM: I aimed to use LLM as a partner in order focus on manually coding the finer details and debugging. This allowed my workflow to move efficiently and productively. 


1.  PROMPT: Extend the existing IPv4‑only validation logic to support both IPv4 and IPv6 using Python’s ipaddress library. IPv4 addresses must default to a subnet_cidr value of "missing", while IPv6 addresses must automatically receive a /64 prefix. The system must also generate an anomaly entry whenever an IPv4 address lacks an associated CIDR.

    CONSTRAINTS:  
        a) Must perform all IP parsing and validation using the standard ipaddress module.
        b) Must assign "missing" as the default subnet_cidr for IPv4 and construct IPv6 CIDRs as <ip>/64.
        c) Must emit an anomaly record for every IPv4 address that does not include a CIDR value.

    EXPECTED OUTPUT FORMAT: Clean, Pythonic code that minimizes duplication, uses the ipaddress library for all validation steps, and returns normalized IP values along with structured anomaly information.

    JSON: [{ "ip": "10.0.1.1.2", "ip_valid": false, "ip_version": "", "subnet_ci": "" }, { "ip": "fe80::1%e", "ip_valid": true, "ip_version": 6, "subnet_ci": "fe80::/64" }, { "ip": "127.0.0.1", "ip_valid": true, "ip_version": 4, "subnet_ci": "missing" }]

    RATIONALE: Using the ipaddress module ensures secure, RFC‑compliant validation for both IPv4 and IPv6 while reducing custom parsing logic. Default CIDR assignment and anomaly generation will improve data quality and consistency in the pipeline.

2.  PROMPT: Improve RFC 1123–compliant hostname validation and FQDN validation with consistency checking between hostname and FQDN.

    CONSTRAINTS:  
        a) Must validate hostnames and FQDNs using RFC 1123 rules (label length, allowed characters, structural requirements).
        b) Must normalize all hostname and FQDN input to lowercase before validation.
        c) Must verify FQDN consistency by ensuring the FQDN begins with the hostname followed by a valid domain suffix.

    EXPECTED OUTPUT FORMAT: Standards‑compliant Python code that performs hostname and FQDN validation using regex and deterministic rule checks, returning boolean validity flags and normalized values.

    JSON: [{"hostname": "host-10","hostname_valid": true,"fqdn": false,"fqdn_consistent": null },{ "hostname": "missing-ip", "hostname_valid": false,"fqdn": false,"fqdn_consistent": null}]

    RATIONALE: RFC‑aligned hostname and FQDN validation prevents malformed DNS identifiers from entering the pipeline and ensures consistent, predictable behavior across different sources.

3.  PROMPT: Improve of this implementation of reverse PTR generation for valid IPv4 addresses using the in-addr.arpa format.

    CONSTRAINTS:  
        a) Must only generate PTR records for IPv4 addresses validated by the IP parser.
        b) Must reverse octets and append .in-addr.arpa.
        c) Must return an empty string for IPv6 or invalid IPs.

    EXPECTED OUTPUT FORMAT: A more efficient implementation of the original process.

    RATIONALE: Reverse DNS entries may be required for certain network workflows and generating them deterministically improves consistency across inventory systems.

4.  PROMPT:  Extract owner name, email, and team information from a owner field using regex and string parsing.
    
    CONSTRAINTS:  
        a) Must detect the first valid email address using a regex pattern.
        b) Must extract team names from parentheses when present.
        c) Must return all components in lowercase and trimmed.

    EXPECTED OUTPUT FORMAT: Python code returning a tuple (owner_name, owner_email, owner_team) with normalized values.
    
    JSON:[ { "owner": "priya", "owner_email": "priya@corp.example.com", "owner_team": "platform" }, { "owner": "ops", "owner_email": "", "owner_team": "" }, { "owner": "jane@corp.example.com", "owner_email": "jane@corp.example.com", "owner_team": "" } ]

    RATIONALE: Owner metadata is often unstructured and parsing it into discrete fields enables reliable assignment and editing.

