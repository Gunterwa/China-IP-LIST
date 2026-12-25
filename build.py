import ipaddress as ip
import urllib.request

URL = "https://raw.githubusercontent.com/gaoyifan/china-operator-ip/ip-lists/china.txt"

def parse(text):
    nets, domains = [], []
    for line in text.splitlines():
        s = line.split("#")[0].strip()
        if not s:
            continue
        try:
            nets.append(ip.IPv4Network(s, strict=False))
        except ValueError:
            domains.append(s)
    return nets, domains

def read(name):
    with open(name, encoding="utf-8-sig") as f:
        return parse(f.read())

with urllib.request.urlopen(URL, timeout=60) as resp:
    base, _ = parse(resp.read().decode())
if len(base) < 1000:
    raise SystemExit("上游列表异常，本次不更新")

add, add_domains = read("add.txt")
remove, remove_domains = read("remove.txt")

nets = list(ip.collapse_addresses(base + add))
for r in remove:
    result = []
    for n in nets:
        if n.subnet_of(r):
            continue
        if r.subnet_of(n):
            result.extend(n.address_exclude(r))
        else:
            result.append(n)
    nets = result

out = [str(n) for n in sorted(nets)]
out += sorted(set(add_domains) - set(remove_domains))
with open("list.txt", "w") as f:
    f.write("\n".join(out) + "\n")
print("完成，共", len(out), "条")
