# -*- coding: utf-8 -*-
"""
label_studio_io.py - Trao doi du lieu NER voi Label Studio (Chuong 11).
  python src/label_studio_io.py export data/ner/silver.jsonl data/ner/ls_tasks.json --ids data/ner/mau_gan_nhan.txt
      -> file nhiem vu co san "du doan" cua quy tac (nguoi gan nhan chi can SUA)
  python src/label_studio_io.py import ls_export.json data/ner/entities_gold.jsonl
      -> doc file xuat (JSON) cua Label Studio, tra ve dinh dang {id, text, entities}
"""
import json
import sys


def to_tasks(src, dst, ids_file=None):
    keep = set(open(ids_file, encoding="utf-8").read().split()) if ids_file else None
    tasks = []
    for line in open(src, encoding="utf-8"):
        d = json.loads(line)
        if keep is not None and d["id"] not in keep:
            continue
        result = [{"from_name": "label", "to_name": "text", "type": "labels",
                   "value": {"start": e["start"], "end": e["end"], "text": e["text"], "labels": [e["label"]]}}
                  for e in d["entities"]]
        tasks.append({"data": {"text": d["text"], "uid": d["id"]},
                      "predictions": [{"model_version": "rules-v1", "result": result}]})
    json.dump(tasks, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(tasks)} nhiem vu -> {dst}")


def from_export(src, dst):
    rows = json.load(open(src, encoding="utf-8"))
    with open(dst, "w", encoding="utf-8") as f:
        for t in rows:
            ann = t["annotations"][-1]["result"] if t.get("annotations") else []
            ents = [{"start": r["value"]["start"], "end": r["value"]["end"], "label": r["value"]["labels"][0],
                     "text": r["value"]["text"], "canon": r["value"]["text"].lower()}
                    for r in ann if r.get("type") == "labels"]
            ents.sort(key=lambda e: e["start"])
            f.write(json.dumps({"id": t["data"]["uid"], "text": t["data"]["text"], "entities": ents},
                               ensure_ascii=False) + "\n")
    print(f"{len(rows)} don vi -> {dst}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "export":
        ids = sys.argv[sys.argv.index("--ids") + 1] if "--ids" in sys.argv else None
        to_tasks(sys.argv[2], sys.argv[3], ids)
    else:
        from_export(sys.argv[2], sys.argv[3])
