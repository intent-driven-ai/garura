#!/usr/bin/env python3
"""
write_version.py — write the next version of the architecture or the surfaces, with only what the
person confirmed in force.

The position is never edited in place: each run that changes it writes a new numbered version
file, a readable Markdown copy of it, and then _current.yaml naming it as the version in force.
The earlier versions stay as they were.

What comes into force:
  - each item the proposal kept unchanged from the version in force (it carries confirmed_by and
    confirmed_at and no status), as it is, with no answer needed;
  - each proposed item the person confirmed, with confirmed_by and confirmed_at from the
    confirmation record;
  - for an item the person did not confirm that the version in force already holds, the version
    in force's item, unchanged (a choice sent back never takes away what was confirmed before);
  - an item the version in force holds that the proposal leaves out is removed, as the proposal's
    changes say.
An item that cannot stand without another one that is not in force (a seam whose part is not in
force, a property or guideline whose surface is not, a guideline whose property is not) stays out
too. Every proposed item that does not come into force is listed under proposed_not_confirmed,
with the person's answer (sent_back or dropped) and a note. A changes entry that speaks only of
items that did not come into force is left out.

When the person confirmed nothing, nothing is written and the record says written: false.
The script refuses (exit 2) to overwrite a version file that exists, and refuses a confirmation
record that is not ok or was made for a different proposal.

    python3 write_version.py --kind architecture|surfaces --proposal <W>/proposal.yaml
                             --confirmation <W>/confirmation.json --folder <folder>
                             --date <YYYY-MM-DD> --out <W>/write.json

Exit: 0 written (or nothing to write); 2 bad input or a refused write.
"""

import argparse
import copy
import os
import sys

import design_common as c

SCRIPT = "write_version.py"
ANSWER_WORD = {"send_back": "sent_back", "drop": "dropped"}


class Builder:
    def __init__(self, kind, proposal, old, confirmation):
        self.kind = kind
        self.proposal = proposal
        self.old = old or {}
        self.conf = confirmation
        self.confirmed = set(confirmation.get("confirmed") or [])
        self.answers = confirmation.get("answers") or {}
        self.notes = confirmation.get("notes") or {}
        self.old_items = {k: i for k, _, _, i in c.items(self.old, kind)} if old else {}
        self.placed = set()        # proposal keys in force as proposed
        self.in_force = set()      # every key in force, proposed or kept
        self.left_out = []         # proposed_not_confirmed entries

    def stamp(self, item):
        out = {k: copy.deepcopy(v) for k, v in item.items() if k not in ("status", "confirmed_by", "confirmed_at")}
        out["confirmed_by"] = self.conf["by"]
        out["confirmed_at"] = self.conf["at"]
        return out

    def leave_out(self, key, note=None):
        answer = self.answers.get(key)
        entry = {"item": key, "answer": ANSWER_WORD.get(answer, "sent_back")}
        text = note or self.notes.get(key) or ("no answer was given" if answer is None else "")
        if text:
            entry["note"] = text
        self.left_out.append(entry)

    def pick(self, key, item, parents=()):
        """The item to put in force for a key, or None. Records what it decided."""
        missing = [p for p in parents if p not in self.in_force]
        if item.get("status") != "proposed" and c.is_kept(item):
            if not missing:
                self.in_force.add(key)
                return copy.deepcopy(item)
            self.left_out.append({"item": key, "answer": "sent_back",
                                  "note": f"kept from the version in force, but {', '.join(missing)} is not in force"})
            return None
        if key in self.confirmed and not missing:
            self.placed.add(key)
            self.in_force.add(key)
            return self.stamp(item)
        if key in self.confirmed:
            self.leave_out(key, f"confirmed, but {', '.join(missing)} is not in force")
        else:
            self.leave_out(key)
        old = self.old_items.get(key)
        if old is not None and not [p for p in parents if p not in self.in_force]:
            self.in_force.add(key)
            return copy.deepcopy(old)
        return None

    def build(self):
        if self.kind == "architecture":
            body = self.build_architecture()
        else:
            body = self.build_surfaces()
        return body

    def build_architecture(self):
        body = {}
        style = self.proposal.get("style")
        if isinstance(style, dict):
            picked = self.pick("style", style)
            if picked is not None:
                body["style"] = picked
        elif "style" in self.old_items:
            body["style"] = copy.deepcopy(self.old_items["style"])
            self.in_force.add("style")
        parts = []
        for part in c.as_list(self.proposal.get("parts")):
            picked = self.pick(f"part:{part.get('id')}", part)
            if picked is not None:
                parts.append(picked)
        body["parts"] = parts
        seams = []
        for seam in c.as_list(self.proposal.get("seams")):
            key = f"seam:{seam.get('from')}->{seam.get('to')}"
            picked = self.pick(key, seam, c.parent_keys(key, seam, self.kind))
            if picked is not None:
                seams.append(picked)
        body["seams"] = seams
        return body

    def build_surfaces(self):
        surfaces = []
        for surface in c.as_list(self.proposal.get("surfaces")):
            sid = surface.get("id")
            head = {k: v for k, v in surface.items() if k not in ("properties", "guidelines")}
            picked = self.pick(f"surface:{sid}", head)
            props, guides = [], []
            for prop in c.as_list(surface.get("properties")):
                key = f"property:{sid}/{prop.get('id')}"
                p = self.pick(key, prop, c.parent_keys(key, prop, self.kind))
                if p is not None:
                    props.append(p)
            for guide in c.as_list(surface.get("guidelines")):
                key = f"guideline:{sid}/{guide.get('id')}"
                g = self.pick(key, guide, c.parent_keys(key, guide, self.kind))
                if g is not None:
                    guides.append(g)
            if picked is not None:
                picked["properties"] = props
                picked["guidelines"] = guides
                surfaces.append(picked)
        return {"surfaces": surfaces}

    def kept_changes(self):
        """Drop a changes entry that names only items that did not come into force as proposed."""
        all_keys = {}
        for k, _, label, _ in c.items(self.proposal, self.kind):
            all_keys[k] = label
        for k, _, label, _ in c.items(self.old, self.kind) if self.old else []:
            all_keys.setdefault(k, label)
        proposal_keys = set(c.item_keys(self.proposal, self.kind))
        kept = []
        for change in c.as_list(self.proposal.get("changes")):
            covered = [k for k, label in all_keys.items() if c.change_covers(change, k, label)]
            # a removal (a key only the old version has) applies as proposed
            live = [k for k in covered if k in self.placed or k not in proposal_keys]
            if covered and not live:
                continue
            kept.append(copy.deepcopy(change))
        return kept


def render_md(kind, doc):
    title = c.KINDS[kind]["title"]
    lines = [f"# {title}, version {doc['version']}", "",
             f"- Version: {doc['version']}",
             f"- Replaces: {doc['replaces'] if doc.get('replaces') is not None else 'none (first version)'}",
             f"- Date: {doc.get('date')}", ""]

    def cell(value):
        if isinstance(value, dict):
            value = " ".join(str(v) for v in value.values() if v is not None)
        return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ")

    def table(heading, cols, rows):
        lines.extend([f"## {heading}", ""])
        if not rows:
            lines.extend(["None.", ""])
            return
        lines.append("| " + " | ".join(name for name, _ in cols) + " |")
        lines.append("|" + "---|" * len(cols))
        for row in rows:
            lines.append("| " + " | ".join(cell(row.get(field)) for _, field in cols) + " |")
        lines.append("")

    who = [("Reasons", "reasons"), ("Source", "source"), ("Confirmed by", "confirmed_by"),
           ("Confirmed at", "confirmed_at")]
    if kind == "architecture":
        style = doc.get("style")
        table("Style", [("Style", "value")] + who, [style] if isinstance(style, dict) else [])
        table("Parts", [("Part", "id"), ("Job", "job"), ("Technology", "technology")] + who, doc.get("parts") or [])
        table("Seams", [("From", "from"), ("To", "to"), ("What crosses", "crosses")] + who, doc.get("seams") or [])
    else:
        surfaces = doc.get("surfaces") or []
        table("Surfaces", [("Surface", "id"), ("Kind", "kind"), ("Opened by", "opened_by"),
                           ("Does there", "does_there")] + who, surfaces)
        for s in surfaces:
            table(f"Surface {s.get('id')}: properties", [("Property", "id"), ("Text", "text")] + who,
                  s.get("properties") or [])
            table(f"Surface {s.get('id')}: guidelines", [("Guideline", "id"), ("Text", "text"),
                                                         ("Serves", "serves")] + who,
                  s.get("guidelines") or [])
    table("Gaps", [("Needed", "need"), ("Memory update", "memory_update")], doc.get("gaps") or [])
    table("Changes", [("What changed", "what"), ("Replaced", "replaced"), ("Why", "why")], doc.get("changes") or [])
    table("Proposed, not confirmed", [("Item", "item"), ("Answer", "answer"), ("Note", "note")],
          doc.get("proposed_not_confirmed") or [])
    return "\n".join(lines).rstrip() + "\n"


def write(args):
    proposal = c.read_yaml(args.proposal, "proposal")
    conf = c.read_json(args.confirmation, "confirmation record")
    if not isinstance(conf, dict) or conf.get("ok") is not True:
        raise c.BadInput("the confirmation record is not ok; nothing can be written from it")
    if conf.get("kind") not in (None, args.kind):
        raise c.BadInput(f"the confirmation record is for {conf.get('kind')}, not {args.kind}")
    if conf.get("proposal_sha256") and conf["proposal_sha256"] != c.sha256_file(args.proposal):
        raise c.BadInput("the confirmation record was made for a different proposal")
    if proposal.get("kind") != args.kind:
        raise c.BadInput(f"the proposal is kind {proposal.get('kind')!r}, not {args.kind!r}")

    old_number, old = c.load_current(args.kind, args.folder)
    existing = c.list_versions(args.kind, args.folder)
    number = (max(existing) if existing else 0) + 1
    yaml_path = os.path.join(args.folder, c.version_name(args.kind, number))
    md_path = os.path.join(args.folder, c.version_name(args.kind, number, "md"))
    current_path = os.path.join(args.folder, c.CURRENT_FILE)
    report = {"kind": args.kind, "written": False, "version": None, "replaces": old_number,
              "problems": []}
    if not conf.get("confirmed"):
        report["reason"] = "The person confirmed nothing, so no version was written."
        return report
    for path in (yaml_path, md_path):
        if os.path.exists(path):
            raise c.BadInput(f"{path} exists; a version file is never overwritten")

    b = Builder(args.kind, proposal, old, conf)
    body = b.build()
    doc = {"kind": args.kind, "version": number, "replaces": old_number, "date": args.date}
    doc.update(body)
    doc["gaps"] = [copy.deepcopy(g) for g in c.as_list(proposal.get("gaps"))]
    doc["changes"] = b.kept_changes()
    doc["proposed_not_confirmed"] = b.left_out

    os.makedirs(args.folder, exist_ok=True)
    with open(yaml_path, "x", encoding="utf-8") as fh:
        fh.write(c.dump_yaml(doc))
    with open(md_path, "x", encoding="utf-8") as fh:
        fh.write(render_md(args.kind, doc))
    with open(current_path, "w", encoding="utf-8") as fh:
        fh.write(c.dump_yaml({"version": number}))
    report.update({"written": True, "version": number, "file": yaml_path, "md": md_path,
                   "current_file": current_path, "in_force": sorted(b.in_force),
                   "proposed_not_confirmed": [e["item"] for e in b.left_out]})
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write the next version with only confirmed items in force.")
    c.add_kind_arg(ap)
    ap.add_argument("--proposal", required=True)
    ap.add_argument("--confirmation", required=True)
    ap.add_argument("--folder", required=True)
    ap.add_argument("--date", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        report = write(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
