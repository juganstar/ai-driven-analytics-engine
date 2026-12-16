"""Build the owner-held transfer packet. No access control is implied by a ZIP."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from .fixtures import ROOT, OUT

LEDGER = ("root_id,packet,family,unit,key,author,pass,prediction,alternative,check,evidence,"
          "decision,baseline_overlap,validation,reviewer_disposition,reusable_check\n")
EFFORT = ("participant,arm,start_utc,end_utc,activity,gate_id,proposal_id,disposition,correction_id,"
          "input_tokens,output_tokens,cost,currency,source\n")


def pack(folder=OUT):
    result = json.loads((ROOT / "docs/evaluation.json").read_text(encoding="utf-8"))
    content = {"instructions.md": Path(__file__).with_name("REVIEWER.md").read_bytes(),
               "baseline.json": json.dumps(result["predictions"]["B"], indent=2).encode(),
               "findings.csv": LEDGER.encode(), "effort.csv": EFFORT.encode()}
    for name in ("H1", "H2", "H3", "H4"):
        packet = (folder / "held" / (name + ".json")).read_bytes()
        if sha256(packet).hexdigest() != result["inputs"][name]:
            raise ValueError("Participant packet differs")
        content[name + ".json"] = packet
    target = folder / "participant.zip"
    with ZipFile(target, "w", ZIP_DEFLATED) as archive:
        for name, value in content.items():
            archive.writestr(name, value)
    return target


if __name__ == "__main__":
    print(pack().name)
