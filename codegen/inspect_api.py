"""Print a summary of the built API description. A development aid."""
import sys, collections
sys.path.insert(0, ".")
import core
api = core.load("spec/openapi.yaml", "naming.yaml")
models = core.used_models(api)
def show(t):
    if t is None: return "-"
    n = "?" if t.nullable else ""
    if t.kind == "ref": return t.ref + n
    if t.kind == "array": return "[" + show(t.items) + "]" + n
    if t.kind == "map": return "{" + show(t.items) + "}" + n
    return t.kind + (":" + t.fmt if t.fmt else "") + n
print("operations:", len(api.operations), "| models built:", len(api.models), "| reachable:", len(models), "| enums:", len(api.enums))
what = sys.argv[1] if len(sys.argv) > 1 else "ops"
if what == "ops":
    for r, ops in core.operations_by_resource(api).items():
        print("##", r)
        for op in ops:
            pp = ", ".join(p.name for p in op.path_params)
            req = ", ".join(p.name + "*" for p in op.query_params if p.required)
            print("   %-22s(%s%s) -> %-34s q=%d %s%s" % (op.method, pp, ("; " + req) if req else "", show(op.response), len(op.query_params), "KEYLESS " if op.keyless else "", "PAGED" if op.pagination else ""))
elif what == "inline":
    for m in models:
        if not m.source.startswith("#/components/schemas/") or "." in m.source[len("#/components/schemas/"):]:
            print("%-52s %s" % (m.name, m.source[:120]))
elif what == "models":
    for m in models:
        print("%-40s %d fields  %s" % (m.name, len(m.fields), m.source[:70]))
elif what == "enums":
    for e in api.enums.values(): print(e.name, e.values)
elif what == "kinds":
    c = collections.Counter()
    for op in api.operations:
        for p in op.path_params + op.query_params: c[(p.location, p.kind)] += 1
    for k, v in sorted(c.items()): print(k, v)
    names = collections.defaultdict(set)
    for op in api.operations:
        for p in op.query_params: names[p.kind].add(p.name)
    for k, v in names.items(): print(k, sorted(v))
elif what == "model":
    for m in models:
        if m.name in sys.argv[2:]:
            print("==", m.name, "|", m.doc[:100])
            for f in m.fields: print("   %-34s %-40s %s" % (f.name, show(f.type), f.doc[:70]))
