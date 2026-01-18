#!/usr/bin/env python3
# Minimal stdout Prometheus exporter for node-exporter textfile collector
# Emits: knet_fdns_ok{resolver,domain} 0/1

import time
import dns.resolver
import dns.exception

DNS_TO_CHECK = ["82.211.192.246", "82.211.192.242"]
DOMAINS_TO_CHECK = ["dr.dk", "google.com"]
TIMEOUT = 2.0  # seconds


def make_resolver(ns_ip: str) -> dns.resolver.Resolver:
    r = dns.resolver.Resolver(configure=False)
    r.nameservers = [ns_ip]
    r.timeout = TIMEOUT
    r.lifetime = TIMEOUT
    return r


def has_valid_answer(resolver: dns.resolver.Resolver, domain: str) -> bool:
    # “valid response” = query succeeds and returns at least one RR
    try:
        ans = resolver.resolve(domain, "A", tcp=False)
        return len(ans) > 0
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.exception.Timeout):
        return False
    except Exception:
        return False


def main():
    now = int(time.time())
    print("# HELP knet_fdns_ok 1 if resolver returns at least one A record for domain, else 0")
    print("# TYPE knet_fdns_ok gauge")
    print("# HELP knet_fdns_last_run_timestamp_seconds Unix timestamp when the script last ran")
    print("# TYPE knet_fdns_last_run_timestamp_seconds gauge")

    for ns_ip in DNS_TO_CHECK:
        r = make_resolver(ns_ip)
        for domain in DOMAINS_TO_CHECK:
            ok = 1 if has_valid_answer(r, domain) else 0
            print(f'knet_fdns_ok{{resolver="{ns_ip}",domain="{domain}"}} {ok}')

    print(f"knet_fdns_last_run_timestamp_seconds {now}")


if __name__ == "__main__":
    main()

