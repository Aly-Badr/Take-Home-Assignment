# cons.md (Template)
List at least 3 concrete limitations and tradeoffs of your approach.

1.  IP Validation Using Python’s ipaddress Library

        Limitations:

            Strict RFC‑compliance may reject legacy or non‑standard data.  
            The ipaddress module enforces modern RFC rules, which means historically accepted but non‑compliant IPv4 formats (e.g., octal‑interpreted addresses, shorthand forms) are rejected outright.

            IPv4 addresses with leading zeros are treated as invalid.  
            While this prevents ambiguity and security risks, it also blocks ingestion of datasets that rely on padded octets for formatting or sorting.

            There is no tolerance for ambiguous or partially malformed inputs.  
            The library does not attempt heuristic correction or normalization; any deviation from RFC syntax results in a hard failure.

        Tradeoffs:
            Security and correctness over permissiveness.  
            Rejecting ambiguous IPv4 addresses eliminates octal‑interpretation risks but increases the burden of pre‑validation and data cleanup.

            Lean, maintainable code vs. reduced flexibility.  
            Using the built‑in library reduces code complexity and maintenance cost, but removes the ability to accept or normalize non‑standard formats without additional logic.

            Predictable behavior vs. limited backward compatibility.  
            RFC‑strict parsing ensures deterministic results across environments, but may break compatibility with legacy systems or datasets that used looser conventions.

2. Defaulting CIDRs: None for IPv4 and /64 for IPv6

        Limitations:

            IPv4 addresses without CIDRs cannot be programmatically subnet‑classified. 
            Treating IPv4 CIDR as “missing” prevents automatic inference of network boundaries, which may be required in downstream IPAM or DHCP logic.

            IPv6 /64 default may not reflect actual network design.  
            While /64 is the standard host‑addressable prefix, some environments use /56, /60, or /48 allocations, making the default potentially inaccurate.

            Future datasets with explicit CIDRs require re‑engineering.  
            The current logic assumes CIDRs are absent. If future data includes them, the validation and normalization pipeline must be redesigned to avoid false invalidation.

            Potential misclassification of valid data.  
            If CIDRs appear unexpectedly, the system may treat otherwise valid addresses as malformed or inconsistent.

        Tradeoffs
            Simplicity and clarity over completeness.  
            Defaulting IPv4 CIDR to “missing” and IPv6 to /64 keeps the logic minimal and predictable but sacrifices the ability to represent real network situation.

            Short‑term task alignment vs. long‑term scalability.  
            The approach satisfies the immediate requirement of handling CIDR‑less data but paves the way if metadata containg CIDRs is introduced later.

            Reduced implementation complexity vs. reduced semantic accuracy.  
            The defaults avoid guesswork and prevent incorrect assumptions, but they also limit the pipeline’s ability to model actual subnet structures.

            Deterministic behavior vs. adaptability.  
            The rules are easy to enforce and audit, but they constrain future flexibility unless the pipeline is expanded.                     

3. Owner Parsing Using Regex‑Based Extraction

        Limitations:

            Regex patterns only capture explicit email and team structures.  
            The parser is built for predictable formats and cannot reliably interpret implicit, nested, or unconventional owner strings.

            Non‑standard or multi‑component owner fields may fail to parse.  
            Inputs containing multiple names, multiple teams, free‑form notes, may not be broken down correctly.

            Ambiguity is not resolved automatically.  
            When multiple substrings resemble team names or email‑like tokens, the parser may select the wrong component or fail entirely.

        Tradeoffs:
            Simplicity and determinism over expressive coverage.  
            Regex‑based parsing is fast, predictable, and easy to audit, but it is not accomodating.

            High accuracy for common formats vs. reduced robustness for edge cases.  
            Standard patterns such as name (team) email@domain.com parse cleanly, while non‑standard or incomplete formats may lose team information.

            Low implementation cost vs. limited adaptability.  
            The approach minimizes code complexity and maintenance overhead, but expanding support for richer or inconsistent formats requires additional logic..
4. Site Normalization Heuristics

        Limitations:
            
            Pattern‑based normalization only handles known structures.  
            The logic relies on predefined patterns, token ordering, and abbreviation. Inputs that are not of these conventions may not normalize consistently.

            Uncommon or ambiguous site name formats may fail normalization.  
            Variants such as reversed word order, multi‑building descriptors, or free‑form text may not match any known pattern and therefore remain unnormalized.

            No semantic interpretation of site components  
            The system does not infer meaning from context, which can lead to inconsistent outputs for semantically equivalent inputs.

        Tradeoff:

            High accuracy for common patterns vs. limited coverage for edge cases. 
            Standard forms normalize reliably, while non‑standard formats may be left unchanged.

            Deterministic, rule‑driven behavior vs. reduced flexibility.  
            Pattern matching ensures predictable transformations, but cannot adapt to new or inconsistent naming conventions without manual updates.

            Low implementation complexity vs. incomplete normalization.  
            The heuristic approach is simple to maintain and fast to execute, but it cannot guarantee uniform normalization across all site name variations.