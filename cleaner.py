#!/usr/bin/env python3
import csv
import json
import sys
import ipaddress
import re
from pathlib import Path

# IP validation
def validate_and_normalize_ip(ip_str):
    if not ip_str or str(ip_str).strip() == "":
        return False, "", "", "", "missing"

    s = str(ip_str).strip()

    try:
        ip_obj = ipaddress.ip_address(s)
        canonical = str(ip_obj)
        version = str(ip_obj.version)

        if ip_obj.version == 4:
            return True, canonical, version, "missing", "ipv4_missing_subnet"

        subnet = str(ipaddress.ip_network(canonical + "/64", strict=False))
        return True, canonical, version, subnet, "ok"

    except ValueError:
        return False, s, "", "", "invalid_format"

# Convert to lowercase and trim, treat n/a as empty
def norm(x):
    if x is None:
        return ""
    s = str(x).strip()
    if s.lower() == "N/A":
        return ""
    return s.lower()

# Check if hostname is valid
def hostname_valid(h):
    if h == "missing-ip":
        return False
    return bool(re.fullmatch(r"[a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?", h))

# Normalize MAC address
def normalize_mac(mac):
    if not mac:
        return "", False
    s = re.sub(r"[^0-9a-fA-F]", "", mac)
    if len(s) != 12:
        return "", False
    return ":".join(s[i:i+2] for i in range(0,12,2)).lower(), True

# Parse owner field
def parse_owner(o):
    if not o:
        return "", "", ""
    email = ""
    team = ""
    m = re.search(r"([\w\.-]+@[\w\.-]+)", o)
    if m:
        email = m.group(1).lower()
    m2 = re.search(r"\(([^)]+)\)", o)
    if m2:
        team = m2.group(1).lower()
    name = o.split("(")[0].strip().lower()
    return name, email, team

# Classify device type
def classify_device(row):
    blob = " ".join([norm(row.get("device_type")),
                     norm(row.get("hostname")),
                     norm(row.get("notes"))])

    if "printer" in blob:
        return "printer", 0.8
    if "cam" in blob or "iot" in blob:
        return "iot", 0.8
    if "switch" in blob:
        return "switch", 0.8
    if "router" in blob:
        return "router", 0.8
    if "srv" in blob or "server" in blob:
        return "server", 0.7
    if "" in blob: 
        return "", 0.2

    dt = norm(row.get("device_type"))
    return dt, 0.6 if dt else 0.2

# Normalize site field
def normalize_site(site):
    if not site or site.strip().lower() == "n/a":
        return "", ""
    s = site.lower().replace(" ","-")
    s = re.sub(r"\s+","-",s).strip()
    return site.lower().strip(), s


#################################
# Main
#################################

def process(input_csv, out_csv, anomalies_json):

    anomalies = []

    with open(input_csv,newline="") as f, open(out_csv,"w",newline="") as g:

        reader = csv.DictReader(f)

        fieldnames = [
            "ip","ip_valid","ip_version","subnet_cidr",
            "hostname","hostname_valid","fqdn","fqdn_consistent","reverse_ptr",
            "mac","mac_valid",
            "owner","owner_email","owner_team",
            "device_type","device_type_confidence",
            "site","site_normalized",
            "source_row_id","normalization_steps"
        ]

        writer = csv.DictWriter(g, fieldnames=fieldnames)
        writer.writeheader()

        for row in reader:

            steps = []

            valid, ip_out, version, subnet, reason = validate_and_normalize_ip(row.get("ip"))
            steps.append("ip_parse|ip_normalize")
            ip_valid = "true" if valid else "false"

            if not valid:
                anomalies.append({
                    "source_row_id": row.get("source_row_id"),
                    "issues":[{"field":"ip","type":reason}],
                    "recommended_actions":["Fix IP"]
                })
                steps.append("ip_invalid")
                
            elif reason == "ipv4_missing_subnet":
                anomalies.append({
                    "source_row_id": row.get("source_row_id"),
                    "issues":[{"field":"subnet_cidr","type":"missing"}],
                    "recommended_actions":["Provide IPv4 CIDR"]
                })
                steps.append("subnet_missing")
            
               
            

            hostname = norm(row.get("hostname"))
            hostname_ok = hostname_valid(hostname)
            steps.append("hostname_trim_validate")

            fqdn = norm(row.get("fqdn"))
            fqdn_consistent = bool(fqdn and hostname and fqdn.startswith(hostname+"."))
            steps.append("fqdn_trim_validate")

            reverse_ptr = ""
            if valid and version=="4":
                reverse_ptr = ".".join(reversed(ip_out.split(".")))+".in-addr.arpa"
                steps.append("reverse_ptr_generate")

            mac, mac_valid = normalize_mac(norm(row.get("mac")))
            steps.append("mac_normalize")
            if row.get("mac") and not mac_valid:
                anomalies.append({
                    "source_row_id": row.get("source_row_id"),
                    "issues":[{"field":"mac","type":"invalid"}],
                    "recommended_actions":["Fix MAC"]
                })
                steps.append("mac_invalid")

            owner, owner_email, owner_team = parse_owner(norm(row.get("owner")))
            steps.append("owner_parse")

            device_type, device_conf = classify_device(row)
            steps.append("device_type_classify")
            site_raw = row.get("site")
            site, site_norm = normalize_site(site_raw)
            steps.append("site_normalize")
            steps.append("finalized")

            writer.writerow({
                "ip":ip_out,
                "ip_valid":ip_valid,
                "ip_version":version,
                "subnet_cidr":subnet,
                "hostname":hostname,
                "hostname_valid":hostname_ok,
                "fqdn":fqdn,
                "fqdn_consistent":fqdn_consistent,
                "reverse_ptr":reverse_ptr,
                "mac":mac,
                "mac_valid":mac_valid,
                "owner":owner,
                "owner_email":owner_email,
                "owner_team":owner_team,
                "device_type":device_type,
                "device_type_confidence":device_conf,
                "site":site_raw,
                "site_normalized":site_norm,
                "source_row_id":row.get("source_row_id"),
                "normalization_steps":"|".join(steps)
            })

    with open(anomalies_json,"w") as h:
        json.dump(anomalies,h,indent=2)



if __name__=="__main__":
    infile = sys.argv[1] if len(sys.argv)>1 else "inventory_raw.csv"
    process(infile,"inventory_clean.csv","anomalies.json")
    print("Generated inventory_clean.csv and anomalies.json")
