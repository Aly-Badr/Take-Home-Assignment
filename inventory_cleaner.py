#!/usr/bin/env python3
import csv
import json
import sys
import ipaddress
from pathlib import Path

 #Determine if an IP address is valid, its version, and its subnet
def validate_and_normalize_ip(ip_str):
    if ip_str is None or str(ip_str).strip() == "":
        return (False, "", "", "", "missing")

    s = str(ip_str).strip()

    try:
        ip_obj = ipaddress.ip_address(s)

        ip_version = str(ip_obj.version)
        canonical_ip = str(ip_obj)

       
        if ip_obj.version == 4:
            subnet = "missing"
        else:
            subnet = str(ipaddress.ip_network(canonical_ip + "/64", strict=False))
        return (True, canonical_ip, ip_version, subnet, "ok")

    except ValueError:
        return (False, s, "", "", "invalid_format")
    
#

def process(input_csv, out_csv, anomalies_json):
    anomalies = []

    with open(input_csv, newline="") as f, open(out_csv, "w", newline="") as g:
        reader = csv.DictReader(f)

        fieldnames = [
            "ip",
            "ip_valid",
            "ip_version",
            "subnet_cidr",
            "normalization_steps",
            "source_row_id"
        ] + [c for c in reader.fieldnames if c not in ("ip", "source_row_id")]

        writer = csv.DictWriter(g, fieldnames=fieldnames)
        writer.writeheader()

        for row in reader:
            raw_ip = row.get("ip", "")

            valid, ip_out, version, subnet, reason = validate_and_normalize_ip(raw_ip)

            steps = ["ip_trim"]

            if valid:
                steps.extend(["ip_parse", "ip_normalize"])
                ip_valid = "true"
            else:
                ip_valid = "false"
                anomalies.append({
                    "source_row_id": row.get("source_row_id"),
                    "issues": [{
                        "field": "ip",
                        "type": reason,
                        "value": raw_ip
                    }],
                    "recommended_actions": [
                        "IP address is ambiguous or invalid. Please verify and correct."
                    ]
                })
                steps.append(f"ip_invalid_{reason}")
            if subnet == "missing":
                anomalies.append({
                    "source_row_id": row.get("source_row_id"),
                    "issues": [{
                        "field": "subnet_cidr", 
                        "type": "missing",
                        "value": subnet
                    }],
                    "recommended_actions": [
                        "Subnet CIDR is missing. Please provide the subnet information."
                    ]
                })

            out_row = {
                "ip": ip_out,
                "ip_valid": ip_valid,
                "ip_version": version,
                "subnet_cidr": subnet,
                "normalization_steps": "|".join(steps),
                "source_row_id": row.get("source_row_id")
            }

            # pass through remaining fields
            for k, v in row.items():
                if k not in ("ip", "source_row_id"):
                    out_row[k] = v

            writer.writerow(out_row)

    with open(anomalies_json, "w") as h:
        json.dump(anomalies, h, indent=2)

if __name__ == "__main__":
    in_csv = sys.argv[1] if len(sys.argv) > 1 else "inventory_raw.csv"
    out_csv = "inventory_clean.csv"
    anomalies_json = "anomalies.json"

    process(in_csv, out_csv, anomalies_json)
    print(f"Wrote {out_csv} and {anomalies_json}")
