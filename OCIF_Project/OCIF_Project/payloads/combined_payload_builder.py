import json
import base64
from pathlib import Path
from typing import Dict

def build_payload(bundle: Dict) -> Dict[str, str]:
    """
    bundle = {
      'texts': {...},
      'images': {...},
      'bins': {...}
    }
    returns dict with branch names as keys and Base64-encoded payloads as values
    """
    out = {}
    for branch in ('branch_A', 'branch_B', 'branch_C'):
        branch_data = {}
        for section in ('texts', 'images', 'bins'):
            branch_data[section] = {}
            for k, v in bundle.get(section, {}).items():
                if section in ('images', 'bins'):
                    data_bytes = Path(v).read_bytes()
                else:  # texts
                    data_bytes = Path(v).read_text(encoding='utf-8').encode('utf-8')
                branch_data[section][k] = base64.b64encode(data_bytes).decode('ascii')
        out[branch] = json.dumps(branch_data, separators=(',', ':'))
    return out

if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Build a combined payload from a JSON bundle manifest")
    parser.add_argument("bundle", help="Path to bundle JSON file")
    parser.add_argument("-o", "--output", help="Output file (writes bytes)")
    args = parser.parse_args()

    manifest_path = Path(args.bundle)
    if not manifest_path.exists():
        print(f"Bundle file not found: {manifest_path}", file=sys.stderr)
        sys.exit(2)

    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    payloads_per_branch = build_payload(manifest)

    if args.output:
        out_path = Path(args.output)
        out_path.write_text(json.dumps(payloads_per_branch), encoding='utf-8')
        print(f"Wrote payloads for {len(payloads_per_branch)} branches to {out_path}")
    else:
        sys.stdout.buffer.write(json.dumps(payloads_per_branch).encode('utf-8'))
